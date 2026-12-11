from datetime import datetime, timezone

from app.governance.config import get_governance_config
from app.governance.rules import RULES
from app.governance.scoring import score_assessment
from app.services.integration_client import IntegrationClient
from app.services.workspace_store import Workspace, workspaces
from fastapi import HTTPException
from time import monotonic


class AssessmentService:
    def __init__(self, integration: IntegrationClient, session_id: str):
        self.integration = integration
        self.session_id = session_id
        self.workspace = workspaces.get(session_id)

    async def sync_repositories(self) -> list[dict]:
        remote = await self.integration.repositories()
        self.workspace.repositories = {item["id"]: item for item in remote}
        current_ids = set(self.workspace.repositories)
        self.workspace.latest_assessments = {
            key: value for key, value in self.workspace.latest_assessments.items() if key in current_ids
        }
        self.workspace.findings = {key: value for key, value in self.workspace.findings.items() if key in current_ids}
        return sorted(remote, key=lambda item: item["name"].casefold())

    async def repository(self, repository_id: str) -> dict:
        repository = self.workspace.repositories.get(repository_id)
        if repository is None:
            await self.sync_repositories()
            repository = self.workspace.repositories.get(repository_id)
        if repository is None:
            raise LookupError("Repository not found")
        return repository

    async def assess_repository(self, repository_id: str) -> dict:
        self._consume_assessment_limit("repository")
        return await self._assess_repository(repository_id)

    async def _assess_repository(self, repository_id: str) -> dict:
        repository = await self.repository(repository_id)
        policies = await self.integration.policies(repository_id)
        normalized = [{
            "id": policy.get("id"),
            "repository_id": policy.get("repository_id", repository_id),
            "type": policy.get("type"),
            "display_name": policy.get("display_name"),
            "is_enabled": policy.get("is_enabled"),
            "is_blocking": policy.get("is_blocking"),
            "settings": policy.get("settings", {}),
        } for policy in policies]

        config = get_governance_config()
        enabled_ids = {rule.id for rule in config.rules if rule.enabled}
        evaluated = [
            result
            for rule in RULES
            if rule.rule_id in enabled_ids
            and (result := rule.evaluate(repository, normalized)) is not None
        ]
        score = score_assessment(evaluated, dict(config.weights))
        assessment_id = self.workspace.next_assessment_id
        self.workspace.next_assessment_id += 1
        timestamp = datetime.now(timezone.utc).replace(tzinfo=None).isoformat()
        findings = []
        for rule_result in evaluated:
            if rule_result["status"] not in {"FAIL", "NEEDS_REVIEW"}:
                continue
            contribution = score["rule_contributions"][rule_result["rule_id"]]
            findings.append({
                "id": self.workspace.next_finding_id,
                "assessment_id": assessment_id,
                "repository_id": repository_id,
                **rule_result,
                "weight": contribution["weight"],
                "contribution": contribution["contribution"],
            })
            self.workspace.next_finding_id += 1

        assessment = {
            "id": assessment_id,
            "repository_id": repository_id,
            "score": score["total_score"],
            "grade": score["grade"],
            "status": score["overall_status"],
            "assessed_at": timestamp,
            "policy_count": len(normalized),
            "evaluated_rules": score["evaluated_rules"],
            "passed_rules": score["passed_rules"],
            "failed_rules": score["failed_rules"],
            "rules_requiring_review": score["rules_requiring_review"],
            "provisional": score["provisional"],
            "rule_config_version": config.version,
            "applied_weights": {key: value for key, value in config.weights.items() if key in enabled_ids},
            "rule_contributions": score["rule_contributions"],
            "total_applicable_weight": score["total_applicable_weight"],
            "earned_weight": score["earned_weight"],
            "methodology": score["methodology"],
            "explanation": score["explanation"],
            "findings": findings,
        }
        self.workspace.assessments.insert(0, assessment)
        del self.workspace.assessments[100:]
        self.workspace.latest_assessments[repository_id] = assessment
        self.workspace.findings[repository_id] = findings
        return assessment

    async def assess_all(self) -> list[dict]:
        self._consume_assessment_limit("organization")
        repositories = await self.sync_repositories()
        results = []
        for repository in repositories:
            results.append(await self._assess_repository(repository["id"]))
        return results

    def _consume_assessment_limit(self, scope: str) -> None:
        now = monotonic()
        if scope == "organization":
            attempts = self.workspace.organization_assessments
            maximum = 5
        else:
            attempts = self.workspace.repository_assessments
            maximum = 30
        attempts[:] = [timestamp for timestamp in attempts if timestamp > now - 60]
        if len(attempts) >= maximum:
            raise HTTPException(status_code=429, detail="Assessment rate limit reached. Wait before retrying.")
        attempts.append(now)

    def history(self, limit: int = 100) -> list[dict]:
        return self.workspace.assessments[:limit]

    def current_findings(self, severity: str | None = None) -> list[dict]:
        result = [finding for findings in self.workspace.findings.values() for finding in findings]
        if severity:
            result = [finding for finding in result if finding["severity"].lower() == severity.lower()]
        return sorted(result, key=lambda finding: finding["id"], reverse=True)

    def overview(self) -> dict:
        repositories = list(self.workspace.repositories.values())
        latest = list(self.workspace.latest_assessments.values())
        scores = [item["score"] for item in latest]
        return {
            "repository_count": len(repositories),
            "assessed_count": len(latest),
            "average_score": round(sum(scores) / len(scores), 1) if scores else 0.0,
            "finding_count": len(self.current_findings()),
            "compliance": {status: sum(1 for item in latest if item["status"] == status) for status in ("PASS", "FAIL", "NEEDS_REVIEW")},
        }

    def dashboard_summary(self) -> dict:
        findings = self.current_findings()
        overview = self.overview()
        return {
            "total_repositories": overview["repository_count"],
            "compliant_repositories": sum(1 for item in self.workspace.latest_assessments.values() if item["status"] == "PASS"),
            "repositories_requiring_attention": sum(1 for item in self.workspace.latest_assessments.values() if item["status"] != "PASS"),
            "critical_findings": sum(1 for item in findings if item["severity"].lower() == "critical"),
            "overall_governance_score": overview["average_score"],
        }
