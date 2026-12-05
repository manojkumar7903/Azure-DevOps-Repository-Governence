import os

os.environ["APP_MODE"] = "mock"

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_mock_repositories():
    response = client.get("/api/v1/repositories")
    assert response.status_code == 200
    assert len(response.json()) == 4


def test_repository_policies():
    response = client.get("/api/v1/repositories/repo-100/policies")
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_read_only_methods():
    response = client.post("/api/v1/repositories")
    assert response.status_code == 405
