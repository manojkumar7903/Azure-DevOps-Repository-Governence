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
    assert all(finding.assessment_id == max(item.id for item in assessments) for finding in db.query(Finding).all())
    assert len(current_findings) == 2
    assert {finding.status for finding in current_findings} <= {"FAIL", "NEEDS_REVIEW"}
