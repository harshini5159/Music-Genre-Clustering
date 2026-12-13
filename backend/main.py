
import hashlib
import json
import time
import urllib.request
import urllib.parse
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from rooms import create_room, join_room, get_room, list_rooms, process_ws_message, build_sync_state
from recommendations import get_recommendations
from clustering_analytics import get_clustering_analytics, get_euclidean_distances
from preview_service import (
    get_available_providers,
    search_audius_previews,
    import_previews_workflow,
    clear_imported_previews,
)
from schemas import (
    RoomCreateResponse,
    RoomJoinResponse,
    PlaybackState,
    WsMessage,
    WsAction,
    RecommendationResponse,
    ClusteringAnalyticsResponse,
    EuclideanDistanceResponse,
    PreviewProviderInfo,
    PreviewSearchResponse,
    PreviewImportRequest,
    PreviewImportResponse,
)

BASE_DIR = Path(__file__).resolve().parent
AUDIO_DIR = BASE_DIR / "audio"
SONGS_FILE = BASE_DIR / "catalog.json"
PREVIEWS_CATALOG_FILE = BASE_DIR / "previews_catalog.json"

AUDIO_DIR.mkdir(parents=True, exist_ok=True)

# Approved Audius discovery node for proxy streaming
AUDIUS_APP_NAME = "MusicDiscoveryResearch"
NETWORK_TIMEOUT = 15.0

app = FastAPI(title="Music Discovery API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



import mimetypes
import re

mimetypes.add_type("audio/mpeg", ".mpeg")
mimetypes.add_type("audio/mpeg", ".mp3")

SUPPORTED_AUDIO_EXTENSIONS = {".mp3", ".mpeg", ".wav", ".ogg", ".m4a", ".flac", ".aac"}


def _clean_audio_tag(val) -> str:
    if isinstance(val, list) and val:
        val = val[0]
    if isinstance(val, str):
        return re.split(r"::|-SenSongs", val, flags=re.IGNORECASE)[0].strip()
    return ""


def _discover_local_audio(songs: list) -> list:
    """Auto-discover any audio files placed directly in AUDIO_DIR that are not yet in songs."""
    if not AUDIO_DIR.is_dir():
        return songs

    known_filenames = {
        s.get("filename") for s in songs if isinstance(s, dict) and s.get("filename")
    }
    known_ids = {
        s.get("id") for s in songs if isinstance(s, dict) and s.get("id")
    }

    # Normalize existing entries: if a catalog file doesn't exist on disk, check for .mpeg / .mp3 variant
    for s in songs:
        if not isinstance(s, dict):
            continue
        fname = s.get("filename", "")
        if fname and not (AUDIO_DIR / fname).is_file():
            stem = Path(fname).stem.lower().replace(" ", "").replace("_", "")
            for disk_file in AUDIO_DIR.iterdir():
                if disk_file.is_file() and disk_file.suffix.lower() in SUPPORTED_AUDIO_EXTENSIONS:
                    disk_stem = disk_file.stem.lower().replace(" ", "").replace("_", "")
                    if stem == disk_stem:
                        s["filename"] = disk_file.name
                        known_filenames.add(disk_file.name)
                        break

    new_discovered = []
    for path in sorted(AUDIO_DIR.iterdir()):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_AUDIO_EXTENSIONS:
            continue
        if path.name in known_filenames:
            continue

        title = ""
        artist = "Unknown Artist"
        language = "Telugu"
        try:
            from mutagen import File as MutagenFile
            audio = MutagenFile(path, easy=True)
            if audio:
                title = _clean_audio_tag(audio.get("title"))
                tag_artist = _clean_audio_tag(audio.get("artist"))
                if tag_artist:
                    artist = tag_artist
                genre = _clean_audio_tag(audio.get("genre"))
                if genre in ("Telugu", "Hindi", "Tamil"):
                    language = genre
        except Exception:
            pass

        if not title:
            title = path.stem.replace("_", " ").replace("-", " ").title()

        base_id = re.sub(r"[^a-z0-9]+", "-", path.stem.lower()).strip("-") or "song"
        song_id = base_id
        counter = 1
        while song_id in known_ids:
            song_id = f"{base_id}-{counter}"
            counter += 1

        entry = {
            "id": song_id,
            "title": title,
            "artist": artist,
            "language": language,
            "filename": path.name,
        }
        songs.append(entry)
        known_filenames.add(path.name)
        known_ids.add(song_id)
        new_discovered.append(entry)

    # Persist newly discovered files so catalog.json remains the source of truth
    if new_discovered:
        try:
            with SONGS_FILE.open("w", encoding="utf-8") as f:
                json.dump({"songs": songs}, f, indent=2)
        except Exception:
            pass

    return songs


def load_songs():
    if not SONGS_FILE.exists():
        return _discover_local_audio([])

    try:
        with SONGS_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, OSError):
        raise HTTPException(
            status_code=500,
            detail="Could not read the song catalog JSON file",
        )

    # Support both a direct list and {"songs": [...]}
    if isinstance(data, dict):
        songs = data.get("songs", [])
    elif isinstance(data, list):
        songs = data
    else:
        raise HTTPException(
            status_code=500,
            detail="Catalog must be a list or an object containing a songs list",
        )

    if not isinstance(songs, list):
        raise HTTPException(
            status_code=500,
            detail="The 'songs' property must contain a list",
        )

    return _discover_local_audio(songs)


