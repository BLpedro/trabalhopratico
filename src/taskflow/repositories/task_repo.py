"""Repositório SQLite para tarefas."""

import sqlite3

from taskflow.models import Task, TaskPriority, TaskStatus
from taskflow.repositories.base import BaseRepository


class TaskRepository(BaseRepository):
    """Operações de persistência para a entidade Task."""

    @staticmethod
    def _to_entity(row: sqlite3.Row) -> Task:
        return Task(
            id=row["id"],
            project_id=row["project_id"],
            title=row["title"],
            description=row["description"],
            status=TaskStatus(row["status"]),
            priority=TaskPriority(row["priority"]),
            assignee_id=row["assignee_id"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def create(
        self,
        project_id: int,
        title: str,
        description: str,
        priority: TaskPriority,
        assignee_id: int | None,
    ) -> Task:
        """Insere uma nova tarefa no estado inicial TODO."""
        now = self.utc_now_iso()
        status = TaskStatus.TODO
        with self.db.connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO tasks (
                    project_id, title, description, status, priority, assignee_id, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (project_id, title, description, status.value, priority.value, assignee_id, now, now),
            )
            task_id = cursor.lastrowid
        return Task(
            id=task_id,
            project_id=project_id,
            title=title,
            description=description,
            status=status,
            priority=priority,
            assignee_id=assignee_id,
            created_at=now,
            updated_at=now,
        )

    def get_by_id(self, task_id: int) -> Task | None:
        """Busca uma tarefa pelo ID."""
        row = self.fetch_one("SELECT * FROM tasks WHERE id = ?", (task_id,))
        return self._to_entity(row) if row else None

    def list_filtered(
        self,
        project_id: int | None = None,
        status: TaskStatus | None = None,
    ) -> list[Task]:
        """Lista tarefas aplicando filtros opcionais de projeto e status."""
        clauses: list[str] = []
        params: list[object] = []

        if project_id is not None:
            clauses.append("project_id = ?")
            params.append(project_id)
        if status is not None:
            clauses.append("status = ?")
            params.append(status.value)

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self.fetch_all(f"SELECT * FROM tasks {where_sql} ORDER BY id ASC", tuple(params))
        return [self._to_entity(row) for row in rows]

    def update_fields(
        self,
        task_id: int,
        title: str,
        description: str,
        priority: TaskPriority,
        assignee_id: int | None,
    ) -> Task | None:
        """Atualiza dados editáveis de uma tarefa existente."""
        updated_at = self.utc_now_iso()
        with self.db.connection() as conn:
            cursor = conn.execute(
                """
                UPDATE tasks
                SET title = ?, description = ?, priority = ?, assignee_id = ?, updated_at = ?
                WHERE id = ?
                """,
                (title, description, priority.value, assignee_id, updated_at, task_id),
            )
            if cursor.rowcount == 0:
                return None
        return self.get_by_id(task_id)

    def update_status(self, task_id: int, status: TaskStatus) -> Task | None:
        """Atualiza o status de uma tarefa e seu timestamp de modificação."""
        updated_at = self.utc_now_iso()
        with self.db.connection() as conn:
            cursor = conn.execute(
                "UPDATE tasks SET status = ?, updated_at = ? WHERE id = ?",
                (status.value, updated_at, task_id),
            )
            if cursor.rowcount == 0:
                return None
        return self.get_by_id(task_id)

    def delete(self, task_id: int) -> bool:
        """Exclui uma tarefa pelo ID."""
        with self.db.connection() as conn:
            cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            return cursor.rowcount > 0
