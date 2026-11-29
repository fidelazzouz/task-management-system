import logging
import sqlite3
from abc import ABC, abstractmethod

from app.models.task import Task
from app.database.connection import create_connection, DATABASE_PATH

logger = logging.getLogger(__name__)


class TaskRepository(ABC):

    @abstractmethod
    def save(self, task, project_id):
        pass

    @abstractmethod
    def get_by_id(self, task_id):
        pass

    @abstractmethod
    def get_all(self, project_id=None):
        pass

    @abstractmethod
    def update(self, task):
        pass

    @abstractmethod
    def delete(self, task_id):
        pass


class InMemoryTaskRepository(TaskRepository):

    def __init__(self):
        self.tasks = []
        self.task_project_ids = {}
        self.next_id = 1

    @staticmethod
    def _validate_id(value, name):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{name} must be a positive integer")

    @staticmethod
    def _validate_task(task):

        if not isinstance(task, Task):
            raise ValueError("Task must be a Task instance")

        if not isinstance(task.title, str) or not task.title.strip():
            raise ValueError("Task must have a valid title")

        if task.description is not None and not isinstance(task.description, str):
            raise ValueError("Task description must be a string or None")

        if task.priority not in ("low", "medium", "high"):
            raise ValueError("Invalid task priority")

        if task.status not in ("todo", "in_progress", "done"):
            raise ValueError("Invalid task status")

        if task.id is not None:
            InMemoryTaskRepository._validate_id(task.id, "Task ID")

    def save(self, task, project_id):

        self._validate_task(task)
        self._validate_id(project_id, "Project ID")

        if any(
            existing is task or (task.id is not None and existing.id == task.id)
            for existing in self.tasks
        ):
            return False

        if task.id is None:
            task.id = self.next_id

        self.next_id = max(self.next_id, task.id + 1)

        self.tasks.append(task)
        self.task_project_ids[task.id] = project_id

        return True

    def get_by_id(self, task_id):

        self._validate_id(task_id, "Task ID")

        for task in self.tasks:
            if task.id == task_id:
                return task

        return None

    def get_all(self, project_id=None):

        if project_id is None:
            return self.tasks.copy()

        self._validate_id(project_id, "Project ID")

        return [
            task
            for task in self.tasks
            if self.task_project_ids.get(task.id) == project_id
        ]

    def update(self, task):

        if task is None:
            return False

        self._validate_task(task)

        if task.id is None:
            return False

        existing_task = self.get_by_id(task.id)

        if existing_task is None:
            return False

        existing_task.title = task.title
        existing_task.description = task.description
        existing_task.priority = task.priority
        existing_task.status = task.status

        return True

    def delete(self, task_id):

        self._validate_id(task_id, "Task ID")

        task = self.get_by_id(task_id)

        if task is None:
            return False

        self.tasks.remove(task)
        self.task_project_ids.pop(task_id, None)

        return True


class SQLiteTaskRepository(TaskRepository):

    def __init__(self, database_path=DATABASE_PATH):
        self.database_path = database_path

    @staticmethod
    def _validate_id(value, name):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{name} must be a positive integer")

    @staticmethod
    def _validate_task(task):

        if not isinstance(task, Task):
            raise ValueError("Task must be a Task instance")

        if not isinstance(task.title, str) or not task.title.strip():
            raise ValueError("Task must have a valid title")

        if task.description is not None and not isinstance(task.description, str):
            raise ValueError("Task description must be a string or None")

        if task.priority not in ("low", "medium", "high"):
            raise ValueError("Invalid task priority")

        if task.status not in ("todo", "in_progress", "done"):
            raise ValueError("Invalid task status")

        if task.id is not None:
            SQLiteTaskRepository._validate_id(task.id, "Task ID")

    def save(self, task, project_id):

        self._validate_task(task)
        self._validate_id(project_id, "Project ID")

        connection = create_connection(self.database_path)

        try:
            if task.id is None:
                cursor = connection.execute(
                    """
                    INSERT INTO tasks (
                        title, description, priority, status, project_id
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        task.title,
                        task.description,
                        task.priority,
                        task.status,
                        project_id,
                    ),
                )
            else:
                cursor = connection.execute(
                    """
                    INSERT INTO tasks (
                        id, title, description, priority, status, project_id
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        task.id,
                        task.title,
                        task.description,
                        task.priority,
                        task.status,
                        project_id,
                    ),
                )

            connection.commit()

            task.id = cursor.lastrowid

            logger.info("Task saved with ID: %s", task.id)

            return True

        except sqlite3.Error:
            connection.rollback()
            raise

        finally:
            connection.close()

    def get_by_id(self, task_id):

        self._validate_id(task_id, "Task ID")

        connection = create_connection(self.database_path)

        try:
            row = connection.execute(
                """
                SELECT id, title, description, priority, status
                FROM tasks
                WHERE id = ?
                """,
                (task_id,),
            ).fetchone()

            if row is None:
                return None

            task = Task(
                title=row[1],
                description=row[2],
                priority=row[3],
                task_id=row[0],
            )

            task.update_status(row[4])

            return task

        finally:
            connection.close()

    def get_all(self, project_id=None):

        if project_id is not None:
            self._validate_id(project_id, "Project ID")

        connection = create_connection(self.database_path)

        try:
            if project_id is None:
                rows = connection.execute("""
                    SELECT id, title, description, priority, status
                    FROM tasks
                    ORDER BY id
                    """).fetchall()
            else:
                rows = connection.execute(
                    """
                    SELECT id, title, description, priority, status
                    FROM tasks
                    WHERE project_id = ?
                    ORDER BY id
                    """,
                    (project_id,),
                ).fetchall()

            tasks = []

            for row in rows:
                task = Task(
                    title=row[1],
                    description=row[2],
                    priority=row[3],
                    task_id=row[0],
                )

                task.update_status(row[4])
                tasks.append(task)

            return tasks

        finally:
            connection.close()

    def update(self, task):

        if task is None or task.id is None:
            return False

        self._validate_task(task)
        self._validate_id(task.id, "Task ID")

        connection = create_connection(self.database_path)

        try:
            cursor = connection.execute(
                """
                UPDATE tasks
                SET title = ?,
                    description = ?,
                    priority = ?,
                    status = ?
                WHERE id = ?
                """,
                (
                    task.title,
                    task.description,
                    task.priority,
                    task.status,
                    task.id,
                ),
            )

            connection.commit()

            return cursor.rowcount > 0

        except sqlite3.Error:
            connection.rollback()
            raise

        finally:
            connection.close()

    def delete(self, task_id):

        self._validate_id(task_id, "Task ID")

        connection = create_connection(self.database_path)

        try:
            cursor = connection.execute(
                "DELETE FROM tasks WHERE id = ?",
                (task_id,),
            )

            connection.commit()

            return cursor.rowcount > 0

        except sqlite3.Error:
            connection.rollback()
            raise

        finally:
            connection.close()
