import pytest

from app.models.task import Task, InvalidTaskStatusError


def test_task_initial_status():
    task = Task("Learn Python", "Study Unit Testing", "high")

    assert task.status == "todo"


def test_task_initial_title():
    task = Task(
        title="Learn OOP",
        description="Study Object Oriented Programming",
        priority="medium",
    )

    assert task.title == "Learn OOP"


def test_task_initial_priority():
    task = Task(
        title="Learn OOP",
        description="Study Object Oriented Programming",
        priority="high",
    )

    assert task.priority == "high"


def test_task_initial_id():
    task = Task("Learn Python", "Study Testing", "high", task_id=5)

    assert task.id == 5


def test_task_default_id():
    task = Task("Learn Python", "Study Testing", "high")

    assert task.id is None


def test_empty_title():
    with pytest.raises(ValueError, match="Task title cannot be empty"):
        Task(
            title="",
            description="Testing empty title",
            priority="high",
        )


@pytest.mark.parametrize("title", [None, 123, True])
def test_invalid_title_type(title):
    with pytest.raises(ValueError, match="Task title cannot be empty"):
        Task(title, "Description", "high")


def test_task_description_can_be_none():
    task = Task("Test", None, "high")

    assert task.description is None


@pytest.mark.parametrize("description", [123, True])
def test_invalid_description(description):
    with pytest.raises(
        ValueError,
        match="Task description must be a string or None",
    ):
        Task("Test", description, "high")


@pytest.mark.parametrize("priority", ["urgent", "critical", "normal", None, 123])
def test_invalid_priorities(priority):
    with pytest.raises(ValueError, match="Invalid task priority"):
        Task(
            title="Test",
            description="Testing invalid priority",
            priority=priority,
        )


@pytest.mark.parametrize("task_id", [0, -1, True, "5", 1.5])
def test_invalid_task_id(task_id):
    with pytest.raises(
        ValueError,
        match="Task ID must be a positive integer or None",
    ):
        Task("Test", "Description", "high", task_id=task_id)


@pytest.mark.parametrize("status", ["todo", "in_progress", "done"])
def test_valid_status_update(status):
    task = Task("Test", "Description", "high")

    task.update_status(status)

    assert task.status == status


@pytest.mark.parametrize("status", ["invalid", None, 123, True])
def test_invalid_status_update(status):
    task = Task("Test", "Description", "high")

    with pytest.raises(InvalidTaskStatusError):
        task.update_status(status)

    assert task.status == "todo"


def test_task_string_representation():
    task = Task("Learn Python", "Study Unit Testing", "high")

    result = str(task)

    assert "Task: Learn Python" in result
    assert "Description: Study Unit Testing" in result
    assert "Priority: high" in result
    assert "Status: todo" in result
