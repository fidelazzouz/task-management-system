import logging

logger = logging.getLogger(__name__)


class ProjectService:

    def __init__(self):
        self.projects = []

    def create_project(self, project):
        if project is None:
            raise ValueError("Project cannot be None")

        if project in self.projects:
            logger.warning("Project already exists: %s", project.name)
            return False

        self.projects.append(project)

        logger.info("Project created successfully: %s", project.name)
        return True

    def add_task_to_project(self, project, task):
        if project not in self.projects:
            raise ValueError("Project does not exist in this service")

        if task is None:
            raise ValueError("Task cannot be None")

        project.add_task(task)

        logger.info("Task '%s' added to project '%s'", task.title, project.name)

        return True

    def delete_project(self, project):
        if project is None:
            raise ValueError("Project cannot be None")

        if project not in self.projects:
            logger.warning("Project not found: %s", project.name)
            return False

        self.projects.remove(project)

        logger.info("Project deleted successfully: %s", project.name)
        return True

    def get_all_projects(self):
        return self.projects.copy()
