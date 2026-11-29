"""Regras de negócio e indicadores para gerenciamento de projetos."""

from taskflow.exceptions import NotFoundError, ValidationError
from taskflow.models import PRIORITY_WEIGHTS, Project, TaskStatus
from taskflow.repositories.member_repo import MemberRepository
from taskflow.repositories.project_repo import ProjectRepository
from taskflow.repositories.task_repo import TaskRepository
from taskflow.schemas import ProjectStatsResponse


class ProjectService:
    """Camada de serviço para criação, consulta e métricas de projetos."""

    def __init__(
        self,
        project_repo: ProjectRepository,
        task_repo: TaskRepository,
        member_repo: MemberRepository,
    ) -> None:
        self.project_repo = project_repo
        self.task_repo = task_repo
        self.member_repo = member_repo

    def create_project(
        self,
        name: str,
        description: str = "",
        owner_id: int | None = None,
    ) -> Project:
        """Cria um projeto após validar nome e existência do responsável."""
        normalized_name = name.strip()
        if len(normalized_name) < 2:
            raise ValidationError("Nome do projeto deve ter pelo menos 2 caracteres.")

        if owner_id is not None and self.member_repo.get_by_id(owner_id) is None:
            raise NotFoundError(f"Responsável (membro {owner_id}) não encontrado.")

        return self.project_repo.create(
            name=normalized_name,
            description=description.strip(),
            owner_id=owner_id,
        )

    def get_project(self, project_id: int) -> Project:
        """Obtém um projeto pelo ID ou lança NotFoundError."""
        project = self.project_repo.get_by_id(project_id)
        if project is None:
            raise NotFoundError(f"Projeto {project_id} não encontrado.")
        return project

    def list_projects(self) -> list[Project]:
        """Retorna todos os projetos cadastrados."""
        return self.project_repo.list_all()

    def delete_project(self, project_id: int) -> None:
        """Remove um projeto existente."""
        if not self.project_repo.delete(project_id):
            raise NotFoundError(f"Projeto {project_id} não encontrado.")

    def compute_stats(self, project_id: int) -> ProjectStatsResponse:
        """Calcula estatísticas de progresso e peso do backlog de um projeto."""
        self.get_project(project_id)
        tasks = self.task_repo.list_filtered(project_id=project_id)

        counts = {status: 0 for status in TaskStatus}
        weighted_backlog = 0
        for task in tasks:
            counts[task.status] += 1
            if task.status != TaskStatus.DONE:
                weighted_backlog += PRIORITY_WEIGHTS[task.priority]

        total = len(tasks)
        done = counts[TaskStatus.DONE]
        completion = round((done / total) * 100.0, 2) if total > 0 else 0.0

        return ProjectStatsResponse(
            project_id=project_id,
            total_tasks=total,
            todo_tasks=counts[TaskStatus.TODO],
            in_progress_tasks=counts[TaskStatus.IN_PROGRESS],
            review_tasks=counts[TaskStatus.REVIEW],
            done_tasks=done,
            completion_percentage=completion,
            weighted_backlog_score=weighted_backlog,
        )
