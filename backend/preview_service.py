"""Audio Preview Import and Processing Service.

Provides a secure, verified workflow to import and analyze short music previews
from documented online music APIs (e.g., Audius API) to expand the acoustic
dataset while minimizing local storage. Temporary audio files are safely streamed
to memory/temp files, analyzed via librosa, and deleted immediately.
"""

from __future__ import annotations

import ipaddress
import json
import os
from pathlib import Path
import re
import socket
import tempfile
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

import librosa
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from schemas import (
    ImportedTrackResult,
    PreviewImportRequest,
    PreviewImportResponse,
    PreviewProviderInfo,
    PreviewSearchResponse,
    PreviewSearchResultItem,
)

BASE_DIR = Path(__file__).resolve().parent
AUDIO_DIR = BASE_DIR / "audio"
CATALOG_PATH = BASE_DIR / "catalog.json"
PREVIEWS_CATALOG_PATH = BASE_DIR / "previews_catalog.json"
FEATURES_CSV = BASE_DIR / "audio_features.csv"
CLUSTERED_CSV = BASE_DIR / "clustered_songs.csv"
PLOT_PATH = BASE_DIR / "music_clusters.png"

# Configurable limits with safe defaults
AUDIUS_APP_NAME = os.getenv("AUDIUS_APP_NAME", "MusicDiscoveryResearch")
MAX_PREVIEW_DURATION_SECONDS = float(os.getenv("PREVIEW_MAX_DURATION_SECONDS", "30.0"))
PREVIEW_BUFFER_BYTES = int(os.getenv("PREVIEW_BUFFER_BYTES", str(2 * 1024 * 1024)))  # 2 MB is ample for ~35-45s of 320kbps MP3
MAX_FILE_SIZE_BYTES = int(os.getenv("PREVIEW_MAX_FILE_SIZE_BYTES", str(10 * 1024 * 1024)))  # 10 MB absolute safety ceiling
NETWORK_TIMEOUT_SECONDS = float(os.getenv("PREVIEW_TIMEOUT_SECONDS", "10.0"))

# SSRF Approved Domain patterns
APPROVED_HOST_PATTERNS = [
    re.compile(r"^([a-zA-Z0-9-]+\.)*audius\.co$"),
    re.compile(r"^([a-zA-Z0-9-]+\.)*cloudflarestorage\.com$"),
    re.compile(r"^([a-zA-Z0-9-]+\.)*open-audio-validator\.com$"),
    re.compile(r"^([a-zA-Z0-9-]+\.)*theblueprint\.xyz$"),
    re.compile(r"^([a-zA-Z0-9-]+\.)*archive\.org$"),
]

# Non-acoustic metadata columns that should never enter clustering feature vectors
NON_ACOUSTIC_COLUMNS = {
    "id",
    "song_id",
    "filename",
    "title",
    "artist",
    "language",
    "genre",
    "cluster",
    "pca_1",
    "pca_2",
    "is_preview",
    "preview_source",
    "analyzed_segment_duration",
    "preview_url",
    "stream_url",
}


def get_available_providers() -> List[PreviewProviderInfo]:
    """Return documented and supported preview providers with usage terms and configuration details."""
    return [
        PreviewProviderInfo(
            id="audius",
            name="Audius API (Verified)",
            status="Active - No API Key Required",
            description=(
                "Decentralized, open-source streaming platform for independent artists. "
                "Provides official REST API endpoints for track discovery and direct MP3 audio previews."
            ),
            terms_summary=(
                "Documented developer API (https://docs.audius.org) permits third-party music "
                "discovery and stream playback. Previews are streamed as standard MP3 without scraping."
            ),
            requires_key=False,
            env_var_key="AUDIUS_APP_NAME",
            preview_format="MP3 (audio/mpeg)",
            max_duration_seconds=int(MAX_PREVIEW_DURATION_SECONDS),
        ),
        PreviewProviderInfo(
            id="archive",
            name="Internet Archive (Archive.org Audio)",
            status="Active - No API Key Required",
            description=(
                "Public domain and Creative Commons audio collections available via Archive.org's "
                "official search API."
            ),
            terms_summary=(
                "Open access API (https://archive.org/help/aboutsearch.htm) for public cultural "
                "and historical audio recordings."
            ),
            requires_key=False,
            env_var_key=None,
            preview_format="MP3 (audio/mpeg)",
            max_duration_seconds=int(MAX_PREVIEW_DURATION_SECONDS),
        ),
    ]


