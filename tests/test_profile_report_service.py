import pytest

from app.models.user import User
from app.models.project import Project
from app.services.profile_report_service import ProfileReportGenerator


@pytest.fixture
def user():
    user = User("fidel", "fidel@example.com")
    user.add_project(Project("Task Management", "Testing project"))
    return user


@pytest.fixture
def report_generator():
    return ProfileReportGenerator()


def test_generate_profile_report(report_generator, user):
    report = report_generator.generate_profile_report(user)

    assert "User Profile Report" in report
    assert "Username: fidel" in report
    assert "Email: fidel@example.com" in report
    assert "Projects: 1" in report


def test_generate_report_without_projects(report_generator):
    user = User("test", "test@example.com")

    report = report_generator.generate_profile_report(user)

    assert "Projects: 0" in report


def test_generate_report_with_none_user(report_generator):
    with pytest.raises(ValueError, match="User cannot be None"):
        report_generator.generate_profile_report(None)


@pytest.mark.parametrize(
    "invalid_user",
    [
        object(),
        {"username": "fidel", "email": "fidel@example.com"},
    ],
)
def test_generate_report_with_invalid_user(report_generator, invalid_user):
    with pytest.raises(ValueError, match="Invalid user object"):
        report_generator.generate_profile_report(invalid_user)


def test_generate_report_without_projects_attribute(report_generator):
    user = type(
        "InvalidUser",
        (),
        {
            "username": "fidel",
            "email": "fidel@example.com",
        },
    )()

    with pytest.raises(ValueError, match="User must have a projects attribute"):
        report_generator.generate_profile_report(user)
