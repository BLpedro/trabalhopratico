"""Modelos e regras de estado do domínio TaskFlow."""

from dataclasses import dataclass
from enum import Enum


class TaskStatus(str, Enum):
    """Estados válidos do ciclo de vida de uma tarefa."""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    REVIEW = "review"
    DONE = "done"


class TaskPriority(str, Enum):
    """Níveis de prioridade de uma tarefa."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


ALLOWED_TRANSITIONS: dict[TaskStatus, set[TaskStatus]] = {
    TaskStatus.TODO: {TaskStatus.IN_PROGRESS},
    TaskStatus.IN_PROGRESS: {TaskStatus.TODO, TaskStatus.REVIEW, TaskStatus.DONE},
    TaskStatus.REVIEW: {TaskStatus.IN_PROGRESS, TaskStatus.DONE},
    TaskStatus.DONE: {TaskStatus.IN_PROGRESS},
}

PRIORITY_WEIGHTS: dict[TaskPriority, int] = {
    TaskPriority.LOW: 1,
    TaskPriority.MEDIUM: 2,
    TaskPriority.HIGH: 3,
    TaskPriority.CRITICAL: 4,
}


def is_valid_transition(current: TaskStatus, target: TaskStatus) -> bool:
    """Verifica se a transição entre dois estados de tarefa é permitida."""
    if current == target:
        return True
    return target in ALLOWED_TRANSITIONS.get(current, set())


@dataclass
class Member:
    """Representa um membro da equipe."""

    id: int | None
    name: str
    email: str
    role: str
    created_at: str


@dataclass
class Project:
    """Representa um projeto de software gerenciado no sistema."""

    id: int | None
    name: str
    description: str
    owner_id: int | None
    created_at: str


@dataclass
class Task:
    """Representa uma tarefa associada a um projeto."""

    id: int | None
    project_id: int
    title: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    assignee_id: int | None
    created_at: str
    updated_at: str
