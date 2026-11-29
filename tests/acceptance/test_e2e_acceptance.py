"""Testes de aceitação automatizados (funcionais e não funcionais) contra servidor real."""

import socket
import threading
import time

import httpx
import pytest
import uvicorn

from taskflow.config import Settings
from taskflow.main import create_app


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture()
def live_server(tmp_path):
    port = _find_free_port()
    settings = Settings(
        app_name="TaskFlow Acceptance",
        version="1.0.0",
        environment="acceptance",
        database_path=str(tmp_path / "acceptance.db"),
        host="127.0.0.1",
        port=port,
    )
    app = create_app(settings)
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)

    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    base_url = f"http://127.0.0.1:{port}"
    deadline = time.monotonic() + 10.0
    while time.monotonic() < deadline:
        try:
            resp = httpx.get(f"{base_url}/health", timeout=0.5)
            if resp.status_code == 200:
                break
        except httpx.HTTPError:
            time.sleep(0.1)
    else:
        server.should_exit = True
        raise RuntimeError("Servidor de aceitação não iniciou dentro do tempo esperado.")

    yield base_url

    server.should_exit = True
    thread.join(timeout=5)


def test_acceptance_user_journey_and_performance_sla(live_server: str) -> None:
    """
    Cenário de aceitação funcional e não funcional:
    1. O usuário acessa a página web inicial e verifica disponibilidade (< 500 ms).
    2. Cadastra membro, cria projeto, cria duas tarefas e conclui o fluxo de trabalho.
    3. Verifica erro amigável para recurso inexistente (404) e métricas finais.
    """
    with httpx.Client(base_url=live_server, timeout=5.0) as client:
        # Requisito não funcional: disponibilidade e latência < 500 ms
        start = time.perf_counter()
        home = client.get("/")
        elapsed_ms = (time.perf_counter() - start) * 1000
        assert home.status_code == 200
        assert "TaskFlow" in home.text
        assert elapsed_ms < 500.0

        # Requisito funcional: fluxo completo de gestão de tarefas
        member = client.post(
            "/api/members",
            json={"name": "Equipe DevOps", "email": "devops@taskflow.local", "role": "developer"},
        )
        assert member.status_code == 201
        member_id = member.json()["id"]

        project = client.post(
            "/api/projects",
            json={
                "name": "Entrega Contínua",
                "description": "Validação de aceitação do trabalho prático",
                "owner_id": member_id,
            },
        )
        assert project.status_code == 201
        project_id = project.json()["id"]

        task_a = client.post(
            "/api/tasks",
            json={"project_id": project_id, "title": "Build", "priority": "high", "assignee_id": member_id},
        )
        task_b = client.post(
            "/api/tasks",
            json={"project_id": project_id, "title": "Deploy", "priority": "critical", "assignee_id": member_id},
        )
        assert task_a.status_code == 201
        assert task_b.status_code == 201

        for tid in (task_a.json()["id"], task_b.json()["id"]):
            assert client.patch(f"/api/tasks/{tid}/status", json={"status": "in_progress"}).status_code == 200
            assert client.patch(f"/api/tasks/{tid}/status", json={"status": "review"}).status_code == 200
            assert client.patch(f"/api/tasks/{tid}/status", json={"status": "done"}).status_code == 200

        stats = client.get(f"/api/projects/{project_id}/stats")
        assert stats.status_code == 200
        assert stats.json()["completion_percentage"] == 100.0
        assert stats.json()["done_tasks"] == 2

        missing = client.get("/api/projects/99999")
        assert missing.status_code == 404
