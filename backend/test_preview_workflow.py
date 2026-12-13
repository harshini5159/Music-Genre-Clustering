"""Unit and integration tests for the online preview workflow, SSRF guard, and dataset re-clustering."""

import os
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from main import app
from preview_service import (
    validate_url_security,
    get_available_providers,
    search_audius_previews,
    extract_features_from_preview_stream,
    import_previews_workflow,
    clear_imported_previews,
    recalculate_clusters_and_dataset,
)
from clustering_analytics import get_clustering_analytics, get_euclidean_distances
from schemas import PreviewImportRequest

client = TestClient(app)

def test_ssrf_security_guard():
    print("Testing SSRF security guard...")
    # 1. Non-HTTPS must be rejected
    with pytest.raises(ValueError, match="Only HTTPS is permitted"):
        validate_url_security("http://audius.co/track/123")

    # 2. Localhost and loopback must be rejected
    with pytest.raises(ValueError):
        validate_url_security("https://localhost/audio.mp3")

    with pytest.raises(ValueError):
        validate_url_security("https://127.0.0.1/audio.mp3")

    # 3. Disallowed domains must be rejected
    with pytest.raises(ValueError, match="not in the approved provider allowlist"):
        validate_url_security("https://malicious-site.com/track.mp3")

    # 4. Valid Audius domain must pass
    validate_url_security("https://discoveryprovider.audius.co/v1/tracks")
    print("SSRF security guard passed all tests.")


def test_providers_endpoint():
    print("Testing GET /api/previews/providers endpoint...")
    resp = client.get("/api/previews/providers")
    assert resp.status_code == 200
    providers = resp.json()
    assert len(providers) >= 1
    audius = next((p for p in providers if p["id"] == "audius"), None)
    assert audius is not None
    assert audius["requires_key"] is False
    assert "Audius" in audius["name"]
    assert "MP3" in audius["preview_format"]
    print("Providers endpoint verified:", [p["id"] for p in providers])


def test_preview_search():
    print("Testing Audius preview search...")
    resp = search_audius_previews(query="trending", limit=2)
    assert resp.total_found > 0
    assert len(resp.items) > 0
    item = resp.items[0]
    assert item.id.startswith("audius-")
    assert item.preview_available is True
    assert item.stream_url is not None
    assert item.stream_url.startswith("https://")
    print(f"Found track: '{item.title}' by {item.artist} (Stream: {item.stream_url[:50]}...)")


def test_preview_search_endpoint():
    print("Testing GET /api/previews/search endpoint...")
    resp = client.get("/api/previews/search?query=trending&limit=2")
    assert resp.status_code == 200
    data = resp.json()
    assert data["provider"] == "audius"
    assert len(data["items"]) >= 1
    print("Preview search endpoint passed.")


def test_import_and_recluster_workflow():
    print("Testing small test batch preview import workflow (limit=3)...")
    clear_imported_previews()  # Start from clean baseline of local songs
    req = PreviewImportRequest(provider="audius", query="trending", limit=3)
    resp = import_previews_workflow(req)

    print(f"Import response: succeeded={resp.succeeded_count}, failed={resp.failed_count}, total={resp.total_dataset_size}")
    assert resp.total_dataset_size >= 2
    assert resp.n_clusters >= 1

    # Verify clustering analytics reflects the combined dataset
    analytics = get_clustering_analytics()
    stats = analytics.statistics
    print(f"Updated Analytics Stats: total_songs={stats.total_songs}, local={stats.local_song_count}, preview={stats.preview_song_count}, clusters={stats.n_clusters}")
    assert stats.total_songs == resp.total_dataset_size
    if resp.succeeded_count > 0:
        assert stats.preview_song_count >= 1
        # Check that preview rows are labeled with is_preview=True
        preview_rows = [s for s in analytics.songs if s.is_preview]
        assert len(preview_rows) >= 1
        p_row = preview_rows[0]
        assert p_row.preview_source is not None
        assert p_row.audio_url.startswith("http")
        print(f"Sample preview track in analytics: '{p_row.title}' ({p_row.preview_source}, cluster={p_row.cluster})")

    # Test Euclidean distances with a preview or against a preview
    if analytics.songs:
        first_song_id = analytics.songs[0].id
        dist_res = get_euclidean_distances(first_song_id)
        assert len(dist_res.nearest_songs) > 0
        print(f"Euclidean distance test from '{first_song_id}' passed with {len(dist_res.nearest_songs)} neighbors.")


def test_clear_previews_endpoint():
    print("Testing POST /api/previews/clear endpoint...")
    resp = client.post("/api/previews/clear")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    print("Clear endpoint response:", data)

    # Verify dataset is restored to local songs only (2 catalog songs)
    analytics = get_clustering_analytics()
    assert analytics.statistics.preview_song_count == 0
    assert analytics.statistics.local_song_count == 2
    print("Dataset cleanly restored to local songs only.")


if __name__ == "__main__":
    test_ssrf_security_guard()
    test_providers_endpoint()
    test_preview_search()
    test_preview_search_endpoint()
    test_import_and_recluster_workflow()
    test_clear_previews_endpoint()
    print("\nALL PREVIEW WORKFLOW TESTS PASSED SUCCESSFULLY!")
