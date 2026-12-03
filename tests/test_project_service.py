import pytest

from app.models.project import Project
from app.repositories import InMemoryProjectRepository
from app.services.project_service import ProjectService


@pytest.fixture
def repository():
    return InMemoryProjectRepository()


@pytest.fixture
def service(repository):
    return ProjectService(repository)


@pytest.fixture
def project():
    return Project(
        name="Test Project",
        description="Testing ProjectService",
        user_id=1,
    )


def test_create_project(service, project):
    result = service.create_project(project)

    assert result is True
    assert project.id is not None


def test_create_duplicate_project(service, project):
    service.create_project(project)

    result = service.create_project(project)

    assert result is False


@pytest.mark.parametrize("invalid_project", [None, "not a project", 123])
def test_create_invalid_project(service, invalid_project):
    with pytest.raises(ValueError, match="Project must be a Project instance"):
        service.create_project(invalid_project)


def test_get_project_by_id(service, project):
    service.create_project(project)

    result = service.get_project_by_id(project.id)

    assert result is project


def test_get_project_by_id_not_found(service):
    result = service.get_project_by_id(999)

    assert result is None


def test_get_projects_by_user_id(service, project):
    service.create_project(project)

    result = service.get_projects_by_user_id(1)

    assert project in result


def test_get_all_projects(service, project):
    service.create_project(project)

    result = service.get_all_projects()

    assert len(result) == 1
    assert project in result


def test_get_all_projects_returns_copy(service, project):
    service.create_project(project)

    projects = service.get_all_projects()
    projects.clear()

    assert len(service.get_all_projects()) == 1


def test_delete_project(service, project):
    service.create_project(project)

    result = service.delete_project(project.id)

    assert result is True
    assert service.get_project_by_id(project.id) is None


def test_delete_project_not_found(service):
    result = service.delete_project(999)

    assert result is False


@pytest.mark.parametrize("invalid_id", [None, 0, -1, "1", True])
def test_get_project_by_id_invalid_id(service, invalid_id):
    with pytest.raises(ValueError, match="Project ID must be a positive integer"):
        service.get_project_by_id(invalid_id)


def test_get_projects_by_invalid_user_id(service):
    with pytest.raises(ValueError, match="User ID must be a positive integer"):
        service.get_projects_by_user_id(0)


def test_delete_project_invalid_id(service):
    with pytest.raises(ValueError, match="Project ID must be a positive integer"):
        service.delete_project(0)


def test_project_service_without_repository():
    with pytest.raises(ValueError, match="Repository cannot be None"):
        ProjectService(None)
