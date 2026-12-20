
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.services.project import ProjectService
from app.core.exceptions import NotFoundException


@pytest.fixture
def project_service(monkeypatch):
    # Подменяем настоящую сессию БД
    session = AsyncMock()

    # Подменяем настоящий репозиторий
    project_repo = AsyncMock()

    # При создании ProjectService вместо настоящего
    # ProjectRepository будет использоваться наш mock
    monkeypatch.setattr(
        "app.services.project.ProjectRepository",
        lambda session: project_repo
    )

    service = ProjectService(session)

    return service, project_repo, session


@pytest.fixture
def project():
    return SimpleNamespace(
        id=1,
        owner_id=10,
        name="Test project",
        description="Test description"
    )


# 1. Проект найден
@pytest.mark.asyncio
async def test_get_project_returns_project(project_service, project):
    service, repo, session = project_service

    repo.get_by_id.return_value = project

    result = await service.get_project(project_id=1)

    assert result is project
    repo.get_by_id.assert_awaited_once_with(1)


# 2. Проект не найден
@pytest.mark.asyncio
async def test_get_project_raises_not_found(project_service,project):
    service, repo, session = project_service

    repo.get_by_id.return_value = None

    with pytest.raises(NotFoundException, match="Project not found"):
        await service.get_project(project_id=999)

    repo.get_by_id.assert_awaited_once_with(999)


# 3. Получение проектов пользователя
@pytest.mark.asyncio
async def test_get_user_projects(project_service, project):
    service, repo, session = project_service

    expected_projects = [project]
    repo.get_by_owner.return_value = expected_projects

    result = await service.get_user_projects(
        owner_id=10,
        limit=20,
        offset=0
    )

    assert result == expected_projects

    repo.get_by_owner.assert_awaited_once_with(
        owner_id=10,
        limit=20,
        offset=0
    )


# 4. Создание проекта
@pytest.mark.asyncio
async def test_create_project(project_service, project):
    service, repo, session = project_service

    repo.create.return_value = project

    result = await service.create_project(
        owner_id=10,
        name="Test project",
        description="Test description"
    )

    assert result is project

    repo.create.assert_awaited_once_with(
        owner_id=10,
        name="Test project",
        description="Test description"
    )

    session.commit.assert_awaited_once()
