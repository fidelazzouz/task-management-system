import logging

from app.models.task import Task, InvalidTaskStatusError

logger = logging.getLogger(__name__)


class TaskService:

    def __init__(self, repository):
        if repository is None:
            raise ValueError("Repository cannot be None")

        self.repository = repository

    @staticmethod
    def _validate_id(value, name):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{name} must be a positive integer")

    def create_task(self, task, project_id):

        if not isinstance(task, Task):
            raise ValueError("Task must be a Task instance")

        self._validate_id(project_id, "Project ID")

        if task.id is not None:
            self._validate_id(task.id, "Task ID")

            existing_task = self.repository.get_by_id(task.id)

            if existing_task is not None:
                logger.warning("Task already exists: %s", task.title)
                return False

        saved = self.repository.save(task, project_id)

        if not saved:
            logger.warning("Failed to create task: %s", task.title)
            return False

        logger.info("Task created successfully: %s", task.title)
        return True

    def get_task_by_id(self, task_id):

        self._validate_id(task_id, "Task ID")

        return self.repository.get_by_id(task_id)

    def update_task_status(self, task, status):

        if task is None:
            raise ValueError("Task cannot be None")

        self._validate_id(task.id, "Task ID")

        old_status = task.status

        try:
            task.update_status(status)

            updated = self.repository.update(task)

            if not updated:
                task.update_status(old_status)
                raise ValueError("Task does not exist in repository")

            logger.info(
                "Task '%s' status updated to '%s'",
                task.title,
                status,
            )

            return True

        except InvalidTaskStatusError:
            task.update_status(old_status)
            logger.exception("Failed to update task status")
            raise

        except Exception:
            task.update_status(old_status)
            raise

    def delete_task(self, task):

        if task is None:
            raise ValueError("Task cannot be None")

        self._validate_id(task.id, "Task ID")

        deleted = self.repository.delete(task.id)

        if not deleted:
            logger.warning("Task not found: %s", task.title)
            return False

        logger.info("Task deleted successfully: %s", task.title)
        return True

    def get_all_tasks(self, project_id=None):

        if project_id is not None:
            self._validate_id(project_id, "Project ID")

        return self.repository.get_all(project_id)
