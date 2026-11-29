"""Testes de integração para persistência SQLite e integridade referencial."""

from taskflow.database import DatabaseManager
from taskflow.models import TaskPriority, TaskStatus
from taskflow.repositories.member_repo import MemberRepository
from taskflow.repositories.project_repo import ProjectRepository
from taskflow.repositories.task_repo import TaskRepository


def test_repositories_crud_and_cascade_delete(tmp_path) -> None:
    db = DatabaseManager(str(tmp_path / "integration_repo.db"))
    db.initialize()

    members = MemberRepository(db)
    projects = ProjectRepository(db)
    tasks = TaskRepository(db)

    dev = members.create("Lucas", "lucas@equipe.dev", "developer")
    proj = projects.create("TaskFlow", "Sistema de gestão", dev.id)
    t1 = tasks.create(proj.id, "Setup inicial", "Criar base", TaskPriority.HIGH, dev.id)
    t2 = tasks.create(proj.id, "Implementar API", "Endpoints REST", TaskPriority.MEDIUM, None)

    assert len(projects.list_all()) == 1
    assert len(tasks.list_filtered(project_id=proj.id)) == 2

    updated = tasks.update_status(t1.id, TaskStatus.IN_PROGRESS)
    assert updated is not None
    assert updated.status == TaskStatus.IN_PROGRESS
    assert len(tasks.list_filtered(project_id=proj.id, status=TaskStatus.TODO)) == 1

    # Ao remover o projeto, a foreign key ON DELETE CASCADE remove suas tarefas
    assert projects.delete(proj.id) is True
    assert tasks.get_by_id(t1.id) is None
    assert tasks.get_by_id(t2.id) is None
