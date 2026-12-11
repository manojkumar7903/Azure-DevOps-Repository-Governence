from dataclasses import dataclass, field
from time import monotonic

from app.core.config import get_settings


@dataclass
class Workspace:
    expires_at: float
    repositories: dict[str, dict] = field(default_factory=dict)
    assessments: list[dict] = field(default_factory=list)
    latest_assessments: dict[str, dict] = field(default_factory=dict)
    findings: dict[str, list[dict]] = field(default_factory=dict)
    next_assessment_id: int = 1
    next_finding_id: int = 1
    organization_assessments: list[float] = field(default_factory=list)
    repository_assessments: list[float] = field(default_factory=list)


class EphemeralWorkspaceStore:
    def __init__(self, ttl_seconds: int = 2700, maximum_workspaces: int = 5000):
        self.ttl_seconds = ttl_seconds
        self.maximum_workspaces = maximum_workspaces
        self._workspaces: dict[str, Workspace] = {}

    def get(self, session_id: str) -> Workspace:
        self._prune()
        workspace = self._workspaces.get(session_id)
        if workspace is None:
            if len(self._workspaces) >= self.maximum_workspaces:
                oldest = min(self._workspaces, key=lambda key: self._workspaces[key].expires_at)
                self._workspaces.pop(oldest, None)
            workspace = Workspace(expires_at=monotonic() + self.ttl_seconds)
            self._workspaces[session_id] = workspace
        else:
            workspace.expires_at = monotonic() + self.ttl_seconds
        return workspace

    def delete(self, session_id: str) -> None:
        self._workspaces.pop(session_id, None)

    def _prune(self) -> None:
        now = monotonic()
        expired = [key for key, workspace in self._workspaces.items() if workspace.expires_at <= now]
        for key in expired:
            self._workspaces.pop(key, None)


workspaces = EphemeralWorkspaceStore(ttl_seconds=get_settings().workspace_ttl_seconds)
