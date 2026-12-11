from app.api.auth import router as auth_router, session_for_request
from app.core.config import Settings, get_settings
from app.schemas.models import Health, Policy, Project, Repository
from app.services.repository_service import RepositoryService
from fastapi import APIRouter, Depends, Request

router = APIRouter(prefix="/api/v1")


def get_service(request: Request, settings: Settings = Depends(get_settings)) -> RepositoryService:
    if settings.app_mode.lower() == "mock":
        return RepositoryService(settings)
    user_session = session_for_request(request)
    return RepositoryService(settings, user_session.access_token, user_session.organization)


@router.get("/health", response_model=Health)
async def health(settings: Settings = Depends(get_settings)):
    mode = settings.app_mode.lower()
    if mode not in {"mock", "azure"}:
        mode = "mock"
    return Health(status="healthy", mode=mode)


@router.get("/azure-devops/connection")
async def connection(service: RepositoryService = Depends(get_service)):
    return await service.connection_status()


@router.get("/azure-devops/projects", response_model=list[Project])
async def azure_projects(service: RepositoryService = Depends(get_service)):
    return await service.projects()


@router.get("/azure-devops/repositories", response_model=list[Repository])
async def azure_repositories(service: RepositoryService = Depends(get_service)):
    return await service.repositories()


@router.get("/azure-devops/repositories/{repository_id}", response_model=Repository)
async def azure_repository(repository_id: str, service: RepositoryService = Depends(get_service)):
    items = await service.repositories()
    for item in items:
        if item.id == repository_id:
            return item
    from fastapi import HTTPException
    raise HTTPException(status_code=404, detail="Repository not found")


@router.get("/azure-devops/repositories/{repository_id}/policies", response_model=list[Policy])
async def azure_policies(repository_id: str, service: RepositoryService = Depends(get_service)):
    return await service.policies(repository_id)


@router.get("/projects", response_model=list[Project])
async def projects(service: RepositoryService = Depends(get_service)):
    return await service.projects()


@router.get("/repositories", response_model=list[Repository])
async def repositories(service: RepositoryService = Depends(get_service)):
    return await service.repositories()


@router.get("/repositories/{repository_id}", response_model=Repository)
async def repository(repository_id: str, service: RepositoryService = Depends(get_service)):
    items = await service.repositories()
    for item in items:
        if item.id == repository_id:
            return item
    from fastapi import HTTPException
    raise HTTPException(status_code=404, detail="Repository not found")


@router.get("/repositories/{repository_id}/policies", response_model=list[Policy])
async def policies(repository_id: str, service: RepositoryService = Depends(get_service)):
    return await service.policies(repository_id)


@router.get("/policies", response_model=list[Policy])
async def all_policies(service: RepositoryService = Depends(get_service)):
    return await service.policies()
