import pytest

from app.models.task import Task, InvalidTaskStatusError
from app.services.task_service import TaskService
from app.repositories import InMemoryTaskRepository


@pytest.fixture
def service():
    repository = InMemoryTaskRepository()
    return TaskService(repository)


@pytest.fixture
def task():
    return Task(
        title="Learn Pytest",
        description="Study Unit Testing",
        priority="high",
    )


def test_create_task(service, task):
    result = service.create_task(task)

    assert result is True
    assert task.id is not None
    assert task in service.get_all_tasks()


def test_create_duplicate_task(service, task):
    service.create_task(task)

    result = service.create_task(task)

    assert result is False
    assert len(service.get_all_tasks()) == 1


def test_create_none_task(service):
    with pytest.raises(ValueError, match="Task cannot be None"):
        service.create_task(None)


def test_update_task_status(service, task):
    service.create_task(task)

    result = service.update_task_status(task, "in_progress")

    assert result is True
    assert task.status == "in_progress"


def test_update_task_status_invalid(service, task):
    service.create_task(task)

    with pytest.raises(InvalidTaskStatusError):
        service.update_task_status(task, "invalid")

    assert task.status == "todo"


def test_update_task_not_in_service(service, task):
    with pytest.raises(ValueError, match="Task must have a valid ID"):
        service.update_task_status(task, "done")


def test_delete_task(service, task):
    service.create_task(task)

    result = service.delete_task(task)

    assert result is True
    assert len(service.get_all_tasks()) == 0


def test_delete_task_not_found(service, task):
    task.id = 999

    result = service.delete_task(task)

    assert result is False


def test_get_all_tasks(service):
    task1 = Task("Task 1", "Description 1", "high")
    task2 = Task("Task 2", "Description 2", "medium")

    service.create_task(task1)
    service.create_task(task2)

    tasks = service.get_all_tasks()

    assert len(tasks) == 2
    assert task1 in tasks
    assert task2 in tasks


def test_get_all_tasks_returns_copy(service, task):
    service.create_task(task)

    tasks = service.get_all_tasks()
    tasks.clear()

    assert len(service.get_all_tasks()) == 1


def test_update_task_not_found_in_repository(service):
    task = Task("External Task", "Not saved", "high")
    task.id = 999

    with pytest.raises(ValueError, match="Task does not exist in repository"):
        service.update_task_status(task, "done")

    assert task.status == "todo"


def test_delete_task_without_id(service, task):
    with pytest.raises(ValueError, match="Task must have a valid ID"):
        service.delete_task(task)


def test_task_service_without_repository():
    with pytest.raises(ValueError, match="Repository cannot be None"):
        TaskService(None)
