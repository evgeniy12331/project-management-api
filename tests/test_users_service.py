
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from sqlalchemy.exc import IntegrityError

from app.services.user import UserService
from app.core.exceptions import NotFoundException, ConflictException


@pytest.fixture
def service(monkeypatch):
    user_repo = AsyncMock()
    session = AsyncMock()

    monkeypatch.setattr(
        "app.services.user.UserRepository",
        lambda session: user_repo,
    )

    service = UserService(session)

    return service, user_repo, session


@pytest.mark.asyncio
async def test_get_by_id_success(service):
    service, user_repo, session = service

    user = SimpleNamespace(id=1, email="user@example.com")
    user_repo.get_by_id.return_value = user

    result = await service.get_by_id(user_id=1)

    assert result is user
    user_repo.get_by_id.assert_awaited_once_with(1)


@pytest.mark.asyncio
async def test_get_by_id_not_found(service):
    service, user_repo, session = service

    user_repo.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        await service.get_by_id(user_id=999)


@pytest.mark.asyncio
async def test_list_users_success(service):
    service, user_repo, session = service

    users = [
        SimpleNamespace(id=1),
        SimpleNamespace(id=2),
    ]
    user_repo.get_all.return_value = users

    result = await service.list_users(limit=10, offset=5)

    assert result == users
    user_repo.get_all.assert_awaited_once_with(
        limit=10,
        offset=5,
    )


@pytest.mark.asyncio
async def test_update_profile_success(service, monkeypatch):
    service, user_repo, session = service

    user = SimpleNamespace(id=1)
    updated_user = SimpleNamespace(
        id=1,
        email="new@example.com",
        username="new_user",
        hashed_password="hashed_password",
    )

    user_repo.get_by_id.return_value = user
    user_repo.get_by_email.return_value = None
    user_repo.get_by_username.return_value = None
    user_repo.update.return_value = updated_user

    monkeypatch.setattr(
        "app.services.user.hash_password",
        lambda password: "hashed_password",
    )

    result = await service.update_profile(
        user_id=1,
        email=" NEW@EXAMPLE.COM ",
        username=" new_user ",
        password="secret",
    )

    assert result is updated_user

    user_repo.update.assert_awaited_once_with(
        user,
        email="new@example.com",
        username="new_user",
        hashed_password="hashed_password",
    )
    session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_profile_email_conflict(service):
    service, user_repo, session = service

    user = SimpleNamespace(id=1)
    another_user = SimpleNamespace(id=2)

    user_repo.get_by_id.return_value = user
    user_repo.get_by_email.return_value = another_user

    with pytest.raises(ConflictException):
        await service.update_profile(
            user_id=1,
            email="taken@example.com",
        )

    user_repo.update.assert_not_awaited()
    session.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_profile_without_changes(service):
    service, user_repo, session = service

    user = SimpleNamespace(id=1)
    user_repo.get_by_id.return_value = user

    result = await service.update_profile(user_id=1)

    assert result is user
    user_repo.update.assert_not_awaited()
    session.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_profile_integrity_error(service):
    service, user_repo, session = service

    user = SimpleNamespace(id=1)

    user_repo.get_by_id.return_value = user
    user_repo.get_by_email.return_value = None
    user_repo.update.side_effect = IntegrityError(
        "UPDATE users",
        {},
        Exception("Database error"),
    )

    with pytest.raises(ConflictException):
        await service.update_profile(
            user_id=1,
            email="new@example.com",
        )

    session.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_admin_update_user_success(service):
    service, user_repo, session = service

    user = SimpleNamespace(id=1)
    updated_user = SimpleNamespace(
        id=1,
        email="new@example.com",
    )

    user_repo.get_by_id.return_value = user
    user_repo.get_by_email.return_value = None
    user_repo.update.return_value = updated_user

    user_data = Mock()
    user_data.model_dump.return_value = {
        "email": " NEW@EXAMPLE.COM ",
        "is_active": False,
    }

    result = await service.admin_update_user(
        user_id=1,
        user_data=user_data,
    )

    assert result is updated_user

    user_repo.update.assert_awaited_once_with(
        user,
        email="new@example.com",
        is_active=False,
    )
    session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_admin_update_user_without_changes(service):
    service, user_repo, session = service

    user = SimpleNamespace(id=1)
    user_repo.get_by_id.return_value = user

    user_data = Mock()
    user_data.model_dump.return_value = {}

    result = await service.admin_update_user(
        user_id=1,
        user_data=user_data,
    )

    assert result is user
    user_repo.update.assert_not_awaited()
    session.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_admin_update_user_username_conflict(service):
    service, user_repo, session = service

    user = SimpleNamespace(id=1)
    another_user = SimpleNamespace(id=2)

    user_repo.get_by_id.return_value = user
    user_repo.get_by_username.return_value = another_user

    user_data = Mock()
    user_data.model_dump.return_value = {
        "username": "taken_name",
    }

    with pytest.raises(ConflictException):
        await service.admin_update_user(
            user_id=1,
            user_data=user_data,
        )

    user_repo.update.assert_not_awaited()


@pytest.mark.asyncio
async def test_admin_update_user_integrity_error(service):
    service, user_repo, session = service

    user = SimpleNamespace(id=1)

    user_repo.get_by_id.return_value = user
    user_repo.update.side_effect = IntegrityError(
        "UPDATE users",
        {},
        Exception("Database error"),
    )

    user_data = Mock()
    user_data.model_dump.return_value = {
        "is_active": False,
    }

    with pytest.raises(ConflictException):
        await service.admin_update_user(
            user_id=1,
            user_data=user_data,
        )

    session.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_deactivate_user_success(service):
    service, user_repo, session = service

    user = SimpleNamespace(id=1, is_active=True)
    deactivated_user = SimpleNamespace(id=1, is_active=False)

    user_repo.get_by_id.return_value = user
    user_repo.update.return_value = deactivated_user

    result = await service.deactivate_user(user_id=1)

    assert result is deactivated_user

    user_repo.update.assert_awaited_once_with(
        user,
        is_active=False,
    )
    session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_deactivate_user_already_inactive(service):
    service, user_repo, session = service

    user = SimpleNamespace(id=1, is_active=False)
    user_repo.get_by_id.return_value = user

    result = await service.deactivate_user(user_id=1)

    assert result is user
    user_repo.update.assert_not_awaited()
    session.commit.assert_not_awaited()
