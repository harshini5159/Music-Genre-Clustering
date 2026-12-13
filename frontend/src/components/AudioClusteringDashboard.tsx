import { useEffect, useMemo, useState } from "react";
import {
  clearPreviews,
  fetchClusteringAnalytics,
  fetchEuclideanDistances,
  fetchPreviewProviders,
  importPreviews,
  searchPreviews,
} from "../api";
import type {
  ClusteringAnalyticsResponse,
  EuclideanDistanceResponse,
  PcaPoint,
  PreviewImportResponse,
  PreviewProviderInfo,
  PreviewSearchResultItem,
  Song,
} from "../types";
import "./AudioClusteringDashboard.css";

// Distinct color palette for clusters
const CLUSTER_COLORS = [
  "#7c4dff", // Cluster 0: Purple/Indigo
  "#00e676", // Cluster 1: Neon Green
  "#ff9100", // Cluster 2: Amber/Orange
  "#00e5ff", // Cluster 3: Cyan
  "#f50057", // Cluster 4: Rose/Magenta
  "#ffea00", // Cluster 5: Yellow
];

function getClusterColor(clusterId: number): string {
  return CLUSTER_COLORS[Math.abs(clusterId) % CLUSTER_COLORS.length];
}

interface AudioClusteringDashboardProps {
  onSelectSong: (song: Song) => void;
  currentSongId: string | null;
}

