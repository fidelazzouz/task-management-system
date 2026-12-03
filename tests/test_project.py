import pytest

from app.models.project import Project
from app.models.task import Task


@pytest.fixture
def project():
    return Project(
        "My Project",
        "Testing Project",
        user_id=1,
    )


def test_project_name(project):
    assert project.name == "My Project"


def test_project_description(project):
    assert project.description == "Testing Project"


def test_project_initial_tasks(project):
    assert project.tasks == []


def test_project_user_id(project):
    assert project.user_id == 1


@pytest.mark.parametrize("name", ["", "   ", None, 123])
def test_invalid_project_name(name):
    with pytest.raises(ValueError, match="Project name cannot be empty"):
        Project(name, "Testing Project", user_id=1)


@pytest.mark.parametrize("description", ["", "   ", None, 123, True])
def test_invalid_project_description(description):
    with pytest.raises(ValueError, match="Project description"):
        Project("My Project", description, user_id=1)


@pytest.mark.parametrize("invalid_user_id", [None, 0, -1, "1", True])
def test_invalid_user_id(invalid_user_id):
    with pytest.raises(ValueError, match="User ID must be a positive integer"):
        Project("My Project", "Testing Project", user_id=invalid_user_id)


@pytest.mark.parametrize("invalid_project_id", [0, -1, "1", True])
def test_invalid_project_id(invalid_project_id):
    with pytest.raises(ValueError, match="Project ID must be a positive integer"):
        Project(
            "My Project",
            "Testing Project",
            project_id=invalid_project_id,
            user_id=1,
        )


def test_add_task(project):
    task = Task("Learn Python", "Study Python", "high")

    project.add_task(task)

    assert task in project.tasks
    assert len(project.tasks) == 1


@pytest.mark.parametrize("invalid_task", [None, "not a task", 123])
def test_add_invalid_task(project, invalid_task):
    with pytest.raises(
        ValueError,
        match="Task must be a Task instance",
    ):
        project.add_task(invalid_task)


def test_add_duplicate_task(project):
    task = Task("Learn Python", "Study Python", "high")

    project.add_task(task)
    project.add_task(task)

    assert len(project.tasks) == 1


def test_remove_task(project):
    task = Task("Learn Python", "Study Python", "high")

    project.add_task(task)
    project.remove_task(task)

    assert task not in project.tasks
    assert len(project.tasks) == 0


def test_remove_nonexistent_task(project):
    task = Task("Learn Python", "Study Python", "high")

    with pytest.raises(ValueError):
        project.remove_task(task)

    assert project.tasks == []


def test_get_tasks(project):
    task = Task("Learn Python", "Study Python", "high")

    project.add_task(task)

    assert project.get_tasks() == [task]


def test_get_tasks_returns_copy(project):
    task = Task("Learn Python", "Study Python", "high")

    project.add_task(task)

    tasks = project.get_tasks()
    tasks.clear()

    assert len(project.tasks) == 1
