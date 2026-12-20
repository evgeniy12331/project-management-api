
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.services.task import TaskService
from app.core.exceptions import NotFoundException, ForbiddenException


@pytest.fixture
def service(monkeypatch):
    # Подменяем репозитории, чтобы тесты не обращались к БД.
    task_repo = AsyncMock()
    project_repo = AsyncMock()
    session = AsyncMock()

    monkeypatch.setattr(
        "app.services.task.TaskRepository",
        lambda session: task_repo,
    )
    monkeypatch.setattr(
        "app.services.task.ProjectRepository",
        lambda session: project_repo,
    )

    service = TaskService(session)

    return service, task_repo, project_repo, session


@pytest.mark.asyncio
async def test_get_task_success(service):
    service, task_repo, project_repo, session = service

    task = SimpleNamespace(id=1, project_id=10)
    project = SimpleNamespace(id=10, owner_id=5)

    task_repo.get_by_id.return_value = task
    project_repo.get_by_id.return_value = project

    result = await service.get_task(task_id=1, user_id=5)

    assert result is task
    task_repo.get_by_id.assert_awaited_once_with(1)
    project_repo.get_by_id.assert_awaited_once_with(10)


@pytest.mark.asyncio
async def test_get_task_not_found(service):
    service, task_repo, project_repo, session = service

    task_repo.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        await service.get_task(task_id=999, user_id=5)

    project_repo.get_by_id.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_task_forbidden(service):
    service, task_repo, project_repo, session = service

    task = SimpleNamespace(id=1, project_id=10)
    project = SimpleNamespace(id=10, owner_id=100)

    task_repo.get_by_id.return_value = task
    project_repo.get_by_id.return_value = project

    with pytest.raises(ForbiddenException):
        await service.get_task(task_id=1, user_id=5)


@pytest.mark.asyncio
async def test_get_project_tasks_success(service):
    service, task_repo, project_repo, session = service

    project = SimpleNamespace(id=10, owner_id=5)
    tasks = [
        SimpleNamespace(id=1),
        SimpleNamespace(id=2),
    ]

    project_repo.get_by_id.return_value = project
    task_repo.get_by_project.return_value = tasks

    result = await service.get_project_tasks(
        project_id=10,
        user_id=5,
        limit=10,
        offset=5,
    )

    assert result == tasks
    task_repo.get_by_project.assert_awaited_once_with(
        project_id=10,
        limit=10,
        offset=5,
    )


@pytest.mark.asyncio
async def test_create_task_success(service):
    service, task_repo, project_repo, session = service

    project = SimpleNamespace(id=10, owner_id=5)
    task = SimpleNamespace(id=1, title="Test task")

    project_repo.get_by_id.return_value = project
    task_repo.create.return_value = task

    result = await service.create(
        project_id=10,
        user_id=5,
        title="Test task",
        description="Description",
    )

    assert result is task

    task_repo.create.assert_awaited_once_with(
        project_id=10,
        created_by_id=5,
        title="Test task",
        description="Description",
        status="todo",
        priority="medium",
        due_date=None,
    )

    session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_task_success(service):
    service, task_repo, project_repo, session = service

    task = SimpleNamespace(id=1, project_id=10)
    project = SimpleNamespace(id=10, owner_id=5)
    updated_task = SimpleNamespace(id=1, title="Updated title")

    task_repo.get_by_id.return_value = task
    project_repo.get_by_id.return_value = project
    task_repo.update.return_value = updated_task

    result = await service.update_task(
        task_id=1,
        user_id=5,
        title="Updated title",
    )

    assert result is updated_task

    task_repo.update.assert_awaited_once_with(
        task,
        title="Updated title",
    )
    session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_task_without_changes(service):
    service, task_repo, project_repo, session = service

    task = SimpleNamespace(id=1, project_id=10)
    project = SimpleNamespace(id=10, owner_id=5)

    task_repo.get_by_id.return_value = task
    project_repo.get_by_id.return_value = project

    result = await service.update_task(
        task_id=1,
        user_id=5,
    )

    assert result is task
    task_repo.update.assert_not_awaited()
    session.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_delete_task_success(service):
    service, task_repo, project_repo, session = service

    task = SimpleNamespace(id=1, project_id=10)
    project = SimpleNamespace(id=10, owner_id=5)

    task_repo.get_by_id.return_value = task
    project_repo.get_by_id.return_value = project

    result = await service.delete_task(
        task_id=1,
        user_id=5,
    )

    assert result is None
    task_repo.delete.assert_awaited_once_with(task)
    session.commit.assert_awaited_once()
