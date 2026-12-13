"""Audio Clustering Analytics and Mathematical Distance Service.

Provides scientific and statistical calculations for K-Means clustering,
PCA dimensionality reduction, cluster size distributions, feature averages,
heatmaps, and multi-dimensional Euclidean distances.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

from fastapi import HTTPException
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from schemas import (
    ClusteringStats,
    PcaPoint,
    ClusterSize,
    ClusterAverages,
    FeatureHeatmap,
    SongClusterRow,
    ClusteringAnalyticsResponse,
    EuclideanNeighbor,
    EuclideanDistanceResponse,
)

BASE_DIR = Path(__file__).resolve().parent
CATALOG_PATH = BASE_DIR / "catalog.json"
PREVIEWS_CATALOG_PATH = BASE_DIR / "previews_catalog.json"
AUDIO_DIR = BASE_DIR / "audio"
FEATURES_CSV = BASE_DIR / "audio_features.csv"
CLUSTERED_CSV = BASE_DIR / "clustered_songs.csv"

# Columns to strictly exclude from numerical acoustic feature computations.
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


def load_catalog_entries() -> List[Dict[str, Any]]:
    """Read catalog.json and previews_catalog.json safely."""
    entries: List[Dict[str, Any]] = []

    # 1. Local catalog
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
        except Exception:
            pass

    # 2. Online previews catalog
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


def load_clean_clustered_dataset() -> Tuple[pd.DataFrame, List[str], List[Dict[str, Any]]]:
    """Load dataset, match catalog song IDs, and extract numeric audio features."""
    catalog = load_catalog_entries()
    if not catalog:
        return pd.DataFrame(), [], []

    csv_path = CLUSTERED_CSV if CLUSTERED_CSV.is_file() else FEATURES_CSV
    if not csv_path.is_file():
        return pd.DataFrame(), [], catalog

    try:
        df = pd.read_csv(csv_path)
    except Exception:
        return pd.DataFrame(), [], catalog

    if df.empty:
        return pd.DataFrame(), [], catalog

    filename_to_song = {s["filename"]: s for s in catalog if "filename" in s}
    id_to_song = {s["id"]: s for s in catalog}

    song_ids = []
    song_ids = []
    for _, row in df.iterrows():
        matched_id = None

        candidate_id = ""
        raw_sid = row.get("song_id")
        raw_id = row.get("id")
        if pd.notna(raw_sid) and str(raw_sid).strip() and str(raw_sid).strip().lower() != "nan":
            candidate_id = str(raw_sid).strip()
        elif pd.notna(raw_id) and str(raw_id).strip() and str(raw_id).strip().lower() != "nan":
            candidate_id = str(raw_id).strip()

        if candidate_id and candidate_id in id_to_song:
            matched_id = candidate_id
        elif candidate_id and (candidate_id.startswith("audius-") or row.get("is_preview")):
            matched_id = candidate_id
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
    df = df.dropna(subset=["song_id"])
    df = df.drop_duplicates(subset=["song_id"]).reset_index(drop=True)

    numeric_cols = df.select_dtypes(include=[np.number]).columns
    feature_cols = [
        col for col in numeric_cols if col not in NON_ACOUSTIC_COLUMNS
    ]

    return df, feature_cols, catalog


def get_clustering_analytics() -> ClusteringAnalyticsResponse:
    """Compute and compile comprehensive clustering and dimensionality analytics."""
    df, feature_cols, catalog = load_clean_clustered_dataset()

    if df.empty or not feature_cols:
        empty_stats = ClusteringStats(
            total_songs=0,
            feature_count=0,
            feature_names=[],
            n_clusters=0,
            inertia=None,
            pca_explained_variance=[],
            pca_total_explained_variance=0.0,
            silhouette_score=None,
            silhouette_note="No analyzed audio features found.",
            dataset_limitation_note="Run audio_analysis.py and music_clustering.py to populate features.",
        )
        return ClusteringAnalyticsResponse(
            statistics=empty_stats,
            pca_points=[],
            cluster_sizes=[],
            cluster_averages=[],
            feature_heatmap=FeatureHeatmap(features=[], clusters=[], matrix=[]),
            songs=[],
        )

    cat_map = {s["id"]: s for s in catalog}
    n_samples = len(df)
    n_features = len(feature_cols)

    # 1. Clean & Standardize features
    X = df[feature_cols].replace([np.inf, -np.inf], np.nan)
    X = X.fillna(X.median()).fillna(0.0)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_scaled = np.nan_to_num(X_scaled, nan=0.0)

    # 2. Cluster labels & K-Means Inertia
    if "cluster" in df.columns and df["cluster"].notna().all():
        labels = df["cluster"].astype(int).to_numpy()
    else:
        n_clusters_auto = min(3, max(1, n_samples - 1))
        km = KMeans(n_clusters=n_clusters_auto, random_state=42, n_init=10)
        labels = km.fit_predict(X_scaled)
        df["cluster"] = labels

    unique_clusters = sorted(list(set(labels.tolist())))
    n_clusters = len(unique_clusters)

    # Calculate K-Means inertia
    inertia: Optional[float] = None
    try:
        # Re-fit or fit KMeans with the current cluster count to compute inertia
        km_model = KMeans(n_clusters=max(1, n_clusters), random_state=42, n_init=10)
        km_model.fit(X_scaled)
        inertia = round(float(km_model.inertia_), 4)
    except Exception:
        inertia = None

    # 3. Silhouette Score (only when mathematically valid: 2 <= k < n)
    silhouette: Optional[float] = None
    silhouette_note: Optional[str] = None
    if n_clusters >= 2 and n_clusters < n_samples:
        try:
            score_val = silhouette_score(X_scaled, labels)
            silhouette = round(float(score_val), 4)
            silhouette_note = "Calculated across standardized acoustic feature vectors."
        except Exception as e:
            silhouette = None
            silhouette_note = f"Could not calculate silhouette score: {e}"
    else:
        silhouette = None
        silhouette_note = (
            f"Not available: Silhouette score requires at least 2 clusters and strictly more "
            f"samples than clusters (currently {n_clusters} cluster(s) across {n_samples} song(s))."
        )

    # 4. PCA Projection (2 Components for visualization)
    n_components = min(2, X_scaled.shape[0], X_scaled.shape[1])
    pca = PCA(n_components=n_components)
    reduced = pca.fit_transform(X_scaled)

    explained_var = [
        round(float(ratio * 100), 2) for ratio in pca.explained_variance_ratio_
    ]
    total_explained = round(float(sum(explained_var)), 2)

    # Pad with 0.0 if only 1 component could be computed
    pca_1_vals = reduced[:, 0]
    pca_2_vals = reduced[:, 1] if n_components > 1 else np.zeros(n_samples)

    pca_points: List[PcaPoint] = []
    song_rows: List[SongClusterRow] = []

    for i in range(n_samples):
        row = df.iloc[i]
        sid = row["song_id"]
        c_entry = cat_map.get(sid, {})

        title = c_entry.get("title") or str(row.get("title", sid))
        artist = c_entry.get("artist") or str(row.get("artist", "Unknown"))
        language = c_entry.get("language") or str(row.get("language", "Unknown"))
        fn = c_entry.get("filename", str(row.get("filename", "")))
        cluster_id = int(labels[i])

        is_preview = bool(c_entry.get("is_preview")) or (
            pd.notna(row.get("is_preview")) and str(row.get("is_preview")).strip().lower() in ("true", "1")
        )
        preview_source = c_entry.get("preview_source") or (str(row.get("preview_source")) if pd.notna(row.get("preview_source")) else None) if is_preview else None
        raw_url = c_entry.get("audio_url")
        if not raw_url and "audio_url" in row and pd.notna(row["audio_url"]):
            val = str(row["audio_url"]).strip()
            if val and val.lower() != "nan":
                raw_url = val
        audio_url = str(raw_url) if raw_url else f"/audio/{fn}"
        analyzed_segment = (
            round(float(row["analyzed_segment_duration"]), 1)
            if "analyzed_segment_duration" in row and pd.notna(row["analyzed_segment_duration"])
            else None
        )

        pca_points.append(
            PcaPoint(
                song_id=sid,
                title=title,
                artist=artist,
                language=language,
                cluster=cluster_id,
                pca_1=round(float(pca_1_vals[i]), 4),
                pca_2=round(float(pca_2_vals[i]), 4),
                is_preview=is_preview,
                preview_source=preview_source,
            )
        )

        song_rows.append(
            SongClusterRow(
                id=sid,
                title=title,
                artist=artist,
                language=language,
                filename=fn,
                audio_url=audio_url,
                cluster=cluster_id,
                tempo_bpm=round(float(row["tempo_bpm"]), 1) if "tempo_bpm" in row and pd.notna(row["tempo_bpm"]) else None,
                rms_energy=round(float(row["rms_energy"]), 4) if "rms_energy" in row and pd.notna(row["rms_energy"]) else None,
                spectral_centroid=round(float(row["spectral_centroid"]), 1) if "spectral_centroid" in row and pd.notna(row["spectral_centroid"]) else None,
                spectral_rolloff=round(float(row["spectral_rolloff"]), 1) if "spectral_rolloff" in row and pd.notna(row["spectral_rolloff"]) else None,
                zero_crossing_rate=round(float(row["zero_crossing_rate"]), 4) if "zero_crossing_rate" in row and pd.notna(row["zero_crossing_rate"]) else None,
                duration_seconds=round(float(row["duration_seconds"]), 1) if "duration_seconds" in row and pd.notna(row["duration_seconds"]) else None,
                is_preview=is_preview,
                preview_source=preview_source,
                analyzed_segment_duration=analyzed_segment,
            )
        )

    # 5. Cluster Sizes
    cluster_sizes: List[ClusterSize] = []
    for c_id in unique_clusters:
        count = int(np.sum(labels == c_id))
        pct = round(count / n_samples * 100, 1)
        cluster_sizes.append(ClusterSize(cluster=c_id, count=count, percentage=pct))

    # 6. Cluster Averages (Raw and Standardized)
    # Selected prominent audio features for clear visual comparison
    comparison_features = [
        col for col in ["tempo_bpm", "rms_energy", "spectral_centroid", "spectral_rolloff", "zero_crossing_rate"]
        if col in feature_cols
    ]

    cluster_averages: List[ClusterAverages] = []
    for c_id in unique_clusters:
        c_mask = labels == c_id
        raw_dict = {}
        for feat in comparison_features:
            raw_dict[feat] = round(float(np.mean(X.loc[c_mask, feat])), 4)

        # Standardized z-score mean
        std_dict = {}
        for feat in comparison_features:
            feat_idx = feature_cols.index(feat)
            std_dict[feat] = round(float(np.mean(X_scaled[c_mask, feat_idx])), 4)

        cluster_averages.append(
            ClusterAverages(
                cluster=c_id,
                raw_features=raw_dict,
                standardized_features=std_dict,
            )
        )

    # 7. Feature Heatmap Matrix
    heatmap_matrix: List[List[float]] = []
    for c_id in unique_clusters:
        c_mask = labels == c_id
        c_feature_means = []
        for feat_idx in range(n_features):
            mean_z = float(np.mean(X_scaled[c_mask, feat_idx]))
            c_feature_means.append(round(mean_z, 3))
        heatmap_matrix.append(c_feature_means)

    heatmap_data = FeatureHeatmap(
        features=feature_cols,
        clusters=unique_clusters,
        matrix=heatmap_matrix,
    )

    # Dataset limitation explanation
    limitation_note: Optional[str] = None
    if n_samples <= 3:
        limitation_note = (
            f"The current audio library contains {n_samples} analyzed song(s). "
            f"With very small sample sizes, clustering and PCA serve as an algorithmic "
            f"and mathematical demonstration. A larger, diverse music catalog is recommended "
            f"for generalized cluster separation."
        )

    local_count = sum(1 for p in pca_points if not p.is_preview)
    preview_count = sum(1 for p in pca_points if p.is_preview)

    stats = ClusteringStats(
        total_songs=n_samples,
        local_song_count=local_count,
        preview_song_count=preview_count,
        feature_count=n_features,
        feature_names=feature_cols,
        n_clusters=n_clusters,
        inertia=inertia,
        pca_explained_variance=explained_var,
        pca_total_explained_variance=total_explained,
        silhouette_score=silhouette,
        silhouette_note=silhouette_note,
        dataset_limitation_note=limitation_note,
    )

    return ClusteringAnalyticsResponse(
        statistics=stats,
        pca_points=pca_points,
        cluster_sizes=cluster_sizes,
        cluster_averages=cluster_averages,
        feature_heatmap=heatmap_data,
        songs=song_rows,
    )


def get_euclidean_distances(song_id: str) -> EuclideanDistanceResponse:
    """Calculate Euclidean distances from song_id to all other songs in standardized feature space."""
    df, feature_cols, catalog = load_clean_clustered_dataset()

    if df.empty or not feature_cols:
        raise HTTPException(
            status_code=404,
            detail="No analyzed audio features available to calculate distances.",
        )

    cat_map = {s["id"]: s for s in catalog}
    query_cat = cat_map.get(song_id)

    query_mask = df["song_id"] == song_id
    if not query_mask.any():
        raise HTTPException(
            status_code=404,
            detail=f"Song '{song_id}' not found in the analyzed feature dataset.",
        )

    query_title = query_cat.get("title", song_id) if query_cat else song_id

    # Clean & Standardize
    X = df[feature_cols].replace([np.inf, -np.inf], np.nan)
    X = X.fillna(X.median()).fillna(0.0)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_scaled = np.nan_to_num(X_scaled, nan=0.0)

    query_idx = df.index[query_mask][0]
    query_vec = X_scaled[query_idx]

    cluster_col = df["cluster"] if "cluster" in df.columns else None
    query_cluster = int(cluster_col.iloc[query_idx]) if cluster_col is not None and pd.notna(cluster_col.iloc[query_idx]) else None

    # Calculate Euclidean distance: d(u, v) = sqrt(sum((u_i - v_i)^2))
    neighbors: List[EuclideanNeighbor] = []
    for idx in range(len(df)):
        if idx == query_idx:
            continue  # Exclude self

        cand_row = df.iloc[idx]
        cand_id = cand_row["song_id"]
        cand_cat = cat_map.get(cand_id, {})
        cand_vec = X_scaled[idx]

        dist = float(np.linalg.norm(query_vec - cand_vec))
        # Relative closeness score: 100 / (1 + distance)
        closeness = round(100.0 / (1.0 + dist), 1)

        c_val = cand_row.get("cluster")
        c_int = int(c_val) if pd.notna(c_val) else None
        fn = cand_cat.get("filename", str(cand_row.get("filename", "")))
        is_p = bool(cand_cat.get("is_preview")) or (
            pd.notna(cand_row.get("is_preview")) and str(cand_row.get("is_preview")).strip().lower() in ("true", "1")
        )
        p_src = cand_cat.get("preview_source") or (str(cand_row.get("preview_source")) if pd.notna(cand_row.get("preview_source")) else None) if is_p else None
        raw_url = cand_cat.get("audio_url")
        if not raw_url and "audio_url" in cand_row and pd.notna(cand_row["audio_url"]):
            val = str(cand_row["audio_url"]).strip()
            if val and val.lower() != "nan":
                raw_url = val
        audio_url = str(raw_url) if raw_url else f"/audio/{fn}"

        neighbors.append(
            EuclideanNeighbor(
                id=cand_id,
                title=cand_cat.get("title") or str(cand_row.get("title", cand_id)),
                artist=cand_cat.get("artist") or str(cand_row.get("artist", "Unknown")),
                language=cand_cat.get("language") or str(cand_row.get("language", "Unknown")),
                audio_url=audio_url,
                cluster=c_int,
                euclidean_distance=round(dist, 4),
                relative_closeness_percentage=closeness,
                is_preview=is_p,
                preview_source=p_src,
            )
        )

    neighbors.sort(key=lambda n: n.euclidean_distance)

    explanation = (
        f"Euclidean distance was calculated across all {len(feature_cols)} standardized "
        f"acoustic feature dimensions: d(u, v) = √∑(u_i - v_i)². Standardizing features "
        f"ensures features with large ranges (e.g., Spectral Rolloff ~3000 Hz) do not drown out "
        f"fine-grained metrics (e.g., RMS Energy ~0.15). Smaller Euclidean distances "
        f"indicate greater acoustic proximity in multi-dimensional space."
    )

    return EuclideanDistanceResponse(
        query_song_id=song_id,
        query_song_title=query_title,
        query_cluster=query_cluster,
        features_used=feature_cols,
        nearest_songs=neighbors,
        explanation=explanation,
    )
