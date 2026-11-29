import logging
import sqlite3
from abc import ABC, abstractmethod

from app.models.user import User
from app.database.connection import create_connection, DATABASE_PATH

logger = logging.getLogger(__name__)


class UserRepository(ABC):

    @abstractmethod
    def save(self, user):
        pass

    @abstractmethod
    def get_by_id(self, user_id):
        pass


class InMemoryUserRepository(UserRepository):

    def __init__(self):
        self.users = []
        self.next_id = 1

    @staticmethod
    def _validate_id(user_id):
        if isinstance(user_id, bool) or not isinstance(user_id, int) or user_id <= 0:
            raise ValueError("User ID must be a positive integer")

    @staticmethod
    def _validate_user(user):
        if not isinstance(user, User):
            raise ValueError("User must be a User instance")

        if not isinstance(user.username, str) or not user.username.strip():
            raise ValueError("User must have a valid username")

        if not isinstance(user.email, str) or not user.email.strip():
            raise ValueError("User must have a valid email")

        if user.id is not None:
            InMemoryUserRepository._validate_id(user.id)

    def save(self, user):

        self._validate_user(user)

        if any(existing is user or existing.id == user.id for existing in self.users):
            return False

        if any(
            existing.username == user.username or existing.email == user.email
            for existing in self.users
        ):
            return False

        if user.id is None:
            user.id = self.next_id

        self.next_id = max(self.next_id, user.id + 1)

        self.users.append(user)

        return True

    def get_by_id(self, user_id):

        self._validate_id(user_id)

        for user in self.users:
            if user.id == user_id:
                return user

        return None


class SQLiteUserRepository(UserRepository):

    def __init__(self, database_path=DATABASE_PATH):
        self.database_path = database_path

    @staticmethod
    def _validate_user(user):
        if not isinstance(user, User):
            raise ValueError("User must be a User instance")

        if not isinstance(user.username, str) or not user.username.strip():
            raise ValueError("User must have a valid username")

        if not isinstance(user.email, str) or not user.email.strip():
            raise ValueError("User must have a valid email")

    @staticmethod
    def _validate_id(user_id):
        if isinstance(user_id, bool) or not isinstance(user_id, int) or user_id <= 0:
            raise ValueError("User ID must be a positive integer")

    def save(self, user):

        self._validate_user(user)

        connection = create_connection(self.database_path)

        try:
            cursor = connection.execute(
                """
                INSERT INTO users (username, email)
                VALUES (?, ?)
                """,
                (user.username, user.email),
            )

            connection.commit()
            user.id = cursor.lastrowid

            logger.info("User saved with ID: %s", user.id)

            return True

        except sqlite3.Error:
            connection.rollback()
            raise

        finally:
            connection.close()

    def get_by_id(self, user_id):

        self._validate_id(user_id)

        connection = create_connection(self.database_path)

        try:
            row = connection.execute(
                """
                SELECT id, username, email
                FROM users
                WHERE id = ?
                """,
                (user_id,),
            ).fetchone()

            if row is None:
                return None

            return User(
                username=row[1],
                email=row[2],
                user_id=row[0],
            )

        finally:
            connection.close()
