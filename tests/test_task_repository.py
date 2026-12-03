import sqlite3
import pytest

from app.models.user import User
from app.models.project import Project
from app.models.task import Task

from app.database.initialization import initialize_database

from app.repositories.user_repository import SQLiteUserRepository
from app.repositories.project_repository import SQLiteProjectRepository

from app.repositories.task_repository import (
    SQLiteTaskRepository,
    InMemoryTaskRepository,
)


@pytest.fixture
def database_path(tmp_path):
    return tmp_path / "test_tasks.db"


@pytest.fixture
def sqlite_repositories(database_path):
    initialize_database(database_path)

    return {
        "users": SQLiteUserRepository(database_path),
        "projects": SQLiteProjectRepository(database_path),
        "tasks": SQLiteTaskRepository(database_path),
    }


@pytest.fixture
def repository(sqlite_repositories):
    return sqlite_repositories["tasks"]


@pytest.fixture
def project_id(sqlite_repositories):
    user = User("fidel", "fidel@example.com")
    sqlite_repositories["users"].save(user)

    project = Project(
        "Test Project",
        "Testing TaskRepository",
        user_id=user.id,
    )

    sqlite_repositories["projects"].save(project)

    return project.id


@pytest.fixture
def memory_repository():
    return InMemoryTaskRepository()


@pytest.fixture
def task():
    return Task(
        "Learn SQLite",
        "Integrate SQLite with Python",
        "high",
    )


@pytest.fixture
def memory_task():
    return Task(
        "Learn SQLite",
        "Integrate SQLite with Python",
        "high",
    )


# SQLite tests


def test_save_task(repository, task, project_id):
    result = repository.save(task, project_id)

    assert result is True
    assert task.id is not None
    assert task.id > 0


def test_get_task_by_id(repository, task, project_id):
    repository.save(task, project_id)

    result = repository.get_by_id(task.id)

    assert result is not None
    assert result.id == task.id
    assert result.title == task.title


def test_get_task_by_id_not_found(repository):
    assert repository.get_by_id(999) is None


def test_get_all_tasks(repository, task, project_id):
    repository.save(task, project_id)

    tasks = repository.get_all()

    assert len(tasks) == 1
    assert tasks[0].id == task.id


def test_get_all_tasks_empty(repository):
    assert repository.get_all() == []


def test_get_all_tasks_by_project_id(
    repository,
    sqlite_repositories,
    project_id,
):
    task1 = Task("Task 1", "Description 1", "high")
    repository.save(task1, project_id)

    user = User("another", "another@example.com")
    sqlite_repositories["users"].save(user)

    another_project = Project(
        "Another Project",
        "Another description",
        user_id=user.id,
    )
    sqlite_repositories["projects"].save(another_project)

    task2 = Task("Task 2", "Description 2", "medium")
    repository.save(task2, another_project.id)

    result = repository.get_all(project_id)

    assert len(result) == 1
    assert result[0].title == "Task 1"


def test_update_task(repository, task, project_id):
    repository.save(task, project_id)

    task.update_status("in_progress")

    result = repository.update(task)

    assert result is True
    assert repository.get_by_id(task.id).status == "in_progress"


def test_update_nonexistent_task(repository):
    task = Task("External Task", "Not saved", "high")
    task.id = 999

    assert repository.update(task) is False


def test_update_task_without_id(repository, task):
    assert repository.update(task) is False


def test_delete_task(repository, task, project_id):
    repository.save(task, project_id)

    result = repository.delete(task.id)

    assert result is True
    assert repository.get_all() == []


def test_delete_nonexistent_task(repository):
    assert repository.delete(999) is False


def test_delete_task_with_invalid_id(repository):
    with pytest.raises(
        ValueError,
        match="Task ID must be a positive integer",
    ):
        repository.delete(None)


def test_save_multiple_tasks(repository, project_id):
    task1 = Task("Task 1", "Description 1", "high")
    task2 = Task("Task 2", "Description 2", "medium")

    repository.save(task1, project_id)
    repository.save(task2, project_id)

    tasks = repository.get_all()

    assert len(tasks) == 2
    assert task1.id != task2.id


def test_task_persistence(repository, database_path, task, project_id):
    repository.save(task, project_id)

    new_repository = SQLiteTaskRepository(database_path)
    tasks = new_repository.get_all()

    assert len(tasks) == 1
    assert tasks[0].title == task.title
    assert tasks[0].id == task.id


def test_save_task_with_none_description(repository, project_id):
    task = Task("Task without description", None, "medium")

    assert repository.save(task, project_id) is True

    saved_task = repository.get_by_id(task.id)

    assert saved_task.description is None


