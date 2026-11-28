import pytest

from app.models.project import Project
from app.models.task import Task


@pytest.fixture
def project():
    return Project("My Project", "Testing Project")


def test_project_name(project):
    assert project.name == "My Project"


def test_project_description(project):
    assert project.description == "Testing Project"


def test_project_initial_tasks(project):
    assert project.tasks == []


@pytest.mark.parametrize("name", ["", "   ", None, 123])
def test_invalid_project_name(name):
    with pytest.raises(ValueError, match="Project name cannot be empty"):
        Project(name, "Testing Project")


@pytest.mark.parametrize("description", [None, 123, True])
def test_invalid_project_description(description):
    with pytest.raises(ValueError, match="Project description must be a string"):
        Project("My Project", description)


def test_add_task(project):
    task = Task("Learn Python", "Study Python", "high")

    project.add_task(task)

    assert task in project.tasks
    assert len(project.tasks) == 1


def test_add_none_task(project):
    with pytest.raises(ValueError, match="Task cannot be None"):
        project.add_task(None)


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
