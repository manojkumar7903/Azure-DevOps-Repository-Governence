import asyncio
import json

from app.governance.config import load_governance_config, reset_governance_config
from app.services.assessment_service import AssessmentService
from app.services.workspace_store import workspaces


class FakeIntegration:
    def __init__(self, policies=None):
        self.policies_data = policies or []

    async def repositories(self):
        return [{
            "id": "repo-1",
            "name": "live-repository",
            "project_id": "project-1",
            "project_name": "Live Project",
            "default_branch": "refs/heads/main",
            "is_disabled": False,
            "web_url": "https://dev.azure.com/org/project/_git/repo",
        }]

    async def policies(self, repository_id):
        return self.policies_data


def test_refresh_replaces_current_findings_and_keeps_session_history():
    workspaces.delete("session-a")
    service = AssessmentService(FakeIntegration([]), "session-a")
    asyncio.run(service.sync_repositories())
    asyncio.run(service.assess_repository("repo-1"))

    service.integration = FakeIntegration([{
        "id": "policy-1",
        "repository_id": "repo-1",
        "type": "minimumApproverCount",
        "display_name": "Minimum reviewer count",
        "is_enabled": True,
        "is_blocking": True,
        "settings": {"minimumApproverCount": 1},
    }])
    asyncio.run(service.assess_repository("repo-1"))

    history = service.history()
    current_findings = service.current_findings()
    assert len(history) == 2
    assert all(item["repository_id"] == "repo-1" for item in history)
    assert {item["assessment_id"] for item in current_findings} == {history[0]["id"]}
    assert all(item["status"] in {"FAIL", "NEEDS_REVIEW"} for item in current_findings)


def test_history_is_isolated_between_sessions():
    workspaces.delete("session-a")
    workspaces.delete("session-b")
    service_a = AssessmentService(FakeIntegration([]), "session-a")
    asyncio.run(service_a.assess_all())

    service_b = AssessmentService(FakeIntegration([]), "session-b")
    assert service_a.history()
    assert service_b.history() == []
    assert service_b.current_findings() == []


def test_history_retains_configuration_snapshot_in_memory(tmp_path):
    workspaces.delete("snapshot-session")
    base = {
        "version": "snapshot-a",
        "weights": {"MAIN_BRANCH_EXISTS": 10, "BRANCH_PROTECTION": 10, "MINIMUM_REVIEWERS": 10, "BUILD_VALIDATION": 10, "POLICY_BYPASS": 10},
        "rules": [
            {"id": "MAIN_BRANCH_EXISTS", "name": "Default branch exists", "severity": "CRITICAL", "enabled": True},
            {"id": "BRANCH_PROTECTION", "name": "Default branch protection", "severity": "HIGH", "enabled": True},
            {"id": "MINIMUM_REVIEWERS", "name": "Minimum reviewers", "severity": "HIGH", "enabled": True},
            {"id": "BUILD_VALIDATION", "name": "Build validation", "severity": "HIGH", "enabled": True},
            {"id": "POLICY_BYPASS", "name": "Policy bypass permissions", "severity": "MEDIUM", "enabled": True},
        ],
        "minimumReviewerCount": 1,
        "creatorVoteCountsAllowed": False,
    }
    first_file = tmp_path / "first.json"
    first_file.write_text(json.dumps(base), encoding="utf-8")
    load_governance_config(first_file)
    service = AssessmentService(FakeIntegration([]), "snapshot-session")
    first = asyncio.run(service.assess_all())[0]

    changed = json.loads(json.dumps(base))
    changed["version"] = "snapshot-b"
    changed["weights"] = {rule_id: 20 for rule_id in changed["weights"]}
    second_file = tmp_path / "second.json"
    second_file.write_text(json.dumps(changed), encoding="utf-8")
    load_governance_config(second_file)
    asyncio.run(service.assess_repository("repo-1"))

    history = service.history()
    assert history[1]["id"] == first["id"]
    assert history[1]["rule_config_version"] == "snapshot-a"
    assert history[1]["applied_weights"]["MAIN_BRANCH_EXISTS"] == 10
    reset_governance_config()
