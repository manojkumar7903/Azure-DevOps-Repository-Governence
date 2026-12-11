from fastapi.testclient import TestClient

from app.api.routes import get_integration
from app.main import app


class ExpiredSessionIntegration:
    async def session_status(self):
        return {"authenticated": False, "sign_in_available": True}


def test_governance_rejects_expired_or_missing_session():
    app.dependency_overrides[get_integration] = lambda: ExpiredSessionIntegration()
    try:
        response = TestClient(app).get("/api/v1/repositories")
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 401
    assert "Sign in" in response.json()["detail"]