def validate_url_security(url: str) -> None:
    """Protect against SSRF: check URL scheme, domain allowlist, and IP resolution."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme.lower() != "https":
        raise ValueError(f"Insecure scheme '{parsed.scheme}'. Only HTTPS is permitted.")

    hostname = (parsed.hostname or "").lower()
    if not hostname:
        raise ValueError("Missing hostname in preview URL.")

    # Check approved host pattern
    if not any(pattern.match(hostname) for pattern in APPROVED_HOST_PATTERNS):
        raise ValueError(
            f"Host '{hostname}' is not in the approved provider allowlist. "
            "Requests are restricted to verified audio providers."
        )

    # Resolve IP and check for private / loopback addresses
    try:
        addr_info = socket.getaddrinfo(hostname, 443, socket.AF_UNSPEC, socket.SOCK_STREAM)
    except Exception as e:
        raise ValueError(f"Could not resolve host '{hostname}': {e}")

    for _, _, _, _, sockaddr in addr_info:
        ip_str = sockaddr[0]
        try:
            ip_obj = ipaddress.ip_address(ip_str)
            if (
                ip_obj.is_private
                or ip_obj.is_loopback
                or ip_obj.is_link_local
                or ip_obj.is_multicast
                or ip_obj.is_reserved
            ):
                raise ValueError(
                    f"SSRF violation: Host '{hostname}' resolves to forbidden address {ip_str}."
                )
        except ValueError as err:
            if "SSRF violation" in str(err):
                raise
            # Ignore standard parsing errors for exotic addresses


def load_previews_catalog() -> List[Dict[str, Any]]:
    """Read the persistent preview metadata catalog."""
    if not PREVIEWS_CATALOG_PATH.is_file():
        return []
    try:
        with PREVIEWS_CATALOG_PATH.open("r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def save_previews_catalog(entries: List[Dict[str, Any]]) -> None:
    """Save preview metadata catalog."""
    with PREVIEWS_CATALOG_PATH.open("w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)


def search_audius_previews(query: str = "trending", limit: int = 5, genre: Optional[str] = None) -> PreviewSearchResponse:
    """Query Audius official API for available tracks and preview streams."""
    base_endpoint = "https://discoveryprovider.audius.co/v1/tracks"

    if query.strip().lower() in ("trending", ""):
        api_url = f"{base_endpoint}/trending?app_name={urllib.parse.quote(AUDIUS_APP_NAME)}&limit={limit * 2}"
        if genre:
            api_url += f"&genre={urllib.parse.quote(genre)}"
    else:
        api_url = f"{base_endpoint}/search?query={urllib.parse.quote(query)}&app_name={urllib.parse.quote(AUDIUS_APP_NAME)}&limit={limit * 2}"

    validate_url_security(api_url)

    req = urllib.request.Request(
        api_url,
        headers={
            "User-Agent": f"MusicDiscoveryResearch/1.0 ({AUDIUS_APP_NAME})",
            "Accept": "application/json",
        },
    )

    with urllib.request.urlopen(req, timeout=NETWORK_TIMEOUT_SECONDS) as resp:
        if resp.status != 200:
            raise ValueError(f"Audius API returned status {resp.status}")
        raw_data = resp.read().decode("utf-8")
        json_resp = json.loads(raw_data)

    track_items = json_resp.get("data", [])
    existing_previews = {p["id"] for p in load_previews_catalog()}

    results: List[PreviewSearchResultItem] = []
    for t in track_items:
        t_id = str(t.get("id", "")).strip()
        if not t_id:
            continue
        full_id = f"audius-{t_id}"

        # Stream endpoint for this track
        stream_url = f"https://discoveryprovider.audius.co/v1/tracks/{t_id}/stream?app_name={urllib.parse.quote(AUDIUS_APP_NAME)}"

        user_obj = t.get("user") or {}
        artist_name = user_obj.get("name") or "Audius Artist"
        title = t.get("title") or "Untitled Track"
        track_genre = t.get("genre") or "Electronic"
        duration = float(t.get("duration", 0))

        results.append(
            PreviewSearchResultItem(
                id=full_id,
                title=title,
                artist=artist_name,
                genre=track_genre,
                duration_seconds=duration,
                preview_available=True,
                stream_url=stream_url,
                provider="audius",
            )
        )
        if len(results) >= limit:
            break

    return PreviewSearchResponse(
        provider="audius",
        query=query,
        total_found=len(results),
        items=results,
    )


def extract_features_from_preview_stream(stream_url: str) -> Tuple[Dict[str, float], float]:
    """Download preview stream safely into a temporary file, extract 31 audio features, and delete temp file."""
    validate_url_security(stream_url)

    req = urllib.request.Request(
        stream_url,
        headers={
            "User-Agent": f"MusicDiscoveryResearch/1.0 ({AUDIUS_APP_NAME})",
            "Accept": "audio/*, */*",
        },
    )

    temp_path: Optional[str] = None
    try:
        with urllib.request.urlopen(req, timeout=NETWORK_TIMEOUT_SECONDS) as resp:
            # Handle possible redirect: validate final URL
            final_url = resp.geturl()
            validate_url_security(final_url)

            content_type = (resp.headers.get("Content-Type") or "").lower()
            valid_types = ("audio/", "application/octet-stream", "video/mp4", "application/x-")
            if not any(vt in content_type for vt in valid_types):
                raise ValueError(f"Invalid Content-Type '{content_type}' for audio preview.")

            # Create temporary file for decoding
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_file:
                temp_path = tmp_file.name
                total_bytes = 0
                while True:
                    chunk = resp.read(64 * 1024)
                    if not chunk:
                        break
                    tmp_file.write(chunk)
                    total_bytes += len(chunk)
                    # Stop reading once we have buffered sufficient data for a 30s preview snippet
                    if total_bytes >= PREVIEW_BUFFER_BYTES:
                        break
                    if total_bytes > MAX_FILE_SIZE_BYTES:
                        break

        if not temp_path or os.path.getsize(temp_path) < 1024:
            raise ValueError("Downloaded preview is empty or incomplete.")

        # Load audio snippet into librosa (capped at MAX_PREVIEW_DURATION_SECONDS)
        y, sr = librosa.load(temp_path, sr=22050, mono=True, duration=MAX_PREVIEW_DURATION_SECONDS)
        if len(y) == 0:
            raise ValueError("No readable audio samples in preview.")

        actual_duration = float(librosa.get_duration(y=y, sr=sr))

        features: Dict[str, float] = {
            "duration_seconds": actual_duration,
            "tempo_bpm": float(librosa.feature.tempo(y=y, sr=sr)[0]),
            "rms_energy": float(np.mean(librosa.feature.rms(y=y))),
            "spectral_centroid": float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))),
            "spectral_rolloff": float(np.mean(librosa.feature.spectral_rolloff(y=y, sr=sr))),
            "zero_crossing_rate": float(np.mean(librosa.feature.zero_crossing_rate(y=y))),
        }

        # 13 MFCC coefficients
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        for i in range(13):
            features[f"mfcc_{i + 1}"] = float(np.mean(mfcc[i]))

        # 12 Chroma features
        chroma = librosa.feature.chroma_stft(y=y, sr=sr)
        for i in range(12):
            features[f"chroma_{i + 1}"] = float(np.mean(chroma[i]))

        return features, actual_duration

    finally:
        # Guarantee cleanup: temporary audio file is never left on disk
        if temp_path and os.path.exists(temp_path):
            try:
                os.unlink(temp_path)
            except Exception:
                pass


def recalculate_clusters_and_dataset() -> Tuple[int, int, Optional[float], Optional[str]]:
    """Merge local features and preview features, re-cluster, compute PCA, and update clustered_songs.csv."""
    if not FEATURES_CSV.is_file():
        return 0, 0, None, "No features CSV file found."

    df = pd.read_csv(FEATURES_CSV)
    if df.empty:
        return 0, 0, None, "Empty features dataset."

    numeric_cols = df.select_dtypes(include=[np.number]).columns
    feature_cols = [c for c in numeric_cols if c not in NON_ACOUSTIC_COLUMNS]

    if not feature_cols or len(df) == 0:
        return len(df), 0, None, "No numeric features available."

    n_samples = len(df)
    X = df[feature_cols].replace([np.inf, -np.inf], np.nan)
    X = X.fillna(X.median()).fillna(0.0)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_scaled = np.nan_to_num(X_scaled, nan=0.0)

    # Determine K-Means cluster count dynamically (2 or 3 clusters when sample size permits)
    n_clusters = min(3, max(1, n_samples - 1))
    km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = km.fit_predict(X_scaled)
    df["cluster"] = labels

    # PCA 2D coordinates
    n_components = min(2, X_scaled.shape[0], X_scaled.shape[1])
    pca = PCA(n_components=n_components)
    reduced = pca.fit_transform(X_scaled)

    df["pca_1"] = reduced[:, 0]
    df["pca_2"] = reduced[:, 1] if n_components > 1 else 0.0

    # Save updated clustered songs CSV
    df.to_csv(CLUSTERED_CSV, index=False, encoding="utf-8-sig")

    # Calculate Silhouette score if valid
    silhouette: Optional[float] = None
    silhouette_note: Optional[str] = None
    if n_clusters >= 2 and n_clusters < n_samples:
        try:
            silhouette = round(float(silhouette_score(X_scaled, labels)), 4)
            silhouette_note = "Computed across standardized acoustic feature space."
        except Exception as e:
            silhouette = None
            silhouette_note = f"Could not calculate silhouette: {e}"
    else:
        silhouette = None
        silhouette_note = (
            f"Silhouette requires at least 2 clusters and strictly more samples than clusters "
            f"(currently {n_clusters} cluster(s) across {n_samples} song(s))."
        )

    return n_samples, n_clusters, silhouette, silhouette_note


def import_previews_workflow(request: PreviewImportRequest) -> PreviewImportResponse:
    """Execute the preview import workflow: fetch metadata, process streams, extract features, and update dataset."""
    provider_id = request.provider.lower().strip()
    if provider_id != "audius":
        raise ValueError(
            f"Provider '{request.provider}' is not supported yet. Currently supported: 'audius'."
        )

    # Search provider for candidates
    search_resp = search_audius_previews(
        query=request.query,
        limit=request.limit,
        genre=request.genre,
    )

    existing_previews = {p["id"]: p for p in load_previews_catalog()}
    existing_df = pd.read_csv(FEATURES_CSV) if FEATURES_CSV.is_file() else pd.DataFrame()

    existing_titles = set()
    if not existing_df.empty:
        for _, row in existing_df.iterrows():
            t = str(row.get("title", "")).strip().lower()
            a = str(row.get("artist", "")).strip().lower()
            if t and a:
                existing_titles.add((t, a))

    succeeded: List[ImportedTrackResult] = []
    failed: List[ImportedTrackResult] = []
    new_feature_rows: List[Dict[str, Any]] = []
    new_catalog_entries: List[Dict[str, Any]] = []

    for item in search_resp.items:
        # Prevent duplicates
        if item.id in existing_previews:
            failed.append(
                ImportedTrackResult(
                    id=item.id,
                    title=item.title,
                    artist=item.artist,
                    genre=item.genre,
                    analyzed_duration=0.0,
                    is_preview=True,
                    success=False,
                    error="Track is already imported in the dataset (duplicate skipped).",
                )
            )
            continue

        if (item.title.strip().lower(), item.artist.strip().lower()) in existing_titles:
            failed.append(
                ImportedTrackResult(
                    id=item.id,
                    title=item.title,
                    artist=item.artist,
                    genre=item.genre,
                    analyzed_duration=0.0,
                    is_preview=True,
                    success=False,
                    error="A track with identical title and artist already exists in catalog.",
                )
            )
            continue

        if not item.stream_url:
            failed.append(
                ImportedTrackResult(
                    id=item.id,
                    title=item.title,
                    artist=item.artist,
                    genre=item.genre,
                    analyzed_duration=0.0,
                    is_preview=True,
                    success=False,
                    error="No preview audio stream URL provided by the source.",
                )
            )
            continue

        try:
            # Extract 31 audio features from the safe stream
            features, seg_duration = extract_features_from_preview_stream(item.stream_url)

            # Assemble row with metadata and numerical features
            row_dict = dict(features)
            row_dict["id"] = item.id
            row_dict["song_id"] = item.id
            row_dict["title"] = item.title
            row_dict["artist"] = item.artist
            row_dict["language"] = item.genre
            row_dict["genre"] = item.genre
            row_dict["filename"] = f"{item.id}.mp3"
            row_dict["audio_url"] = item.stream_url
            row_dict["is_preview"] = True
            row_dict["preview_source"] = "Audius API (Verified)"
            row_dict["analyzed_segment_duration"] = round(seg_duration, 2)

            new_feature_rows.append(row_dict)

            # Metadata entry for catalog
            cat_entry = {
                "id": item.id,
                "title": item.title,
                "artist": item.artist,
                "language": item.genre,
                "genre": item.genre,
                "filename": f"{item.id}.mp3",
                "audio_url": item.stream_url,
                "is_preview": True,
                "preview_source": "Audius API (Verified)",
                "analyzed_segment_duration": round(seg_duration, 2),
            }
            new_catalog_entries.append(cat_entry)

            succeeded.append(
                ImportedTrackResult(
                    id=item.id,
                    title=item.title,
                    artist=item.artist,
                    genre=item.genre,
                    analyzed_duration=round(seg_duration, 2),
                    is_preview=True,
                    success=True,
                    error=None,
                )
            )

        except Exception as e:
            failed.append(
                ImportedTrackResult(
                    id=item.id,
                    title=item.title,
                    artist=item.artist,
                    genre=item.genre,
                    analyzed_duration=0.0,
                    is_preview=True,
                    success=False,
                    error=str(e),
                )
            )

    # Persist newly imported features if any succeeded
    if new_feature_rows:
        all_previews = load_previews_catalog()
        all_previews.extend(new_catalog_entries)
        save_previews_catalog(all_previews)

        if FEATURES_CSV.is_file():
            df_old = pd.read_csv(FEATURES_CSV)
            df_new = pd.DataFrame(new_feature_rows)
            # Ensure consistent columns
            df_combined = pd.concat([df_old, df_new], ignore_index=True)
        else:
            df_combined = pd.DataFrame(new_feature_rows)

        df_combined.to_csv(FEATURES_CSV, index=False, encoding="utf-8-sig")

        # Recalculate clusters and PCA
        total_size, n_clusters, sil_score, sil_note = recalculate_clusters_and_dataset()
    else:
        total_size = len(existing_df) if not existing_df.empty else 0
        n_clusters = 1
        sil_score = None
        sil_note = "No new tracks were imported."

    msg = (
        f"Import completed: {len(succeeded)} preview(s) successfully analyzed and integrated, "
        f"{len(failed)} failed or skipped. Total dataset size: {total_size} tracks across {n_clusters} cluster(s)."
    )

    return PreviewImportResponse(
        success=len(succeeded) > 0,
        provider=provider_id,
        total_requested=len(search_resp.items),
        succeeded_count=len(succeeded),
        failed_count=len(failed),
        imported_tracks=succeeded,
        failed_tracks=failed,
        total_dataset_size=total_size,
        n_clusters=n_clusters,
        silhouette_score=sil_score,
        silhouette_note=sil_note,
        message=msg,
    )


def clear_imported_previews() -> Tuple[int, int]:
    """Remove all imported preview records and restore dataset to local songs only."""
    if PREVIEWS_CATALOG_PATH.is_file():
        try:
            PREVIEWS_CATALOG_PATH.unlink()
        except Exception:
            pass

    if not FEATURES_CSV.is_file():
        return 0, 0

    df = pd.read_csv(FEATURES_CSV)
    if "is_preview" in df.columns:
        df_local = df[df["is_preview"] != True].reset_index(drop=True)
    else:
        df_local = df

    df_local.to_csv(FEATURES_CSV, index=False, encoding="utf-8-sig")
    total_samples, n_clusters, _, _ = recalculate_clusters_and_dataset()
    return total_samples, n_clusters
