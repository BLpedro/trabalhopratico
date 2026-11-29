"""Testes de integração HTTP entre FastAPI, serviços e SQLite."""

from fastapi.testclient import TestClient

from taskflow.config import Settings
from taskflow.main import create_app


def _make_client(tmp_path) -> TestClient:
    settings = Settings(
        app_name="TaskFlow Integration",
        version="1.0.0",
        environment="test",
        database_path=str(tmp_path / "integration_api.db"),
        host="127.0.0.1",
        port=8000,
    )
    return TestClient(create_app(settings))


def test_full_api_workflow_integration(tmp_path) -> None:
    client = _make_client(tmp_path)

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    member_res = client.post(
        "/api/members",
        json={"name": "Mariana", "email": "mariana@empresa.com", "role": "config_manager"},
    )
    assert member_res.status_code == 201
    member_id = member_res.json()["id"]

    project_res = client.post(
        "/api/projects",
        json={"name": "Projeto CircleCI", "description": "Integração contínua", "owner_id": member_id},
    )
    assert project_res.status_code == 201
    project_id = project_res.json()["id"]

    task_res = client.post(
        "/api/tasks",
        json={
            "project_id": project_id,
            "title": "Validar build automatizado",
            "priority": "high",
            "assignee_id": member_id,
        },
    )
    assert task_res.status_code == 201
    task_id = task_res.json()["id"]

    # Transição inválida direta TODO -> DONE deve retornar 409
    bad_transition = client.patch(f"/api/tasks/{task_id}/status", json={"status": "done"})
    assert bad_transition.status_code == 409

    # Transição válida TODO -> IN_PROGRESS -> DONE
    assert client.patch(f"/api/tasks/{task_id}/status", json={"status": "in_progress"}).status_code == 200
    assert client.patch(f"/api/tasks/{task_id}/status", json={"status": "done"}).status_code == 200

    stats = client.get(f"/api/projects/{project_id}/stats")
    assert stats.status_code == 200
    assert stats.json()["completion_percentage"] == 100.0
    assert stats.json()["weighted_backlog_score"] == 0

    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    assert metrics.json() == {"projects_total": 1, "tasks_total": 1, "tasks_done": 1}
