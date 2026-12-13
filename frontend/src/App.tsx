import { useEffect, useMemo, useRef, useState } from "react";
import {
  audioUrl,
  fetchHealth,
  fetchLibraryVersion,
  fetchSongs,
  createRoom,
  joinRoom,
  openRoomWs,
  fetchRecommendations,
} from "./api";
import type {
  Song,
  PlaybackState,
  WsMessage,
  RecommendedSong,
} from "./types";
import { WsAction } from "./types";
import { AudioClusteringDashboard } from "./components/AudioClusteringDashboard";
import "./App.css";

const LANGUAGES = ["All", "Telugu", "Tamil", "Hindi"] as const;

function formatTime(seconds: number): string {
  if (!Number.isFinite(seconds) || seconds < 0) return "0:00";

  const total = Math.floor(seconds);
  return `${Math.floor(total / 60)}:${String(total % 60).padStart(2, "0")}`;
}

function App() {
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const clientIdRef = useRef("");
  const applyingRemoteRef = useRef(false);
  const pendingPositionRef = useRef<number | null>(null);
  const pendingPlaybackRef = useRef<boolean | null>(null);
  const remoteTimerRef = useRef<number | null>(null);
  const songsRef = useRef<Song[]>([]);
  const pendingRoomStateRef = useRef<PlaybackState | null>(null);
  const libraryVersionRef = useRef<string | null>(null);

  const [songs, setSongs] = useState<Song[]>([]);
  const [libraryLoading, setLibraryLoading] = useState(true);
  const [libraryError, setLibraryError] = useState("");
  const [healthOk, setHealthOk] = useState(false);

  const [roomCode, setRoomCode] = useState("");
  const [isHost, setIsHost] = useState(false);
  const [roomBusy, setRoomBusy] = useState(false);
  const [roomError, setRoomError] = useState("");
  const [roomStatus, setRoomStatus] = useState("");
  const [peerCount, setPeerCount] = useState(0);
  const [copiedCode, setCopiedCode] = useState(false);
  const [needAudioUnlock, setNeedAudioUnlock] = useState(false);

  const [query, setQuery] = useState("");
  const [language, setLanguage] =
    useState<(typeof LANGUAGES)[number]>("All");

  const [currentId, setCurrentId] = useState<string | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [audioLoading, setAudioLoading] = useState(false);
  const [playerError, setPlayerError] = useState("");
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [volume, setVolume] = useState(0.8);

  const [recommendations, setRecommendations] = useState<RecommendedSong[]>([]);
  const [recLoading, setRecLoading] = useState(false);
  const [recError, setRecError] = useState("");
  const [recMessage, setRecMessage] = useState<string | null>(null);

  // Tab navigation: "player" | "analytics"
  const [activeTab, setActiveTab] = useState<"player" | "analytics">("player");

  // Load acoustic recommendations whenever the active song changes
  useEffect(() => {
    if (!currentId) {
      setRecommendations([]);
      setRecError("");
      setRecMessage(null);
      return;
    }

    let active = true;
    setRecLoading(true);
    setRecError("");
    setRecMessage(null);

    fetchRecommendations(currentId, 5)
      .then((data) => {
        if (!active) return;
        setRecommendations(data.recommendations || []);
        setRecMessage(data.message ?? null);
      })
      .catch((err: unknown) => {
        if (!active) return;
        setRecommendations([]);
        setRecError(
          err instanceof Error
            ? err.message
            : "Could not load recommendations for this song.",
        );
      })
      .finally(() => {
        if (active) setRecLoading(false);
      });

    return () => {
      active = false;
    };
  }, [currentId]);

  useEffect(() => {
    songsRef.current = songs;
    if (songs.length > 0 && pendingRoomStateRef.current) {
      const pending = pendingRoomStateRef.current;
      pendingRoomStateRef.current = null;
      void applyRemotePlayback(pending);
    }
  }, [songs]);

  const filteredSongs = useMemo(() => {
    const needle = query.trim().toLowerCase();

    return songs.filter((song) => {
      const languageMatch =
        language === "All" || song.language === language;

      const textMatch =
        !needle ||
        song.title.toLowerCase().includes(needle) ||
        song.artist.toLowerCase().includes(needle);

      return languageMatch && textMatch;
    });
  }, [songs, query, language]);

  const currentSong =
    songs.find((song) => song.id === currentId) ?? null;

  const currentIndex = filteredSongs.findIndex(
    (song) => song.id === currentId,
  );

  // Backend health check.
  useEffect(() => {
    let active = true;

    fetchHealth()
      .then(() => {
        if (active) setHealthOk(true);
      })
      .catch(() => {
        if (active) setHealthOk(false);
      });

    return () => {
      active = false;
    };
  }, []);

  // Load songs.
  useEffect(() => {
    let active = true;

    setLibraryLoading(true);
    setLibraryError("");

    fetchSongs()
      .then((data) => {
        if (active) setSongs(data);
      })
      .catch((error: unknown) => {
        if (!active) return;

        setSongs([]);
        setLibraryError(
          error instanceof Error
            ? error.message
            : "Could not load the song library.",
        );
      })
      .finally(() => {
        if (active) setLibraryLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  // Poll for library changes every 3 seconds and silently refresh the song list.
  useEffect(() => {
    const interval = setInterval(() => {
      fetchLibraryVersion()
        .then((version) => {
          if (libraryVersionRef.current === null) {
            // First poll — just record the baseline, no reload needed.
            libraryVersionRef.current = version;
            return;
          }
          if (version !== libraryVersionRef.current) {
            libraryVersionRef.current = version;
            // Silently refresh song list without showing loading indicator.
            fetchSongs()
              .then((data) => setSongs(data))
              .catch(() => {
                // Ignore transient errors during background refresh.
              });
          }
        })
        .catch(() => {
          // Ignore transient network errors during polling.
        });
    }, 3000);

    return () => clearInterval(interval);
  }, []);


  // Apply volume to the audio element.
  useEffect(() => {
    if (audioRef.current) {
      audioRef.current.volume = volume;
    }
  }, [volume]);

  // Periodic drift check & sync while in a room and playing
  useEffect(() => {
    if (!roomCode || !isPlaying) return;

    const interval = setInterval(() => {
      sendRoomAction(WsAction.SYNC_STATE, {});
    }, 4000);

    return () => clearInterval(interval);
  }, [roomCode, isPlaying]);

  // Close the WebSocket when the component unmounts.
  useEffect(() => {
    return () => {
      if (remoteTimerRef.current !== null) {
        window.clearTimeout(remoteTimerRef.current);
      }

      const socket = wsRef.current;
      wsRef.current = null;

      if (socket && socket.readyState < WebSocket.CLOSING) {
        socket.close();
      }
    };
  }, []);

  function sendRoomAction(
    action: WsAction,
    payload: Record<string, unknown> = {},
  ) {
    const socket = wsRef.current;

    if (
      !socket ||
      socket.readyState !== WebSocket.OPEN ||
      !clientIdRef.current ||
      applyingRemoteRef.current
    ) {
      return;
    }

    const message: WsMessage = {
      client_id: clientIdRef.current,
      action,
      payload,
    };

    try {
      socket.send(JSON.stringify(message));
    } catch {
      setRoomError("Could not send the playback update.");
    }
  }

  function releaseRemoteGuard(delayMs = 300) {
    if (remoteTimerRef.current !== null) {
      window.clearTimeout(remoteTimerRef.current);
    }

    remoteTimerRef.current = window.setTimeout(() => {
      applyingRemoteRef.current = false;
      remoteTimerRef.current = null;
    }, delayMs);
  }

  // Update the listener's player from a complete authoritative server state.
  async function applyRemotePlayback(state: PlaybackState) {
    const audio = audioRef.current;
    if (!audio) return;

    if (typeof state.peer_count === "number") {
      setPeerCount(state.peer_count);
    }

    // If songs are still loading from backend, buffer state until songs are loaded
    if (songsRef.current.length === 0 && libraryLoading) {
      pendingRoomStateRef.current = state;
      return;
    }

    applyingRemoteRef.current = true;

    try {
      if (typeof state.volume === "number") {
        setVolume(Math.max(0, Math.min(1, state.volume)));
      }

      // Latency compensation between server timestamp and client receipt
      const nowSec = Date.now() / 1000;
      const latency = state.timestamp ? Math.max(0, nowSec - state.timestamp) : 0;
      const safeLatency = latency < 4 ? latency : 0;
      const basePos =
        typeof state.position === "number" && Number.isFinite(state.position)
          ? Math.max(0, state.position)
          : 0;
      const targetPosition = state.is_playing ? basePos + safeLatency : basePos;

      pendingPositionRef.current = targetPosition;
      pendingPlaybackRef.current = Boolean(state.is_playing);

      if (state.song_id) {
        const songExists = songsRef.current.some(
          (song) => song.id === state.song_id,
        );

        if (!songExists) {
          setRoomError(
            "The room's current song is not found in your song library.",
          );
          return;
        }

        if (state.song_id !== currentId) {
          setCurrentId(state.song_id);
          setCurrentTime(targetPosition);
          setAudioLoading(true);
          return;
        }
      }

      // If the audio element already has this song ready
      if (audio.readyState >= HTMLMediaElement.HAVE_METADATA) {
        const maxDuration =
          Number.isFinite(audio.duration) && audio.duration > 0
            ? audio.duration
            : targetPosition;
        const finalTarget = Math.min(targetPosition, maxDuration);

        // Correct drift only if difference exceeds 0.4s to avoid audio glitching
        if (Math.abs(audio.currentTime - finalTarget) > 0.4) {
          audio.currentTime = finalTarget;
          setCurrentTime(finalTarget);
        }
        pendingPositionRef.current = null;

        if (state.is_playing) {
          try {
            await audio.play();
            setIsPlaying(true);
            setNeedAudioUnlock(false);
            setPlayerError("");
          } catch {
            setIsPlaying(false);
            setNeedAudioUnlock(true);
          }
        } else {
          audio.pause();
          setIsPlaying(false);
        }

        pendingPlaybackRef.current = null;
      }
    } finally {
      releaseRemoteGuard(300);
    }
  }

  function handleWsMessage(event: MessageEvent) {
    let message: WsMessage;

    try {
      message = JSON.parse(event.data) as WsMessage;
    } catch {
      console.error("Invalid WebSocket message:", event.data);
      return;
    }

    if (message.action === WsAction.SYNC_STATE) {
      void applyRemotePlayback(message.payload as PlaybackState);
      setRoomStatus(`Connected to room ${roomCode}`);
      return;
    }

    if (message.action === WsAction.CHANGE_TRACK) {
      const payload = (message.payload || {}) as {
        song_id?: string;
        position?: number;
      };

      if (!payload.song_id) return;

      applyingRemoteRef.current = true;
      const startPos =
        typeof payload.position === "number" ? payload.position : 0;
      pendingPositionRef.current = startPos;
      pendingPlaybackRef.current = true;

      setCurrentId(payload.song_id);
      setCurrentTime(startPos);
      setPlayerError("");
      setAudioLoading(true);
      setIsPlaying(true);

      releaseRemoteGuard(500);
      return;
    }

    if (message.action === WsAction.PLAY) {
      applyingRemoteRef.current = true;
      pendingPlaybackRef.current = true;

      const payload = (message.payload || {}) as { position?: number };
      const audio = audioRef.current;

      if (audio && audio.readyState >= HTMLMediaElement.HAVE_METADATA) {
        if (typeof payload.position === "number") {
          const latency = message.timestamp
            ? Math.max(0, Date.now() / 1000 - message.timestamp)
            : 0;
          const target = payload.position + (latency < 4 ? latency : 0);
          if (Math.abs(audio.currentTime - target) > 0.3) {
            audio.currentTime = Math.min(
              target,
              Number.isFinite(audio.duration) && audio.duration > 0
                ? audio.duration
                : target,
            );
            setCurrentTime(audio.currentTime);
          }
        }

        void audio
          .play()
          .then(() => {
            setIsPlaying(true);
            setNeedAudioUnlock(false);
            setPlayerError("");
          })
          .catch(() => {
            setIsPlaying(false);
            setNeedAudioUnlock(true);
          });
      } else {
        if (typeof payload.position === "number") {
          pendingPositionRef.current = payload.position;
        }
        setIsPlaying(true);
      }

      releaseRemoteGuard(300);
      return;
    }

    if (message.action === WsAction.PAUSE) {
      applyingRemoteRef.current = true;
      pendingPlaybackRef.current = false;

      const payload = (message.payload || {}) as { position?: number };
      const audio = audioRef.current;

      if (audio) {
        audio.pause();
        if (typeof payload.position === "number") {
          audio.currentTime = payload.position;
          setCurrentTime(payload.position);
        }
      }

      setIsPlaying(false);
      releaseRemoteGuard(300);
      return;
    }

    if (message.action === WsAction.SEEK) {
      const payload = (message.payload || {}) as {
        position?: number;
        is_playing?: boolean;
      };
      const position = payload.position;

      if (typeof position === "number" && Number.isFinite(position)) {
        applyingRemoteRef.current = true;
        const target = Math.max(0, position);
        const audio = audioRef.current;

        if (audio && audio.readyState >= HTMLMediaElement.HAVE_METADATA) {
          audio.currentTime = Math.min(
            target,
            Number.isFinite(audio.duration) && audio.duration > 0
              ? audio.duration
              : target,
          );
          setCurrentTime(audio.currentTime);
          pendingPositionRef.current = null;

          if (payload.is_playing) {
            void audio.play().catch(() => {});
          }
        } else {
          pendingPositionRef.current = target;
        }

        releaseRemoteGuard(300);
      }
    }
  }

  function connectToRoom(code: string, id: string) {
    const previous = wsRef.current;
    wsRef.current = null;

    if (previous && previous.readyState < WebSocket.CLOSING) {
      previous.close();
    }

    clientIdRef.current = id;

    const socket = openRoomWs(code);
    wsRef.current = socket;

    socket.onopen = () => {
      const initMsg = { client_id: clientIdRef.current };
      try {
        socket.send(JSON.stringify(initMsg));
      } catch (e) {
        console.error("Failed to send init client_id", e);
      }
      setRoomError("");
      setRoomStatus(`Connected to room ${code}`);
    };

    socket.onmessage = handleWsMessage;

    socket.onerror = () => {
      setRoomError(
        "Room connection error. Check that the backend is running.",
      );
    };

    socket.onclose = () => {
      if (wsRef.current === socket) {
        wsRef.current = null;
        setRoomStatus("Disconnected from room");
        setPeerCount(0);
      }
    };
  }

  async function handleCreateRoom() {
    // Prime the audio element within the user click gesture
    if (audioRef.current) {
      audioRef.current.load();
    }

    setRoomBusy(true);
    setRoomError("");

    try {
      const result = await createRoom();

      if (!result.code || !result.host_id) {
        throw new Error("The server did not return a room code and host ID.");
      }

      setRoomCode(result.code);
      setIsHost(true);
      connectToRoom(result.code, result.host_id);
    } catch (error) {
      setRoomError(
        error instanceof Error ? error.message : "Could not create room.",
      );
    } finally {
      setRoomBusy(false);
    }
  }

  async function handleJoinRoom() {
    const code = roomCode.trim().toUpperCase();

    if (!code) {
      setRoomError("Enter a room code first.");
      return;
    }

    // Prime the audio element within the user click gesture to satisfy browser autoplay policy
    if (audioRef.current) {
      audioRef.current.load();
    }

    setRoomBusy(true);
    setRoomError("");

    try {
      const result = await joinRoom(code);

      if (!result.client_id) {
        throw new Error("The server did not return a client ID.");
      }

      setRoomCode(code);
      setIsHost(false);
      connectToRoom(code, result.client_id);
    } catch (error) {
      setRoomError(
        error instanceof Error ? error.message : "Could not join room.",
      );
    } finally {
      setRoomBusy(false);
    }
  }

  function handleLeaveRoom() {
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    setRoomCode("");
    clientIdRef.current = "";
    setIsHost(false);
    setPeerCount(0);
    setRoomStatus("");
    setRoomError("");
    setNeedAudioUnlock(false);
  }

  function handleCopyCode() {
    if (!roomCode) return;
    navigator.clipboard
      .writeText(roomCode)
      .then(() => {
        setCopiedCode(true);
        setTimeout(() => setCopiedCode(false), 2000);
      })
      .catch(() => {});
  }

  function handleAudioUnlock() {
    const audio = audioRef.current;
    if (!audio) return;

    setNeedAudioUnlock(false);
    setPlayerError("");

    void audio
      .play()
      .then(() => {
        setIsPlaying(true);
      })
      .catch((err) => {
        console.error("Playback unlock failed:", err);
      });
  }

  function handleSelectSong(song: Song) {
    setPlayerError("");
    setCurrentTime(0);
    setDuration(song.duration ?? 0);
    setCurrentId(song.id);
    setAudioLoading(true);
    setIsPlaying(true);
    setNeedAudioUnlock(false);

    sendRoomAction(WsAction.CHANGE_TRACK, {
      song_id: song.id,
      position: 0,
    });
  }

  function handlePlaySimilar(rec: RecommendedSong) {
    const matched = songs.find((s) => s.id === rec.id);
    if (matched) {
      handleSelectSong(matched);
    } else {
      handleSelectSong({
        id: rec.id,
        title: rec.title,
        artist: rec.artist,
        language: rec.language,
        duration: null,
        audio_url: rec.audio_url,
      });
    }
  }

  function togglePlayPause() {
    const audio = audioRef.current;
    if (!audio || !currentSong) return;

    if (isPlaying) {
      audio.pause();
      setIsPlaying(false);
      sendRoomAction(WsAction.PAUSE, {
        position: audio.currentTime,
      });
      return;
    }

    setPlayerError("");
    const pos = audio.currentTime;

    void audio
      .play()
      .then(() => {
        setIsPlaying(true);
        setNeedAudioUnlock(false);
        sendRoomAction(WsAction.PLAY, {
          position: pos,
        });
      })
      .catch(() => {
        setIsPlaying(false);
        setNeedAudioUnlock(true);
        setPlayerError(
          "This file could not be played, or the browser blocked playback.",
        );
      });
  }

  function playAtIndex(index: number) {
    const song = filteredSongs[index];
    if (song) handleSelectSong(song);
  }

  function playPrevious() {
    if (filteredSongs.length === 0) return;

    playAtIndex(
      currentIndex < 0
        ? 0
        : (currentIndex - 1 + filteredSongs.length) %
            filteredSongs.length,
    );
  }

  function playNext() {
    if (filteredSongs.length === 0) return;

    playAtIndex(
      currentIndex < 0
        ? 0
        : (currentIndex + 1) % filteredSongs.length,
    );
  }

  function handleSeek(value: number) {
    const audio = audioRef.current;
    if (!audio || !Number.isFinite(audio.duration)) return;

    audio.currentTime = value;
    setCurrentTime(value);

    sendRoomAction(WsAction.SEEK, {
      position: value,
      is_playing: isPlaying,
    });
  }

  function handleMetadata(audio: HTMLAudioElement) {
    setDuration(Number.isFinite(audio.duration) ? audio.duration : 0);
    setAudioLoading(false);

    if (pendingPositionRef.current !== null) {
      const position = pendingPositionRef.current;
      const target =
        Number.isFinite(audio.duration) && audio.duration > 0
          ? Math.min(position, audio.duration)
          : position;

      audio.currentTime = target;
      setCurrentTime(target);
      pendingPositionRef.current = null;
    }

    const shouldPlay = pendingPlaybackRef.current;

    if (shouldPlay === true) {
      void audio
        .play()
        .then(() => {
          setIsPlaying(true);
          setNeedAudioUnlock(false);
          setPlayerError("");
        })
        .catch(() => {
          setIsPlaying(false);
          setNeedAudioUnlock(true);
        });

      pendingPlaybackRef.current = null;
    } else if (shouldPlay === false) {
      audio.pause();
      setIsPlaying(false);
      pendingPlaybackRef.current = null;
    } else if (isPlaying) {
      void audio.play().catch(() => setIsPlaying(false));
    }
  }

  return (
    <div className="app">
      <header className="topbar">
        <div>
          <p className="eyebrow">Real-Time Sync</p>
          <h1>Music Discovery</h1>
        </div>

        <nav className="main-tabs" role="tablist" aria-label="Main navigation">
          <button
            type="button"
            role="tab"
            className={activeTab === "player" ? "main-tab main-tab-active" : "main-tab"}
            aria-selected={activeTab === "player"}
            onClick={() => setActiveTab("player")}
          >
            🎵 Player
          </button>
          <button
            type="button"
            role="tab"
            className={activeTab === "analytics" ? "main-tab main-tab-active" : "main-tab"}
            aria-selected={activeTab === "analytics"}
            onClick={() => setActiveTab("analytics")}
          >
            📊 Analytics
          </button>
        </nav>

        <p className={healthOk ? "status status-ok" : "status status-bad"}>
          {healthOk ? "Backend connected" : "Backend unreachable"}
        </p>
      </header>

      <section className="room-section">
        <div className="room-bar">
          <button
            type="button"
            className="room-btn room-btn-primary"
            onClick={() => void handleCreateRoom()}
            disabled={roomBusy}
          >
            {roomBusy && !roomCode ? "Creating..." : "Create Room"}
          </button>

          <div className="room-input-group">
            <input
              type="text"
              className="room-input"
              placeholder="Enter room code"
              value={roomCode}
              onChange={(event) =>
                setRoomCode(event.target.value.toUpperCase())
              }
              aria-label="Room code"
            />

            <button
              type="button"
              className="room-btn"
              onClick={() => void handleJoinRoom()}
              disabled={roomBusy}
            >
              {roomBusy && roomCode ? "Joining..." : "Join Room"}
            </button>
          </div>

          {roomCode && (
            <div className="room-info-pill">
              <span className="room-code-tag">
                Room: <strong>{roomCode}</strong>
              </span>

              <button
                type="button"
                className="btn-copy"
                onClick={handleCopyCode}
                title="Copy room code"
              >
                {copiedCode ? "Copied!" : "Copy"}
              </button>

              <span className="badge-peers" title="Active synchronized listeners in room">
                👥 {peerCount || 1} Active {peerCount === 1 ? "Listener" : "Listeners"}
              </span>

              <span className="badge-sync">🟢 Sync Active</span>

              <button
                type="button"
                className="btn-leave"
                onClick={handleLeaveRoom}
                title="Leave room"
              >
                Leave
              </button>
            </div>
          )}
        </div>

        {needAudioUnlock && (
          <div className="audio-unlock-banner">
            <span>
              🔊 Synchronized playback ready for{" "}
              <strong>{currentSong?.title ?? "current room song"}</strong>.
            </span>
            <button
              type="button"
              className="btn-tune-in"
              onClick={handleAudioUnlock}
            >
              ▶ Click to Listen in Sync
            </button>
          </div>
        )}

        {roomStatus && !needAudioUnlock && (
          <p className="room-status-text" role="status">
            {roomStatus}
          </p>
        )}
        {roomError && <p className="banner banner-error">{roomError}</p>}
      </section>

      {activeTab === "player" && (
        <>
          <section className="controls-row">
            <input
              className="search"
              type="search"
              placeholder="Search title or artist"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              aria-label="Search songs"
            />

            <div
              className="language-filters"
              role="group"
              aria-label="Filter by language"
            >
              {LANGUAGES.map((item) => (
                <button
                  key={item}
                  type="button"
                  className={language === item ? "chip chip-active" : "chip"}
                  onClick={() => setLanguage(item)}
                >
                  {item}
                </button>
              ))}
            </div>
          </section>

          {libraryLoading && <p className="banner">Loading song library...</p>}
          {libraryError && <p className="banner banner-error">{libraryError}</p>}
          {playerError && <p className="banner banner-error">{playerError}</p>}

          {audioLoading && currentSong && !playerError && (
            <p className="banner">
              Buffering “{currentSong.title}”...
            </p>
          )}

          <div className="layout">
            <section className="library" aria-label="Song list">
              {!libraryLoading && !libraryError && filteredSongs.length === 0 && (
                <p className="empty">
                  No playable songs match this filter. Add authorized audio files
                  to <code>backend/audio/</code> and list them in{" "}
                  <code>backend/catalog.json</code>.
                </p>
              )}

              <ul className="song-list">
                {filteredSongs.map((song) => (
                  <li key={song.id}>
                    <button
                      type="button"
                      className={
                        song.id === currentId
                          ? "song-row song-row-active"
                          : "song-row"
                      }
                      onClick={() => handleSelectSong(song)}
                    >
                      <span className="song-lang">{song.language}</span>

                      <span className="song-meta">
                        <strong>{song.title}</strong>
                        {song.is_preview && (
                          <span
                            className="preview-badge"
                            title={`Online 30s preview via ${song.preview_source ?? "Audius"}`}
                          >
                            🌐 Preview
                          </span>
                        )}
                        <em>{song.artist}</em>
                      </span>

                      <span className="song-duration">
                        {song.duration != null
                          ? formatTime(song.duration)
                          : "--:--"}
                      </span>
                    </button>
                  </li>
                ))}
              </ul>
            </section>

            <section className="player" aria-label="Music player">
              <p className="now-playing-label">
                Now playing {roomCode && <span className="sync-chip">In Room {roomCode}</span>}
              </p>

              <h2>{currentSong?.title ?? "No song selected"}</h2>

              <p className="artist">
                {currentSong
                  ? `${currentSong.artist} · ${currentSong.language}`
                  : "Choose a song to start listening together"}
                {currentSong?.is_preview && (
                  <span className="preview-badge" style={{ marginLeft: 8 }}>
                    🌐 30s Preview · {currentSong.preview_source ?? "Audius"}
                  </span>
                )}
              </p>

              <audio
                ref={audioRef}
                src={currentSong ? audioUrl(currentSong) : undefined}
                preload="auto"
                onLoadedMetadata={(event) => handleMetadata(event.currentTarget)}
                onDurationChange={(event) =>
                  setDuration(event.currentTarget.duration || 0)
                }
                onTimeUpdate={(event) =>
                  setCurrentTime(event.currentTarget.currentTime)
                }
                onWaiting={() => setAudioLoading(true)}
                onCanPlay={() => setAudioLoading(false)}
                onPlaying={() => {
                  setAudioLoading(false);
                  setIsPlaying(true);
                  setPlayerError("");
                  setNeedAudioUnlock(false);
                }}
                onPause={() => setIsPlaying(false)}
                onEnded={() => {
                  setIsPlaying(false);
                  if (isHost || !roomCode) {
                    playNext();
                  }
                }}
                onError={() => {
                  setAudioLoading(false);
                  setIsPlaying(false);
                  setPlayerError(
                    currentSong
                      ? `Audio is unavailable for "${currentSong.title}". Check that the file exists and is served by the backend.`
                      : "Audio is unavailable.",
                  );
                }}
              />

              <label className="seek-label">
                <span>{formatTime(currentTime)}</span>

                <input
                  type="range"
                  min={0}
                  max={duration || 0}
                  step={0.1}
                  value={Math.min(currentTime, duration || 0)}
                  disabled={!currentSong || !duration}
                  onChange={(event) => handleSeek(Number(event.target.value))}
                  aria-label="Seek"
                />

                <span>{formatTime(duration)}</span>
              </label>

              <div className="transport">
                <button
                  type="button"
                  onClick={playPrevious}
                  disabled={filteredSongs.length === 0}
                >
                  Previous
                </button>

                <button
                  type="button"
                  className="play-btn"
                  onClick={togglePlayPause}
                  disabled={!currentSong}
                >
                  {isPlaying ? "Pause" : "Play"}
                </button>

                <button
                  type="button"
                  onClick={playNext}
                  disabled={filteredSongs.length === 0}
                >
                  Next
                </button>
              </div>

              <label className="volume">
                Volume
                <input
                  type="range"
                  min={0}
                  max={1}
                  step={0.01}
                  value={volume}
                  onChange={(event) => setVolume(Number(event.target.value))}
                  aria-label="Volume"
                />
                <span>{Math.round(volume * 100)}%</span>
              </label>

              <section className="similar-songs-panel" aria-label="Similar songs recommendations">
                <div className="similar-header">
                  <h3 className="similar-title">Similar Songs</h3>
                  <span className="similar-tagline">Acoustic Audio Analysis</span>
                </div>

                {recLoading && (
                  <p className="similar-status">Analyzing audio features &amp; calculating similarity...</p>
                )}

                {!recLoading && recError && (
                  <p className="similar-status similar-status-error">{recError}</p>
                )}

                {!recLoading && !recError && recMessage && (
                  <p className="similar-status similar-status-info">{recMessage}</p>
                )}

                {!recLoading && !recError && recommendations.length > 0 && (
                  <ul className="similar-list">
                    {recommendations.map((rec) => (
                      <li key={rec.id} className="similar-card">
                        <div className="similar-details">
                          <div className="similar-main-row">
                            <strong className="similar-song-title">{rec.title}</strong>
                            <span
                              className="similarity-badge"
                              title={`Cosine similarity score: ${rec.similarity_score}`}
                            >
                              {rec.similarity_percentage}% match
                            </span>
                          </div>

                          <div className="similar-sub-row">
                            <span className="similar-artist">{rec.artist} · {rec.language}</span>
                            {rec.cluster !== null && rec.cluster !== undefined && (
                              <span className="cluster-badge" title="K-Means acoustic cluster">
                                Cluster {rec.cluster}
                              </span>
                            )}
                            {rec.tempo_bpm && (
                              <span className="tempo-badge">{rec.tempo_bpm} BPM</span>
                            )}
                          </div>
                        </div>

                        <button
                          type="button"
                          className="btn-similar-play"
                          onClick={() => handlePlaySimilar(rec)}
                          title={`Play ${rec.title}`}
                        >
                          ▶ Play
                        </button>
                      </li>
                    ))}
                  </ul>
                )}

                {!recLoading && !recError && !currentSong && (
                  <p className="similar-status">Select a song above to see acoustic recommendations.</p>
                )}
              </section>

              <p className="hint">
                Audio is synchronized in real-time across all users in room{" "}
                {roomCode ? <strong>{roomCode}</strong> : "session"}.
              </p>
            </section>
          </div>
        </>
      )}

      {activeTab === "analytics" && (
        <AudioClusteringDashboard
          onSelectSong={(song) => {
            setActiveTab("player");
            handleSelectSong(song);
          }}
          currentSongId={currentId}
        />
      )}
    </div>
  );
}

export default App;
