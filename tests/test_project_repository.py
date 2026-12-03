import sqlite3

import pytest

from app.models.user import User
from app.models.project import Project

from app.database.initialization import initialize_database

from app.repositories.project_repository import (
    InMemoryProjectRepository,
    SQLiteProjectRepository,
)

from app.repositories.user_repository import SQLiteUserRepository


@pytest.fixture
def memory_repository():
    return InMemoryProjectRepository()


@pytest.fixture
def memory_project():
    return Project(
        "Test Project",
        "Testing ProjectRepository",
        user_id=1,
    )


@pytest.fixture
def database_path(tmp_path):
    return str(tmp_path / "test_projects.db")


@pytest.fixture
def sqlite_repositories(database_path):
    initialize_database(database_path)

    return {
        "users": SQLiteUserRepository(database_path),
        "projects": SQLiteProjectRepository(database_path),
    }


@pytest.fixture
def repository(sqlite_repositories):
    return sqlite_repositories["projects"]


@pytest.fixture
def user(sqlite_repositories):
    user = User("fidel", "fidel@example.com")
    sqlite_repositories["users"].save(user)
    return user


@pytest.fixture
def project(user):
    return Project(
        "Test Project",
        "Testing ProjectRepository",
        user_id=user.id,
    )


# InMemory Repository tests


def test_in_memory_save_project(memory_repository, memory_project):
    result = memory_repository.save(memory_project)

    assert result is True
    assert memory_project.id == 1
    assert len(memory_repository.projects) == 1


def test_in_memory_save_duplicate_project(
    memory_repository,
    memory_project,
):
    memory_repository.save(memory_project)

    assert memory_repository.save(memory_project) is False
    assert len(memory_repository.projects) == 1


def test_in_memory_get_by_id(memory_repository, memory_project):
    memory_repository.save(memory_project)

    result = memory_repository.get_by_id(memory_project.id)

    assert result is memory_project


def test_in_memory_get_by_id_not_found(memory_repository):
    assert memory_repository.get_by_id(999) is None


def test_in_memory_get_by_user_id(memory_repository):
    project1 = Project("Project 1", "Description 1", user_id=1)
    project2 = Project("Project 2", "Description 2", user_id=2)

    memory_repository.save(project1)
    memory_repository.save(project2)

    result = memory_repository.get_by_user_id(1)

    assert result == [project1]


def test_in_memory_get_all(memory_repository, memory_project):
    memory_repository.save(memory_project)

    result = memory_repository.get_all()

    assert len(result) == 1
    assert result[0] is memory_project


def test_in_memory_get_all_returns_copy(
    memory_repository,
    memory_project,
):
    memory_repository.save(memory_project)

    projects = memory_repository.get_all()
    projects.clear()

    assert len(memory_repository.get_all()) == 1


def test_in_memory_delete_project(memory_repository, memory_project):
    memory_repository.save(memory_project)

    result = memory_repository.delete(memory_project.id)

    assert result is True
    assert memory_repository.get_all() == []


def test_in_memory_delete_nonexistent_project(memory_repository):
    assert memory_repository.delete(999) is False


@pytest.mark.parametrize(
    "invalid_project",
    [None, "not a project", 123],
)
def test_in_memory_save_invalid_project(
    memory_repository,
    invalid_project,
):
    with pytest.raises(
        ValueError,
        match="Project must be a Project instance",
    ):
        memory_repository.save(invalid_project)


@pytest.mark.parametrize("invalid_id", [None, 0, -1, "1", True])
def test_in_memory_get_by_id_invalid_id(
    memory_repository,
    invalid_id,
):
    with pytest.raises(
        ValueError,
        match="Project ID must be a positive integer",
    ):
        memory_repository.get_by_id(invalid_id)


def test_in_memory_get_by_user_id_invalid_id(memory_repository):
    with pytest.raises(
        ValueError,
        match="User ID must be a positive integer",
    ):
        memory_repository.get_by_user_id(0)


# SQLite Repository tests


def test_sqlite_save_project(repository, project):
    result = repository.save(project)

    assert result is True
    assert project.id is not None
    assert project.id > 0


def test_sqlite_get_by_id(repository, project):
    repository.save(project)

    result = repository.get_by_id(project.id)

    assert result is not None
    assert result.id == project.id
    assert result.name == project.name
    assert result.description == project.description
    assert result.user_id == project.user_id


def test_sqlite_get_by_id_not_found(repository):
    assert repository.get_by_id(999) is None


def test_sqlite_get_by_user_id(
    repository,
    sqlite_repositories,
    user,
):
    project1 = Project("Project 1", "Description 1", user_id=user.id)
    repository.save(project1)

    another_user = User("another", "another@example.com")
    sqlite_repositories["users"].save(another_user)

    project2 = Project(
        "Project 2",
        "Description 2",
        user_id=another_user.id,
    )
    repository.save(project2)

    result = repository.get_by_user_id(user.id)

    assert len(result) == 1
    assert result[0].name == "Project 1"


def test_sqlite_get_by_user_id_empty(repository, user):
    assert repository.get_by_user_id(user.id) == []


def test_sqlite_get_all(repository, project):
    repository.save(project)

    result = repository.get_all()

    assert len(result) == 1
    assert result[0].name == project.name


def test_sqlite_get_all_empty(repository):
    assert repository.get_all() == []


def test_sqlite_delete_project(repository, project):
    repository.save(project)

    result = repository.delete(project.id)

    assert result is True
    assert repository.get_by_id(project.id) is None


def test_sqlite_delete_nonexistent_project(repository):
    assert repository.delete(999) is False


def test_sqlite_foreign_key_constraint(repository):
    project = Project(
        "Invalid Project",
        "User does not exist",
        user_id=999,
    )

    with pytest.raises(sqlite3.IntegrityError):
        repository.save(project)


def test_sqlite_save_invalid_project(repository):
    with pytest.raises(
        ValueError,
        match="Project must be a Project instance",
    ):
        repository.save(None)


@pytest.mark.parametrize("invalid_id", [None, 0, -1, "1", True])
def test_sqlite_get_by_id_invalid_id(repository, invalid_id):
    with pytest.raises(
        ValueError,
        match="Project ID must be a positive integer",
    ):
        repository.get_by_id(invalid_id)


@pytest.mark.parametrize("invalid_id", [None, 0, -1, "1", True])
def test_sqlite_get_by_user_id_invalid_id(repository, invalid_id):
    with pytest.raises(
        ValueError,
        match="User ID must be a positive integer",
    ):
        repository.get_by_user_id(invalid_id)


def test_sqlite_delete_invalid_id(repository):
    with pytest.raises(
        ValueError,
        match="Project ID must be a positive integer",
    ):
        repository.delete(0)
