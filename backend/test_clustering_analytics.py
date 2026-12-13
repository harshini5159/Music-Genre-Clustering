from fastapi.testclient import TestClient
from main import app
from clustering_analytics import get_clustering_analytics, get_euclidean_distances

client = TestClient(app)

def test_analytics_function():
    print("Testing get_clustering_analytics()...")
    res = get_clustering_analytics()
    stats = res.statistics
    print(f"Stats: Total songs={stats.total_songs}, features={stats.feature_count}, clusters={stats.n_clusters}")
    assert stats.total_songs == 2, f"Expected 2 songs, got {stats.total_songs}"
    assert stats.feature_count == 31, f"Expected 31 features, got {stats.feature_count}"
    assert stats.n_clusters >= 1, f"Expected >= 1 cluster, got {stats.n_clusters}"
    assert len(res.pca_points) == 2, f"Expected 2 PCA points, got {len(res.pca_points)}"
    assert len(res.cluster_sizes) >= 1, "Expected cluster sizes"
    assert len(res.cluster_averages) >= 1, "Expected cluster averages"
    assert len(res.feature_heatmap.features) == 31, "Expected 31 heatmap features"
    assert len(res.songs) == 2, "Expected 2 song rows"
    print("Clustering analytics function test passed.")

def test_analytics_endpoint():
    print("Testing GET /api/clustering/analytics endpoint...")
    resp = client.get("/api/clustering/analytics")
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    data = resp.json()
    assert "statistics" in data
    assert "pca_points" in data
    assert "cluster_sizes" in data
    assert "cluster_averages" in data
    assert "feature_heatmap" in data
    assert "songs" in data
    print("Clustering analytics endpoint test passed.")

def test_euclidean_distances():
    print("Testing get_euclidean_distances()...")
    song_id = "seethamma-vakitlo-sirimalle-chettu"
    res = get_euclidean_distances(song_id)
    assert res.query_song_id == song_id
    assert len(res.nearest_songs) == 1
    neighbor = res.nearest_songs[0]
    assert neighbor.id == "aaya-sher"
    assert neighbor.euclidean_distance > 0.0
    assert 0.0 <= neighbor.relative_closeness_percentage <= 100.0
    print(f"Euclidean distance from {song_id} to {neighbor.id}: {neighbor.euclidean_distance:.4f} ({neighbor.relative_closeness_percentage}% closeness)")

def test_euclidean_distances_endpoint():
    print("Testing GET /api/clustering/distances/{song_id} endpoint...")
    resp = client.get("/api/clustering/distances/aaya-sher")
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    data = resp.json()
    assert data["query_song_id"] == "aaya-sher"
    assert len(data["nearest_songs"]) == 1
    assert data["nearest_songs"][0]["id"] == "seethamma-vakitlo-sirimalle-chettu"
    print("Euclidean distance endpoint test passed.")

def test_euclidean_distances_404():
    print("Testing 404 on missing song ID for distances...")
    resp = client.get("/api/clustering/distances/nonexistent")
    assert resp.status_code == 404
    print("404 handled correctly.")

if __name__ == "__main__":
    test_analytics_function()
    test_analytics_endpoint()
    test_euclidean_distances()
    test_euclidean_distances_endpoint()
    test_euclidean_distances_404()
    print("\nALL CLUSTERING ANALYTICS TESTS PASSED!")
