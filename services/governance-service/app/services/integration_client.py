import httpx


class IntegrationClient:
    def __init__(self, base_url: str, timeout: float):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    async def get_json(self, path: str) -> list | dict:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(f"{self.base_url}/api/v1/{path.lstrip('/')}")
            response.raise_for_status()
            return response.json()

    async def repositories(self) -> list:
        return await self.get_json("repositories")

    async def repository(self, repository_id: str) -> dict:
        return await self.get_json(f"repositories/{repository_id}")

    async def policies(self, repository_id: str) -> list:
        return await self.get_json(f"repositories/{repository_id}/policies")
