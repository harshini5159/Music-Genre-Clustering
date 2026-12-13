export type Song = {
  id: string;
  title: string;
  artist: string;
  language: "Telugu" | "Tamil" | "Hindi" | string;
  duration: number | null;
  audio_url: string;
  is_preview?: boolean;
  preview_source?: string | null;
};

export type HealthResponse = {
  status: string;
  message?: string;
};

// Types for collaborative listening
export type RoomCreateResponse = {
  code: string; // human‑readable room code
  host_id: string; // server‑generated host token
};

export type RoomJoinResponse = {
  code: string;
  client_id: string; // token for this client within the room
};

export type PlaybackState = {
  song_id: string | null;
  is_playing: boolean;
  position: number; // seconds
  volume: number;
  queue: string[]; // list of song IDs
  timestamp: number; // server epoch seconds
  peer_count?: number;
};

export const WsAction = {
  PLAY: "play",
  PAUSE: "pause",
  SEEK: "seek",
  CHANGE_TRACK: "change_track",
  QUEUE_UPDATE: "queue_update",
  SYNC_STATE: "sync_state",
} as const;

export type WsAction = (typeof WsAction)[keyof typeof WsAction];

export type WsMessage = {
  client_id: string;
  action: WsAction;
  payload: any; // varies per action
  timestamp?: number;
};

// Types for content-based music recommendations
export type RecommendedSong = {
  id: string;
  title: string;
  artist: string;
  language: string;
  audio_url: string;
  similarity_score: number;
  similarity_percentage: number;
  cluster?: number | null;
  tempo_bpm?: number | null;
  rms_energy?: number | null;
};

export type RecommendationResponse = {
  query_song_id: string;
  query_song_title: string;
  recommendations: RecommendedSong[];
  total_catalog_songs: number;
  total_analyzed_songs: number;
  message?: string | null;
};

// Types for Audio Clustering Analytics Dashboard
export type ClusteringStats = {
  total_songs: number;
  local_song_count?: number;
  preview_song_count?: number;
  feature_count: number;
  feature_names: string[];
  n_clusters: number;
  inertia: number | null;
  pca_explained_variance: number[];
  pca_total_explained_variance: number;
  silhouette_score: number | null;
  silhouette_note?: string | null;
  dataset_limitation_note?: string | null;
};

export type PcaPoint = {
  song_id: string;
  title: string;
  artist: string;
  language: string;
  cluster: number;
  pca_1: number;
  pca_2: number;
  is_preview?: boolean;
  preview_source?: string | null;
};

export type ClusterSize = {
  cluster: number;
  count: number;
  percentage: number;
};

export type ClusterAverages = {
  cluster: number;
  raw_features: Record<string, number>;
  standardized_features: Record<string, number>;
};

export type FeatureHeatmap = {
  features: string[];
  clusters: number[];
  matrix: number[][]; // [cluster_idx][feature_idx]
};

export type SongClusterRow = {
  id: string;
  title: string;
  artist: string;
  language: string;
  filename: string;
  audio_url: string;
  cluster: number;
  tempo_bpm?: number | null;
  rms_energy?: number | null;
  spectral_centroid?: number | null;
  spectral_rolloff?: number | null;
  zero_crossing_rate?: number | null;
  duration_seconds?: number | null;
  is_preview?: boolean;
  preview_source?: string | null;
  analyzed_segment_duration?: number | null;
};

export type ClusteringAnalyticsResponse = {
  statistics: ClusteringStats;
  pca_points: PcaPoint[];
  cluster_sizes: ClusterSize[];
  cluster_averages: ClusterAverages[];
  feature_heatmap: FeatureHeatmap;
  songs: SongClusterRow[];
};

export type EuclideanNeighbor = {
  id: string;
  title: string;
  artist: string;
  language: string;
  audio_url: string;
  cluster?: number | null;
  euclidean_distance: number;
  relative_closeness_percentage: number;
  is_preview?: boolean;
  preview_source?: string | null;
};

export type EuclideanDistanceResponse = {
  query_song_id: string;
  query_song_title: string;
  query_cluster?: number | null;
  features_used: string[];
  nearest_songs: EuclideanNeighbor[];
  explanation: string;
};

// Types for Online Audio Preview Workflow
export type PreviewProviderInfo = {
  id: string;
  name: string;
  status: string;
  description: string;
  terms_summary: string;
  requires_key: boolean;
  env_var_key?: string | null;
  preview_format: string;
  max_duration_seconds: number;
};

export type PreviewSearchResultItem = {
  id: string;
  title: string;
  artist: string;
  genre: string;
  duration_seconds: number;
  preview_available: boolean;
  stream_url?: string | null;
  provider: string;
};

export type PreviewSearchResponse = {
  provider: string;
  query: string;
  total_found: number;
  items: PreviewSearchResultItem[];
};

export type PreviewImportRequest = {
  provider: string;
  query: string;
  limit: number;
  genre?: string | null;
  track_ids?: string[] | null;
};

export type ImportedTrackResult = {
  id: string;
  title: string;
  artist: string;
  genre: string;
  analyzed_duration: number;
  is_preview: boolean;
  success: boolean;
  error?: string | null;
};

export type PreviewImportResponse = {
  success: boolean;
  provider: string;
  total_requested: number;
  succeeded_count: number;
  failed_count: number;
  imported_tracks: ImportedTrackResult[];
  failed_tracks: ImportedTrackResult[];
  total_dataset_size: number;
  n_clusters: number;
  silhouette_score: number | null;
  silhouette_note?: string | null;
  message: string;
};