def load_previews_catalog():
    """Load imported online preview track metadata."""
    if not PREVIEWS_CATALOG_FILE.exists():
        return []
    try:
        with PREVIEWS_CATALOG_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []



def _library_fingerprint() -> str:
    """Compute a short hash that changes whenever catalog.json or the audio
    folder contents change.  Used by the frontend to detect library updates."""
    h = hashlib.md5()

    # Hash catalog.json modification time
    if SONGS_FILE.exists():
        h.update(str(SONGS_FILE.stat().st_mtime).encode())
    if PREVIEWS_CATALOG_FILE.exists():
        h.update(str(PREVIEWS_CATALOG_FILE.stat().st_mtime).encode())

    # Hash each audio file name + mtime (sorted for determinism)
    if AUDIO_DIR.is_dir():
        for f in sorted(AUDIO_DIR.iterdir()):
            if f.is_file():
                h.update((f.name + str(f.stat().st_mtime)).encode())

    return h.hexdigest()[:16]


@app.get("/api/library/version")
def library_version():
    """Return a short fingerprint that changes whenever the song library changes.
    The frontend polls this endpoint to detect when it should re-fetch /api/songs.
    """
    return {"version": _library_fingerprint()}


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "message": "Music Discovery backend is running",
    }

# ---------- Room management endpoints ----------

@app.post("/api/rooms")
def api_create_room() -> RoomCreateResponse:
    """Create a new listening room and return its code and host token."""
    return create_room()

@app.post("/api/rooms/{code}/join")
def api_join_room(code: str) -> RoomJoinResponse:
    """Join an existing room by its public code."""
    return join_room(code)

@app.get("/api/rooms")
def api_list_rooms():
    """List all active rooms (debug/administrative endpoint)."""
    return list_rooms()

# ---------- WebSocket endpoint for real‑time sync ----------

@app.websocket("/ws/rooms/{code}")
async def ws_room_endpoint(websocket: WebSocket, code: str):
    await websocket.accept()
    # The client must send a JSON payload immediately containing its client_id.
    try:
        init_msg = await websocket.receive_json()
        client_id = init_msg.get("client_id")
        if not client_id:
            await websocket.close(code=1008)
            return
    except Exception:
        await websocket.close(code=1008)
        return

    room = get_room(code)
    if not room:
        await websocket.close(code=1008)
        return

    # Register the client.
    room.add_client(client_id, websocket)
    # Send the current dynamic authoritative state directly to the new client.
    sync_msg = build_sync_state(room)
    await websocket.send_json(sync_msg.dict())

    # Broadcast updated participant count & state to everyone in the room.
    await room.broadcast(sync_msg)

    # Listen for incoming messages.
    try:
        while True:
            data = await websocket.receive_json()
            msg = WsMessage(**data)
            try:
                broadcast_msg = process_ws_message(room, msg)
                await room.broadcast(broadcast_msg)
            except HTTPException as exc:
                # Do not terminate websocket on validation issue, return notice to caller
                await websocket.send_json({
                    "client_id": "server",
                    "action": "error",
                    "payload": {"detail": exc.detail},
                    "timestamp": time.time(),
                })
    except WebSocketDisconnect:
        room.remove_client(client_id)
        if room.clients:
            await room.broadcast(build_sync_state(room))
    except Exception:
        # On unexpected socket error, ensure cleanup.
        room.remove_client(client_id)
        if room.clients:
            await room.broadcast(build_sync_state(room))
        try:
            await websocket.close()
        except Exception:
            pass


@app.get("/api/songs")
def list_songs(
    language: str | None = Query(default=None),
    search: str | None = Query(default=None),
):
    songs = load_songs()
    results = []

    # --- Local audio files ---
    for song in songs:
        filename = song.get("filename", "")

        # Only allow simple filenames, not arbitrary file paths.
        if (
            not isinstance(filename, str)
            or not filename
            or Path(filename).name != filename
            or filename in {".", ".."}
        ):
            continue

        audio_path = AUDIO_DIR / filename

        if not audio_path.is_file():
            continue

        item = {
            "id": song.get("id", ""),
            "title": song.get("title", ""),
            "artist": song.get("artist", ""),
            "language": song.get("language", ""),
            "audio_url": f"/audio/{filename}",
            "is_preview": False,
        }

        if language and item["language"].lower() != language.lower():
            continue

        if search:
            searchable = (
                item["title"] + " " +
                item["artist"] + " " +
                item["language"]
            ).lower()
            if search.lower() not in searchable:
                continue

        results.append(item)

    # --- Online preview tracks (proxied through /api/previews/stream/<id>) ---
    existing_ids = {r["id"] for r in results}
    for preview in load_previews_catalog():
        p_id = preview.get("id", "")
        if not p_id or p_id in existing_ids:
            continue

        item = {
            "id": p_id,
            "title": preview.get("title", "Untitled"),
            "artist": preview.get("artist", "Unknown Artist"),
            "language": preview.get("language") or preview.get("genre") or "Unknown",
            # Route audio through our backend proxy to avoid CORS issues
            "audio_url": f"/api/previews/stream/{urllib.parse.quote(p_id, safe='')}",
            "is_preview": True,
            "preview_source": preview.get("preview_source", "Audius"),
        }

        if language and item["language"].lower() != language.lower():
            continue

        if search:
            searchable = (
                item["title"] + " " +
                item["artist"] + " " +
                item["language"]
            ).lower()
            if search.lower() not in searchable:
                continue

        results.append(item)
        existing_ids.add(p_id)

    return results


