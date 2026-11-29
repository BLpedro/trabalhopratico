"""Testes de unidade para a camada de serviços com repositórios isolados em memória."""

import pytest

from taskflow.database import DatabaseManager
from taskflow.exceptions import ConflictError, InvalidTransitionError, NotFoundError, ValidationError
from taskflow.models import TaskPriority, TaskStatus
from taskflow.repositories.member_repo import MemberRepository
from taskflow.repositories.project_repo import ProjectRepository
from taskflow.repositories.task_repo import TaskRepository
from taskflow.services.member_service import MemberService
from taskflow.services.project_service import ProjectService
from taskflow.services.task_service import TaskService


@pytest.fixture()
def services(tmp_path):
    db = DatabaseManager(str(tmp_path / "unit.db"))
    db.initialize()
    member_repo = MemberRepository(db)
    project_repo = ProjectRepository(db)
    task_repo = TaskRepository(db)
    return (
        MemberService(member_repo),
        ProjectService(project_repo, task_repo, member_repo),
        TaskService(task_repo, project_repo, member_repo),
    )


def test_member_registration_validation_and_conflict(services) -> None:
    member_service, _, _ = services

    with pytest.raises(ValidationError):
        member_service.register_member("A", "ana@example.com")

    with pytest.raises(ValidationError):
        member_service.register_member("Ana Silva", "email-invalido")

    created = member_service.register_member("Ana Silva", "ANA@Example.com", "QA")
    assert created.email == "ana@example.com"
    assert created.role == "qa"

    with pytest.raises(ConflictError):
        member_service.register_member("Ana Clone", "ana@example.com")


def test_project_stats_calculation(services) -> None:
    member_service, project_service, task_service = services
    owner = member_service.register_member("Pedro", "pedro@example.com")
    project = project_service.create_project("Pipeline CI", "Projeto piloto", owner.id)

    t1 = task_service.create_task(project.id, "Configurar CircleCI", priority=TaskPriority.CRITICAL)
    t2 = task_service.create_task(project.id, "Criar Dockerfile", priority=TaskPriority.HIGH)

    task_service.transition_status(t1.id, TaskStatus.IN_PROGRESS)
    task_service.transition_status(t1.id, TaskStatus.DONE)

    stats = project_service.compute_stats(project.id)
    assert stats.total_tasks == 2
    assert stats.done_tasks == 1
    assert stats.todo_tasks == 1
    assert stats.completion_percentage == 50.0
    assert stats.weighted_backlog_score == 3  # Apenas t2 (HIGH=3) continua em aberto

    assert t2.status == TaskStatus.TODO


def test_task_invalid_transition_and_missing_entities(services) -> None:
    _, project_service, task_service = services

    with pytest.raises(NotFoundError):
        task_service.create_task(999, "Órfã")

    project = project_service.create_project("App", "Desc")
    task = task_service.create_task(project.id, "Escrever testes")

    with pytest.raises(InvalidTransitionError):
        task_service.transition_status(task.id, TaskStatus.DONE)
