import sys
import os
from uuid import uuid4
from fastapi.testclient import TestClient

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.main import app

client = TestClient(app)


def test_list_companies():
    response = client.get("/api/v1/companies?page=1&page_size=10")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "items" in data
    assert len(data["items"]) <= 10
    assert data["pagination"]["total"] >= 500


def test_get_company_detail():
    # 1. Fetch first company
    list_resp = client.get("/api/v1/companies?page=1&page_size=1")
    assert list_resp.status_code == 200
    comp_id = list_resp.json()["items"][0]["id"]

    # 2. Fetch detail
    detail_resp = client.get(f"/api/v1/companies/{comp_id}")
    assert detail_resp.status_code == 200
    company = detail_resp.json()
    assert company["id"] == comp_id
    assert "active_jobs_count" in company


def test_get_company_not_found():
    fake_id = str(uuid4())
    response = client.get(f"/api/v1/companies/{fake_id}")
    assert response.status_code == 404
    data = response.json()
    assert data["status"] == "error"
