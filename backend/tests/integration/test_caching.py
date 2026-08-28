import sys
import os
import time
from fastapi.testclient import TestClient

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.main import app
from app.core.redis import get_redis_client

client = TestClient(app)


def test_cache_aside_hit_and_miss():
    """Verify Redis Cache-Aside gives MISS on first request, HIT on second request."""
    redis_client = get_redis_client()
    redis_client.flushdb()  # Clear cache

    url = "/api/v1/jobs?query=Python&page=1&page_size=5"

    # Request 1: Cache MISS
    start1 = time.perf_counter()
    res1 = client.get(url)
    dur1 = (time.perf_counter() - start1) * 1000

    assert res1.status_code == 200
    assert res1.headers.get("X-Cache-Status") == "MISS"
    print(f"\n[Test Result] 1st Search Query (MISS): {dur1:.2f}ms")

    # Request 2: Cache HIT
    start2 = time.perf_counter()
    res2 = client.get(url)
    dur2 = (time.perf_counter() - start2) * 1000

    assert res2.status_code == 200
    assert res2.headers.get("X-Cache-Status") == "HIT"
    assert res1.json() == res2.json(), "Cached JSON payload must be identical to fresh query"
    print(f"[Test Result] 2nd Search Query (HIT):  {dur2:.2f}ms")
    assert dur2 < dur1 or dur2 < 10.0, "Cache HIT response time should be faster than MISS"


def test_cache_invalidation_on_new_job():
    """Verify that creating a new job invalidates existing search cache keys."""
    redis_client = get_redis_client()
    redis_client.flushdb()

    url = "/api/v1/jobs?query=FastAPI&page=1&page_size=5"

    # 1. Warm cache
    client.get(url)
    res_cached = client.get(url)
    assert res_cached.headers.get("X-Cache-Status") == "HIT"

    # 2. Fetch a valid company and category
    comp_res = client.get("/api/v1/companies?page=1&page_size=1")
    assert comp_res.status_code == 200
    comp_id = comp_res.json()["items"][0]["id"]

    # 3. Create a new job
    new_job_payload = {
        "company_id": comp_id,
        "category_id": 1,
        "title": "Lead FastAPI & Redis Cache Architect",
        "description": "Designing high-scale caching architectures.",
        "location": "Ho Chi Minh",
        "employment_type": "Full-time",
        "experience_level": "Senior",
        "min_salary": 3000,
        "max_salary": 5000,
        "is_remote": True,
        "skill_ids": []
    }
    create_res = client.post("/api/v1/jobs", json=new_job_payload)
    assert create_res.status_code == 201

    # 4. Search query must now be a Cache MISS because cache was invalidated
    res_after = client.get(url)
    assert res_after.headers.get("X-Cache-Status") == "MISS"
