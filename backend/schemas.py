from __future__ import annotations

from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Literal

class RoomCreateResponse(BaseModel):
    """Response payload when a room is created.

    `code` is a short human‑readable identifier that clients use to join the room.
    `host_id` is a secret token that identifies the client that created the room –
    only this client may perform host‑only actions (play, pause, seek, etc.).
    """
    code: str = Field(..., description="Human‑readable room code (e.g., ABC123)")
    host_id: str = Field(..., description="UUID identifying the host client")

class RoomJoinResponse(BaseModel):
    """Response payload when a client joins an existing room.

    `code` repeats the room code, and `client_id` is a UUID for this particular
    connection (used to correlate WebSocket messages with the room).
    """
    code: str
    client_id: str = Field(..., description="UUID identifying this client in the room")

class PlaybackState(BaseModel):
    song_id: Optional[str] = None
    is_playing: bool = False
    position: float = 0.0  # seconds
    volume: float = 0.8
    queue: List[str] = Field(default_factory=list)
    # Server timestamp (seconds since epoch) of the last state change – helps clients
    # reconcile network lag and buffering.
    timestamp: float = 0.0
    peer_count: Optional[int] = None

class SyncStateMessage(BaseModel):
    """Full state broadcast sent to a client when it joins or reconnects."""
    action: Literal["sync_state"] = "sync_state"
    payload: PlaybackState

class WsAction(str, Enum):
    PLAY = "play"
    PAUSE = "pause"
    SEEK = "seek"
    CHANGE_TRACK = "change_track"
    QUEUE_UPDATE = "queue_update"
    SYNC_STATE = "sync_state"

class WsMessage(BaseModel):
    """Message format exchanged over the WebSocket.

    `client_id` identifies the sender (must match the token returned on join).
    `action` specifies the type of event.
    `payload` carries action‑specific data.
    `timestamp` is the server‑generated time when the message is processed.
    """
    client_id: str
    action: WsAction
    payload: dict
    timestamp: Optional[float] = None

class RecommendedSong(BaseModel):
    id: str
    title: str
    artist: str
    language: str
    audio_url: str
    similarity_score: float = Field(..., description="Cosine similarity score between -1.0 and 1.0")
    similarity_percentage: float = Field(..., description="Similarity expressed as a percentage (0-100%)")
    cluster: Optional[int] = Field(default=None, description="K-Means acoustic cluster if clustered data is available")
    tempo_bpm: Optional[float] = Field(default=None, description="Analyzed tempo in beats per minute")
    rms_energy: Optional[float] = Field(default=None, description="Analyzed RMS energy")
    is_preview: bool = Field(default=False, description="Whether this track is an online audio preview")
    preview_source: Optional[str] = Field(default=None, description="Source provider for online preview")

class RecommendationResponse(BaseModel):
    query_song_id: str
    query_song_title: str
    recommendations: List[RecommendedSong] = Field(default_factory=list)
    total_catalog_songs: int = 0
    total_analyzed_songs: int = 0
    message: Optional[str] = None

# ---------- Clustering Analytics Dashboard Schemas ----------

class ClusteringStats(BaseModel):
    total_songs: int
    local_song_count: int = 0
    preview_song_count: int = 0
    feature_count: int
    feature_names: List[str]
    n_clusters: int
    inertia: Optional[float] = None
    pca_explained_variance: List[float] = Field(default_factory=list, description="Explained variance percentage for each component")
    pca_total_explained_variance: float = 0.0
    silhouette_score: Optional[float] = None
    silhouette_note: Optional[str] = None
    dataset_limitation_note: Optional[str] = None

class PcaPoint(BaseModel):
    song_id: str
    title: str
    artist: str
    language: str
    cluster: int
    pca_1: float
    pca_2: float
    is_preview: bool = False
    preview_source: Optional[str] = None

class ClusterSize(BaseModel):
    cluster: int
    count: int
    percentage: float

class ClusterAverages(BaseModel):
    cluster: int
    raw_features: Dict[str, float]
    standardized_features: Dict[str, float]

class FeatureHeatmap(BaseModel):
    features: List[str]
    clusters: List[int]
    matrix: List[List[float]]  # [cluster_idx][feature_idx] (mean z-scores)

class SongClusterRow(BaseModel):
    id: str
    title: str
    artist: str
    language: str
    filename: str
    audio_url: str
    cluster: int
    tempo_bpm: Optional[float] = None
    rms_energy: Optional[float] = None
    spectral_centroid: Optional[float] = None
    spectral_rolloff: Optional[float] = None
    zero_crossing_rate: Optional[float] = None
    duration_seconds: Optional[float] = None
    is_preview: bool = False
    preview_source: Optional[str] = None
    analyzed_segment_duration: Optional[float] = None

class ClusteringAnalyticsResponse(BaseModel):
    statistics: ClusteringStats
    pca_points: List[PcaPoint]
    cluster_sizes: List[ClusterSize]
    cluster_averages: List[ClusterAverages]
    feature_heatmap: FeatureHeatmap
    songs: List[SongClusterRow]

class EuclideanNeighbor(BaseModel):
    id: str
    title: str
    artist: str
    language: str
    audio_url: str
    cluster: Optional[int] = None
    euclidean_distance: float
    relative_closeness_percentage: float
    is_preview: bool = False
    preview_source: Optional[str] = None

class EuclideanDistanceResponse(BaseModel):
    query_song_id: str
    query_song_title: str
    query_cluster: Optional[int] = None
    features_used: List[str]
    nearest_songs: List[EuclideanNeighbor]
    explanation: str

# ---------- Online Preview Workflow Schemas ----------

class PreviewProviderInfo(BaseModel):
    id: str
    name: str
    status: str
    description: str
    terms_summary: str
    requires_key: bool
    env_var_key: Optional[str] = None
    preview_format: str
    max_duration_seconds: int

class PreviewSearchResultItem(BaseModel):
    id: str
    title: str
    artist: str
    genre: str
    duration_seconds: float
    preview_available: bool
    stream_url: Optional[str] = None
    provider: str

class PreviewSearchResponse(BaseModel):
    provider: str
    query: str
    total_found: int
    items: List[PreviewSearchResultItem]

class PreviewImportRequest(BaseModel):
    provider: str = Field(default="audius", description="Provider identifier (e.g., 'audius', 'archive')")
    query: str = Field(default="trending", description="Search query or 'trending'")
    limit: int = Field(default=5, ge=1, le=15, description="Number of preview tracks to process (default 5 for test batch)")
    genre: Optional[str] = Field(default=None, description="Optional genre filter")
    track_ids: Optional[List[str]] = Field(default=None, description="Optional explicit list of provider track IDs to import")

class ImportedTrackResult(BaseModel):
    id: str
    title: str
    artist: str
    genre: str
    analyzed_duration: float
    is_preview: bool
    success: bool
    error: Optional[str] = None

class PreviewImportResponse(BaseModel):
    success: bool
    provider: str
    total_requested: int
    succeeded_count: int
    failed_count: int
    imported_tracks: List[ImportedTrackResult]
    failed_tracks: List[ImportedTrackResult]
    total_dataset_size: int
    n_clusters: int
    silhouette_score: Optional[float] = None
    silhouette_note: Optional[str] = None
    message: str

