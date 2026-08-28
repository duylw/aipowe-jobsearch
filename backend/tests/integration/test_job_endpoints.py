import sys
import os
from uuid import uuid4
from fastapi.testclient import TestClient

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.main import app

client = TestClient(app)


def test_list_jobs_default_pagination():
    response = client.get("/api/v1/jobs?page=1&page_size=10")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "items" in data
    assert "pagination" in data
    assert data["pagination"]["page"] == 1
    assert data["pagination"]["page_size"] == 10
    assert len(data["items"]) == 10
    assert "X-Process-Time" in response.headers


def test_search_jobs_with_query_and_facets():
    response = client.get("/api/v1/jobs?query=Python&page=1&page_size=5&include_facets=true")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert len(data["items"]) > 0
    assert "facets" in data
    assert data["facets"] is not None
    assert "location_facet" in data["facets"]
    assert "skills_facet" in data["facets"]


def test_get_search_facets_endpoint():
    response = client.get("/api/v1/jobs/facets")
    assert response.status_code == 200
    data = response.json()
    assert "locations" in data
    assert "skills" in data
    assert len(data["locations"]) > 0


def test_get_suggestions_endpoint():
    response = client.get("/api/v1/jobs/suggestions?prefix=Lead&limit=5")
    assert response.status_code == 200
    suggestions = response.json()
    assert isinstance(suggestions, list)


def test_get_job_detail_existing():
    # 1. Fetch first job from list
    list_resp = client.get("/api/v1/jobs?page=1&page_size=1")
    assert list_resp.status_code == 200
    job_id = list_resp.json()["items"][0]["id"]

    # 2. Fetch full detail
    detail_resp = client.get(f"/api/v1/jobs/{job_id}")
    assert detail_resp.status_code == 200
    job = detail_resp.json()
    assert job["id"] == job_id
    assert "company" in job
    assert "category" in job
    assert "skills" in job


def test_get_job_detail_not_found():
    random_id = str(uuid4())
    response = client.get(f"/api/v1/jobs/{random_id}")
    assert response.status_code == 404
    data = response.json()
    assert data["status"] == "error"
    assert "not found" in data["message"].lower()
