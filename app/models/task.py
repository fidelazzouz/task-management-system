class InvalidTaskStatusError(ValueError):
    pass


class Task:

    ALLOWED_STATUSES = ("todo", "in_progress", "done")
    ALLOWED_PRIORITIES = ("low", "medium", "high")

    def __init__(self, title, description, priority, task_id=None):

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Task title cannot be empty")

        if description is not None and not isinstance(description, str):
            raise ValueError("Task description must be a string or None")

        if not isinstance(priority, str) or priority not in self.ALLOWED_PRIORITIES:
            raise ValueError("Invalid task priority")

        if task_id is not None and (
            isinstance(task_id, bool) or not isinstance(task_id, int) or task_id <= 0
        ):
            raise ValueError("Task ID must be a positive integer or None")

        self.id = task_id
        self.title = title
        self.description = description
        self.priority = priority
        self.status = "todo"

    def update_status(self, new_status):

        if not isinstance(new_status, str) or new_status not in self.ALLOWED_STATUSES:
            raise InvalidTaskStatusError(
                f"Invalid status: '{new_status}'. "
                f"Allowed statuses are: {self.ALLOWED_STATUSES}"
            )

        self.status = new_status

    def __str__(self):
        return (
            f"Task: {self.title}\n"
            f"Description: {self.description}\n"
            f"Priority: {self.priority}\n"
            f"Status: {self.status}"
        )
