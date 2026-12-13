import type {
  HealthResponse,
  Song,
  RoomCreateResponse,
  RoomJoinResponse,
  RecommendationResponse,
  ClusteringAnalyticsResponse,
  EuclideanDistanceResponse,
  PreviewProviderInfo,
  PreviewSearchResponse,
  PreviewImportRequest,
  PreviewImportResponse,
} from "./types";

// Empty default uses the Vite proxy (/api -> FastAPI) so the browser
// talks to the backend through the same origin as the React app.
export const API_BASE = import.meta.env.VITE_API_BASE ?? "";

async function readErrorDetail(response: Response, fallback: string): Promise<string> {
  try {
    const data = (await response.json()) as { detail?: string };
    if (data.detail) {
      return data.detail;
    }
  } catch {
    // Response was not JSON.
  }
  return fallback;
}

export function audioUrl(song: Song): string {
  if (song.audio_url.startsWith("http://") || song.audio_url.startsWith("https://")) {
    return song.audio_url;
  }
  return `${API_BASE}${song.audio_url}`;
}

export async function fetchHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE}/api/health`);
  if (!response.ok) {
    throw new Error("Backend returned an error");
  }
  return response.json();
}

export async function fetchLibraryVersion(): Promise<string> {
  const response = await fetch(`${API_BASE}/api/library/version`);
  if (!response.ok) {
    throw new Error("Could not fetch library version");
  }
  const data = (await response.json()) as { version: string };
  return data.version;
}

export async function fetchSongs(): Promise<Song[]> {
  const response = await fetch(`${API_BASE}/api/songs`);
  if (!response.ok) {
    throw new Error(await readErrorDetail(response, "Could not load the song library."));
  }
  return response.json();
}

// ---------- Room management ----------
export async function createRoom(): Promise<RoomCreateResponse> {
  const response = await fetch(`${API_BASE}/api/rooms`, { method: "POST" });
  if (!response.ok) {
    throw new Error("Failed to create room");
  }
  return response.json();
}

export async function joinRoom(code: string): Promise<RoomJoinResponse> {
  const response = await fetch(`${API_BASE}/api/rooms/${code}/join`, { method: "POST" });
  if (!response.ok) {
    const detail = await readErrorDetail(response, "Failed to join room");
    throw new Error(detail);
  }
  return response.json();
}

export async function listRooms(): Promise<RoomCreateResponse[]> {
  const response = await fetch(`${API_BASE}/api/rooms`);
  if (!response.ok) {
    throw new Error("Failed to list rooms");
  }
  return response.json();
}

export function openRoomWs(code: string): WebSocket {
  // Build WebSocket URL based on API_BASE; fallback to same origin.
  let base = API_BASE;
  if (!base) {
    base = location.origin.replace(/^http/, "ws");
  } else {
    base = base.replace(/^http/, "ws");
  }
  if (!base.endsWith("/")) {
    base += "/";
  }
  return new WebSocket(`${base}ws/rooms/${code}`);
}

// ---------- Recommendations ----------
export async function fetchRecommendations(
  songId: string,
  limit: number = 5,
): Promise<RecommendationResponse> {
  const response = await fetch(
    `${API_BASE}/api/recommendations/${encodeURIComponent(songId)}?limit=${limit}`,
  );
  if (!response.ok) {
    const detail = await readErrorDetail(
      response,
      "Could not load recommendations for this song.",
    );
    throw new Error(detail);
  }
  return response.json();
}

// ---------- Clustering Analytics & Distances ----------
export async function fetchClusteringAnalytics(): Promise<ClusteringAnalyticsResponse> {
  const response = await fetch(`${API_BASE}/api/clustering/analytics`);
  if (!response.ok) {
    const detail = await readErrorDetail(
      response,
      "Could not load clustering analytics.",
    );
    throw new Error(detail);
  }
  return response.json();
}

export async function fetchEuclideanDistances(
  songId: string,
): Promise<EuclideanDistanceResponse> {
  const response = await fetch(
    `${API_BASE}/api/clustering/distances/${encodeURIComponent(songId)}`,
  );
  if (!response.ok) {
    const detail = await readErrorDetail(
      response,
      "Could not calculate Euclidean distances for this song.",
    );
    throw new Error(detail);
  }
  return response.json();
}

// ---------- Online Audio Previews Workflow ----------
export async function fetchPreviewProviders(): Promise<PreviewProviderInfo[]> {
  const response = await fetch(`${API_BASE}/api/previews/providers`);
  if (!response.ok) {
    const detail = await readErrorDetail(response, "Could not fetch preview providers.");
    throw new Error(detail);
  }
  return response.json();
}

export async function searchPreviews(
  query: string = "trending",
  limit: number = 5,
  genre?: string,
): Promise<PreviewSearchResponse> {
  let url = `${API_BASE}/api/previews/search?query=${encodeURIComponent(query)}&limit=${limit}`;
  if (genre) {
    url += `&genre=${encodeURIComponent(genre)}`;
  }
  const response = await fetch(url);
  if (!response.ok) {
    const detail = await readErrorDetail(response, "Failed to search online previews.");
    throw new Error(detail);
  }
  return response.json();
}

export async function importPreviews(
  req: PreviewImportRequest,
): Promise<PreviewImportResponse> {
  const response = await fetch(`${API_BASE}/api/previews/import`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  });
  if (!response.ok) {
    const detail = await readErrorDetail(response, "Failed to import preview tracks.");
    throw new Error(detail);
  }
  return response.json();
}

export async function clearPreviews(): Promise<{ status: string; message: string; total_songs: number; n_clusters: number }> {
  const response = await fetch(`${API_BASE}/api/previews/clear`, {
    method: "POST",
  });
  if (!response.ok) {
    const detail = await readErrorDetail(response, "Failed to reset previews.");
    throw new Error(detail);
  }
  return response.json();
}


