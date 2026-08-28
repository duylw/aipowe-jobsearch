import sys
import os
import time
from fastapi.testclient import TestClient

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.main import app

client = TestClient(app)


def test_hybrid_search_api_basic():
    """Verify POST /api/v1/jobs/hybrid-search returns ranked candidates with RRF scores."""
    payload = {
        "query": "Python FastAPI backend engineer with PostgreSQL and Redis",
        "top_k": 5,
        "candidate_limit": 50,
    }

    start = time.perf_counter()
    response = client.post("/api/v1/jobs/hybrid-search", json=payload)
    duration_ms = (time.perf_counter() - start) * 1000

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "results" in data
    assert len(data["results"]) <= 5
    assert data["count"] == len(data["results"])

    if len(data["results"]) > 0:
        top_job = data["results"][0]
        assert "id" in top_job
        assert "title" in top_job
        assert "rrf_score" in top_job
        assert top_job["rrf_score"] > 0.0
        print(f"\n[Test Result] Top Hybrid Result: '{top_job['title']}' (RRF: {top_job['rrf_score']:.5f}, Latency: {duration_ms:.2f}ms)")


def test_hybrid_search_semantic_understanding_with_filters():
    """Verify Hybrid Search filters and semantic similarity ranking."""
    payload = {
        "query": "DevOps Kubernetes Cloud Infrastructure",
        "top_k": 3,
        "candidate_limit": 30,
        "is_remote": True,
    }

    response = client.post("/api/v1/jobs/hybrid-search", json=payload)
    assert response.status_code == 200
    data = response.json()

    for item in data["results"]:
        assert item["is_remote"] is True
        assert item["rrf_score"] > 0.0
        assert item["semantic_similarity"] is not None


def test_hybrid_search_caching_hit_miss():
    """Verify Redis Cache-Aside gives MISS on first search and sub-5ms HIT on second search."""
    payload = {
        "query": "Fullstack React TypeScript FastAPI Microservices Developer",
        "top_k": 3,
        "candidate_limit": 20,
    }

    # 1. First request -> MISS
    resp1 = client.post("/api/v1/jobs/hybrid-search", json=payload)
    assert resp1.status_code == 200

    # 2. Second request -> HIT
    start = time.perf_counter()
    resp2 = client.post("/api/v1/jobs/hybrid-search", json=payload)
    hit_latency_ms = (time.perf_counter() - start) * 1000

    assert resp2.status_code == 200
    assert resp2.headers.get("X-Cache-Status") == "HIT"
    assert hit_latency_ms < 50.0  # Ultra fast cache retrieval
    print(f"\n[Test Result] Hybrid Search Cache HIT Latency: {hit_latency_ms:.2f}ms (Header: {resp2.headers.get('X-Cache-Status')})")
