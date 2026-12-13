import sys
from pathlib import Path
from fastapi.testclient import TestClient

from main import app
from recommendations import get_recommendations, load_feature_dataset, load_catalog

client = TestClient(app)

def test_load_catalog():
    print("Testing catalog loading...")
    catalog = load_catalog()
    assert len(catalog) >= 2, f"Expected at least 2 catalog songs, found {len(catalog)}"
    song_ids = [s["id"] for s in catalog]
    assert "seethamma-vakitlo-sirimalle-chettu" in song_ids
    assert "aaya-sher" in song_ids
    print("Catalog loaded successfully:", song_ids)

def test_load_feature_dataset():
    print("Testing feature dataset loading...")
    df, feature_cols = load_feature_dataset()
    assert not df.empty, "Feature dataframe should not be empty"
    assert len(feature_cols) >= 20, f"Expected at least 20 numerical audio features, got {len(feature_cols)}"
    assert "song_id" in df.columns
    # Ensure non-acoustic columns are excluded from feature_cols
    forbidden = {"id", "song_id", "filename", "title", "artist", "language", "genre", "cluster"}
    for f in forbidden:
        assert f not in feature_cols, f"Forbidden column '{f}' found in feature_cols"
    print(f"Feature dataset loaded with {len(df)} songs and {len(feature_cols)} acoustic features: {feature_cols[:6]}...")

def test_recommendation_function():
    print("Testing recommendation engine function...")
    query_id = "seethamma-vakitlo-sirimalle-chettu"
    res = get_recommendations(query_id, limit=5)

    assert res.query_song_id == query_id
    assert res.query_song_title == "Seethamma Vakitlo Sirimalle Chettu"
    assert len(res.recommendations) > 0, "Expected at least 1 recommendation"

    # Must exclude the query song itself
    rec_ids = [r.id for r in res.recommendations]
    assert query_id not in rec_ids, "Queried song must NOT be in its own recommendations"

    top_rec = res.recommendations[0]
    assert top_rec.id == "aaya-sher"
    assert top_rec.title == "Aaya Sher"
    assert top_rec.artist == "Anirudh Ravichander"
    assert top_rec.language == "Hindi"
    assert top_rec.audio_url == "/audio/Aaya Sher.mp3"
    assert -1.0 <= top_rec.similarity_score <= 1.0
    assert 0.0 <= top_rec.similarity_percentage <= 100.0
    print(f"Top recommendation for '{res.query_song_title}': '{top_rec.title}' ({top_rec.similarity_percentage}% match, cluster={top_rec.cluster}, tempo={top_rec.tempo_bpm} BPM)")

def test_recommendations_endpoint():
    print("Testing GET /api/recommendations/{song_id} endpoint...")
    query_id = "aaya-sher"
    response = client.get(f"/api/recommendations/{query_id}")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    data = response.json()
    assert data["query_song_id"] == query_id
    assert data["query_song_title"] == "Aaya Sher"
    assert len(data["recommendations"]) == 1
    rec = data["recommendations"][0]
    assert rec["id"] == "seethamma-vakitlo-sirimalle-chettu"
    assert rec["title"] == "Seethamma Vakitlo Sirimalle Chettu"
    assert "similarity_score" in rec
    assert "similarity_percentage" in rec
    print("Endpoint response verified:", data)

def test_unknown_song_404():
    print("Testing 404 on unknown song ID...")
    response = client.get("/api/recommendations/non-existent-song-id")
    assert response.status_code == 404
    detail = response.json().get("detail", "")
    assert "not found" in detail.lower()
    print("Unknown song returned 404 as expected:", detail)

def test_existing_endpoints_preserved():
    print("Testing existing /api/songs and /api/health endpoints...")
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json().get("status") == "ok"

    songs = client.get("/api/songs")
    assert songs.status_code == 200
    songs_data = songs.json()
    assert len(songs_data) >= 2
    print(f"Existing endpoints work smoothly. Found {len(songs_data)} songs.")

if __name__ == "__main__":
    test_load_catalog()
    test_load_feature_dataset()
    test_recommendation_function()
    test_recommendations_endpoint()
    test_unknown_song_404()
    test_existing_endpoints_preserved()
    print("\nALL RECOMMENDATION TESTS PASSED SUCCESSFULLY!")
