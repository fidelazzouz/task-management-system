import logging

from app.models.project import Project

logger = logging.getLogger(__name__)


class ProjectService:

    def __init__(self, repository):

        if repository is None:
            raise ValueError("Repository cannot be None")

        self.repository = repository

    @staticmethod
    def _validate_id(value, name):

        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{name} must be a positive integer")

    def create_project(self, project):

        if not isinstance(project, Project):
            raise ValueError("Project must be a Project instance")

        self._validate_id(project.user_id, "User ID")

        saved = self.repository.save(project)

        if not saved:
            logger.warning("Failed to create project: %s", project.name)
            return False

        logger.info("Project created successfully: %s", project.name)
        return True

    def get_project_by_id(self, project_id):

        self._validate_id(project_id, "Project ID")

        return self.repository.get_by_id(project_id)

    def get_projects_by_user_id(self, user_id):

        self._validate_id(user_id, "User ID")

        return self.repository.get_by_user_id(user_id)

    def get_all_projects(self):

        return self.repository.get_all()

    def delete_project(self, project_id):

        self._validate_id(project_id, "Project ID")

        deleted = self.repository.delete(project_id)

        if not deleted:
            logger.warning("Project not found: %s", project_id)
            return False

        logger.info("Project deleted successfully: %s", project_id)
        return True
