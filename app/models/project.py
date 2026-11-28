class Project:

    def __init__(self, name, description):

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Project name cannot be empty")

        if not isinstance(description, str):
            raise ValueError("Project description must be a string")

        self.name = name
        self.description = description
        self.tasks = []

    def add_task(self, task):

        if task is None:
            raise ValueError("Task cannot be None")

        if task not in self.tasks:
            self.tasks.append(task)

    def remove_task(self, task):

        if task in self.tasks:
            self.tasks.remove(task)

    def get_tasks(self):
        return self.tasks.copy()
