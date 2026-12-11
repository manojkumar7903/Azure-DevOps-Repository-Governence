import asyncio

import httpx
import pytest
from app.clients.azure_devops import AzureDevOpsClient
from app.core.config import Settings
from app.core.exceptions import (
    AzureAuthenticationError,
    AzureForbiddenError,
    AzureNotFoundError,
    AzureTimeoutError,
)
from app.services.repository_service import RepositoryService
from pydantic import ValidationError


def test_projects_pagination_uses_continuation_header():
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if "continuationToken" not in request.url.params:
            return httpx.Response(200, json={"value": [{"id": "1", "name": "One"}] * 100}, headers={"x-ms-continuationtoken": "next-page"})
        return httpx.Response(200, json={"value": [{"id": "2", "name": "Two"}]})

    client = AzureDevOpsClient("https://dev.azure.com/example", "access-token", 1, transport=httpx.MockTransport(handler), auth_scheme="Bearer")
    payload = asyncio.run(client.projects())

    assert len(payload["value"]) == 101
    assert calls == 2


def test_entra_access_token_uses_bearer_authorization():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == "Bearer user-session-token"
        return httpx.Response(200, json={"value": []})

    client = AzureDevOpsClient(
        "https://dev.azure.com/example",
        "user-session-token",
        1,
        transport=httpx.MockTransport(handler),
        auth_scheme="Bearer",
    )
    assert asyncio.run(client.projects()) == {"value": []}


def test_retry_after_and_bounded_retry():
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(429, json={"message": "slow down"}, headers={"Retry-After": "0"})
        return httpx.Response(200, json={"value": []})

    client = AzureDevOpsClient("https://dev.azure.com/example", "pat", 1, transport=httpx.MockTransport(handler))
    assert asyncio.run(client.projects()) == {"value": []}
    assert calls == 2


@pytest.mark.parametrize("status,exception", [(401, AzureAuthenticationError), (403, AzureForbiddenError), (404, AzureNotFoundError)])
def test_auth_and_not_found_are_not_retried(status, exception):
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(status, json={"message": "error"})

    client = AzureDevOpsClient("https://dev.azure.com/example", "pat", 1, transport=httpx.MockTransport(handler))
    with pytest.raises(exception):
        asyncio.run(client.projects())
    assert calls == 1


def test_timeout_raises_consistent_exception():
    calls = 0

    async def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        raise httpx.TimeoutException("timed out", request=request)

    client = AzureDevOpsClient("https://dev.azure.com/example", "pat", 0.1, max_retries=1, transport=httpx.MockTransport(handler))
    with pytest.raises(AzureTimeoutError):
        asyncio.run(client.projects())
    assert calls == 2


def test_config_rejects_invalid_mode_url_and_timeout():
    with pytest.raises(ValidationError):
        Settings(app_mode="invalid")
    with pytest.raises(ValidationError):
        Settings(app_environment="production", app_mode="mock")
    with pytest.raises(ValidationError):
        Settings(app_mode="entra", azure_devops_api_timeout_seconds=0)


def test_missing_user_session_is_rejected():
    service = RepositoryService(Settings(app_mode="entra"))
    with pytest.raises(Exception) as exc:
        asyncio.run(service.projects())
    assert exc.value.status_code == 401
    assert "Sign in" in exc.value.detail


def test_missing_policies_normalize_to_empty_list():
    class EmptyPolicyClient:
        async def projects(self):
            return {"value": [{"id": "p1", "name": "Project"}]}

        async def repositories(self, project):
            return {"value": [{"id": "repo-1", "name": "Repo", "defaultBranch": None}]}

        async def policies(self, project):
            return {"value": []}

    settings = Settings(app_mode="entra")
    service = RepositoryService(settings, "fake-access-token", "example")
    service.client = EmptyPolicyClient()
    assert asyncio.run(service.policies("repo-1")) == []


def test_invalid_repository_returns_404():
    class RepositoryClient:
        async def projects(self):
            return {"value": [{"id": "p1", "name": "Project"}]}

        async def repositories(self, project):
            return {"value": []}

    settings = Settings(app_mode="entra")
    service = RepositoryService(settings, "fake-access-token", "example")
    service.client = RepositoryClient()

    with pytest.raises(Exception) as exc:
        asyncio.run(service.policies("missing"))
    assert exc.value.status_code == 404
