"""Endpoints de observabilidade e verificação de saúde."""

from fastapi import APIRouter, Depends

from taskflow.api.dependencies import get_project_service, get_settings, get_task_service
from taskflow.config import Settings
from taskflow.models import TaskStatus
from taskflow.schemas import HealthResponse
from taskflow.services.project_service import ProjectService
from taskflow.services.task_service import TaskService

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """Retorna o status operacional da aplicação para probes de CI/CD e container."""
    return HealthResponse(
        status="ok",
        app=settings.app_name,
        version=settings.version,
        environment=settings.environment,
    )


@router.get("/metrics")
def application_metrics(
    project_service: ProjectService = Depends(get_project_service),
    task_service: TaskService = Depends(get_task_service),
) -> dict[str, int]:
    """Retorna métricas resumidas de utilização do sistema."""
    projects = project_service.list_projects()
    tasks = task_service.list_tasks()
    done_tasks = [t for t in tasks if t.status == TaskStatus.DONE]
    return {
        "projects_total": len(projects),
        "tasks_total": len(tasks),
        "tasks_done": len(done_tasks),
    }