@pytest.mark.parametrize("invalid_project_id", [None, 0, -1, "1", True])
def test_save_task_with_invalid_project_id_type(
    repository,
    task,
    invalid_project_id,
):
    with pytest.raises(
        ValueError,
        match="Project ID must be a positive integer",
    ):
        repository.save(task, invalid_project_id)


def test_save_task_with_nonexistent_project_id(repository, task):
    with pytest.raises(sqlite3.IntegrityError):
        repository.save(task, 999)


def test_delete_project_cascades_tasks(
    sqlite_repositories,
    project_id,
):
    task = Task("Task to delete", "Cascade test", "high")

    sqlite_repositories["tasks"].save(task, project_id)

    result = sqlite_repositories["projects"].delete(project_id)

    assert result is True
    assert sqlite_repositories["tasks"].get_all() == []


@pytest.mark.parametrize("invalid_id", [None, 0, -1, "1", True])
def test_get_by_id_invalid_id(repository, invalid_id):
    with pytest.raises(
        ValueError,
        match="Task ID must be a positive integer",
    ):
        repository.get_by_id(invalid_id)


@pytest.mark.parametrize("invalid_project_id", [0, -1, "1", True])
def test_get_all_invalid_project_id(repository, invalid_project_id):
    with pytest.raises(
        ValueError,
        match="Project ID must be a positive integer",
    ):
        repository.get_all(invalid_project_id)


@pytest.mark.parametrize("invalid_task", [None, "not a task", 123])
def test_save_invalid_task(repository, invalid_task, project_id):
    with pytest.raises(
        ValueError,
        match="Task must be a Task instance",
    ):
        repository.save(invalid_task, project_id)


# InMemory tests


def test_in_memory_save_task(memory_repository, memory_task):
    result = memory_repository.save(memory_task, 1)

    assert result is True
    assert memory_task.id == 1
    assert len(memory_repository.tasks) == 1


def test_in_memory_save_duplicate_task(memory_repository, memory_task):
    memory_repository.save(memory_task, 1)

    assert memory_repository.save(memory_task, 1) is False
    assert len(memory_repository.tasks) == 1


def test_in_memory_get_by_id(memory_repository, memory_task):
    memory_repository.save(memory_task, 1)

    assert memory_repository.get_by_id(memory_task.id) is memory_task


def test_in_memory_get_all_returns_copy(memory_repository, memory_task):
    memory_repository.save(memory_task, 1)

    tasks = memory_repository.get_all()
    tasks.clear()

    assert len(memory_repository.tasks) == 1


def test_in_memory_get_all_by_project_id(memory_repository):
    task1 = Task("Task 1", "Description 1", "high")
    task2 = Task("Task 2", "Description 2", "medium")

    memory_repository.save(task1, 1)
    memory_repository.save(task2, 2)

    assert memory_repository.get_all(1) == [task1]


def test_in_memory_update_task(memory_repository, memory_task):
    memory_repository.save(memory_task, 1)

    memory_task.update_status("done")

    assert memory_repository.update(memory_task) is True
    assert memory_repository.get_by_id(memory_task.id).status == "done"


def test_in_memory_update_nonexistent_task(memory_repository):
    task = Task("External Task", "Not saved", "high")
    task.id = 999

    assert memory_repository.update(task) is False


def test_in_memory_update_task_without_id(memory_repository):
    task = Task("Task", "Description", "high")

    assert memory_repository.update(task) is False


def test_in_memory_delete_task(memory_repository, memory_task):
    memory_repository.save(memory_task, 1)

    assert memory_repository.delete(memory_task.id) is True
    assert memory_repository.get_all() == []


def test_in_memory_delete_nonexistent_task(memory_repository):
    assert memory_repository.delete(999) is False


def test_in_memory_delete_task_with_invalid_id(memory_repository):
    with pytest.raises(
        ValueError,
        match="Task ID must be a positive integer",
    ):
        memory_repository.delete(None)


@pytest.mark.parametrize("invalid_project_id", [0, -1, "1", True])
def test_in_memory_save_invalid_project_id(
    memory_repository,
    memory_task,
    invalid_project_id,
):
    with pytest.raises(
        ValueError,
        match="Project ID must be a positive integer",
    ):
        memory_repository.save(memory_task, invalid_project_id)


@pytest.mark.parametrize("invalid_task", [None, "not a task", 123])
def test_in_memory_save_invalid_task(memory_repository, invalid_task):
    with pytest.raises(
        ValueError,
        match="Task must be a Task instance",
    ):
        memory_repository.save(invalid_task, 1)
