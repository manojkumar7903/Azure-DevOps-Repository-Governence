import json
from pathlib import Path

import httpx
from fastapi import HTTPException

from app.clients.azure_devops import AzureDevOpsClient
from app.core.config import Settings
from app.schemas.models import Policy, Project, Repository


class RepositoryService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.sample_dir = Path("/app/sample-data") if Path("/app/sample-data").exists() else Path(__file__).resolve().parents[4] / "sample-data"
        self.client = None
        if settings.app_mode.lower() == "azure":
            self.client = AzureDevOpsClient(settings.azure_devops_org_url, settings.azure_devops_pat, settings.azure_devops_api_timeout_seconds)

    def _load_sample(self, filename: str) -> list:
        with (self.sample_dir / filename).open("r", encoding="utf-8") as handle:
            return json.load(handle)

    async def projects(self) -> list[Project]:
        if self.client is None:
            return [Project(**item) for item in self._load_sample("projects.json")]
        try:
            payload = await self.client.projects()
            return [Project(id=str(item["id"]), name=item["name"], description=item.get("description")) for item in payload.get("value", [])]
        except (httpx.TimeoutException, httpx.NetworkError):
            raise HTTPException(status_code=502, detail="Azure DevOps integration timed out")
        except httpx.HTTPStatusError as exc:
            raise HTTPException(status_code=502, detail="Azure DevOps integration returned an upstream error")

    async def repositories(self) -> list[Repository]:
        if self.client is None:
            return [Repository(**item) for item in self._load_sample("repositories.json")]
        try:
            payload = await self.client.repositories(self.settings.azure_devops_project or None)
            result = []
            for item in payload.get("value", []):
                project = item.get("project") or {}
                result.append(Repository(
                    id=str(item["id"]), name=item["name"],
                    project_id=str(project.get("id", "")), project_name=project.get("name", ""),
                    default_branch=item.get("defaultBranch"), is_disabled=item.get("isDisabled", False),
                    web_url=item.get("webUrl"),
                ))
            return result
        except (httpx.TimeoutException, httpx.NetworkError):
            raise HTTPException(status_code=502, detail="Azure DevOps integration timed out")
        except httpx.HTTPStatusError as exc:
            raise HTTPException(status_code=502, detail="Azure DevOps integration returned an upstream error")

    async def policies(self, repository_id: str | None = None) -> list[Policy]:
        if self.client is None:
            items = self._load_sample("policies.json")
            if repository_id:
                items = [item for item in items if item["repository_id"] == repository_id]
            return [Policy(**item) for item in items]
        try:
            payload = await self.client.policies(self.settings.azure_devops_project or None)
            result = []
            for item in payload.get("value", []):
                settings_data = item.get("settings") or {}
                repo = item.get("settings", {}).get("scope", [{}])[0].get("repositoryId") if isinstance(item.get("settings", {}).get("scope"), list) else None
                type_details = item.get("type", {})
                normalized = Policy(
                    id=str(item["id"]), repository_id=str(repo or ""),
                    type=str(type_details.get("displayName", type_details.get("id", "unknown"))),
                    display_name=str(type_details.get("displayName", "Policy")),
                    is_enabled=item.get("isEnabled", True), is_blocking=item.get("isBlocking", True),
                    settings=settings_data,
                )
                if repository_id is None or normalized.repository_id == repository_id:
                    result.append(normalized)
            return result
        except (httpx.TimeoutException, httpx.NetworkError):
            raise HTTPException(status_code=502, detail="Azure DevOps integration timed out")
        except httpx.HTTPStatusError:
            raise HTTPException(status_code=502, detail="Azure DevOps integration returned an upstream error")
