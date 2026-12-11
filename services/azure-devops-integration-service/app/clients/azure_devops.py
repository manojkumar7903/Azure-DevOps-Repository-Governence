import asyncio
import email.utils
from datetime import datetime, timezone

import httpx
from app.core.api_versions import AZURE_DEVOPS_REST_API_VERSION
from app.core.exceptions import (
    AzureAuthenticationError,
    AzureForbiddenError,
    AzureNotFoundError,
    AzureTimeoutError,
    AzureUpstreamError,
)


class AzureDevOpsClient:
    def __init__(self, org_url: str, token: str, timeout: float, max_retries: int = 3, transport=None, auth_scheme: str = "Basic"):
        self.org_url = org_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.auth = ("", token) if token and auth_scheme == "Basic" else None
        self.headers = {"Authorization": f"{auth_scheme} {token}"} if token and auth_scheme != "Basic" else {}
        self.transport = transport

    @staticmethod
    def _retry_after(response: httpx.Response) -> float | None:
        value = response.headers.get("retry-after")
        if not value:
            return None
        try:
            return max(0.0, float(value))
        except ValueError:
            try:
                retry_at = email.utils.parsedate_to_datetime(value)
                if retry_at.tzinfo is None:
                    retry_at = retry_at.replace(tzinfo=timezone.utc)
                return max(0.0, (retry_at - datetime.now(timezone.utc)).total_seconds())
            except (TypeError, ValueError, OverflowError):
                return None

    def _raise_status(self, response: httpx.Response) -> None:
        if response.status_code == 401:
            raise AzureAuthenticationError("Azure DevOps authentication failed")
        if response.status_code == 403:
            raise AzureForbiddenError("Azure DevOps access was denied")
        if response.status_code == 404:
            raise AzureNotFoundError("Azure DevOps resource was not found")
        if response.status_code == 400:
            raise AzureUpstreamError("Azure DevOps returned a bad request")

    async def _request(self, path: str, params: dict | None = None) -> tuple[dict, httpx.Headers]:
        url = f"{self.org_url}/{path.lstrip('/')}"
        request_params = dict(params or {})
        request_params.setdefault("api-version", AZURE_DEVOPS_REST_API_VERSION)

        async with httpx.AsyncClient(timeout=self.timeout, auth=self.auth, headers=self.headers, transport=self.transport) as client:
            for attempt in range(self.max_retries + 1):
                try:
                    response = await client.get(url, params=request_params)
                except (httpx.TimeoutException, asyncio.TimeoutError) as exc:
                    if attempt < self.max_retries:
                        await asyncio.sleep(2 ** attempt * 0.25)
                        continue
                    raise AzureTimeoutError("Azure DevOps integration timed out") from exc
                except httpx.NetworkError as exc:
                    if attempt < self.max_retries:
                        await asyncio.sleep(2 ** attempt * 0.25)
                        continue
                    raise AzureUpstreamError("Azure DevOps network request failed") from exc

                if response.status_code in {429, 502, 503, 504}:
                    if attempt < self.max_retries:
                        retry_after = self._retry_after(response) if response.status_code == 429 else None
                        await asyncio.sleep(retry_after if retry_after is not None else 2 ** attempt * 0.25)
                        continue

                if response.status_code >= 400:
                    self._raise_status(response)
                    raise AzureUpstreamError("Azure DevOps returned an upstream error")

                try:
                    return response.json(), response.headers
                except (ValueError, httpx.ResponseNotRead) as exc:
                    raise AzureUpstreamError("Azure DevOps returned invalid JSON") from exc

        raise AzureUpstreamError("Azure DevOps returned an upstream error")

    async def get(self, path: str, params: dict | None = None) -> dict:
        payload, _ = await self._request(path, params)
        return payload

    async def _paginated(self, path: str, params: dict | None = None) -> dict:
        all_items: list = []
        page_params = dict(params or {})
        page_params.setdefault("$top", 100)
        continuation_token: str | None = None
        seen_continuations: set[str] = set()
        skip = 0

        while True:
            current_params = dict(page_params)
            if continuation_token:
                current_params["continuationToken"] = continuation_token
            else:
                current_params["$skip"] = skip

            payload, headers = await self._request(path, current_params)
            items = payload.get("value", []) if isinstance(payload, dict) else []
            all_items.extend(items if isinstance(items, list) else [])

            continuation_token = headers.get("x-ms-continuationtoken")
            if continuation_token and continuation_token not in seen_continuations:
                seen_continuations.add(continuation_token)
                continue
            if len(items if isinstance(items, list) else []) < int(page_params["$top"]):
                break
            skip += int(page_params["$top"])

        return {"value": all_items}

    async def projects(self) -> dict:
        return await self._paginated("_apis/projects")

    async def repositories(self, project: str | None = None) -> dict:
        path = f"{project}/_apis/git/repositories" if project else "_apis/git/repositories"
        return await self._paginated(path)

    async def policies(self, project: str | None = None) -> dict:
        path = f"{project}/_apis/policy/configurations" if project else "_apis/policy/configurations"
        return await self._paginated(path)

    async def git_refs(self, project: str, repository_id: str) -> dict:
        path = f"{project}/_apis/git/repositories/{repository_id}/refs"
        return await self._paginated(path, {"$top": 100})
