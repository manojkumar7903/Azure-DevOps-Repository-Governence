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
            if not settings.azure_devops_org_url or not settings.azure_devops_pat:
                return
            self.client = AzureDevOpsClient(settings.azure_devops_org_url, settings.azure_devops_pat, settings.azure_devops_api_timeout_seconds)

    def _load_sample(self, filename: str) -> list:
        with (self.sample_dir / filename).open("r", encoding="utf-8") as handle:
            return json.load(handle)

    async def projects(self) -> list[Project]:
        if self.client is None:
            if self.settings.app_mode.lower() == "mock":
                return [Project(**item) for item in self._load_sample("projects.json")]
            return []
        try:
            payload = await self.client.projects()
            return [Project(id=str(item["id"]), name=item["name"], description=item.get("description")) for item in payload.get("value", [])]
        except (httpx.TimeoutException, httpx.NetworkError):
            raise HTTPException(status_code=502, detail="Azure DevOps integration timed out")
        except httpx.HTTPStatusError as exc:
            raise HTTPException(status_code=502, detail="Azure DevOps integration returned an upstream error")

    async def repositories(self) -> list[Repository]:
        if self.client is None:
            if self.settings.app_mode.lower() == "mock":
                return [Repository(**item) for item in self._load_sample("repositories.json")]
            return []

        try:
            projects_payload = await self.client.projects()
            projects = projects_payload.get("value", [])
            if self.settings.azure_devops_project:
                projects = [project for project in projects if project.get("name") == self.settings.azure_devops_project or project.get("id") == self.settings.azure_devops_project]

            result = []
            seen_ids = set()
            for project in projects:
                project_key = str(project.get("id") or project.get("name"))
                payload = await self.client.repositories(project_key)
                for item in payload.get("value", []):
                    repository_id = str(item["id"])
                    if repository_id in seen_ids:
                        continue
                    seen_ids.add(repository_id)
                    result.append(Repository(
                        id=repository_id,
                        name=item["name"],
                        project_id=str(project.get("id", "")),
                        project_name=project.get("name", ""),
                        default_branch=item.get("defaultBranch"),
                        is_disabled=item.get("isDisabled", False),
                        web_url=item.get("webUrl"),
                    ))
            return result
        except (httpx.TimeoutException, httpx.NetworkError):
            raise HTTPException(status_code=502, detail="Azure DevOps integration timed out")
        except httpx.HTTPStatusError as exc:
            raise HTTPException(status_code=502, detail="Azure DevOps integration returned an upstream error")

    async def policies(self, repository_id: str | None = None) -> list[Policy]:
        if self.client is None:
            if self.settings.app_mode.lower() != "mock":
                return []
            items = self._load_sample("policies.json")
            if repository_id:
                items = [item for item in items if item["repository_id"] == repository_id]
            return [Policy(**item) for item in items]
        try:
            projects_payload = await self.client.projects()
            projects = projects_payload.get("value", [])
            if self.settings.azure_devops_project:
                projects = [project for project in projects if project.get("name") == self.settings.azure_devops_project or project.get("id") == self.settings.azure_devops_project]

            result = []
            for project in projects:
                project_key = str(project.get("id") or project.get("name"))
                payload = await self.client.policies(project_key)
                for item in payload.get("value", []):
                    settings_data = item.get("settings") or {}
                    scopes = settings_data.get("scope") if isinstance(settings_data.get("scope"), list) else []
                    repo_ids = {str(scope.get("repositoryId")) for scope in scopes if scope.get("repositoryId")}
                    ref_names = {str(scope.get("refName")) for scope in scopes if scope.get("refName")}
                    type_details = item.get("type", {})
                    type_name = str(type_details.get("displayName") or type_details.get("id") or "unknown")

                    normalized_repo_ids = repo_ids or {repository_id} if repository_id else repo_ids
                    if repository_id and normalized_repo_ids and repository_id not in normalized_repo_ids:
                        continue

                    normalized_type = type_name.lower().replace(" ", "")
                    if "minimum" in normalized_type and "review" in normalized_type:
                        normalized_type = "minimumApproverCount"
                    elif normalized_type in {"build", "buildvalidation"}:
                        normalized_type = "build"

                    normalized = Policy(
                        id=str(item["id"]), repository_id=repository_id or ",".join(sorted(repo_ids)),
                        type=normalized_type,
                        display_name=str(type_details.get("displayName", "Policy")),
                        is_enabled=item.get("isEnabled", True), is_blocking=item.get("isBlocking", True),
                        settings={**settings_data, "scopeRefNames": sorted(ref_names)},
                    )
                    result.append(normalized)
            return result
        except (httpx.TimeoutException, httpx.NetworkError):
            raise HTTPException(status_code=502, detail="Azure DevOps integration timed out")
        except httpx.HTTPStatusError:
            raise HTTPException(status_code=502, detail="Azure DevOps integration returned an upstream error")
