from app.models.task import Task


class Project:

    def __init__(self, name, description, project_id=None, user_id=None):

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Project name cannot be empty")

        if not isinstance(description, str) or not description.strip():
            raise ValueError("Project description cannot be empty")

        if project_id is not None:
            if (
                isinstance(project_id, bool)
                or not isinstance(project_id, int)
                or project_id <= 0
            ):
                raise ValueError("Project ID must be a positive integer or None")

        if user_id is not None:
            if (
                isinstance(user_id, bool)
                or not isinstance(user_id, int)
                or user_id <= 0
            ):
                raise ValueError("User ID must be a positive integer or None")

        self.id = project_id
        self.user_id = user_id
        self.name = name
        self.description = description
        self.tasks = []

    def add_task(self, task):

        if not isinstance(task, Task):
            raise ValueError("Task must be a Task instance")

        if task not in self.tasks:
            self.tasks.append(task)

    def remove_task(self, task):

        if task not in self.tasks:
            raise ValueError("Task does not exist in project")

        self.tasks.remove(task)

    def get_tasks(self):

        return self.tasks.copy()
