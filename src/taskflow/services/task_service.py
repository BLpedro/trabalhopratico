"""Regras de negócio e máquina de estados para tarefas."""

from taskflow.exceptions import InvalidTransitionError, NotFoundError, ValidationError
from taskflow.models import Task, TaskPriority, TaskStatus, is_valid_transition
from taskflow.repositories.member_repo import MemberRepository
from taskflow.repositories.project_repo import ProjectRepository
from taskflow.repositories.task_repo import TaskRepository


class TaskService:
    """Camada de serviço para ciclo de vida das tarefas."""

    def __init__(
        self,
        task_repo: TaskRepository,
        project_repo: ProjectRepository,
        member_repo: MemberRepository,
    ) -> None:
        self.task_repo = task_repo
        self.project_repo = project_repo
        self.member_repo = member_repo

    def _ensure_project_exists(self, project_id: int) -> None:
        if self.project_repo.get_by_id(project_id) is None:
            raise NotFoundError(f"Projeto {project_id} não encontrado.")

    def _ensure_assignee_exists(self, assignee_id: int | None) -> None:
        if assignee_id is not None and self.member_repo.get_by_id(assignee_id) is None:
            raise NotFoundError(f"Membro {assignee_id} não encontrado.")

    def create_task(
        self,
        project_id: int,
        title: str,
        description: str = "",
        priority: TaskPriority = TaskPriority.MEDIUM,
        assignee_id: int | None = None,
    ) -> Task:
        """Cria uma nova tarefa validando projeto, título e responsável."""
        normalized_title = title.strip()
        if len(normalized_title) < 2:
            raise ValidationError("Título da tarefa deve ter pelo menos 2 caracteres.")

        self._ensure_project_exists(project_id)
        self._ensure_assignee_exists(assignee_id)

        return self.task_repo.create(
            project_id=project_id,
            title=normalized_title,
            description=description.strip(),
            priority=priority,
            assignee_id=assignee_id,
        )

    def get_task(self, task_id: int) -> Task:
        """Obtém uma tarefa pelo ID ou lança NotFoundError."""
        task = self.task_repo.get_by_id(task_id)
        if task is None:
            raise NotFoundError(f"Tarefa {task_id} não encontrada.")
        return task

    def list_tasks(
        self,
        project_id: int | None = None,
        status: TaskStatus | None = None,
    ) -> list[Task]:
        """Lista tarefas com filtros opcionais de projeto e status."""
        if project_id is not None:
            self._ensure_project_exists(project_id)
        return self.task_repo.list_filtered(project_id=project_id, status=status)

    def update_task(
        self,
        task_id: int,
        title: str | None = None,
        description: str | None = None,
        priority: TaskPriority | None = None,
        assignee_id: int | None = None,
        update_assignee: bool = False,
    ) -> Task:
        """Atualiza campos editáveis de uma tarefa existente."""
        current = self.get_task(task_id)

        next_title = current.title if title is None else title.strip()
        if len(next_title) < 2:
            raise ValidationError("Título da tarefa deve ter pelo menos 2 caracteres.")

        next_description = current.description if description is None else description.strip()
        next_priority = current.priority if priority is None else priority
        next_assignee = assignee_id if update_assignee else current.assignee_id
        self._ensure_assignee_exists(next_assignee)

        updated = self.task_repo.update_fields(
            task_id=task_id,
            title=next_title,
            description=next_description,
            priority=next_priority,
            assignee_id=next_assignee,
        )
        if updated is None:
            raise NotFoundError(f"Tarefa {task_id} não encontrada.")
        return updated

    def transition_status(self, task_id: int, target_status: TaskStatus) -> Task:
        """Move uma tarefa para um novo estado respeitando a máquina de estados."""
        current = self.get_task(task_id)
        if not is_valid_transition(current.status, target_status):
            raise InvalidTransitionError(
                f"Transição inválida de '{current.status.value}' para '{target_status.value}'."
            )

        updated = self.task_repo.update_status(task_id, target_status)
        if updated is None:
            raise NotFoundError(f"Tarefa {task_id} não encontrada.")
        return updated

    def delete_task(self, task_id: int) -> None:
        """Remove uma tarefa existente."""
        if not self.task_repo.delete(task_id):
            raise NotFoundError(f"Tarefa {task_id} não encontrada.")
