"""Repositório SQLite para membros da equipe."""

import sqlite3

from taskflow.models import Member
from taskflow.repositories.base import BaseRepository


class MemberRepository(BaseRepository):
    """Operações de persistência para a entidade Member."""

    @staticmethod
    def _to_entity(row: sqlite3.Row) -> Member:
        return Member(
            id=row["id"],
            name=row["name"],
            email=row["email"],
            role=row["role"],
            created_at=row["created_at"],
        )

    def create(self, name: str, email: str, role: str) -> Member:
        """Insere um novo membro no banco de dados."""
        created_at = self.utc_now_iso()
        with self.db.connection() as conn:
            cursor = conn.execute(
                "INSERT INTO members (name, email, role, created_at) VALUES (?, ?, ?, ?)",
                (name, email, role, created_at),
            )
            member_id = cursor.lastrowid
        return Member(id=member_id, name=name, email=email, role=role, created_at=created_at)

    def get_by_id(self, member_id: int) -> Member | None:
        """Busca membro pelo identificador."""
        row = self.fetch_one("SELECT * FROM members WHERE id = ?", (member_id,))
        return self._to_entity(row) if row else None

    def get_by_email(self, email: str) -> Member | None:
        """Busca membro pelo endereço de e-mail."""
        row = self.fetch_one("SELECT * FROM members WHERE email = ?", (email,))
        return self._to_entity(row) if row else None

    def list_all(self) -> list[Member]:
        """Lista todos os membros ordenados por ID."""
        rows = self.fetch_all("SELECT * FROM members ORDER BY id ASC")
        return [self._to_entity(row) for row in rows]
