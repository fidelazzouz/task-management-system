class User:

    def __init__(self, username, email):

        if not isinstance(username, str) or not username.strip():
            raise ValueError("Username cannot be empty")

        if not isinstance(email, str) or not email.strip():
            raise ValueError("Email cannot be empty")

        self.username = username
        self.email = email
        self.projects = []

    def update_email(self, new_email):

        if not isinstance(new_email, str) or not new_email.strip():
            raise ValueError("Email cannot be empty")

        self.email = new_email

    def add_project(self, project):

        if project is None:
            raise ValueError("Project cannot be None")

        if project not in self.projects:
            self.projects.append(project)
