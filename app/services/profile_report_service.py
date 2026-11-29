from app.models.user import User


class ProfileReportGenerator:

    def __init__(self, project_repository):

        if project_repository is None:
            raise ValueError("Project repository cannot be None")

        self.project_repository = project_repository

    def generate_profile_report(self, user):

        if not isinstance(user, User):
            raise ValueError("User must be a User instance")

        if not isinstance(user.username, str) or not user.username.strip():
            raise ValueError("User must have a valid username")

        if not isinstance(user.email, str) or not user.email.strip():
            raise ValueError("User must have a valid email")

        if isinstance(user.id, bool) or not isinstance(user.id, int) or user.id <= 0:
            raise ValueError("User must have a valid ID")

        projects = self.project_repository.get_by_user_id(user.id)

        report = (
            "User Profile Report\n"
            "-------------------\n"
            f"Username: {user.username}\n"
            f"Email: {user.email}\n"
            f"Projects: {len(projects)}"
        )

        return report
