from fastapi import APIRouter, Depends, HTTPException, Query, Request

from app.core.config import Settings, get_settings
from app.schemas.models import AssessmentRead, Health, RepositoryRead
from app.services.assessment_service import AssessmentService
from app.services.integration_client import IntegrationClient
from app.services.workspace_store import workspaces

router = APIRouter(prefix="/api/v1")


def require_same_origin(request: Request, settings: Settings) -> None:
    origin = request.headers.get("origin", "").rstrip("/")
    if not origin or origin != settings.public_app_url.rstrip("/"):
        raise HTTPException(status_code=403, detail="Request origin is not allowed")


def get_integration(request: Request, settings: Settings = Depends(get_settings)) -> IntegrationClient:
    session_id = request.cookies.get("ado_session")
    return IntegrationClient(settings.integration_base_url, settings.integration_timeout_seconds, session_id)


async def require_session(integration: IntegrationClient = Depends(get_integration)) -> dict:
    try:
        session = await integration.session_status()
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Authentication service is unavailable") from exc
    if not session.get("authenticated"):
        raise HTTPException(status_code=401, detail="Sign in to your Azure DevOps organization")
    return session


def get_assessment_service(
    integration: IntegrationClient = Depends(get_integration),
    session: dict = Depends(require_session),
) -> AssessmentService:
    session_id = integration.session_id or "local-mock-session"
    return AssessmentService(integration, session_id)


@router.get("/health", response_model=Health)
async def health():
    return Health(status="healthy", storage="ephemeral")


@router.get("/repositories", response_model=list[RepositoryRead])
async def repositories(service: AssessmentService = Depends(get_assessment_service)):
    try:
        return await service.sync_repositories()
    except Exception as exc:
        if isinstance(exc, HTTPException):
            raise
        raise HTTPException(status_code=502, detail="Unable to retrieve accessible repositories") from exc


@router.get("/repositories/{repository_id}", response_model=RepositoryRead)
async def repository(repository_id: str, service: AssessmentService = Depends(get_assessment_service)):
    try:
        return await service.repository(repository_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Repository not found in your connected organization") from exc


@router.get("/repositories/{repository_id}/assessment", response_model=AssessmentRead)
async def repository_assessment(repository_id: str, service: AssessmentService = Depends(get_assessment_service)):
    try:
        return await service.assess_repository(repository_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Repository not found in your connected organization") from exc
    except Exception as exc:
        if isinstance(exc, HTTPException):
            raise
        raise HTTPException(status_code=502, detail="Unable to assess repository policies") from exc


@router.get("/assessments", response_model=list[AssessmentRead])
async def assessments(limit: int = Query(default=100, ge=1, le=100), service: AssessmentService = Depends(get_assessment_service)):
    return service.history(limit)


@router.post("/assessments/run", response_model=list[AssessmentRead])
async def run_assessments(
    request: Request,
    settings: Settings = Depends(get_settings),
    service: AssessmentService = Depends(get_assessment_service),
):
    require_same_origin(request, settings)
    try:
        return await service.assess_all()
    except Exception as exc:
        if isinstance(exc, HTTPException):
            raise
        raise HTTPException(status_code=502, detail="Unable to assess the connected organization") from exc


@router.get("/assessments/{assessment_id}", response_model=AssessmentRead)
async def assessment(assessment_id: int, service: AssessmentService = Depends(get_assessment_service)):
    item = next((record for record in service.history(100) if record["id"] == assessment_id), None)
    if item is None:
        raise HTTPException(status_code=404, detail="Assessment is no longer available in this session")
    return item


@router.get("/findings", response_model=list)
async def findings(severity: str | None = None, service: AssessmentService = Depends(get_assessment_service)):
    return service.current_findings(severity)


@router.get("/history", response_model=list[AssessmentRead])
async def history(
    repository_id: str | None = None,
    limit: int = Query(default=100, ge=1, le=100),
    service: AssessmentService = Depends(get_assessment_service),
):
    records = service.history(limit)
    if repository_id:
        records = [record for record in records if record["repository_id"] == repository_id]
    return records


@router.get("/overview")
async def overview(service: AssessmentService = Depends(get_assessment_service)):
    return service.overview()


@router.get("/dashboard/summary")
async def dashboard_summary(service: AssessmentService = Depends(get_assessment_service)):
    return service.dashboard_summary()


@router.get("/settings")
async def settings(
    app_settings: Settings = Depends(get_settings),
    session: dict = Depends(require_session),
):
    return {
        "app_name": app_settings.app_name,
        "mode": "read-only",
        "identity_provider": "Microsoft Entra ID" if not session.get("demo_mode") else "Local demo",
        "organization": session.get("organization"),
        "storage": "ephemeral session memory",
        "database_configured": False,
        "integration_timeout_seconds": app_settings.integration_timeout_seconds,
    }


@router.post("/session/clear", status_code=204)
async def clear_session(
    request: Request,
    settings: Settings = Depends(get_settings),
    session: dict = Depends(require_session),
    service: AssessmentService = Depends(get_assessment_service),
):
    require_same_origin(request, settings)
    workspaces.delete(service.session_id)
