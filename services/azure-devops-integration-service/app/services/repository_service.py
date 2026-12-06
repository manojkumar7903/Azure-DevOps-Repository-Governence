import json
from pathlib import Path

from app.clients.azure_devops import AzureDevOpsClient
from app.core.config import Settings
from app.core.exceptions import (
    AzureAuthenticationError,
    AzureConfigurationError,
    AzureForbiddenError,
    AzureIntegrationError,
    AzureNotFoundError,
    integration_http_error,
)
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

    def _ensure_configured(self) -> None:
        if self.settings.app_mode.lower() != "azure":
            return
        if not self.settings.azure_devops_org_url or not self.settings.azure_devops_pat:
            raise AzureConfigurationError("AZURE_DEVOPS_ORG_URL and AZURE_DEVOPS_PAT are required in Azure mode")

    async def projects(self) -> list[Project]:
        if self.settings.app_mode.lower() == "mock":
            return [Project(**item) for item in self._load_sample("projects.json")]
        try:
            self._ensure_configured()
            payload = await self.client.projects()
            return [Project(id=str(item["id"]), name=item["name"], description=item.get("description")) for item in payload.get("value", [])]
        except AzureIntegrationError as exc:
            raise integration_http_error(exc) from exc

    async def repositories(self) -> list[Repository]:
        if self.settings.app_mode.lower() == "mock":
            return [Repository(**item) for item in self._load_sample("repositories.json")]

        try:
            self._ensure_configured()
            projects_payload = await self.client.projects()
            projects = projects_payload.get("value", [])
            if self.settings.azure_devops_project:
                projects = [project for project in projects if project.get("name") == self.settings.azure_devops_project or str(project.get("id")) == self.settings.azure_devops_project]
                if not projects:
                    raise AzureNotFoundError("Configured Azure DevOps project was not found")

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
        except AzureIntegrationError as exc:
            raise integration_http_error(exc) from exc

    async def connection_status(self) -> dict:
        if self.settings.app_mode.lower() == "mock":
            return {"configured": False, "status": "configured", "mode": "mock"}
        try:
            self._ensure_configured()
            await self.client.projects()
            return {"configured": True, "status": "connected", "mode": "azure"}
        except AzureIntegrationError as exc:
            if isinstance(exc, AzureConfigurationError):
                return {"configured": False, "status": "invalid", "mode": "azure", "detail": "not_configured"}
            if isinstance(exc, (AzureAuthenticationError, AzureForbiddenError, AzureNotFoundError)):
                return {"configured": True, "status": "invalid", "mode": "azure"}
            raise integration_http_error(exc) from exc

    async def policies(self, repository_id: str | None = None) -> list[Policy]:
        if self.settings.app_mode.lower() == "mock":
            items = self._load_sample("policies.json")
            if repository_id:
                items = [item for item in items if item["repository_id"] == repository_id]
            return [Policy(**item) for item in items]
        try:
            self._ensure_configured()
            if repository_id:
                repositories = await self.repositories()
                if repository_id not in {item.id for item in repositories}:
                    raise AzureNotFoundError("Repository not found")

            projects_payload = await self.client.projects()
            projects = projects_payload.get("value", [])
            if self.settings.azure_devops_project:
                projects = [project for project in projects if project.get("name") == self.settings.azure_devops_project or str(project.get("id")) == self.settings.azure_devops_project]
                if not projects:
                    raise AzureNotFoundError("Configured Azure DevOps project was not found")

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

                    normalized_repo_ids = repo_ids or ({repository_id} if repository_id else set())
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
        except AzureIntegrationError as exc:
            raise integration_http_error(exc) from exc
