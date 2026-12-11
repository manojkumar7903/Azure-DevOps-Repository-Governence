import asyncio

import httpx


class IntegrationClient:
    def __init__(self, base_url: str, timeout: float, session_id: str | None = None):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session_id = session_id

    @property
    def session_headers(self) -> dict[str, str]:
        return {"Cookie": f"ado_session={self.session_id}"} if self.session_id else {}

    async def session_status(self) -> dict:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(f"{self.base_url}/auth/session", headers=self.session_headers)
            response.raise_for_status()
            return response.json()

    async def get_json(self, path: str) -> list | dict:
        url = f"{self.base_url}/api/v1/{path.lstrip('/')}"
        last_error: Exception | None = None
        for attempt in range(3):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.get(url, headers=self.session_headers)
                    response.raise_for_status()
                    return response.json()
            except (httpx.TimeoutException, httpx.HTTPStatusError) as exc:
                last_error = exc
                if isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code not in (502, 503, 504):
                    raise
                if attempt < 2:
                    await asyncio.sleep(0.1 * (attempt + 1))
                    continue
                raise
            except Exception:
                raise
        if last_error:
            raise last_error
        raise RuntimeError("Integration request failed")

    async def repositories(self) -> list:
        return await self.get_json("repositories")

    async def repository(self, repository_id: str) -> dict:
        return await self.get_json(f"repositories/{repository_id}")

    async def policies(self, repository_id: str) -> list:
        return await self.get_json(f"repositories/{repository_id}/policies")
