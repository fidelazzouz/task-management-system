import pytest

from app.models.task import Task
from app.database.connection import create_tasks_table

from app.repositories.task_repository import (
    SQLiteTaskRepository,
    InMemoryTaskRepository,
)


@pytest.fixture
def memory_repository():
    return InMemoryTaskRepository()


@pytest.fixture
def memory_task():
    return Task("Learn Python", "Practice repositories", "high")


@pytest.fixture
def database_path(tmp_path):
    return str(tmp_path / "test_tasks.db")


@pytest.fixture
def repository(database_path):
    create_tasks_table(database_path)
    return SQLiteTaskRepository(database_path)


@pytest.fixture
def task():
    return Task("Learn SQLite", "Integrate SQLite with Python", "high")


def test_save_task(repository, task):
    saved_task = repository.save(task)

    assert saved_task.id is not None
    assert saved_task.id > 0


def test_get_all_tasks(repository, task):
    repository.save(task)

    tasks = repository.get_all()

    assert len(tasks) == 1
    assert tasks[0].title == "Learn SQLite"
    assert tasks[0].description == "Integrate SQLite with Python"
    assert tasks[0].priority == "high"
    assert tasks[0].status == "todo"
    assert tasks[0].id == task.id


def test_update_task(repository, task):
    repository.save(task)
    task.update_status("in_progress")

    result = repository.update(task)

    assert result is True

    updated_tasks = repository.get_all()
    assert updated_tasks[0].status == "in_progress"


def test_update_nonexistent_task(repository, task):
    task.id = 999

    result = repository.update(task)

    assert result is False


def test_update_task_without_id(repository, task):
    with pytest.raises(ValueError, match="Cannot update a task without an ID"):
        repository.update(task)


def test_delete_task(repository, task):
    repository.save(task)

    result = repository.delete(task.id)

    assert result is True
    assert repository.get_all() == []


def test_delete_nonexistent_task(repository):
    result = repository.delete(999)

    assert result is False


def test_delete_task_without_id(repository):
    with pytest.raises(ValueError, match="Cannot delete a task without an ID"):
        repository.delete(None)


def test_save_multiple_tasks(repository):
    task1 = Task("Task 1", "Description 1", "high")
    task2 = Task("Task 2", "Description 2", "medium")

    repository.save(task1)
    repository.save(task2)

    tasks = repository.get_all()

    assert len(tasks) == 2
    assert task1.id != task2.id


def test_task_persistence(repository, database_path, task):
    repository.save(task)

    new_repository = SQLiteTaskRepository(database_path)
    tasks = new_repository.get_all()

    assert len(tasks) == 1
    assert tasks[0].title == "Learn SQLite"
    assert tasks[0].id == task.id


def test_save_none_task(repository):
    with pytest.raises(ValueError, match="Task cannot be None"):
        repository.save(None)


def test_get_all_tasks_empty(repository):
    assert repository.get_all() == []


def test_in_memory_save_task(memory_repository, memory_task):
    result = memory_repository.save(memory_task)

    assert result is memory_task
    assert memory_task.id == 1
    assert len(memory_repository.tasks) == 1


def test_in_memory_save_none_task(memory_repository):
    with pytest.raises(ValueError, match="Task cannot be None"):
        memory_repository.save(None)


def test_in_memory_get_all_returns_copy(memory_repository, memory_task):
    memory_repository.save(memory_task)

    tasks = memory_repository.get_all()
    tasks.clear()

    assert len(memory_repository.tasks) == 1


def test_in_memory_update_task(memory_repository, memory_task):
    memory_repository.save(memory_task)
    memory_task.update_status("done")

    result = memory_repository.update(memory_task)

    assert result is True
    assert memory_repository.tasks[0].status == "done"


def test_in_memory_update_task_without_id(memory_repository):
    task = Task("Test", "Description", "high")

    with pytest.raises(ValueError, match="Task must have a valid ID"):
        memory_repository.update(task)


def test_in_memory_update_nonexistent_task(memory_repository):
    task = Task("Test", "Description", "high")
    task.id = 999

    assert memory_repository.update(task) is False


def test_in_memory_delete_task(memory_repository, memory_task):
    memory_repository.save(memory_task)

    result = memory_repository.delete(memory_task.id)

    assert result is True
    assert memory_repository.get_all() == []


def test_in_memory_delete_without_id(memory_repository):
    with pytest.raises(ValueError, match="Cannot delete a task without an ID"):
        memory_repository.delete(None)


def test_in_memory_delete_nonexistent_task(memory_repository):
    assert memory_repository.delete(999) is False
