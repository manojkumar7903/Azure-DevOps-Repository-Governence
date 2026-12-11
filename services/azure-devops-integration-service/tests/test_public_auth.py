from time import monotonic

from fastapi.testclient import TestClient

import app.api.auth as auth
import app.api.routes as routes
from app.core.config import Settings
from app.main import app
from app.services.auth_sessions import UserSession, sessions


def test_organization_data_requires_an_authenticated_session():
    app.dependency_overrides[routes.get_settings] = lambda: Settings(app_mode="entra")
    try:
        response = TestClient(app).get("/api/v1/repositories")
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 401


def test_session_status_never_returns_access_token(monkeypatch):
    settings = Settings(
        app_mode="entra",
        entra_client_id="client-id",
        entra_client_secret="server-only-secret",
        entra_redirect_uri="http://localhost:3000/auth/callback",
    )
    monkeypatch.setattr(auth, "get_settings", lambda: settings)
    session_id = sessions.create(UserSession(
        access_token="do-not-return-this-token",
        organization="example-org",
        display_name="A User",
        username="user@example.org",
        tenant_id="tenant-id",
        expires_at=monotonic() + 300,
    ))

    response = TestClient(app).get("/auth/session", cookies={auth.COOKIE_NAME: session_id})

    assert response.status_code == 200
    assert response.json()["authenticated"] is True
    assert response.json()["organization"] == "example-org"
    assert "access_token" not in response.json()
    assert "do-not-return-this-token" not in response.text


def test_logout_invalidates_ephemeral_session(monkeypatch):
    settings = Settings(app_mode="entra")
    monkeypatch.setattr(auth, "get_settings", lambda: settings)
    session_id = sessions.create(UserSession(
        access_token="short-lived-token",
        organization="example-org",
        display_name="A User",
        username="user@example.org",
        tenant_id="tenant-id",
        expires_at=monotonic() + 300,
    ))
    client = TestClient(app)

    response = client.post("/auth/logout", cookies={auth.COOKIE_NAME: session_id})

    assert response.status_code == 204
    assert sessions.get(session_id) is None


def test_enforced_production_configuration():
    settings = Settings(
        app_mode="entra",
        app_environment="production",
        entra_client_id="client-id",
        entra_client_secret="server-secret",
        entra_redirect_uri="https://app.example.org/auth/callback",
        public_app_url="https://app.example.org",
        session_cookie_secure=True,
    )
    assert settings.entra_configured
