"""Exceções de domínio da aplicação TaskFlow."""


class TaskFlowError(Exception):
    """Exceção base para erros de regra de negócio."""

    status_code: int = 400

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(TaskFlowError):
    """Recurso solicitado não foi encontrado."""

    status_code = 404


class ValidationError(TaskFlowError):
    """Dados informados violam regras de validação do domínio."""

    status_code = 422


class InvalidTransitionError(TaskFlowError):
    """Transição de status de tarefa não permitida pela máquina de estados."""

    status_code = 409


class ConflictError(TaskFlowError):
    """Conflito com recurso existente (ex.: e-mail duplicado)."""

    status_code = 409
