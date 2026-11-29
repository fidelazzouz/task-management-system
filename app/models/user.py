from app.models.project import Project


class User:

    def __init__(self, username, email, user_id=None):

        if not isinstance(username, str) or not username.strip():
            raise ValueError("Username cannot be empty")

        if not isinstance(email, str) or not email.strip():
            raise ValueError("Email cannot be empty")

        if user_id is not None:
            if (
                isinstance(user_id, bool)
                or not isinstance(user_id, int)
                or user_id <= 0
            ):
                raise ValueError("User ID must be a positive integer or None")

        self.username = username
        self.email = email
        self.id = user_id
        self.projects = []

    def update_email(self, new_email):

        if not isinstance(new_email, str) or not new_email.strip():
            raise ValueError("Email cannot be empty")

        self.email = new_email

    def add_project(self, project):

        if not isinstance(project, Project):
            raise ValueError("Project must be a Project instance")

        if project not in self.projects:
            self.projects.append(project)
