"""Classe base compartilhada pelos repositórios SQLite."""

from datetime import datetime, timezone
import sqlite3

from taskflow.database import DatabaseManager


class BaseRepository:
    """Fornece acesso ao DatabaseManager e utilitários comuns de persistência."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    @staticmethod
    def utc_now_iso() -> str:
        """Retorna timestamp UTC atual em formato ISO-8601."""
        return datetime.now(timezone.utc).isoformat()

    def fetch_one(self, query: str, params: tuple = ()) -> sqlite3.Row | None:
        """Executa consulta e retorna uma única linha ou None."""
        with self.db.connection() as conn:
            cursor = conn.execute(query, params)
            return cursor.fetchone()

    def fetch_all(self, query: str, params: tuple = ()) -> list[sqlite3.Row]:
        """Executa consulta e retorna todas as linhas encontradas."""
        with self.db.connection() as conn:
            cursor = conn.execute(query, params)
            return cursor.fetchall()
