import pytest

from app.models.user import User
from app.models.project import Project


@pytest.fixture
def user():
    return User("fidel", "fidel@example.com")


def test_user_username(user):
    assert user.username == "fidel"


def test_user_email(user):
    assert user.email == "fidel@example.com"


def test_user_initial_projects(user):
    assert user.projects == []


@pytest.mark.parametrize("username", ["", "   ", None, 123])
def test_invalid_username(username):
    with pytest.raises(ValueError, match="Username cannot be empty"):
        User(username, "fidel@example.com")


@pytest.mark.parametrize("email", ["", "   ", None, 123])
def test_invalid_email(email):
    with pytest.raises(ValueError, match="Email cannot be empty"):
        User("fidel", email)


def test_update_email(user):
    user.update_email("new@example.com")
    assert user.email == "new@example.com"


@pytest.mark.parametrize("email", ["", "   ", None, 123])
def test_update_email_invalid(email, user):
    with pytest.raises(ValueError, match="Email cannot be empty"):
        user.update_email(email)


def test_add_project(user):
    project = Project(
        "Test Project",
        "Testing project",
        user_id=1,
    )

    user.add_project(project)

    assert project in user.projects
    assert len(user.projects) == 1


def test_add_duplicate_project(user):
    project = Project(
        "Test Project",
        "Testing project",
        user_id=1,
    )

    user.add_project(project)
    user.add_project(project)

    assert len(user.projects) == 1


@pytest.mark.parametrize("invalid_project", [None, "not a project", 123])
def test_add_invalid_project(user, invalid_project):
    with pytest.raises(
        ValueError,
        match="Project must be a Project instance",
    ):
        user.add_project(invalid_project)
