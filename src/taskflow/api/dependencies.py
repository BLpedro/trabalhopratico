"""Provedores de dependência para os endpoints da API."""

from fastapi import Request

from taskflow.config import Settings
from taskflow.services.member_service import MemberService
from taskflow.services.project_service import ProjectService
from taskflow.services.task_service import TaskService


def get_settings(request: Request) -> Settings:
    """Obtém as configurações armazenadas no estado da aplicação."""
    return request.app.state.settings


def get_member_service(request: Request) -> MemberService:
    """Obtém instância do serviço de membros."""
    return request.app.state.member_service


def get_project_service(request: Request) -> ProjectService:
    """Obtém instância do serviço de projetos."""
    return request.app.state.project_service


def get_task_service(request: Request) -> TaskService:
    """Obtém instância do serviço de tarefas."""
    return request.app.state.task_service
