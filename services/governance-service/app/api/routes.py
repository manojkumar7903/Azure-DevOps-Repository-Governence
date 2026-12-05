from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.config import Settings, get_settings
from app.database.database import Base, engine, get_db
from app.models.models import Assessment, Finding, Repository
from app.schemas.models import AssessmentRead, Health, RepositoryRead
from app.services.assessment_service import AssessmentService
from app.services.integration_client import IntegrationClient

router = APIRouter(prefix="/api/v1")


def get_integration(settings: Settings = Depends(get_settings)) -> IntegrationClient:
    return IntegrationClient(settings.integration_base_url, settings.integration_timeout_seconds)


def get_assessment_service(db: Session = Depends(get_db), integration: IntegrationClient = Depends(get_integration)) -> AssessmentService:
    return AssessmentService(db, integration)


@router.get("/health", response_model=Health)
async def health(db: Session = Depends(get_db), settings: Settings = Depends(get_settings)):
    try:
        db.execute(__import__("sqlalchemy").text("SELECT 1"))
        database = "sqlite" if settings.database_url.startswith("sqlite") else "configured"
    except Exception:
        database = "in-memory"
    return Health(status="healthy", database=database)


@router.get("/repositories", response_model=list[RepositoryRead])
async def repositories(db: Session = Depends(get_db), service: AssessmentService = Depends(get_assessment_service)):
    try:
        return await service.sync_repositories()
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Integration service unavailable") from exc


@router.get("/repositories/{repository_id}", response_model=RepositoryRead)
async def repository(repository_id: str, db: Session = Depends(get_db)):
    item = db.get(Repository, repository_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Repository not found")
    return item


@router.get("/repositories/{repository_id}/assessment", response_model=AssessmentRead)
async def repository_assessment(repository_id: str, service: AssessmentService = Depends(get_assessment_service), db: Session = Depends(get_db)):
    if db.get(Repository, repository_id) is None:
        raise HTTPException(status_code=404, detail="Repository not found")
    try:
        return await service.assess_repository(repository_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Integration service unavailable") from exc


@router.get("/assessments", response_model=list[AssessmentRead])
async def assessments(limit: int = Query(default=100, ge=1, le=500), db: Session = Depends(get_db)):
    return db.query(Assessment).order_by(Assessment.assessed_at.desc()).limit(limit).all()


@router.post("/assessments/run")
async def run_assessments(service: AssessmentService = Depends(get_assessment_service)):
    try:
        return await service.assess_all()
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Integration service unavailable") from exc


@router.get("/assessments/{assessment_id}", response_model=AssessmentRead)
async def assessment(assessment_id: int, db: Session = Depends(get_db)):
    item = db.get(Assessment, assessment_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return item


@router.post("/assessments", include_in_schema=False)
async def prohibited_post():
    raise HTTPException(status_code=405, detail="V1.0 is read-only")


@router.get("/findings", response_model=list)
async def findings(db: Session = Depends(get_db), severity: str | None = None):
    latest_assessment_ids = (
        db.query(func.max(Assessment.id).label("latest_id"))
        .group_by(Assessment.repository_id)
        .subquery()
    )
    query = db.query(Finding).join(Assessment).filter(Assessment.id.in_(db.query(latest_assessment_ids.c.latest_id)))
    if severity:
        query = query.filter(Finding.severity == severity.lower())
    return [
        {"id": f.id, "assessment_id": f.assessment_id, "repository_id": f.assessment.repository_id,
         "repository_name": f.repository_name or f.assessment.repository.name,
         "rule_id": f.rule_id, "status": f.status, "severity": f.severity, "title": f.title,
         "description": f.description, "recommendation": f.recommendation}
        for f in query.order_by(Finding.id.desc()).all()
    ]


@router.get("/history", response_model=list[AssessmentRead])
async def history(repository_id: str | None = None, db: Session = Depends(get_db), limit: int = Query(default=100, ge=1, le=500)):
    query = db.query(Assessment)
    if repository_id:
        query = query.filter(Assessment.repository_id == repository_id)
    return query.order_by(Assessment.assessed_at.desc()).limit(limit).all()


@router.get("/overview")
async def overview(db: Session = Depends(get_db)):
    repositories = db.query(Repository).all()
    assessments = db.query(Assessment).order_by(Assessment.assessed_at.desc()).all()
    latest = {}
    for item in assessments:
        latest.setdefault(item.repository_id, item)
    scores = [item.score for item in latest.values()]
    latest_assessment_ids = (
        db.query(func.max(Assessment.id).label("latest_id"))
        .group_by(Assessment.repository_id)
        .subquery()
    )
    findings = db.query(Finding).join(Assessment).filter(Assessment.id.in_(db.query(latest_assessment_ids.c.latest_id))).count()
    return {
        "repository_count": len(repositories),
        "assessed_count": len(latest),
        "average_score": round(sum(scores) / len(scores), 1) if scores else 0.0,
        "finding_count": findings,
        "compliance": {status: sum(1 for item in latest.values() if item.status == status) for status in ("compliant", "mostly-compliant", "needs-attention", "non-compliant")},
    }


@router.get("/dashboard/summary")
async def dashboard_summary(db: Session = Depends(get_db)):
    repositories = db.query(Repository).all()
    assessments = db.query(Assessment).order_by(Assessment.assessed_at.desc()).all()
    latest = {}
    for item in assessments:
        latest.setdefault(item.repository_id, item)
    latest_assessment_ids = (
        db.query(func.max(Assessment.id).label("latest_id"))
        .group_by(Assessment.repository_id)
        .subquery()
    )
    critical_findings = db.query(Finding).join(Assessment).filter(
        Assessment.id.in_(db.query(latest_assessment_ids.c.latest_id)),
        Finding.severity == "critical",
    ).count()
    scores = [item.score for item in latest.values()]
    return {
        "total_repositories": len(repositories),
        "compliant_repositories": sum(1 for item in latest.values() if item.status == "PASS"),
        "repositories_requiring_attention": sum(1 for item in latest.values() if item.status != "PASS"),
        "critical_findings": critical_findings,
        "overall_governance_score": round(sum(scores) / len(scores), 1) if scores else 0.0,
    }


@router.get("/settings")
async def settings(settings: Settings = Depends(get_settings)):
    return {
        "app_name": settings.app_name,
        "integration_base_url": settings.integration_base_url,
        "integration_timeout_seconds": settings.integration_timeout_seconds,
        "database_configured": settings.database_url.startswith("sqlite"),
        "mode": "read-only",
    }
