"""Fábrica da aplicação FastAPI e ponto de entrada do TaskFlow."""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse

from taskflow.api.routes_health import router as health_router
from taskflow.api.routes_members import router as members_router
from taskflow.api.routes_projects import router as projects_router
from taskflow.api.routes_tasks import router as tasks_router
from taskflow.config import Settings
from taskflow.database import DatabaseManager
from taskflow.exceptions import TaskFlowError
from taskflow.repositories.member_repo import MemberRepository
from taskflow.repositories.project_repo import ProjectRepository
from taskflow.repositories.task_repo import TaskRepository
from taskflow.services.member_service import MemberService
from taskflow.services.project_service import ProjectService
from taskflow.services.task_service import TaskService

STATIC_INDEX_PATH = Path(__file__).parent / "static" / "index.html"


def create_app(settings: Settings | None = None) -> FastAPI:
    """Cria e configura a instância principal da aplicação FastAPI."""
    cfg = settings or Settings.from_env()
    db_manager = DatabaseManager(cfg.database_path)
    db_manager.initialize()

    member_repo = MemberRepository(db_manager)
    project_repo = ProjectRepository(db_manager)
    task_repo = TaskRepository(db_manager)

    app = FastAPI(
        title=cfg.app_name,
        version=cfg.version,
        description="API e painel de gerenciamento de projetos e tarefas (CI/CD com CircleCI).",
    )
    app.state.settings = cfg
    app.state.db_manager = db_manager
    app.state.member_service = MemberService(member_repo)
    app.state.project_service = ProjectService(project_repo, task_repo, member_repo)
    app.state.task_service = TaskService(task_repo, project_repo, member_repo)

    @app.exception_handler(TaskFlowError)
    async def domain_error_handler(_: Request, exc: TaskFlowError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    async def dashboard() -> HTMLResponse:
        html = STATIC_INDEX_PATH.read_text(encoding="utf-8")
        return HTMLResponse(content=html)

    app.include_router(health_router)
    app.include_router(members_router)
    app.include_router(projects_router)
    app.include_router(tasks_router)
    return app


app = create_app()
