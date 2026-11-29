"""Endpoints REST para gerenciamento de projetos."""

from dataclasses import asdict

from fastapi import APIRouter, Depends, Response, status

from taskflow.api.dependencies import get_project_service
from taskflow.schemas import ProjectCreate, ProjectResponse, ProjectStatsResponse
from taskflow.services.project_service import ProjectService

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    service: ProjectService = Depends(get_project_service),
) -> ProjectResponse:
    """Cria um novo projeto."""
    project = service.create_project(
        name=payload.name,
        description=payload.description,
        owner_id=payload.owner_id,
    )
    return ProjectResponse(**asdict(project))


@router.get("", response_model=list[ProjectResponse])
def list_projects(service: ProjectService = Depends(get_project_service)) -> list[ProjectResponse]:
    """Lista todos os projetos cadastrados."""
    return [ProjectResponse(**asdict(project)) for project in service.list_projects()]


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: int,
    service: ProjectService = Depends(get_project_service),
) -> ProjectResponse:
    """Retorna um projeto pelo seu identificador."""
    project = service.get_project(project_id)
    return ProjectResponse(**asdict(project))


@router.get("/{project_id}/stats", response_model=ProjectStatsResponse)
def get_project_stats(
    project_id: int,
    service: ProjectService = Depends(get_project_service),
) -> ProjectStatsResponse:
    """Retorna métricas de progresso e pontuação de backlog do projeto."""
    return service.compute_stats(project_id)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    service: ProjectService = Depends(get_project_service),
) -> Response:
    """Remove um projeto existente e suas tarefas associadas."""
    service.delete_project(project_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
