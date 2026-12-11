import json

import httpx
import pytest
from app.api.routes import get_assessment_service
from app.main import app
from fastapi.testclient import TestClient


class UnavailableAssessmentService:
    def __init__(self, exception):
        self.exception = exception

    async def sync_repositories(self):
        raise self.exception

    async def assess_all(self):
        raise self.exception


@pytest.mark.parametrize("exception", [
    httpx.TimeoutException("integration timed out"),
    httpx.HTTPStatusError("upstream 502", request=httpx.Request("GET", "http://integration/api/v1/repositories"), response=httpx.Response(502)),
    json.JSONDecodeError("malformed upstream JSON", "{", 0),
])
def test_integration_unavailable_returns_502(exception):
    app.dependency_overrides[get_assessment_service] = lambda: UnavailableAssessmentService(exception)
    client = TestClient(app)

    response = client.get("/api/v1/repositories")

    assert response.status_code == 502
    assert response.json()["detail"] == "Unable to retrieve accessible repositories"
    app.dependency_overrides.clear()
