import sqlite3
from abc import ABC, abstractmethod

from app.models.task import Task


class TaskRepository(ABC):

    @abstractmethod
    def save(self, task):
        pass

    @abstractmethod
    def get_all(self):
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
        self.next_id = 1

    def save(self, task):
        if task is None:
            raise ValueError("Task cannot be None")

        task.id = self.next_id
        self.next_id += 1

        self.tasks.append(task)
        return task

    def get_all(self):
        return self.tasks.copy()

    def update(self, task):
        if task is None or task.id is None:
            raise ValueError("Task must have a valid ID")

        for index, existing in enumerate(self.tasks):
            if existing.id == task.id:
                self.tasks[index] = task
                return True

        return False

    def delete(self, task_id):
        if task_id is None:
            raise ValueError("Cannot delete a task without an ID")

        for task in self.tasks:
            if task.id == task_id:
                self.tasks.remove(task)
                return True

        return False


class SQLiteTaskRepository(TaskRepository):

    def __init__(self, database_path="task_management.db"):
        self.database_path = database_path

    def save(self, task):
        if task is None:
            raise ValueError("Task cannot be None")

        connection = sqlite3.connect(self.database_path)

        try:
            query = """
            INSERT INTO tasks (title, description, priority, status)
            VALUES (?, ?, ?, ?)
            """

            cursor = connection.execute(
                query, (task.title, task.description, task.priority, task.status)
            )

            connection.commit()
            task.id = cursor.lastrowid

            return task

        except sqlite3.Error:
            connection.rollback()
            raise

        finally:
            connection.close()

    def get_all(self):
        connection = sqlite3.connect(self.database_path)

        try:
            query = """
            SELECT id, title, description, priority, status
            FROM tasks
            """

            cursor = connection.execute(query)
            rows = cursor.fetchall()

            tasks = []

            for row in rows:
                task = Task(
                    title=row[1], description=row[2], priority=row[3], task_id=row[0]
                )

                task.update_status(row[4])
                tasks.append(task)

            return tasks

        finally:
            connection.close()

    def update(self, task):
        if task is None or task.id is None:
            raise ValueError("Cannot update a task without an ID")

        connection = sqlite3.connect(self.database_path)

        try:
            query = """
            UPDATE tasks
            SET title = ?, description = ?, priority = ?, status = ?
            WHERE id = ?
            """

            cursor = connection.execute(
                query,
                (task.title, task.description, task.priority, task.status, task.id),
            )

            connection.commit()
            return cursor.rowcount > 0

        except sqlite3.Error:
            connection.rollback()
            raise

        finally:
            connection.close()

    def delete(self, task_id):
        if task_id is None:
            raise ValueError("Cannot delete a task without an ID")

        connection = sqlite3.connect(self.database_path)

        try:
            query = "DELETE FROM tasks WHERE id = ?"

            cursor = connection.execute(query, (task_id,))
            connection.commit()

            return cursor.rowcount > 0

        except sqlite3.Error:
            connection.rollback()
            raise

        finally:
            connection.close()
