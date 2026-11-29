import logging

from app.models.user import User

logger = logging.getLogger(__name__)


class NotificationService:

    def send_welcome_email(self, user):

        if not isinstance(user, User):
            raise ValueError("User must be a User instance")

        if not isinstance(user.email, str) or not user.email.strip():
            raise ValueError("User must have a valid email")
            
        logger.info(
            "Welcome email notification prepared for: %s",
            user.email,
        )

        return True