export function AudioClusteringDashboard({
  onSelectSong,
  currentSongId,
}: AudioClusteringDashboardProps) {
  const [analytics, setAnalytics] =
    useState<ClusteringAnalyticsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Scatter plot hover state
  const [hoveredPoint, setHoveredPoint] = useState<PcaPoint | null>(null);
  const [tooltipPos, setTooltipPos] = useState<{ x: number; y: number } | null>(
    null,
  );

  // Feature comparison mode: "standardized" vs "raw"
  const [comparisonMode, setComparisonMode] = useState<
    "standardized" | "raw"
  >("standardized");

  // Euclidean distance demo state
  const [selectedDistanceSongId, setSelectedDistanceSongId] = useState<string>(
    "",
  );
  const [distanceData, setDistanceData] =
    useState<EuclideanDistanceResponse | null>(null);
  const [distanceLoading, setDistanceLoading] = useState(false);
  const [distanceError, setDistanceError] = useState("");

  // Song table search, cluster filter & source filter
  const [tableSearch, setTableSearch] = useState("");
  const [tableClusterFilter, setTableClusterFilter] = useState<string>("all");
  const [tableSourceFilter, setTableSourceFilter] = useState<string>("all");

  // Online Previews Import Modal State
  const [showImportModal, setShowImportModal] = useState(false);
  const [importQuery, setImportQuery] = useState("trending");
  const [importLimit, setImportLimit] = useState(5);
  const [importGenre, setImportGenre] = useState("all");
  const [providers, setProviders] = useState<PreviewProviderInfo[]>([]);
  const [previewCandidates, setPreviewCandidates] = useState<
    PreviewSearchResultItem[]
  >([]);
  const [searchingCandidates, setSearchingCandidates] = useState(false);
  const [importing, setImporting] = useState(false);
  const [importProgress, setImportProgress] = useState("");
  const [importResult, setImportResult] = useState<PreviewImportResponse | null>(
    null,
  );
  const [importError, setImportError] = useState("");
  const [clearing, setClearing] = useState(false);

  // Fetch clustering analytics
  const loadAnalytics = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await fetchClusteringAnalytics();
      setAnalytics(data);

      // Default selected distance song to current song or first song
      if (data.songs.length > 0) {
        const initialId =
          currentSongId && data.songs.some((s) => s.id === currentSongId)
            ? currentSongId
            : data.songs[0].id;
        setSelectedDistanceSongId(initialId);
      }
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Could not load clustering analytics.",
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadAnalytics();
    // Load available providers in background
    fetchPreviewProviders()
      .then((data) => setProviders(data))
      .catch(() => {});
  }, []);

  // Update selected distance song when currentSongId changes
  useEffect(() => {
    if (
      currentSongId &&
      analytics?.songs.some((s) => s.id === currentSongId)
    ) {
      setSelectedDistanceSongId(currentSongId);
    }
  }, [currentSongId, analytics]);

  // Fetch Euclidean distances whenever selectedDistanceSongId changes
  useEffect(() => {
    if (!selectedDistanceSongId) return;

    let active = true;
    setDistanceLoading(true);
    setDistanceError("");

    fetchEuclideanDistances(selectedDistanceSongId)
      .then((res) => {
        if (!active) return;
        setDistanceData(res);
      })
      .catch((err) => {
        if (!active) return;
        setDistanceData(null);
        setDistanceError(
          err instanceof Error
            ? err.message
            : "Could not calculate distances.",
        );
      })
      .finally(() => {
        if (active) setDistanceLoading(false);
      });

    return () => {
      active = false;
    };
  }, [selectedDistanceSongId]);

  // Candidate preview search
  const handleSearchCandidates = async () => {
    setSearchingCandidates(true);
    setImportError("");
    try {
      const genreParam = importGenre !== "all" ? importGenre : undefined;
      const res = await searchPreviews(importQuery, importLimit, genreParam);
      setPreviewCandidates(res.items);
    } catch (err) {
      setImportError(
        err instanceof Error ? err.message : "Failed to search previews.",
      );
    } finally {
      setSearchingCandidates(false);
    }
  };

  // Execute preview import
  const handleExecuteImport = async () => {
    setImporting(true);
    setImportError("");
    setImportResult(null);
    setImportProgress(
      "Connecting to Audius API, streaming 30s audio clips in-memory, extracting 31 librosa features...",
    );

    try {
      const genreParam = importGenre !== "all" ? importGenre : undefined;
      const res = await importPreviews({
        provider: "audius",
        query: importQuery,
        limit: importLimit,
        genre: genreParam,
      });

      setImportResult(res);
      setImportProgress("Re-clustering dataset & updating PCA coordinates...");
      // Refresh analytics
      await loadAnalytics();
    } catch (err) {
      setImportError(
        err instanceof Error ? err.message : "Preview import failed.",
      );
    } finally {
      setImporting(false);
      setImportProgress("");
    }
  };

  // Reset dataset back to local songs only
  const handleClearDataset = async () => {
    if (
      !window.confirm(
        "Reset dataset back to local catalog songs only? Imported preview feature vectors will be cleared.",
      )
    ) {
      return;
    }
    setClearing(true);
    try {
      await clearPreviews();
      await loadAnalytics();
      setPreviewCandidates([]);
      setImportResult(null);
    } catch (err) {
      alert(
        err instanceof Error
          ? err.message
          : "Failed to reset dataset to local songs.",
      );
    } finally {
      setClearing(false);
    }
  };

  // PCA coordinate scaling for SVG scatter plot
  const scatterPlotData = useMemo(() => {
    if (!analytics || analytics.pca_points.length === 0) return null;

    const points = analytics.pca_points;
    const xVals = points.map((p) => p.pca_1);
    const yVals = points.map((p) => p.pca_2);

    const minX = Math.min(...xVals);
    const maxX = Math.max(...xVals);
    const minY = Math.min(...yVals);
    const maxY = Math.max(...yVals);

    // Padding to avoid clipping points at borders
    const padX = maxX === minX ? 2.0 : (maxX - minX) * 0.2;
    const padY = maxY === minY ? 2.0 : (maxY - minY) * 0.2;

    const domainX = [minX - padX, maxX + padX];
    const domainY = [minY - padY, maxY + padY];

    const svgWidth = 520;
    const svgHeight = 330;
    const margin = { top: 25, right: 30, bottom: 45, left: 55 };

    const plotWidth = svgWidth - margin.left - margin.right;
    const plotHeight = svgHeight - margin.top - margin.bottom;

    const scaleX = (val: number) =>
      margin.left +
      ((val - domainX[0]) / (domainX[1] - domainX[0])) * plotWidth;

    // Invert Y for SVG coordinates
    const scaleY = (val: number) =>
      margin.top +
      plotHeight -
      ((val - domainY[0]) / (domainY[1] - domainY[0])) * plotHeight;

    const mappedPoints = points.map((p) => ({
      ...p,
      cx: scaleX(p.pca_1),
      cy: scaleY(p.pca_2),
      color: getClusterColor(p.cluster),
    }));

    return {
      svgWidth,
      svgHeight,
      margin,
      plotWidth,
      plotHeight,
      mappedPoints,
      zeroX: scaleX(0),
      zeroY: scaleY(0),
      domainX,
      domainY,
    };
  }, [analytics]);

  // Filtered songs table with source filter support
  const filteredTableSongs = useMemo(() => {
    if (!analytics) return [];
    const query = tableSearch.trim().toLowerCase();

    return analytics.songs.filter((song) => {
      const clusterMatch =
        tableClusterFilter === "all" ||
        String(song.cluster) === tableClusterFilter;

      const sourceMatch =
        tableSourceFilter === "all" ||
        (tableSourceFilter === "local" && !song.is_preview) ||
        (tableSourceFilter === "preview" && song.is_preview);

      const searchMatch =
        !query ||
        song.title.toLowerCase().includes(query) ||
        song.artist.toLowerCase().includes(query) ||
        song.language.toLowerCase().includes(query);

      return clusterMatch && sourceMatch && searchMatch;
    });
  }, [analytics, tableSearch, tableClusterFilter, tableSourceFilter]);

  // Helper to convert heatmap z-score to CSS background color
  function getHeatmapBg(val: number): string {
    const norm = Math.max(-2, Math.min(2, val));
    if (norm < 0) {
      const alpha = Math.min(0.85, Math.abs(norm) / 2);
      return `rgba(99, 102, 241, ${alpha})`;
    } else {
      const alpha = Math.min(0.85, norm / 2);
      return `rgba(16, 185, 129, ${alpha})`;
    }
  }

  if (loading) {
    return (
      <div className="analytics-dashboard">
        <p className="banner">Loading Audio Clustering Analytics Dashboard...</p>
      </div>
    );
  }

  if (error || !analytics) {
    return (
      <div className="analytics-dashboard">
        <div className="banner banner-error">
          <p>Failed to load clustering analytics: {error}</p>
          <button
            type="button"
            className="btn-refresh-analytics"
            onClick={() => void loadAnalytics()}
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  const { statistics } = analytics;
  const hasPreviews = (statistics.preview_song_count ?? 0) > 0;

  return (
    <div className="analytics-dashboard">
      {/* Top Header with Action Buttons */}
      <div className="dashboard-header">
        <div className="dashboard-title-area">
          <h2>Audio Clustering Analytics Dashboard</h2>
          <p className="dashboard-subtitle">
            K-Means Acoustic Clustering, PCA Dimensionality Reduction &amp;
            Euclidean Distance Analysis
          </p>
        </div>

        <div className="dashboard-actions">
          <button
            type="button"
            className="btn-import-previews"
            onClick={() => {
              setShowImportModal(true);
              setImportResult(null);
              setImportError("");
            }}
          >
            🌐 Import Online Previews
          </button>

          {hasPreviews && (
            <button
              type="button"
              className="btn-clear-previews"
              disabled={clearing}
              onClick={() => void handleClearDataset()}
              title="Reset dataset back to local catalog songs only"
            >
              {clearing ? "Resetting..." : "↺ Reset to Local"}
            </button>
          )}

          <button
            type="button"
            className="btn-refresh-analytics"
            onClick={() => void loadAnalytics()}
          >
            ↻ Refresh Data
          </button>
        </div>
      </div>

      {/* Educational Notice Banner distinguishing previews from full songs */}
      <div className="preview-explainer-banner">
        <span>ℹ️</span>
        <div>
          <strong>Online Audio Previews Integration (Option 3):</strong> Features
          for online tracks are extracted on the fly from verified ~30-second
          audio clips via Audius API and deleted immediately from disk to minimize
          storage.{" "}
          <em>
            Note: Features derived from short previews reflect the snippet
            segment and may not capture the dynamic range or structure of
            full-length studio recordings.
          </em>
        </div>
      </div>

      {/* Dataset limitation explanation note if applicable */}
      {statistics.dataset_limitation_note && !hasPreviews && (
        <div className="dashboard-limitation-banner">
          <span>💡</span>
          <div>
            <strong>Dataset Context:</strong> {statistics.dataset_limitation_note}{" "}
            Click <strong>🌐 Import Online Previews</strong> above to expand the
            dataset with real 30s music previews.
          </div>
        </div>
      )}

      {/* 1. Statistics Cards with Local vs Preview Breakdown */}
      <div className="stats-grid">
        <div className="stat-card">
          <span className="stat-label">Total Songs Analyzed</span>
          <span className="stat-value">{statistics.total_songs}</span>
          <span className="stat-subtext">
            {statistics.local_song_count ?? statistics.total_songs} Local Full ·{" "}
            {statistics.preview_song_count ?? 0} Online Previews
          </span>
        </div>

        <div className="stat-card">
          <span className="stat-label">Audio Features</span>
          <span className="stat-value">{statistics.feature_count}</span>
          <span className="stat-subtext">Dimensions per vector (D)</span>
        </div>

        <div className="stat-card">
          <span className="stat-label">Clusters Formed</span>
          <span className="stat-value">{statistics.n_clusters}</span>
          <span className="stat-subtext">K-Means clusters (K)</span>
        </div>

        <div className="stat-card">
          <span className="stat-label">K-Means Inertia</span>
          <span className="stat-value">
            {statistics.inertia !== null ? statistics.inertia : "N/A"}
          </span>
          <span className="stat-subtext">Sum of squared distances</span>
        </div>

        <div className="stat-card">
          <span className="stat-label">PCA Explained Variance</span>
          <span className="stat-value">
            {statistics.pca_total_explained_variance}
            <span className="stat-unit">%</span>
          </span>
          <span className="stat-subtext">
            PC1: {statistics.pca_explained_variance[0] ?? 0}% · PC2:{" "}
            {statistics.pca_explained_variance[1] ?? 0}%
          </span>
        </div>

        <div className="stat-card">
          <span className="stat-label">Silhouette Score</span>
          <span className="stat-value">
            {statistics.silhouette_score !== null
              ? statistics.silhouette_score
              : "N/A"}
          </span>
          <span
            className={
              statistics.silhouette_score !== null
                ? "stat-subtext"
                : "stat-subtext stat-subtext-warn"
            }
            title={statistics.silhouette_note ?? undefined}
          >
            {statistics.silhouette_score !== null
              ? "Cluster separation quality"
              : "Requires 2 ≤ K < N"}
          </span>
        </div>
      </div>

      {/* 2 & 3. Visuals: Interactive PCA Scatter Plot & Cluster Sizes */}
      <div className="dashboard-grid-2col">
        {/* PCA Scatter Plot */}
        <div className="dashboard-card">
          <div className="card-header">
            <h3 className="card-title">K-Means PCA 2D Scatter Plot</h3>
            <span className="card-tagline">Principal Component Projection</span>
          </div>

          <div className="scatter-plot-container">
            <div className="scatter-svg-wrap">
              {scatterPlotData && (
                <svg
                  className="scatter-svg"
                  viewBox={`0 0 ${scatterPlotData.svgWidth} ${scatterPlotData.svgHeight}`}
                  preserveAspectRatio="xMidYMid meet"
                >
                  {/* Grid Lines & Center Axes */}
                  <line
                    x1={scatterPlotData.margin.left}
                    y1={scatterPlotData.zeroY}
                    x2={
                      scatterPlotData.svgWidth - scatterPlotData.margin.right
                    }
                    y2={scatterPlotData.zeroY}
                    stroke="#2e2540"
                    strokeDasharray="4 4"
                  />
                  <line
                    x1={scatterPlotData.zeroX}
                    y1={scatterPlotData.margin.top}
                    x2={scatterPlotData.zeroX}
                    y2={
                      scatterPlotData.svgHeight -
                      scatterPlotData.margin.bottom
                    }
                    stroke="#2e2540"
                    strokeDasharray="4 4"
                  />

                  {/* Outer Bounding Box */}
                  <rect
                    x={scatterPlotData.margin.left}
                    y={scatterPlotData.margin.top}
                    width={scatterPlotData.plotWidth}
                    height={scatterPlotData.plotHeight}
                    fill="none"
                    stroke="#292038"
                  />

                  {/* Axis Labels */}
                  <text
                    x={scatterPlotData.svgWidth / 2}
                    y={scatterPlotData.svgHeight - 10}
                    textAnchor="middle"
                    fill="#9c90b3"
                    fontSize="11"
                  >
                    Principal Component 1 (
                    {statistics.pca_explained_variance[0] ?? 0}% variance)
                  </text>

                  <text
                    x={-scatterPlotData.svgHeight / 2}
                    y={16}
                    transform="rotate(-90)"
                    textAnchor="middle"
                    fill="#9c90b3"
                    fontSize="11"
                  >
                    Principal Component 2 (
                    {statistics.pca_explained_variance[1] ?? 0}% variance)
                  </text>

                  {/* Scatter Data Points */}
                  {scatterPlotData.mappedPoints.map((point) => {
                    const isSelected = point.song_id === selectedDistanceSongId;
                    return (
                      <g key={point.song_id}>
                        {isSelected && (
                          <circle
                            cx={point.cx}
                            cy={point.cy}
                            r={15}
                            fill="none"
                            stroke="#fff"
                            strokeWidth={1.5}
                            strokeDasharray="2 2"
                            className="pulsing-selection-ring"
                          />
                        )}

                        {/* Distinguish online previews with diamond outline */}
                        {point.is_preview && (
                          <rect
                            x={point.cx - 9}
                            y={point.cy - 9}
                            width={18}
                            height={18}
                            fill="none"
                            stroke={point.color}
                            strokeWidth={1.5}
                            strokeDasharray="3 2"
                            transform={`rotate(45 ${point.cx} ${point.cy})`}
                          />
                        )}

                        <circle
                          className={
                            isSelected
                              ? "scatter-point active"
                              : "scatter-point"
                          }
                          cx={point.cx}
                          cy={point.cy}
                          r={point.is_preview ? 6 : 7.5}
                          fill={point.color}
                          stroke="#14101e"
                          strokeWidth={2}
                          onMouseEnter={(e) => {
                            const rect =
                              e.currentTarget.getBoundingClientRect();
                            const parentRect = e.currentTarget
                              .closest(".scatter-svg-wrap")
                              ?.getBoundingClientRect();
                            if (parentRect) {
                              setTooltipPos({
                                x: rect.left - parentRect.left + rect.width / 2,
                                y: rect.top - parentRect.top,
                              });
                            }
                            setHoveredPoint(point);
                          }}
                          onMouseLeave={() => {
                            setHoveredPoint(null);
                            setTooltipPos(null);
                          }}
                          onClick={() => {
                            setSelectedDistanceSongId(point.song_id);
                          }}
                        />
                      </g>
                    );
                  })}
                </svg>
              )}

              {/* Tooltip on Hover */}
              {hoveredPoint && tooltipPos && (
                <div
                  className="scatter-tooltip"
                  style={{ left: tooltipPos.x, top: tooltipPos.y }}
                >
                  <strong>{hoveredPoint.title}</strong>
                  <div>
                    {hoveredPoint.artist} · {hoveredPoint.language}
                  </div>
                  <div style={{ color: getClusterColor(hoveredPoint.cluster) }}>
                    ● Cluster {hoveredPoint.cluster}
                  </div>
                  <div
                    style={{
                      color: hoveredPoint.is_preview ? "#38bdf8" : "#a5b4fc",
                      fontSize: "11px",
                      fontWeight: 600,
                    }}
                  >
                    {hoveredPoint.is_preview
                      ? `🌐 Online 30s Preview (${hoveredPoint.preview_source || "Audius"})`
                      : "🎧 Local Full Track"}
                  </div>
                  <div style={{ color: "#a59cb8", fontSize: "11px" }}>
                    PCA: ({hoveredPoint.pca_1.toFixed(2)},{" "}
                    {hoveredPoint.pca_2.toFixed(2)})
                  </div>
                </div>
              )}
            </div>

            {/* Scatter Legend with marker symbols */}
            <div className="scatter-legend">
              {analytics.cluster_sizes.map((c) => (
                <div
                  key={c.cluster}
                  className="legend-item"
                  onClick={() =>
                    setTableClusterFilter(String(c.cluster))
                  }
                >
                  <span
                    className="legend-dot"
                    style={{ background: getClusterColor(c.cluster) }}
                  />
                  <span>
                    Cluster {c.cluster} ({c.count} songs)
                  </span>
                </div>
              ))}
            </div>

            <div
              style={{
                fontSize: "11px",
                color: "#a59cb8",
                display: "flex",
                gap: "16px",
                padding: "0 8px",
              }}
            >
              <span>● Solid Circle = Local Full Track</span>
              <span>◈ Diamond Outline = Online 30s Preview</span>
            </div>

            {/* Scientific Explanation of PCA */}
            <div className="scientific-explainer">
              <strong>Why PCA for Visualization?</strong> Principal Component
              Analysis projects 31 high-dimensional acoustic features (tempo,
              energy, MFCCs, chroma) down to 2 principal components of maximal
              variance for 2D visualization without distorting relative song
              groupings.
            </div>
          </div>
        </div>

        {/* Cluster Size Bar Chart */}
        <div className="dashboard-card">
          <div className="card-header">
            <h3 className="card-title">Cluster Size Distribution</h3>
            <span className="card-tagline">Songs per Cluster</span>
          </div>

          <div className="cluster-size-list">
            {analytics.cluster_sizes.map((c) => {
              const isFiltered =
                tableClusterFilter === String(c.cluster);
              return (
                <div
                  key={c.cluster}
                  className={
                    isFiltered
                      ? "cluster-size-row selected"
                      : "cluster-size-row"
                  }
                  onClick={() =>
                    setTableClusterFilter(
                      isFiltered ? "all" : String(c.cluster),
                    )
                  }
                  title="Click to filter songs by this cluster"
                >
                  <div className="size-row-header">
                    <span style={{ color: getClusterColor(c.cluster) }}>
                      ● Cluster {c.cluster}
                    </span>
                    <span>
                      {c.count} {c.count === 1 ? "song" : "songs"} ({c.percentage}
                      %)
                    </span>
                  </div>

                  <div className="size-bar-track">
                    <div
                      className="size-bar-fill"
                      style={{
                        width: `${Math.max(8, c.percentage)}%`,
                        background: getClusterColor(c.cluster),
                      }}
                    />
                  </div>
                </div>
              );
            })}
          </div>

          <div className="scientific-explainer">
            <strong>Interactive Filter:</strong> Click any cluster bar above to
            filter the song dataset table below.
          </div>
        </div>
      </div>

      {/* 4. Audio Feature Comparison Chart */}
      <div className="dashboard-card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Audio Feature Comparison Across Clusters</h3>
            <span className="card-tagline">
              Acoustic Profiles: Tempo, Energy &amp; Spectral Attributes
            </span>
          </div>

          <div className="mode-toggle-group">
            <button
              type="button"
              className={
                comparisonMode === "standardized"
                  ? "btn-mode-toggle active"
                  : "btn-mode-toggle"
              }
              onClick={() => setComparisonMode("standardized")}
            >
              Standardized (Z-Score)
            </button>
            <button
              type="button"
              className={
                comparisonMode === "raw"
                  ? "btn-mode-toggle active"
                  : "btn-mode-toggle"
              }
              onClick={() => setComparisonMode("raw")}
            >
              Raw Physical Units
            </button>
          </div>
        </div>

        <div className="comparison-chart-container">
          {analytics.cluster_averages.length > 0 ? (
            <div className="feature-bars-grid">
              {[
                {
                  key: "tempo_bpm",
                  label: "Tempo (BPM)",
                  unit: "BPM",
                  max: 200,
                },
                {
                  key: "rms_energy",
                  label: "RMS Energy",
                  unit: "",
                  max: 0.5,
                },
                {
                  key: "spectral_centroid",
                  label: "Spectral Centroid",
                  unit: "Hz",
                  max: 4000,
                },
                {
                  key: "spectral_rolloff",
                  label: "Spectral Rolloff",
                  unit: "Hz",
                  max: 6000,
                },
                {
                  key: "zero_crossing_rate",
                  label: "Zero-Crossing Rate",
                  unit: "",
                  max: 0.2,
                },
              ].map((feature) => (
                <div key={feature.key} className="feature-bar-group">
                  <div className="feature-group-title">{feature.label}</div>

                  <div className="cluster-value-bars">
                    {analytics.cluster_averages.map((c) => {
                      const isRaw = comparisonMode === "raw";
                      const rawVal = c.raw_features[feature.key] ?? 0;
                      const stdVal = c.standardized_features[feature.key] ?? 0;

                      const displayVal = isRaw
                        ? `${rawVal.toFixed(1)} ${feature.unit}`.trim()
                        : `${stdVal > 0 ? "+" : ""}${stdVal.toFixed(2)} σ`;

                      const barWidth = isRaw
                        ? Math.min(100, Math.max(5, (rawVal / feature.max) * 100))
                        : Math.min(100, Math.max(5, ((stdVal + 2) / 4) * 100));

                      return (
                        <div key={c.cluster} className="val-bar-item">
                          <span className="val-bar-cluster-tag">
                            Cluster {c.cluster}
                          </span>

                          <div className="val-bar-visual-track">
                            <div
                              className="val-bar-visual-fill"
                              style={{
                                width: `${barWidth}%`,
                                background: getClusterColor(c.cluster),
                              }}
                            />
                          </div>

                          <span className="val-bar-number">{displayVal}</span>
                        </div>
                      );
                    })}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="similar-status">No cluster averages available.</p>
          )}

          <div className="scientific-explainer">
            <strong>Why Standardize?</strong> Audio metrics have drastically
            different physical scales (Spectral Centroid can exceed 2000 Hz while
            RMS Energy is ~0.15). Standardizing to z-scores ($z = (x - \mu)/\sigma$)
            allows fair comparisons across different dimensions without large-scale
            features dominating.
          </div>
        </div>
      </div>

      {/* 5. Feature Heatmap */}
      <div className="dashboard-card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Cluster Feature Heatmap</h3>
            <span className="card-tagline">
              Standardized Z-Score Matrix (MFCCs, Chroma &amp; Acoustics)
            </span>
          </div>

          <div className="heatmap-legend-bar">
            <span>Low (-2.0σ)</span>
            <div className="heatmap-gradient-strip" />
            <span>High (+2.0σ)</span>
          </div>
        </div>

        <div className="heatmap-container">
          <table className="heatmap-table">
            <thead>
              <tr>
                <th className="heatmap-th-cluster">Cluster</th>
                {analytics.feature_heatmap.features.map((feat) => (
                  <th key={feat} className="heatmap-th-feature" title={feat}>
                    {feat.replace(/_/g, " ")}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {analytics.feature_heatmap.clusters.map((cId, rIdx) => (
                <tr key={cId}>
                  <td
                    className="heatmap-th-cluster"
                    style={{ color: getClusterColor(cId) }}
                  >
                    Cluster {cId}
                  </td>
                  {analytics.feature_heatmap.matrix[rIdx]?.map((val, cIdx) => {
                    const featName =
                      analytics.feature_heatmap.features[cIdx];
                    return (
                      <td
                        key={featName}
                        className="heatmap-cell"
                        style={{ backgroundColor: getHeatmapBg(val) }}
                        title={`Cluster ${cId} · ${featName}: ${val > 0 ? "+" : ""}${val}σ`}
                      >
                        {val.toFixed(1)}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* 6. Euclidean Distance Demonstration */}
      <div className="dashboard-card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Euclidean Distance Demonstration</h3>
            <span className="card-tagline">
              Mathematical Proximity in Standardized Feature Space
            </span>
          </div>

          <div className="euclidean-controls">
            <label
              htmlFor="seed-song-select"
              style={{ fontSize: "13px", color: "#a59cb8" }}
            >
              Seed Song:
            </label>
            <select
              id="seed-song-select"
              className="euclidean-select"
              value={selectedDistanceSongId}
              onChange={(e) => setSelectedDistanceSongId(e.target.value)}
            >
              {analytics.songs.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.is_preview ? "🌐 [Preview] " : "🎧 [Local] "}
                  {s.title} ({s.artist})
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="euclidean-demo-panel">
          {distanceLoading && (
            <p className="similar-status">
              Calculating multi-dimensional Euclidean distances...
            </p>
          )}

          {distanceError && (
            <p className="similar-status similar-status-error">{distanceError}</p>
          )}

          {!distanceLoading && distanceData && (
            <>
              <div className="nearest-neighbors-list">
                {distanceData.nearest_songs.length > 0 ? (
                  distanceData.nearest_songs.map((neighbor) => (
                    <div key={neighbor.id} className="neighbor-card">
                      <div className="neighbor-meta">
                        <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
                          <strong>{neighbor.title}</strong>
                          <span
                            className={
                              neighbor.is_preview
                                ? "badge-source badge-source-preview"
                                : "badge-source badge-source-local"
                            }
                          >
                            {neighbor.is_preview ? "🌐 Online Preview" : "🎧 Local Full"}
                          </span>
                        </div>
                        <span>
                          {neighbor.artist} · {neighbor.language}
                        </span>
                        {neighbor.cluster !== null &&
                          neighbor.cluster !== undefined && (
                            <span
                              className="cluster-badge"
                              style={{
                                borderColor: getClusterColor(neighbor.cluster),
                              }}
                            >
                              Cluster {neighbor.cluster}
                            </span>
                          )}
                      </div>

                      <div className="distance-badge-group">
                        <span
                          className="badge-distance"
                          title="Smaller distance = closer acoustic profile"
                        >
                          Euclidean Distance:{" "}
                          <strong>
                            {neighbor.euclidean_distance.toFixed(4)}
                          </strong>
                        </span>

                        <span className="similarity-badge">
                          {neighbor.relative_closeness_percentage}% closeness
                        </span>

                        <button
                          type="button"
                          className="btn-play-neighbor"
                          onClick={() => {
                            const songItem: Song = {
                              id: neighbor.id,
                              title: neighbor.title,
                              artist: neighbor.artist,
                              language: neighbor.language,
                              audio_url: neighbor.audio_url,
                              duration: null,
                            };
                            onSelectSong(songItem);
                          }}
                        >
                          ▶ Play
                        </button>
                      </div>
                    </div>
                  ))
                ) : (
                  <p className="similar-status">
                    No other songs found in catalog to calculate distance
                    against.
                  </p>
                )}
              </div>

              <div className="scientific-explainer">
                <strong>Mathematical Foundation:</strong>{" "}
                {distanceData.explanation}
              </div>
            </>
          )}
        </div>
      </div>

      {/* 7. Searchable Song & Cluster Table */}
      <div className="dashboard-card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Analyzed Song Catalog &amp; Clusters</h3>
            <span className="card-tagline">
              Feature Values and Cluster Assignments ({filteredTableSongs.length}{" "}
              of {analytics.songs.length} songs)
            </span>
          </div>

          <div className="table-controls">
            <input
              type="search"
              className="table-search"
              placeholder="Search title, artist, genre..."
              value={tableSearch}
              onChange={(e) => setTableSearch(e.target.value)}
            />

            <select
              className="table-filter-select"
              value={tableSourceFilter}
              onChange={(e) => setTableSourceFilter(e.target.value)}
            >
              <option value="all">All Sources</option>
              <option value="local">Local Full Tracks</option>
              <option value="preview">Online 30s Previews</option>
            </select>

            <select
              className="table-filter-select"
              value={tableClusterFilter}
              onChange={(e) => setTableClusterFilter(e.target.value)}
            >
              <option value="all">All Clusters</option>
              {analytics.cluster_sizes.map((c) => (
                <option key={c.cluster} value={String(c.cluster)}>
                  Cluster {c.cluster} ({c.count})
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="table-responsive-wrapper">
          <table className="songs-analytics-table">
            <thead>
              <tr>
                <th>Song Title</th>
                <th>Artist</th>
                <th>Genre / Language</th>
                <th>Source</th>
                <th>Cluster</th>
                <th>Tempo</th>
                <th>RMS Energy</th>
                <th>Duration</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {filteredTableSongs.length > 0 ? (
                filteredTableSongs.map((song) => (
                  <tr key={song.id}>
                    <td>
                      <strong>{song.title}</strong>
                    </td>
                    <td>{song.artist}</td>
                    <td>{song.language}</td>
                    <td>
                      <span
                        className={
                          song.is_preview
                            ? "badge-source badge-source-preview"
                            : "badge-source badge-source-local"
                        }
                      >
                        {song.is_preview ? "🌐 Preview (30s)" : "🎧 Local Full"}
                      </span>
                    </td>
                    <td>
                      <span
                        className="cluster-badge"
                        style={{
                          background: `${getClusterColor(song.cluster)}22`,
                          color: getClusterColor(song.cluster),
                          borderColor: getClusterColor(song.cluster),
                        }}
                      >
                        Cluster {song.cluster}
                      </span>
                    </td>
                    <td>{song.tempo_bpm ? `${song.tempo_bpm} BPM` : "—"}</td>
                    <td>
                      {song.rms_energy ? song.rms_energy.toFixed(3) : "—"}
                    </td>
                    <td>
                      {song.is_preview
                        ? `${song.analyzed_segment_duration ?? 30.0}s (Clip)`
                        : song.duration_seconds
                          ? `${song.duration_seconds.toFixed(0)}s`
                          : "—"}
                    </td>
                    <td>
                      <button
                        type="button"
                        className="btn-table-play"
                        onClick={() => {
                          const songItem: Song = {
                            id: song.id,
                            title: song.title,
                            artist: song.artist,
                            language: song.language,
                            audio_url: song.audio_url,
                            duration: song.duration_seconds ?? null,
                          };
                          onSelectSong(songItem);
                        }}
                      >
                        ▶ Play
                      </button>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td
                    colSpan={9}
                    style={{ textAlign: "center", color: "#8c82a2" }}
                  >
                    No songs match this filter.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Online Previews Import Modal (Option 3 Workflow) */}
      {showImportModal && (
        <div className="import-modal-overlay" onClick={() => setShowImportModal(false)}>
          <div
            className="import-modal-content"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="modal-header-row">
              <div>
                <h3>Import Online Audio Previews (Option 3)</h3>
                <p>
                  Expand the clustering dataset with verified 30-second audio
                  previews while minimizing local storage.
                </p>
              </div>
              <button
                type="button"
                className="btn-close-modal"
                onClick={() => setShowImportModal(false)}
              >
                ✕
              </button>
            </div>

            {/* Provider Details Card */}
            <div className="provider-info-card">
              <div className="provider-info-header">
                <span>
                  Verified Provider: {providers[0]?.name || "Audius API (Verified)"}
                </span>
                <span className="provider-status-tag">
                  {providers[0]?.status || "Active · No API Key Required"}
                </span>
              </div>
              <p>
                {providers[0]?.terms_summary ||
                  "Audius provides an open, documented REST API (https://docs.audius.org) permitting developer music discovery and direct MP3 preview streaming. Temporary audio files are analyzed in-memory / temporary storage via librosa and deleted immediately."}
              </p>
              <div className="provider-env-hint">
                ℹ️ Optional configuration: Set <code>{providers[0]?.env_var_key || "AUDIUS_APP_NAME"}</code> in your
                environment to configure your application identifier. Supported format: {providers[0]?.preview_format || "MP3"}.
              </div>
            </div>

            {/* Import Controls */}
            <div className="import-controls-grid">
              <div className="import-input-row">
                <input
                  type="text"
                  className="import-query-input"
                  placeholder="Search query (e.g., 'trending', 'synthwave', 'lofi')"
                  value={importQuery}
                  onChange={(e) => setImportQuery(e.target.value)}
                  disabled={importing}
                />

                <select
                  className="import-genre-select"
                  value={importGenre}
                  onChange={(e) => setImportGenre(e.target.value)}
                  disabled={importing}
                >
                  <option value="all">All Genres</option>
                  <option value="Electronic">Electronic</option>
                  <option value="Dubstep">Dubstep</option>
                  <option value="House">House</option>
                  <option value="Hip-Hop/Rap">Hip-Hop / Rap</option>
                  <option value="Rock">Rock</option>
                  <option value="Ambient">Ambient</option>
                </select>

                <select
                  className="import-limit-select"
                  value={importLimit}
                  onChange={(e) => setImportLimit(Number(e.target.value))}
                  disabled={importing}
                  title="Batch size"
                >
                  <option value={3}>3 Tracks</option>
                  <option value={5}>5 Tracks (Test Batch)</option>
                  <option value={10}>10 Tracks</option>
                </select>
              </div>

              <div className="import-preset-chips">
                <span>Presets:</span>
                {["trending", "lofi beats", "electronic", "synthwave", "acoustic"].map(
                  (preset) => (
                    <button
                      key={preset}
                      type="button"
                      className="preset-chip"
                      onClick={() => setImportQuery(preset)}
                      disabled={importing}
                    >
                      {preset}
                    </button>
                  ),
                )}
              </div>
            </div>

            {/* Search Candidates Button */}
            <div style={{ display: "flex", gap: "10px" }}>
              <button
                type="button"
                className="btn-modal-cancel"
                onClick={() => void handleSearchCandidates()}
                disabled={searchingCandidates || importing}
              >
                {searchingCandidates ? "Searching API..." : "🔍 Search Candidates"}
              </button>
            </div>

            {/* Candidate Results Box */}
            {previewCandidates.length > 0 && (
              <div className="preview-candidates-box">
                <span style={{ fontSize: "11px", color: "#c4b5fd", fontWeight: 600 }}>
                  Found {previewCandidates.length} candidate tracks ready for feature extraction:
                </span>
                {previewCandidates.map((c) => (
                  <div key={c.id} className="candidate-row">
                    <div className="candidate-title-col">
                      <strong>{c.title}</strong>
                      <span>{c.artist} · {c.genre}</span>
                    </div>
                    <span className="candidate-tag">Verified Stream</span>
                  </div>
                ))}
              </div>
            )}

            {/* Progress / Loading Spinner */}
            {importing && (
              <div className="import-progress-box">
                <div className="progress-spinner-row">
                  <span>⏳ Processing Previews...</span>
                </div>
                <p style={{ margin: 0 }}>{importProgress}</p>
              </div>
            )}

            {/* Error Message */}
            {importError && (
              <div className="banner banner-error">
                <p>{importError}</p>
              </div>
            )}

            {/* Success Summary Result */}
            {importResult && (
              <div className="import-result-summary">
                <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
                  <span className="import-success-pill">✓ Import Succeeded!</span>
                  <span>{importResult.message}</span>
                </div>
                <div>
                  <strong>Dataset Total:</strong> {importResult.total_dataset_size} songs across {importResult.n_clusters} clusters.
                </div>
                {importResult.silhouette_score !== null && (
                  <div>
                    <strong>New Silhouette Score:</strong> {importResult.silhouette_score} ({importResult.silhouette_note})
                  </div>
                )}
              </div>
            )}

            <div className="modal-footer-actions">
              <button
                type="button"
                className="btn-modal-cancel"
                onClick={() => setShowImportModal(false)}
                disabled={importing}
              >
                Close
              </button>

              <button
                type="button"
                className="btn-modal-submit"
                onClick={() => void handleExecuteImport()}
                disabled={importing}
              >
                {importing ? "Processing Streams..." : `Import & Analyze ${importLimit} Previews`}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
