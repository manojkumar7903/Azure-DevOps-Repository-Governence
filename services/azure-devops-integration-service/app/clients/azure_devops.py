import httpx


class AzureDevOpsClient:
    def __init__(self, org_url: str, pat: str, timeout: float):
        self.org_url = org_url.rstrip("/")
        self.timeout = timeout
        self.auth = ("", pat) if pat else None

    async def get(self, path: str) -> dict:
        url = f"{self.org_url}/{path.lstrip('/')}"
        async with httpx.AsyncClient(timeout=self.timeout, auth=self.auth) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.json()

    async def projects(self) -> dict:
        return await self.get("_apis/projects?api-version=7.1")

    async def repositories(self, project: str | None = None) -> dict:
        path = f"{project}/_apis/git/repositories?api-version=7.1" if project else "_apis/git/repositories?api-version=7.1"
        return await self.get(path)

    async def policies(self, project: str | None = None) -> dict:
        path = f"{project}/_apis/policy/configurations?api-version=7.1" if project else "_apis/policy/configurations?api-version=7.1"
        return await self.get(path)

    async def git_refs(self, project: str, repository_id: str) -> dict:
        path = f"{project}/_apis/git/repositories/{repository_id}/refs?api-version=7.1"
        return await self.get(path)
