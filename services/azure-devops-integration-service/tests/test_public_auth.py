from time import monotonic

import app.api.auth as auth
import app.api.routes as routes
from app.core.config import Settings
from app.main import app
from app.services.auth_sessions import UserSession, sessions
from fastapi.testclient import TestClient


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

    response = client.post(
        "/auth/logout",
        cookies={auth.COOKIE_NAME: session_id},
        headers={"Origin": settings.public_app_url},
    )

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


def test_https_public_url_cannot_start_in_mock_mode():
    import pytest
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        Settings(app_mode="mock", public_app_url="https://public.example.org")


def test_login_rejects_invalid_org_and_unconfigured_identity_provider(monkeypatch):
    monkeypatch.setattr(auth, "get_settings", lambda: Settings(app_mode="entra"))
    client = TestClient(app)
    invalid_org = client.get("/auth/login?organization=not%2Fa%2Fslug")
    missing_registration = client.get("/auth/login?organization=example-org")
    assert invalid_org.status_code == 400
    assert missing_registration.status_code == 503


def test_authorization_callback_sets_only_http_only_session_cookie(monkeypatch):
    settings = Settings(
        app_mode="entra",
        entra_client_id="client-id",
        entra_client_secret="server-only-secret",
        entra_redirect_uri="http://localhost:3000/auth/callback",
        public_app_url="http://localhost:3000",
    )

    class FakeMsalClient:
        def initiate_auth_code_flow(self, **kwargs):
            return {"auth_uri": "https://login.microsoftonline.com/authorize", "state": "known-state"}

        def acquire_token_by_auth_code_flow(self, flow, form):
            assert flow["state"] == form["state"] == "known-state"
            return {
                "access_token": "secret-access-token",
                "expires_in": 1800,
                "id_token_claims": {"name": "Org User", "preferred_username": "user@example.org", "tid": "tenant-id"},
            }

    monkeypatch.setattr(auth, "get_settings", lambda: settings)
    monkeypatch.setattr(auth, "_client", lambda: FakeMsalClient())
    client = TestClient(app, follow_redirects=False)

    login_response = client.get("/auth/login?organization=example-org")
    callback_response = client.post("/auth/callback", data={"state": "known-state", "code": "one-time-code"})

    assert login_response.status_code == 302
    assert callback_response.status_code == 303
    assert callback_response.headers["location"] == "http://localhost:3000/overview"
    cookie = callback_response.headers["set-cookie"]
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    assert "secret-access-token" not in cookie
