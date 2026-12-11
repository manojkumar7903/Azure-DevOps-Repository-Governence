import re
from collections import defaultdict, deque
from time import monotonic

import msal
from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import RedirectResponse

from app.core.config import get_settings
from app.services.auth_sessions import UserSession, sessions

router = APIRouter(prefix="/auth", tags=["authentication"])
COOKIE_NAME = "ado_session"
_ORGANIZATION_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{0,62}$")
_pending_flows: dict[str, tuple[dict, str, float]] = {}
_login_attempts: dict[str, deque[float]] = defaultdict(deque)


def _client() -> msal.ConfidentialClientApplication:
    settings = get_settings()
    if not settings.entra_configured:
        raise HTTPException(status_code=503, detail="Entra sign-in is not configured")
    return msal.ConfidentialClientApplication(
        client_id=settings.entra_client_id,
        client_credential=settings.entra_client_secret,
        authority=f"https://login.microsoftonline.com/{settings.entra_tenant}",
    )


def _cookie(response: Response, session_id: str, max_age: int) -> None:
    settings = get_settings()
    response.set_cookie(
        COOKIE_NAME,
        session_id,
        max_age=max_age,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
        path="/",
    )


def _clean_pending_flows() -> None:
    now = monotonic()
    for state, (_, _, expires_at) in list(_pending_flows.items()):
        if expires_at <= now:
            _pending_flows.pop(state, None)


def _check_login_rate_limit(request: Request) -> None:
    forwarded = request.headers.get("x-forwarded-for", "")
    source_ip = forwarded.split(",")[-1].strip() if forwarded else (request.client.host if request.client else "unknown")
    attempts = _login_attempts[source_ip]
    now = monotonic()
    while attempts and attempts[0] <= now - 60:
        attempts.popleft()
    if len(attempts) >= 10:
        raise HTTPException(status_code=429, detail="Too many sign-in attempts. Wait one minute and retry.")
    attempts.append(now)


def _check_same_origin(request: Request) -> None:
    settings = get_settings()
    origin = request.headers.get("origin", "").rstrip("/")
    expected = settings.public_app_url.rstrip("/")
    if not origin or origin != expected:
        raise HTTPException(status_code=403, detail="Request origin is not allowed")


@router.get("/login")
async def login(organization: str, request: Request):
    _check_login_rate_limit(request)
    if not _ORGANIZATION_PATTERN.fullmatch(organization):
        raise HTTPException(status_code=400, detail="Enter a valid Azure DevOps organization name")

    settings = get_settings()
    client = _client()
    flow = await run_in_threadpool(
        lambda: client.initiate_auth_code_flow(
            scopes=[settings.entra_azure_devops_scope],
            redirect_uri=settings.entra_redirect_uri,
            response_mode="form_post",
            prompt="select_account",
        )
    )
    if "auth_uri" not in flow or "state" not in flow:
        raise HTTPException(status_code=502, detail="Unable to start Microsoft sign-in")

    _clean_pending_flows()
    if len(_pending_flows) >= 5000:
        oldest_state = min(_pending_flows, key=lambda key: _pending_flows[key][2])
        _pending_flows.pop(oldest_state, None)
    _pending_flows[flow["state"]] = (flow, organization, monotonic() + 600)
    return RedirectResponse(flow["auth_uri"], status_code=302)


@router.post("/callback")
async def callback(request: Request):
    form = await request.form()
    state = str(form.get("state", ""))
    pending = _pending_flows.pop(state, None)
    if pending is None or pending[2] <= monotonic():
        raise HTTPException(status_code=400, detail="Sign-in expired. Start again from the dashboard.")

    flow, organization, _ = pending
    result = await run_in_threadpool(lambda: _client().acquire_token_by_auth_code_flow(flow, dict(form)))
    if "access_token" not in result:
        raise HTTPException(status_code=401, detail="Microsoft sign-in was not completed")

    settings = get_settings()
    claims = result.get("id_token_claims") or {}
    expires_in = min(int(result.get("expires_in", 0)), settings.session_ttl_seconds)
    if expires_in <= 0:
        raise HTTPException(status_code=401, detail="Microsoft returned an expired access token")

    session = UserSession(
        access_token=result["access_token"],
        organization=organization,
        display_name=str(claims.get("name") or "Azure DevOps user"),
        username=str(claims.get("preferred_username") or ""),
        tenant_id=str(claims.get("tid") or ""),
        expires_at=monotonic() + expires_in,
    )
    session_id = sessions.create(session)
    response = RedirectResponse(settings.public_app_url.rstrip("/") + "/overview", status_code=303)
    _cookie(response, session_id, expires_in)
    return response


@router.get("/session")
async def session_status(request: Request):
    settings = get_settings()
    if settings.app_mode.lower() == "mock":
        return {
            "authenticated": True,
            "sign_in_available": False,
            "demo_mode": True,
            "display_name": "Local demo",
            "organization": "Sample data",
            "expires_in": 0,
        }
    session = sessions.get(request.cookies.get(COOKIE_NAME))
    if session is None:
        return {"authenticated": False, "sign_in_available": settings.entra_configured}
    return {
        "authenticated": True,
        "sign_in_available": settings.entra_configured,
        "display_name": session.display_name,
        "username": session.username,
        "organization": session.organization,
        "expires_in": max(0, int(session.expires_at - monotonic())),
    }


@router.post("/logout")
async def logout(request: Request):
    _check_same_origin(request)
    sessions.delete(request.cookies.get(COOKIE_NAME))
    response = Response(status_code=204)
    response.delete_cookie(COOKIE_NAME, path="/", httponly=True, secure=get_settings().session_cookie_secure, samesite="lax")
    return response


def session_for_request(request: Request) -> UserSession:
    session = sessions.get(request.cookies.get(COOKIE_NAME))
    if session is None:
        raise HTTPException(status_code=401, detail="Sign in to connect your Azure DevOps organization")
    return session
