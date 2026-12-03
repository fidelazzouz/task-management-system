import pytest
from unittest.mock import Mock

from app.models.user import User
from app.services.registration_service import RegistrationService


@pytest.fixture
def repository():
    return Mock()


@pytest.fixture
def service(repository):
    return RegistrationService(repository)


@pytest.fixture
def user():
    return User("fidel", "fidel@example.com")


def test_register_user(service, repository, user):
    repository.save.return_value = True

    result = service.register(user)

    assert result is True
    repository.save.assert_called_once_with(user)


def test_register_user_failure(service, repository, user):
    repository.save.return_value = False

    result = service.register(user)

    assert result is False
    repository.save.assert_called_once_with(user)


@pytest.mark.parametrize("invalid_user", [None, "not a user", 123])
def test_register_invalid_user(service, repository, invalid_user):
    with pytest.raises(
        ValueError,
        match="User must be a User instance",
    ):
        service.register(invalid_user)

    repository.save.assert_not_called()


def test_registration_service_without_repository():
    with pytest.raises(ValueError, match="Repository cannot be None"):
        RegistrationService(None)
