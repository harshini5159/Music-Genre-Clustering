"""Content-based music recommendation engine based on acoustic features.

Recommends songs similar to a given song by computing cosine similarity
over standardized numerical audio features (tempo, RMS energy, spectral
centroid, spectral rolloff, zero-crossing rate, MFCCs, chroma features).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

from fastapi import HTTPException
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler

from schemas import RecommendedSong, RecommendationResponse

BASE_DIR = Path(__file__).resolve().parent
CATALOG_PATH = BASE_DIR / "catalog.json"
AUDIO_DIR = BASE_DIR / "audio"
FEATURES_CSV = BASE_DIR / "audio_features.csv"
CLUSTERED_CSV = BASE_DIR / "clustered_songs.csv"

PREVIEWS_CATALOG_PATH = BASE_DIR / "previews_catalog.json"

# Metadata and non-acoustic columns to exclude from similarity calculation.
# Titles, artists, languages, filenames, and cluster IDs must NOT be used as features.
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
    "audio_url",
    "preview_url",
    "stream_url",
}


def load_catalog() -> List[Dict[str, Any]]:
    """Load song catalog entries from catalog.json and previews_catalog.json."""
    entries: List[Dict[str, Any]] = []

    if CATALOG_PATH.is_file():
        try:
            with CATALOG_PATH.open("r", encoding="utf-8") as f:
                data = json.load(f)
            songs = data.get("songs", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
            for s in songs:
                if isinstance(s, dict) and s.get("id"):
                    item = dict(s)
                    item.setdefault("is_preview", False)
                    entries.append(item)
        except (json.JSONDecodeError, OSError):
            pass

    if PREVIEWS_CATALOG_PATH.is_file():
        try:
            with PREVIEWS_CATALOG_PATH.open("r", encoding="utf-8") as f:
                p_data = json.load(f)
            if isinstance(p_data, list):
                for p in p_data:
                    if isinstance(p, dict) and p.get("id"):
                        entries.append(p)
        except Exception:
            pass

    return entries


def load_feature_dataset() -> Tuple[pd.DataFrame, List[str]]:
    """Load acoustic feature dataset and return (clean_df, feature_columns).

    Prefers clustered_songs.csv if present (since it includes cluster labels),
    otherwise falls back to audio_features.csv.
    """
    csv_path = CLUSTERED_CSV if CLUSTERED_CSV.is_file() else FEATURES_CSV
    if not csv_path.is_file():
        return pd.DataFrame(), []

    try:
        df = pd.read_csv(csv_path)
    except Exception:
        return pd.DataFrame(), []

    if df.empty:
        return pd.DataFrame(), []

    catalog = load_catalog()
    filename_to_song = {s["filename"]: s for s in catalog if "filename" in s}
    id_to_song = {s["id"]: s for s in catalog}

    # Match each row to its catalog song ID
    song_ids = []
    for _, row in df.iterrows():
        matched_id = None
        cand_id = ""
        raw_sid = row.get("song_id")
        raw_id = row.get("id")
        if pd.notna(raw_sid) and str(raw_sid).strip() and str(raw_sid).strip().lower() != "nan":
            cand_id = str(raw_sid).strip()
        elif pd.notna(raw_id) and str(raw_id).strip() and str(raw_id).strip().lower() != "nan":
            cand_id = str(raw_id).strip()

        if cand_id and cand_id in id_to_song:
            matched_id = cand_id
        elif cand_id and (cand_id.startswith("audius-") or row.get("is_preview")):
            matched_id = cand_id
        else:
            fn = str(row.get("filename", "")).strip()
            if fn in filename_to_song:
                matched_id = filename_to_song[fn]["id"]
            elif fn and Path(fn).name in filename_to_song:
                matched_id = filename_to_song[Path(fn).name]["id"]
            else:
                row_title = str(row.get("title", "")).strip().lower()
                for s in catalog:
                    if s.get("title", "").strip().lower() == row_title:
                        matched_id = s["id"]
                        break

        song_ids.append(matched_id)

    df["song_id"] = song_ids
    # Drop rows that could not be matched to any catalog song
    df = df.dropna(subset=["song_id"])
    # Drop duplicate rows for the same song ID (keep first)
    df = df.drop_duplicates(subset=["song_id"]).reset_index(drop=True)

    # Select numerical audio feature columns only
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    feature_columns = [
        col for col in numeric_cols if col not in NON_ACOUSTIC_COLUMNS
    ]

    return df, feature_columns


def get_recommendations(
    song_id: str,
    limit: int = 5,
) -> RecommendationResponse:
    """Recommend songs acoustically similar to `song_id` using cosine similarity.

    Parameters
    ----------
    song_id: str
        The ID of the seed song to find recommendations for.
    limit: int
        Maximum number of recommendations to return (default: 5).

    Returns
    -------
    RecommendationResponse
        Structured response with query metadata, recommended songs, and similarity scores.
    """
    catalog = load_catalog()
    if not catalog:
        raise HTTPException(status_code=404, detail="Song catalog is empty.")

    catalog_map = {s["id"]: s for s in catalog}
    query_song = catalog_map.get(song_id)

    if not query_song:
        raise HTTPException(
            status_code=404,
            detail=f"Song with id '{song_id}' was not found in the catalog.",
        )

    df, feature_cols = load_feature_dataset()

    if df.empty or not feature_cols:
        return RecommendationResponse(
            query_song_id=song_id,
            query_song_title=query_song.get("title", ""),
            recommendations=[],
            total_catalog_songs=len(catalog),
            total_analyzed_songs=0,
            message="No analyzed audio features found. Run audio_analysis.py to generate acoustic features.",
        )

    query_mask = df["song_id"] == song_id
    if not query_mask.any():
        raise HTTPException(
            status_code=404,
            detail=f"Audio features have not been analyzed for '{query_song.get('title', song_id)}'. Run audio_analysis.py first.",
        )

    # If the catalog only has 1 analyzed song in total, there are no candidates to recommend
    if len(df) <= 1:
        return RecommendationResponse(
            query_song_id=song_id,
            query_song_title=query_song.get("title", ""),
            recommendations=[],
            total_catalog_songs=len(catalog),
            total_analyzed_songs=len(df),
            message="Only 1 song is currently analyzed in the library. Add more audio files to backend/audio/ and run audio_analysis.py to enable recommendations.",
        )

    # Clean numerical features: replace infs with nan, impute with column median, fallback to 0.0
    feature_matrix = df[feature_cols].replace([np.inf, -np.inf], np.nan)
    feature_matrix = feature_matrix.fillna(feature_matrix.median()).fillna(0.0)

    # Standardize features so features with large scales (e.g. spectral centroid)
    # do not overpower features with smaller scales (e.g. RMS energy, chroma).
    scaler = StandardScaler()
    scaled_matrix = scaler.fit_transform(feature_matrix)
    scaled_matrix = np.nan_to_num(scaled_matrix, nan=0.0)

    query_index = df.index[query_mask][0]
    query_vector = scaled_matrix[query_index].reshape(1, -1)

    # Compute cosine similarity between the query song and all songs in the dataset
    sim_scores = cosine_similarity(query_vector, scaled_matrix)[0]

    # Collect and sort candidate recommendations (excluding the query song itself)
    candidates = []
    for idx, score in enumerate(sim_scores):
        if idx == query_index:
            continue  # Exclude self

        cand_row = df.iloc[idx]
        cand_id = cand_row["song_id"]
        cand_cat = catalog_map.get(cand_id)
        if not cand_cat:
            continue

        raw_score = float(score)
        # Cosine similarity ranges from -1 to 1; convert to 0-100% normalized scale
        percentage = round(max(0.0, min(100.0, (raw_score + 1.0) / 2.0 * 100)), 1)

        cluster_val = cand_row.get("cluster")
        cluster_int = int(cluster_val) if pd.notna(cluster_val) else None

        tempo_val = cand_row.get("tempo_bpm")
        tempo_float = round(float(tempo_val), 1) if pd.notna(tempo_val) else None

        rms_val = cand_row.get("rms_energy")
        rms_float = round(float(rms_val), 4) if pd.notna(rms_val) else None

        filename = cand_cat.get("filename", "")
        is_p = bool(cand_cat.get("is_preview")) or (
            pd.notna(cand_row.get("is_preview")) and str(cand_row.get("is_preview")).strip().lower() in ("true", "1")
        )
        p_src = cand_cat.get("preview_source") or (str(cand_row.get("preview_source")) if pd.notna(cand_row.get("preview_source")) else None) if is_p else None
        
        raw_url = cand_cat.get("audio_url")
        if not raw_url and "audio_url" in cand_row and pd.notna(cand_row["audio_url"]):
            val = str(cand_row["audio_url"]).strip()
            if val and val.lower() != "nan":
                raw_url = val
        audio_url = str(raw_url) if raw_url else f"/audio/{filename}"

        candidates.append(
            RecommendedSong(
                id=cand_id,
                title=cand_cat.get("title", cand_id),
                artist=cand_cat.get("artist", "Unknown Artist"),
                language=cand_cat.get("language", "Unknown"),
                audio_url=audio_url,
                similarity_score=round(raw_score, 4),
                similarity_percentage=percentage,
                cluster=cluster_int,
                tempo_bpm=tempo_float,
                rms_energy=rms_float,
                is_preview=is_p,
                preview_source=p_src,
            )
        )

    # Sort descending by similarity score
    candidates.sort(key=lambda s: s.similarity_score, reverse=True)
    top_recommendations = candidates[: max(1, limit)]

    # Helpful message if fewer songs than limit exist in catalog
    msg = None
    if len(top_recommendations) < limit:
        msg = (
            f"Showing {len(top_recommendations)} recommendation(s). "
            f"Add more songs to the catalog to discover more acoustically similar music."
        )

    return RecommendationResponse(
        query_song_id=song_id,
        query_song_title=query_song.get("title", ""),
        recommendations=top_recommendations,
        total_catalog_songs=len(catalog),
        total_analyzed_songs=len(df),
        message=msg,
    )
