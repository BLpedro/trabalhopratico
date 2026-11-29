"""Configuração central da aplicação TaskFlow."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    """Parâmetros de configuração carregados de variáveis de ambiente."""

    app_name: str
    version: str
    environment: str
    database_path: str
    host: str
    port: int

    @classmethod
    def from_env(cls) -> "Settings":
        """Constrói uma instância de Settings usando variáveis de ambiente."""
        return cls(
            app_name=os.getenv("TASKFLOW_APP_NAME", "TaskFlow API"),
            version=os.getenv("TASKFLOW_VERSION", "1.0.0"),
            environment=os.getenv("TASKFLOW_ENV", "development"),
            database_path=os.getenv("TASKFLOW_DB_PATH", "taskflow.db"),
            host=os.getenv("TASKFLOW_HOST", "0.0.0.0"),
            port=int(os.getenv("TASKFLOW_PORT", "8000")),
        )
