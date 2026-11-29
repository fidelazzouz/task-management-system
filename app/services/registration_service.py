import logging

from app.models.user import User

logger = logging.getLogger(__name__)


class RegistrationService:

    def __init__(self, repository):

        if repository is None:
            raise ValueError("Repository cannot be None")

        self.repository = repository

    def register(self, user):

        if not isinstance(user, User):
            raise ValueError("User must be a User instance")
        
        saved = self.repository.save(user)

        if not saved:
            logger.warning("Failed to register user: %s", user.username)
            return False

        logger.info("User registered successfully: %s", user.username)

        return True
