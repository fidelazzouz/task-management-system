import logging

from app.models.task import InvalidTaskStatusError

logger = logging.getLogger(__name__)


class TaskService:

    def __init__(self, repository):
        if repository is None:
            raise ValueError("Repository cannot be None")

        self.repository = repository

    def create_task(self, task):
        if task is None:
            raise ValueError("Task cannot be None")

        tasks = self.repository.get_all()

        if any(existing.id == task.id and task.id is not None for existing in tasks):
            logger.warning("Task already exists: %s", task.title)
            return False

        self.repository.save(task)

        logger.info("Task created successfully: %s", task.title)
        return True

    def update_task_status(self, task, status):
        if task is None or task.id is None:
            raise ValueError("Task must have a valid ID")

        old_status = task.status

        try:
            task.update_status(status)

            updated = self.repository.update(task)

            if not updated:
                task.status = old_status
                raise ValueError("Task does not exist in repository")

            logger.info(
                "Task '%s' status updated to '%s'",
                task.title,
                status
            )

            return True

        except InvalidTaskStatusError:
            logger.exception("Failed to update task status")
            raise

    def delete_task(self, task):
        if task is None or task.id is None:
            raise ValueError("Task must have a valid ID")

        deleted = self.repository.delete(task.id)

        if not deleted:
            logger.warning("Task not found: %s", task.title)
            return False

        logger.info("Task deleted successfully: %s", task.title)
        return True

    def get_all_tasks(self):
        return self.repository.get_all()
