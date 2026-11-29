"""Repositório SQLite para projetos."""

import sqlite3

from taskflow.models import Project
from taskflow.repositories.base import BaseRepository


class ProjectRepository(BaseRepository):
    """Operações de persistência para a entidade Project."""

    @staticmethod
    def _to_entity(row: sqlite3.Row) -> Project:
        return Project(
            id=row["id"],
            name=row["name"],
            description=row["description"],
            owner_id=row["owner_id"],
            created_at=row["created_at"],
        )

    def create(self, name: str, description: str, owner_id: int | None) -> Project:
        """Cria um novo projeto no banco de dados."""
        created_at = self.utc_now_iso()
        with self.db.connection() as conn:
            cursor = conn.execute(
                "INSERT INTO projects (name, description, owner_id, created_at) VALUES (?, ?, ?, ?)",
                (name, description, owner_id, created_at),
            )
            project_id = cursor.lastrowid
        return Project(
            id=project_id,
            name=name,
            description=description,
            owner_id=owner_id,
            created_at=created_at,
        )

    def get_by_id(self, project_id: int) -> Project | None:
        """Busca um projeto pelo ID."""
        row = self.fetch_one("SELECT * FROM projects WHERE id = ?", (project_id,))
        return self._to_entity(row) if row else None

    def list_all(self) -> list[Project]:
        """Retorna todos os projetos cadastrados."""
        rows = self.fetch_all("SELECT * FROM projects ORDER BY id ASC")
        return [self._to_entity(row) for row in rows]

    def delete(self, project_id: int) -> bool:
        """Remove um projeto pelo ID e informa se houve remoção."""
        with self.db.connection() as conn:
            cursor = conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
            return cursor.rowcount > 0
