from datetime import datetime, timezone
import json

import httpx
from sqlalchemy.orm import Session

from app.governance.config import get_governance_config
from app.governance.rules import RULES
from app.governance.scoring import score_assessment
from app.models.models import Assessment, Finding, Repository
from app.services.integration_client import IntegrationClient


class AssessmentService:
    def __init__(self, db: Session, integration: IntegrationClient):
        self.db = db
        self.integration = integration

    async def sync_repositories(self) -> list[Repository]:
        remote = await self.integration.repositories()
        remote_ids = {item["id"] for item in remote}
        existing_ids = {repo.id for repo in self.db.query(Repository).all()}
        for stale_id in existing_ids - remote_ids:
            stale = self.db.get(Repository, stale_id)
            if stale is not None:
                self.db.delete(stale)

        for item in remote:
            repo = self.db.get(Repository, item["id"])
            if repo is None:
                repo = Repository(id=item["id"])
                self.db.add(repo)
            for field in ("name", "project_id", "project_name", "default_branch", "is_disabled", "web_url"):
                setattr(repo, field, item.get(field))
            repo.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
        self.db.commit()
        return self.db.query(Repository).order_by(Repository.name).all()

    async def assess_repository(self, repository_id: str) -> Assessment:
        repository = self.db.get(Repository, repository_id)
        if repository is None:
            raise LookupError("Repository not found")
        repo_dict = {
            "id": repository.id, "name": repository.name, "project_id": repository.project_id,
            "project_name": repository.project_name, "default_branch": repository.default_branch,
            "is_disabled": repository.is_disabled, "web_url": repository.web_url,
        }
        policies = await self.integration.policies(repository_id)
        normalized = [{
            "id": p.get("id"), "repository_id": p.get("repository_id", repository_id),
            "type": p.get("type"), "display_name": p.get("display_name"),
            "is_enabled": p.get("is_enabled"), "is_blocking": p.get("is_blocking"),
            "settings": p.get("settings", {}),
        } for p in policies]
        config = get_governance_config()
        enabled_ids = {rule.id for rule in config.rules if rule.enabled}
        evaluated_findings = [
            finding
            for rule in RULES
            if rule.rule_id in enabled_ids
            and (finding := rule.evaluate(repo_dict, normalized)) is not None
        ]
        result = score_assessment(evaluated_findings, dict(config.weights))
        applied_weights = {
            rule_id: float(weight)
            for rule_id, weight in config.weights.items()
            if rule_id in enabled_ids
        }
        assessment = Assessment(
            repository_id=repository_id,
            score=result["total_score"],
            grade=result["grade"],
            status=result["overall_status"],
            assessed_at=datetime.now(timezone.utc).replace(tzinfo=None),
            policy_count=len(normalized),
            evaluated_rules=result["evaluated_rules"],
            passed_rules=result["passed_rules"],
            failed_rules=result["failed_rules"],
            rules_requiring_review=result["rules_requiring_review"],
            provisional=result["provisional"],
            rule_config_version=config.version,
            applied_weights=json.dumps(applied_weights, sort_keys=True),
            rule_contributions=json.dumps(result["rule_contributions"], sort_keys=True),
            total_applicable_weight=result["total_applicable_weight"],
            earned_weight=result["earned_weight"],
            methodology=result["methodology"],
            explanation=result["explanation"],
        )
        self.db.add(assessment)
        self.db.flush()

        for finding in evaluated_findings:
            if finding["status"] not in {"FAIL", "NEEDS_REVIEW"}:
                continue
            contribution = result["rule_contributions"][finding["rule_id"]]
            self.db.add(Finding(
                assessment_id=assessment.id,
                weight=contribution["weight"],
                contribution=contribution["contribution"],
                **finding,
            ))
        self.db.commit()
        self.db.refresh(assessment)
        return assessment

    async def assess_all(self) -> list[Assessment]:
        await self.sync_repositories()
        repositories = self.db.query(Repository).order_by(Repository.name).all()
        return [await self.assess_repository(repository.id) for repository in repositories]
