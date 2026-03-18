import sqlite3
import time
from db_handler import get_db_connection
from custom_exceptions import (
    InvalidInputError,
    TaskNotFoundError,
    InvalidStatusTransitionError,
)


class Task:
    def __init__(self, task_id, title, description, owner, status, created_at, updated_at):
        self.id = task_id
        self.title = title
        self.description = description
        self.owner = owner
        self.status = status
        self.created_at = created_at
        self.updated_at = updated_at


class TaskManager:
    VALID_TRANSITIONS = {
        "CREATED": ["IN_PROGRESS"],
        "IN_PROGRESS": ["IN_REVIEW"],
        "IN_REVIEW": ["DONE"],
        "DONE": []
    }

    def create_task(self, title: str, owner: str, description=""):
        if not title or not owner:
            raise InvalidInputError("Title and owner cannot be empty")
        now = time.time()
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                           INSERT INTO tasks (title, description, owner, status, created_at, updated_at)
                           VALUES (?, ?, ?, ?, ?, ?)
                           """, (title, description, owner, "CREATED", now, now))
            task_id = cursor.lastrowid
            return Task(task_id, title, description, owner, "CREATED", now, now)

    def list_tasks(self, status: str = None, owner: str = None):
        query = "SELECT * FROM tasks WHERE 1=1"
        params = []
        if status:
            query += " AND status = ?"
            params.append(status)
        if owner:
            query += " AND owner = ?"
            params.append(owner)

        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return [Task(*row) for row in cursor.fetchall()]

    def get_task_by_id(self, task_id: int):
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
            row = cursor.fetchone()
            if not row:
                raise TaskNotFoundError(f"Task {task_id} not found")
            return Task(*row)

    def update_task(self, task_id: int, title=None, owner=None, description=None):
        task = self.get_task_by_id(task_id)
        new_title = title if title is not None else task.title
        new_owner = owner if owner is not None else task.owner
        new_desc = description if description is not None else task.description
        updated = time.time()

        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                           UPDATE tasks
                           SET title       = ?,
                               owner       = ?,
                               description = ?,
                               updated_at  = ?
                           WHERE id = ?
                           """, (new_title, new_owner, new_desc, updated, task_id))
            return self.get_task_by_id(task_id)

    def change_status(self, task_id: int, new_status: str):
        task = self.get_task_by_id(task_id)
        if new_status not in self.VALID_TRANSITIONS.get(task.status, []):
            raise InvalidStatusTransitionError(f"Cannot transition from {task.status} to {new_status}")

        updated = time.time()
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                           UPDATE tasks
                           SET status     = ?,
                               updated_at = ?
                           WHERE id = ?
                           """, (new_status, updated, task_id))
            conn.commit()
            return self.get_task_by_id(task_id)

    def delete_task(self, task_id: int):
        self.get_task_by_id(task_id)
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            conn.commit()