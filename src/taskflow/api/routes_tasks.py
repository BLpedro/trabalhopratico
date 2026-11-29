"""Endpoints REST para gerenciamento de tarefas."""

from dataclasses import asdict

from fastapi import APIRouter, Depends, Response, status

from taskflow.api.dependencies import get_task_service
from taskflow.models import TaskStatus
from taskflow.schemas import TaskCreate, TaskResponse, TaskStatusChange, TaskUpdate
from taskflow.services.task_service import TaskService

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    """Cria uma nova tarefa associada a um projeto."""
    task = service.create_task(
        project_id=payload.project_id,
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        assignee_id=payload.assignee_id,
    )
    return TaskResponse(**asdict(task))


@router.get("", response_model=list[TaskResponse])
def list_tasks(
    project_id: int | None = None,
    task_status: TaskStatus | None = None,
    service: TaskService = Depends(get_task_service),
) -> list[TaskResponse]:
    """Lista tarefas com filtros opcionais de projeto e status."""
    tasks = service.list_tasks(project_id=project_id, status=task_status)
    return [TaskResponse(**asdict(task)) for task in tasks]


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    """Obtém uma tarefa pelo identificador."""
    task = service.get_task(task_id)
    return TaskResponse(**asdict(task))


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    """Atualiza atributos editáveis de uma tarefa."""
    fields_set = payload.model_fields_set
    task = service.update_task(
        task_id=task_id,
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        assignee_id=payload.assignee_id,
        update_assignee="assignee_id" in fields_set,
    )
    return TaskResponse(**asdict(task))


@router.patch("/{task_id}/status", response_model=TaskResponse)
def change_task_status(
    task_id: int,
    payload: TaskStatusChange,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    """Altera o status de uma tarefa validando a máquina de estados."""
    task = service.transition_status(task_id=task_id, target_status=payload.status)
    return TaskResponse(**asdict(task))


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    service: TaskService = Depends(get_task_service),
) -> Response:
    """Exclui uma tarefa existente."""
    service.delete_task(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
