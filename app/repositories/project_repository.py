import logging
import sqlite3
from abc import ABC, abstractmethod

from app.models.project import Project
from app.database.connection import create_connection, DATABASE_PATH

logger = logging.getLogger(__name__)


class ProjectRepository(ABC):

    @abstractmethod
    def save(self, project):
        pass

    @abstractmethod
    def get_by_id(self, project_id):
        pass

    @abstractmethod
    def get_by_user_id(self, user_id):
        pass

    @abstractmethod
    def get_all(self):
        pass

    @abstractmethod
    def delete(self, project_id):
        pass


class InMemoryProjectRepository(ProjectRepository):

    def __init__(self):
        self.projects = []
        self.next_id = 1

    @staticmethod
    def _validate_id(value, name):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{name} must be a positive integer")

    @staticmethod
    def _validate_project(project):

        if not isinstance(project, Project):
            raise ValueError("Project must be a Project instance")

        if not isinstance(project.name, str) or not project.name.strip():
            raise ValueError("Project must have a valid name")

        if not isinstance(project.description, str) or not project.description.strip():
            raise ValueError("Project must have a valid description")

        InMemoryProjectRepository._validate_id(project.user_id, "User ID")

        if project.id is not None:
            InMemoryProjectRepository._validate_id(project.id, "Project ID")

    def save(self, project):

        self._validate_project(project)

        if any(
            existing is project
            or (project.id is not None and existing.id == project.id)
            for existing in self.projects
        ):
            return False

        if project.id is None:
            project.id = self.next_id

        self.next_id = max(self.next_id, project.id + 1)

        self.projects.append(project)

        return True

    def get_by_id(self, project_id):

        self._validate_id(project_id, "Project ID")

        for project in self.projects:
            if project.id == project_id:
                return project

        return None

    def get_by_user_id(self, user_id):

        self._validate_id(user_id, "User ID")

        return [project for project in self.projects if project.user_id == user_id]

    def get_all(self):
        return self.projects.copy()

    def delete(self, project_id):

        self._validate_id(project_id, "Project ID")

        project = self.get_by_id(project_id)

        if project is None:
            return False

        self.projects.remove(project)

        return True


class SQLiteProjectRepository(ProjectRepository):

    def __init__(self, database_path=DATABASE_PATH):
        self.database_path = database_path

    @staticmethod
    def _validate_id(value, name):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{name} must be a positive integer")

    @staticmethod
    def _validate_project(project):

        if not isinstance(project, Project):
            raise ValueError("Project must be a Project instance")

        if not isinstance(project.name, str) or not project.name.strip():
            raise ValueError("Project must have a valid name")

        if not isinstance(project.description, str) or not project.description.strip():
            raise ValueError("Project must have a valid description")

        SQLiteProjectRepository._validate_id(project.user_id, "User ID")

    def save(self, project):

        self._validate_project(project)

        connection = create_connection(self.database_path)

        try:
            cursor = connection.execute(
                """
                INSERT INTO projects (name, description, user_id)
                VALUES (?, ?, ?)
                """,
                (
                    project.name,
                    project.description,
                    project.user_id,
                ),
            )

            connection.commit()

            project.id = cursor.lastrowid

            logger.info("Project saved with ID: %s", project.id)

            return True

        except sqlite3.Error:
            connection.rollback()
            raise

        finally:
            connection.close()

    def get_by_id(self, project_id):

        self._validate_id(project_id, "Project ID")

        connection = create_connection(self.database_path)

        try:
            row = connection.execute(
                """
                SELECT id, name, description, user_id
                FROM projects
                WHERE id = ?
                """,
                (project_id,),
            ).fetchone()

            if row is None:
                return None

            return Project(
                name=row[1],
                description=row[2],
                project_id=row[0],
                user_id=row[3],
            )

        finally:
            connection.close()

    def get_by_user_id(self, user_id):

        self._validate_id(user_id, "User ID")

        connection = create_connection(self.database_path)

        try:
            rows = connection.execute(
                """
                SELECT id, name, description, user_id
                FROM projects
                WHERE user_id = ?
                ORDER BY id
                """,
                (user_id,),
            ).fetchall()

            return [
                Project(
                    name=row[1],
                    description=row[2],
                    project_id=row[0],
                    user_id=row[3],
                )
                for row in rows
            ]

        finally:
            connection.close()

    def get_all(self):

        connection = create_connection(self.database_path)

        try:
            rows = connection.execute("""
                SELECT id, name, description, user_id
                FROM projects
                ORDER BY id
                """).fetchall()

            return [
                Project(
                    name=row[1],
                    description=row[2],
                    project_id=row[0],
                    user_id=row[3],
                )
                for row in rows
            ]

        finally:
            connection.close()

    def delete(self, project_id):

        self._validate_id(project_id, "Project ID")

        connection = create_connection(self.database_path)

        try:
            cursor = connection.execute(
                "DELETE FROM projects WHERE id = ?",
                (project_id,),
            )

            connection.commit()

            return cursor.rowcount > 0

        except sqlite3.Error:
            connection.rollback()
            raise

        finally:
            connection.close()
