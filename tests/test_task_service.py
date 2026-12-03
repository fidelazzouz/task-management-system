import pytest

from app.models.task import Task, InvalidTaskStatusError
from app.services.task_service import TaskService
from app.repositories import InMemoryTaskRepository


@pytest.fixture
def repository():
    return InMemoryTaskRepository()


@pytest.fixture
def service(repository):
    return TaskService(repository)


@pytest.fixture
def task():
    return Task(
        title="Learn Pytest",
        description="Study Unit Testing",
        priority="high",
    )


@pytest.fixture
def project_id():
    return 1


def test_create_task(service, task, project_id):
    result = service.create_task(task, project_id)

    assert result is True
    assert task.id is not None
    assert task in service.get_all_tasks()


def test_create_duplicate_task(service, task, project_id):
    service.create_task(task, project_id)

    result = service.create_task(task, project_id)

    assert result is False
    assert len(service.get_all_tasks()) == 1


def test_create_invalid_task(service):
    with pytest.raises(ValueError, match="Task must be a Task instance"):
        service.create_task(None, 1)


@pytest.mark.parametrize("invalid_project_id", [None, 0, -1, "1", True])
def test_create_task_with_invalid_project_id(service, task, invalid_project_id):
    with pytest.raises(ValueError, match="Project ID must be a positive integer"):
        service.create_task(task, invalid_project_id)


def test_update_task_status(service, task, project_id):
    service.create_task(task, project_id)

    result = service.update_task_status(task, "in_progress")

    assert result is True
    assert task.status == "in_progress"


def test_update_task_status_invalid(service, task, project_id):
    service.create_task(task, project_id)

    with pytest.raises(InvalidTaskStatusError):
        service.update_task_status(task, "invalid")

    assert task.status == "todo"


def test_update_task_without_id(service, task):
    with pytest.raises(ValueError, match="Task ID must be a positive integer"):
        service.update_task_status(task, "done")


def test_update_task_not_found_in_repository(service):
    task = Task("External Task", "Not saved", "high")
    task.id = 999

    with pytest.raises(ValueError, match="Task does not exist in repository"):
        service.update_task_status(task, "done")

    assert task.status == "todo"


def test_delete_task(service, task, project_id):
    service.create_task(task, project_id)

    result = service.delete_task(task)

    assert result is True
    assert service.get_all_tasks() == []


def test_delete_task_not_found(service):
    task = Task("External Task", "Not saved", "high")
    task.id = 999

    result = service.delete_task(task)

    assert result is False


def test_delete_task_without_id(service, task):
    with pytest.raises(ValueError, match="Task ID must be a positive integer"):
        service.delete_task(task)


def test_get_task_by_id(service, task, project_id):
    service.create_task(task, project_id)

    result = service.get_task_by_id(task.id)

    assert result is task


def test_get_task_by_id_not_found(service):
    assert service.get_task_by_id(999) is None


@pytest.mark.parametrize("invalid_task_id", [None, 0, -1, "1", True])
def test_get_task_by_id_invalid_id(service, invalid_task_id):
    with pytest.raises(ValueError, match="Task ID must be a positive integer"):
        service.get_task_by_id(invalid_task_id)


def test_get_all_tasks(service, project_id):
    task1 = Task("Task 1", "Description 1", "high")
    task2 = Task("Task 2", "Description 2", "medium")

    service.create_task(task1, project_id)
    service.create_task(task2, project_id)

    tasks = service.get_all_tasks()

    assert len(tasks) == 2
    assert task1 in tasks
    assert task2 in tasks


def test_get_all_tasks_by_project_id(service):
    task1 = Task("Task 1", "Description 1", "high")
    task2 = Task("Task 2", "Description 2", "medium")

    service.create_task(task1, 1)
    service.create_task(task2, 2)

    tasks = service.get_all_tasks(project_id=1)

    assert tasks == [task1]


def test_get_all_tasks_returns_copy(service, task, project_id):
    service.create_task(task, project_id)

    tasks = service.get_all_tasks()
    tasks.clear()

    assert len(service.get_all_tasks()) == 1


@pytest.mark.parametrize("invalid_project_id", [0, -1, "1", True])
def test_get_all_tasks_with_invalid_project_id(service, invalid_project_id):
    with pytest.raises(ValueError, match="Project ID must be a positive integer"):
        service.get_all_tasks(project_id=invalid_project_id)


def test_task_service_without_repository():
    with pytest.raises(ValueError, match="Repository cannot be None"):
        TaskService(None)