@app.get("/api/recommendations/{song_id}", response_model=RecommendationResponse)
def api_get_recommendations(
    song_id: str,
    limit: int = Query(default=5, ge=1, le=20),
) -> RecommendationResponse:
    """Return top content-based acoustic similarity recommendations for a song."""
    return get_recommendations(song_id=song_id, limit=limit)


@app.get("/api/clustering/analytics", response_model=ClusteringAnalyticsResponse)
def api_get_clustering_analytics() -> ClusteringAnalyticsResponse:
    """Return complete K-Means clustering, PCA coordinates, feature averages, heatmap, and dataset statistics."""
    return get_clustering_analytics()


@app.get("/api/clustering/distances/{song_id}", response_model=EuclideanDistanceResponse)
def api_get_euclidean_distances(song_id: str) -> EuclideanDistanceResponse:
    """Return Euclidean distance comparisons from the query song to all other songs in standardized audio feature space."""
    return get_euclidean_distances(song_id=song_id)


# ---------- Online Audio Preview Workflow Endpoints ----------

@app.get("/api/previews/stream/{track_id}")
def api_stream_preview(track_id: str):
    """Proxy an Audius stream to the browser, avoiding CORS issues.

    Looks up the original stream_url from previews_catalog.json and
    pipes the audio through the FastAPI response so the browser never
    makes a cross-origin request directly to Audius.
    """
    previews = load_previews_catalog()
    entry = next((p for p in previews if p.get("id") == track_id), None)
    if not entry:
        raise HTTPException(status_code=404, detail=f"Preview track '{track_id}' not found.")

    stream_url = entry.get("audio_url", "")
    if not stream_url or not stream_url.startswith("https://"):
        raise HTTPException(status_code=502, detail="No valid stream URL for this preview track.")

    try:
        req = urllib.request.Request(
            stream_url,
            headers={
                "User-Agent": f"MusicDiscoveryResearch/1.0 ({AUDIUS_APP_NAME})",
                "Accept": "audio/*, */*",
            },
        )
        remote = urllib.request.urlopen(req, timeout=NETWORK_TIMEOUT)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Could not reach audio stream: {exc}")

    content_type = remote.headers.get("Content-Type", "audio/mpeg")

    def iter_content():
        try:
            while True:
                chunk = remote.read(64 * 1024)
                if not chunk:
                    break
                yield chunk
        finally:
            remote.close()

    return StreamingResponse(
        iter_content(),
        media_type=content_type,
        headers={
            "Cache-Control": "no-store",
            "Accept-Ranges": "none",
        },
    )


@app.get("/api/previews/providers", response_model=List[PreviewProviderInfo])
def api_get_preview_providers() -> List[PreviewProviderInfo]:
    """List approved online audio preview providers, usage terms, and configuration."""
    return get_available_providers()


@app.get("/api/previews/search", response_model=PreviewSearchResponse)
def api_search_previews(
    query: str = Query(default="trending", description="Search query or 'trending'"),
    limit: int = Query(default=5, ge=1, le=15, description="Number of results to retrieve"),
    genre: Optional[str] = Query(default=None, description="Optional genre filter"),
) -> PreviewSearchResponse:
    """Search or list trending online tracks with authorized preview stream URLs."""
    try:
        return search_audius_previews(query=query, limit=limit, genre=genre)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to query preview provider: {e}")


@app.post("/api/previews/import", response_model=PreviewImportResponse)
def api_import_previews(request: PreviewImportRequest) -> PreviewImportResponse:
    """Download preview clips to temporary memory, extract 31 acoustic features, update dataset, and re-cluster."""
    try:
        return import_previews_workflow(request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Preview import failed: {e}")


@app.post("/api/previews/clear")
def api_clear_previews():
    """Remove imported previews and restore the dataset to local songs only."""
    total, clusters = clear_imported_previews()
    return {
        "status": "ok",
        "message": f"Dataset restored to local songs. Current size: {total} songs in {clusters} cluster(s).",
        "total_songs": total,
        "n_clusters": clusters,
    }


app.mount(
    "/audio",
    StaticFiles(directory=str(AUDIO_DIR)),
    name="audio",
)

