import pytest

from app.models.user import User
from app.models.project import Project
from app.repositories import InMemoryProjectRepository
from app.services.profile_report_service import ProfileReportGenerator


@pytest.fixture
def repository():
    return InMemoryProjectRepository()


@pytest.fixture
def user():
    return User(
        "fidel",
        "fidel@example.com",
        user_id=1,
    )


@pytest.fixture
def report_generator(repository):
    return ProfileReportGenerator(repository)


@pytest.fixture
def project(repository):
    project = Project(
        "Task Management",
        "Testing project",
        user_id=1,
    )
    repository.save(project)
    return project


def test_generate_profile_report(report_generator, user, project):
    report = report_generator.generate_profile_report(user)

    assert "User Profile Report" in report
    assert "Username: fidel" in report
    assert "Email: fidel@example.com" in report
    assert "Projects: 1" in report


def test_generate_report_without_projects(report_generator, user):
    report = report_generator.generate_profile_report(user)

    assert "Projects: 0" in report


@pytest.mark.parametrize(
    "invalid_user",
    [None, object(), "not a user", 123],
)
def test_generate_report_with_invalid_user(
    report_generator,
    invalid_user,
):
    with pytest.raises(
        ValueError,
        match="User must be a User instance",
    ):
        report_generator.generate_profile_report(invalid_user)


def test_generate_report_without_repository():
    with pytest.raises(ValueError, match="Repository cannot be None"):
        ProfileReportGenerator(None)


def test_generate_report_with_invalid_user_id(report_generator):
    user = User("fidel", "fidel@example.com")

    with pytest.raises(ValueError):
        report_generator.generate_profile_report(user)
