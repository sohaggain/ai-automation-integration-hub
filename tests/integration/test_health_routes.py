"""Integration tests for health/status endpoints using FastAPI's TestClient."""
from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)


def test_liveness():
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_integrations_status_returns_all_providers():
    response = client.get("/health/integrations")
    assert response.status_code == 200
    body = response.json()
    assert "slack" in body
    assert "hubspot" in body
    assert isinstance(body["slack"], bool)
