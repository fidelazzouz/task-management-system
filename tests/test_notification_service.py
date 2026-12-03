import logging
import pytest

from app.models.user import User
from app.services.notification_service import NotificationService


@pytest.fixture
def service():
    return NotificationService()


@pytest.fixture
def user():
    return User("fidel", "fidel@example.com")


def test_send_welcome_email(service, user, caplog):
    with caplog.at_level(logging.INFO):
        result = service.send_welcome_email(user)

    assert result is True
    assert "Welcome email notification prepared for: fidel@example.com" in caplog.text


@pytest.mark.parametrize("invalid_user", [None, "not a user", 123])
def test_send_welcome_email_invalid_user(service, invalid_user):
    with pytest.raises(
        ValueError,
        match="User must be a User instance",
    ):
        service.send_welcome_email(invalid_user)


def test_send_welcome_email_invalid_email(service):
    user = User("fidel", "fidel@example.com")
    user.email = "   "

    with pytest.raises(
        ValueError,
        match="User must have a valid email",
    ):
        service.send_welcome_email(user)
