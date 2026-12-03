import sqlite3

import pytest

from app.models.user import User
from app.repositories.user_repository import (
    InMemoryUserRepository,
    SQLiteUserRepository,
)
from app.database.initialization import initialize_database


@pytest.fixture
def repository():
    return InMemoryUserRepository()


@pytest.fixture
def user():
    return User("fidel", "fidel@example.com")


@pytest.fixture
def sqlite_repository(tmp_path):
    database_path = tmp_path / "test_users.db"

    initialize_database(database_path)

    return SQLiteUserRepository(database_path)


def test_save_user(repository, user):
    result = repository.save(user)

    assert result is True
    assert user.id == 1
    assert repository.get_by_id(user.id) is user


def test_save_duplicate_user(repository, user):
    repository.save(user)

    result = repository.save(user)

    assert result is False
    assert len(repository.users) == 1


def test_save_user_with_duplicate_username(repository, user):
    repository.save(user)

    duplicate = User("fidel", "another@example.com")

    result = repository.save(duplicate)

    assert result is False


def test_save_user_with_duplicate_email(repository, user):
    repository.save(user)

    duplicate = User("another", "fidel@example.com")

    result = repository.save(duplicate)

    assert result is False


@pytest.mark.parametrize("invalid_user", [None, "not a user", 123])
def test_save_invalid_user(repository, invalid_user):
    with pytest.raises(ValueError, match="User must be a User instance"):
        repository.save(invalid_user)


def test_get_user_by_id(repository, user):
    repository.save(user)

    result = repository.get_by_id(user.id)

    assert result is user


def test_get_user_by_id_not_found(repository):
    assert repository.get_by_id(999) is None


@pytest.mark.parametrize("invalid_id", [None, 0, -1, "1", True])
def test_get_user_by_invalid_id(repository, invalid_id):
    with pytest.raises(ValueError, match="User ID must be a positive integer"):
        repository.get_by_id(invalid_id)


def test_sqlite_save_user(sqlite_repository, user):
    result = sqlite_repository.save(user)

    assert result is True
    assert user.id is not None

    saved_user = sqlite_repository.get_by_id(user.id)

    assert saved_user is not None
    assert saved_user.username == user.username
    assert saved_user.email == user.email
    assert saved_user.id == user.id


def test_sqlite_save_duplicate_username(sqlite_repository):
    user1 = User("fidel", "fidel@example.com")
    user2 = User("fidel", "another@example.com")

    sqlite_repository.save(user1)

    with pytest.raises(sqlite3.IntegrityError):
        sqlite_repository.save(user2)


def test_sqlite_save_duplicate_email(sqlite_repository):
    user1 = User("fidel", "fidel@example.com")
    user2 = User("another", "fidel@example.com")

    sqlite_repository.save(user1)

    with pytest.raises(sqlite3.IntegrityError):
        sqlite_repository.save(user2)


def test_sqlite_get_user_by_id_not_found(sqlite_repository):
    assert sqlite_repository.get_by_id(999) is None


@pytest.mark.parametrize("invalid_user", [None, "not a user", 123])
def test_sqlite_save_invalid_user(sqlite_repository, invalid_user):
    with pytest.raises(ValueError, match="User must be a User instance"):
        sqlite_repository.save(invalid_user)


@pytest.mark.parametrize("invalid_id", [None, 0, -1, "1", True])
def test_sqlite_get_user_by_invalid_id(sqlite_repository, invalid_id):
    with pytest.raises(ValueError, match="User ID must be a positive integer"):
        sqlite_repository.get_by_id(invalid_id)
