"""Authorized local audio library.

Only files listed in catalog.json AND present on disk are treated as playable.
Missing files are never substituted with a different song.
"""

from __future__ import annotations

import json
from pathlib import Path

try:
    from mutagen import File as MutagenFile
except ImportError:
    # Duration stays null if mutagen is not installed; playback still works.
    MutagenFile = None
from pydantic import BaseModel, Field

BACKEND_DIR = Path(__file__).resolve().parent
AUDIO_DIR = BACKEND_DIR / "audio"
CATALOG_PATH = BACKEND_DIR / "catalog.json"

SUPPORTED_LANGUAGES = ("Telugu", "Tamil", "Hindi")
AUDIO_EXTENSIONS = {".mp3", ".mpeg", ".wav", ".ogg", ".m4a", ".flac", ".aac"}
MEDIA_TYPES = {
    ".mp3": "audio/mpeg",
    ".mpeg": "audio/mpeg",
    ".wav": "audio/wav",
    ".ogg": "audio/ogg",
    ".m4a": "audio/mp4",
    ".flac": "audio/flac",
    ".aac": "audio/aac",
}


class Song(BaseModel):
    id: str
    title: str
    artist: str
    language: str
    duration: float | None = Field(
        default=None,
        description="Length in seconds when it can be read from the file.",
    )
    audio_url: str


class CatalogEntry(BaseModel):
    id: str
    title: str
    artist: str
    language: str
    filename: str


def _load_catalog() -> list[CatalogEntry]:
    if not CATALOG_PATH.is_file():
        return []
    data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    return [CatalogEntry.model_validate(item) for item in data.get("songs", [])]


def _safe_audio_path(filename: str) -> Path | None:
    """Resolve a catalog filename inside AUDIO_DIR. Reject path traversal."""
    if not filename or Path(filename).name != filename:
        return None
    audio_root = AUDIO_DIR.resolve()
    path = (audio_root / filename).resolve()
    if path.parent != audio_root:
        return None
    return path


def _read_duration_seconds(path: Path) -> float | None:
    if MutagenFile is None:
        return None
    try:
        audio = MutagenFile(path)
    except Exception:
        return None
    if audio is None or audio.info is None:
        return None
    length = getattr(audio.info, "length", None)
    if length is None:
        return None
    return round(float(length), 3)


def _read_id3_tags(path: Path) -> tuple[str | None, str | None]:
    if MutagenFile is None:
        return None, None
    try:
        audio = MutagenFile(path, easy=True)
    except Exception:
        return None, None
    if audio is None or audio.tags is None:
        return None, None
    title = audio.tags.get("title", [None])[0]
    artist = audio.tags.get("artist", [None])[0]
    return title, artist


def build_audio_url(song_id: str) -> str:
    return f"/api/songs/{song_id}/audio"


def iter_available_songs() -> list[Song]:
    songs: list[Song] = []
    for entry in _load_catalog():
        if entry.language not in SUPPORTED_LANGUAGES:
            continue
        path = _safe_audio_path(entry.filename)
        if path is None or not path.is_file():
            continue
        if path.suffix.lower() not in AUDIO_EXTENSIONS:
            continue
        tagged_title, tagged_artist = _read_id3_tags(path)
        title = entry.title or tagged_title or path.stem
        artist = entry.artist
        if artist in ("", "Unknown Artist") and tagged_artist:
            artist = tagged_artist
        songs.append(
            Song(
                id=entry.id,
                title=title,
                artist=artist,
                language=entry.language,
                duration=_read_duration_seconds(path),
                audio_url=build_audio_url(entry.id),
            )
        )
    return songs


def get_catalog_entry(song_id: str) -> CatalogEntry | None:
    for entry in _load_catalog():
        if entry.id == song_id:
            return entry
    return None


def get_available_song(song_id: str) -> Song | None:
    for song in iter_available_songs():
        if song.id == song_id:
            return song
    return None


def get_playable_file(song_id: str) -> tuple[Path, str] | None:
    """Return (path, media_type) only if the cataloged file exists."""
    entry = get_catalog_entry(song_id)
    if entry is None:
        return None
    path = _safe_audio_path(entry.filename)
    if path is None or not path.is_file():
        return None
    media_type = MEDIA_TYPES.get(path.suffix.lower(), "application/octet-stream")
    return path, media_type
