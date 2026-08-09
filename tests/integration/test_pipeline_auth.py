"""Integration test: pipeline endpoints require a valid internal API key."""
from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)


def test_pipeline_endpoint_rejects_missing_api_key():
    response = client.post(
        "/pipelines/business-automation",
        json={"first_name": "Jane", "last_name": "Doe", "email": "jane@example.com"},
    )
    assert response.status_code == 401
