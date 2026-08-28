import sys
import os
from fastapi.testclient import TestClient

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert "docs_url" in data
    assert "X-Process-Time" in response.headers


def test_health_check_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["healthy", "degraded"]
    assert "services" in data
    assert "postgres" in data["services"]
    assert "solr" in data["services"]
    assert "mongodb" in data["services"]
    assert "redis" in data["services"]
    assert data["services"]["postgres"]["status"] == "healthy"
    assert data["services"]["solr"]["status"] == "healthy"
    assert data["services"]["mongodb"]["status"] == "healthy"
    assert data["services"]["redis"]["status"] == "healthy"


def test_ui_endpoint():
    response = client.get("/ui")
    assert response.status_code == 200
    assert "AI-Powered Job Aggregator" in response.text
    assert "<!DOCTYPE html>" in response.text
