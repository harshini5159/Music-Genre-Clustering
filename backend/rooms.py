import uuid
import random
import string
import time
from typing import Dict, List

from fastapi import HTTPException

from schemas import (
    RoomCreateResponse,
    RoomJoinResponse,
    PlaybackState,
    WsMessage,
    WsAction,
)

# In‑memory store for rooms – suitable for development/testing.
# Production would use a persistent store or redis.
_rooms: Dict[str, "Room"] = {}

def _generate_code(length: int = 6) -> str:
    """Generate a short, human‑readable room code (e.g., 'AB3XZ9')."""
    charset = string.ascii_uppercase + string.digits
    # Ensure uniqueness – in the extremely unlikely event of collision we retry.
    while True:
        code = "".join(random.choices(charset, k=length))
        if code not in _rooms:
            return code

class Room:
    """Container for a listening session.

    Attributes
    ----------
    code: str
        Human‑readable identifier used by clients to join.
    host_id: str
        UUID of the client that created the room – controls privileged actions.
    clients: Dict[str, "WebSocket"]
        Mapping of client_id → WebSocket connection.
    state: PlaybackState
        Authoritative playback state for the room.
    """

    def __init__(self, code: str, host_id: str):
        self.code = code
        self.host_id = host_id
        self.clients: Dict[str, any] = {}
        self.state = PlaybackState()
        self.last_update = time.time()

    def add_client(self, client_id: str, websocket) -> None:
        self.clients[client_id] = websocket

    def remove_client(self, client_id: str) -> None:
        self.clients.pop(client_id, None)

    def get_current_position(self) -> float:
        """Calculate the current playback position in seconds, factoring in elapsed time if playing."""
        if not self.state.is_playing:
            return float(self.state.position)
        elapsed = time.time() - float(self.state.timestamp or time.time())
        return max(0.0, float(self.state.position) + max(0.0, elapsed))

    def get_current_state(self) -> PlaybackState:
        """Return an authoritative snapshot of PlaybackState with the computed position and client count."""
        now = time.time()
        return PlaybackState(
            song_id=self.state.song_id,
            is_playing=self.state.is_playing,
            position=self.get_current_position(),
            volume=self.state.volume,
            queue=self.state.queue,
            timestamp=now,
            peer_count=len(self.clients),
        )

    async def broadcast(self, message: WsMessage) -> None:
        """Send *message* to every connected client in the room.

        This method iterates over the stored WebSocket connections and sends the
        JSON representation of *message* to each. Errors on a single socket are
        caught so that a failure to send to one client does not stop broadcasting
        to others.
        """
        data = message.dict()
        disconnected = []
        for client_id, ws in list(self.clients.items()):
            try:
                await ws.send_json(data)
            except Exception:
                # Mark for removal; the disconnect handler will clean up.
                disconnected.append(client_id)
        for cid in disconnected:
            self.clients.pop(cid, None)

def create_room() -> RoomCreateResponse:
    """Create a new room and return the public code and host token."""
    code = _generate_code()
    host_id = str(uuid.uuid4())
    _rooms[code] = Room(code, host_id)
    return RoomCreateResponse(code=code, host_id=host_id)

def join_room(code: str) -> RoomJoinResponse:
    """Join an existing room; raises 404 if not found."""
    room = _rooms.get(code)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    client_id = str(uuid.uuid4())
    # Note: actual websocket will be attached later via `add_client`.
    return RoomJoinResponse(code=code, client_id=client_id)

def get_room(code: str):
    return _rooms.get(code)

def list_rooms() -> List[RoomCreateResponse]:
    return [RoomCreateResponse(code=r.code, host_id=r.host_id) for r in _rooms.values()]

def process_ws_message(room: Room, msg: WsMessage) -> WsMessage:
    """Apply a client‑sent WS message to the room's state and return the
    *authoritative* message to broadcast.

    The function updates `room.state`, sets a server timestamp, and returns a
    new WsMessage (with the same client_id) that will be sent to all participants.
    """
    now = time.time()
    state = room.state
    action = msg.action
    payload = msg.payload or {}

    # Any participant joined to this room is allowed to control room playback so
    # multiple users in the room stay smoothly synchronized together.
    if msg.client_id not in room.clients and msg.client_id != room.host_id:
        raise HTTPException(status_code=403, detail="Client is not a member of this room")

    if action == WsAction.PLAY:
        # If client provided an explicit position, sync to it; else resume from current position.
        if "position" in payload and payload["position"] is not None:
            state.position = max(0.0, float(payload["position"]))
        else:
            state.position = room.get_current_position()
        state.is_playing = True
        state.timestamp = now
        payload["position"] = state.position
        payload["is_playing"] = True

    elif action == WsAction.PAUSE:
        # When paused, freeze authoritative position at the exact time of pause.
        if "position" in payload and payload["position"] is not None:
            state.position = max(0.0, float(payload["position"]))
        else:
            state.position = room.get_current_position()
        state.is_playing = False
        state.timestamp = now
        payload["position"] = state.position
        payload["is_playing"] = False

    elif action == WsAction.SEEK:
        pos = float(payload.get("position", 0.0))
        state.position = max(0.0, pos)
        state.timestamp = now
        payload["position"] = state.position
        payload["is_playing"] = state.is_playing

    elif action == WsAction.CHANGE_TRACK:
        state.song_id = payload.get("song_id")
        pos = float(payload.get("position", 0.0))
        state.position = max(0.0, pos)
        state.is_playing = True
        state.timestamp = now
        payload["song_id"] = state.song_id
        payload["position"] = state.position
        payload["is_playing"] = True

    elif action == WsAction.QUEUE_UPDATE:
        state.queue = payload.get("queue", [])
        state.timestamp = now

    elif action == WsAction.SYNC_STATE:
        # Return full current state
        curr = room.get_current_state()
        payload = curr.dict()

    else:
        raise HTTPException(status_code=400, detail="Unsupported action")

    # Prepare broadcast message with updated timestamp.
    broadcast_msg = WsMessage(
        client_id=msg.client_id,
        action=action,
        payload=payload,
        timestamp=now,
    )
    return broadcast_msg

def build_sync_state(room: Room) -> WsMessage:
    """Create a SYNC_STATE message containing the full dynamic PlaybackState.
    This is sent to a client when it first connects or reconnects.
    """
    now = time.time()
    curr_state = room.get_current_state()
    return WsMessage(
        client_id="server",
        action=WsAction.SYNC_STATE,
        payload=curr_state.dict(),
        timestamp=now,
    )
