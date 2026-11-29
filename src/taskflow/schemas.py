"""Schemas Pydantic para entrada e saída da API."""

from pydantic import BaseModel, Field

from taskflow.models import TaskPriority, TaskStatus


class MemberCreate(BaseModel):
    """Payload de criação de membro."""

    name: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=150)
    role: str = Field(default="developer", min_length=2, max_length=60)


class MemberResponse(BaseModel):
    """Representação pública de membro."""

    id: int
    name: str
    email: str
    role: str
    created_at: str


class ProjectCreate(BaseModel):
    """Payload de criação de projeto."""

    name: str = Field(..., min_length=2, max_length=120)
    description: str = Field(default="", max_length=500)
    owner_id: int | None = None


class ProjectResponse(BaseModel):
    """Representação pública de projeto."""

    id: int
    name: str
    description: str
    owner_id: int | None
    created_at: str


class ProjectStatsResponse(BaseModel):
    """Resumo quantitativo de andamento de um projeto."""

    project_id: int
    total_tasks: int
    todo_tasks: int
    in_progress_tasks: int
    review_tasks: int
    done_tasks: int
    completion_percentage: float
    weighted_backlog_score: int


class TaskCreate(BaseModel):
    """Payload de criação de tarefa."""

    project_id: int
    title: str = Field(..., min_length=2, max_length=150)
    description: str = Field(default="", max_length=1000)
    priority: TaskPriority = TaskPriority.MEDIUM
    assignee_id: int | None = None


class TaskUpdate(BaseModel):
    """Payload para atualização parcial de tarefa."""

    title: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=1000)
    priority: TaskPriority | None = None
    assignee_id: int | None = None


class TaskStatusChange(BaseModel):
    """Payload para alteração de status de tarefa."""

    status: TaskStatus


class TaskResponse(BaseModel):
    """Representação pública de tarefa."""

    id: int
    project_id: int
    title: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    assignee_id: int | None
    created_at: str
    updated_at: str


class HealthResponse(BaseModel):
    """Resposta do endpoint de verificação de saúde."""

    status: str
    app: str
    version: str
    environment: str
