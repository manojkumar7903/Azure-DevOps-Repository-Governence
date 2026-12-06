from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.database import Base
from app.models.models import Assessment, Finding, Repository
from app.services.assessment_service import AssessmentService


class FakeIntegration:
    def __init__(self, policies):
        self.policies_data = policies

    async def policies(self, repository_id):
        return self.policies_data


def test_refresh_replaces_current_findings_and_keeps_history():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    db.add(Repository(
        id="repo-1",
        name="live-repository",
        project_id="project-1",
        project_name="Live Project",
        default_branch="refs/heads/main",
    ))
    db.commit()

    service = AssessmentService(db, FakeIntegration([]))

    import asyncio
    asyncio.run(service.assess_repository("repo-1"))

    service.integration = FakeIntegration([
        {
            "id": "policy-1",
            "repository_id": "repo-1",
            "type": "minimumApproverCount",
            "display_name": "Minimum reviewer count",
            "is_enabled": True,
            "is_blocking": True,
            "settings": {"minimumApproverCount": 2},
        }
    ])
    asyncio.run(service.assess_repository("repo-1"))

    assessments = db.query(Assessment).filter(Assessment.repository_id == "repo-1").all()
    current_findings = db.query(Finding).join(Assessment).filter(
        Assessment.id == max(item.id for item in assessments)
    ).all()

    assert len(assessments) == 2
    assert db.query(Finding).count() >= 2
    assert all(finding.assessment_id <= max(item.id for item in assessments) for finding in db.query(Finding).all())
    assert len(current_findings) >= 1


def test_historical_assessment_keeps_config_snapshot(tmp_path):
    import asyncio
    import json

    from app.governance.config import load_governance_config, reset_governance_config

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    db.add(Repository(id="repo-1", name="repo", project_id="p", project_name="Project", default_branch="main"))
    db.commit()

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
    first_path = tmp_path / "first.json"
    first_path.write_text(json.dumps(base), encoding="utf-8")
    load_governance_config(first_path)

    service = AssessmentService(db, FakeIntegration([]))
    asyncio.run(service.assess_repository("repo-1"))
    first = db.query(Assessment).filter(Assessment.repository_id == "repo-1").one()

    changed = json.loads(json.dumps(base))
    changed["version"] = "snapshot-b"
    changed["weights"] = {rule_id: 20 for rule_id in changed["weights"]}
    second_path = tmp_path / "second.json"
    second_path.write_text(json.dumps(changed), encoding="utf-8")
    load_governance_config(second_path)
    asyncio.run(service.assess_repository("repo-1"))

    db.refresh(first)
    assert first.rule_config_version == "snapshot-a"
    assert json.loads(first.applied_weights)["MAIN_BRANCH_EXISTS"] == 10
    assert db.query(Assessment).filter(Assessment.repository_id == "repo-1").count() == 2
    reset_governance_config()
