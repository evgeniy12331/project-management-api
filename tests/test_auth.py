from fastapi import HTTPException
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from jose import JWTError
import pytest

from app.services.auth import AuthService


@pytest.fixture
def auth_service(monkeypatch):
    # Подменяем сессию БД
    session = AsyncMock()

    # Подменяем репозиторий пользователей
    user_repo = AsyncMock()

    # Вместо настоящего UserRepository возвращаем Mock
    monkeypatch.setattr(
        "app.services.auth.UserRepository",
        lambda session: user_repo
    )

    service = AuthService(session)

    return service, user_repo, session


@pytest.fixture
def user():
    return SimpleNamespace(
        id=1,
        email="test@example.com",
        username="testuser",
        hashed_password="hashed_password",
        role="user",
        is_active=True
    )


# 1. Успешная регистрация
@pytest.mark.asyncio
async def test_register_success(auth_service, user, monkeypatch):
    service, repo, session = auth_service

    # Пользователь с таким email и username не существует
    repo.get_by_email.return_value = None
    repo.get_by_username.return_value = None

    # Подменяем хеширование пароля
    hash_mock = Mock(return_value="new_hashed_password")
    monkeypatch.setattr(
        "app.services.auth.hash_password",
        hash_mock
    )

    # Репозиторий возвращает созданного пользователя
    repo.create.return_value = user

    result = await service.register(
        email="test@example.com",
        username="testuser",
        password="password123"
    )

    assert result is user

    repo.get_by_email.assert_awaited_once_with("test@example.com")
    repo.get_by_username.assert_awaited_once_with("testuser")

    hash_mock.assert_called_once_with("password123")

    repo.create.assert_awaited_once_with(
        email="test@example.com",
        username="testuser",
        hashed_password="new_hashed_password"
    )

    session.commit.assert_awaited_once()
    session.refresh.assert_awaited_once_with(user)


# 2. Email уже существует
@pytest.mark.asyncio
async def test_register_email_already_exists(auth_service, user):
    service, repo, session = auth_service

    repo.get_by_email.return_value = user

    with pytest.raises(Exception) as exc_info:
        await service.register(
            email="test@example.com",
            username="another_user",
            password="password123"
        )

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == "Email already exists"

    repo.get_by_username.assert_not_awaited()
    repo.create.assert_not_awaited()
    session.commit.assert_not_awaited()


# 3. Username уже существует
@pytest.mark.asyncio
async def test_register_username_already_exists(auth_service, user):
    service, repo, session = auth_service

    repo.get_by_email.return_value = None
    repo.get_by_username.return_value = user

    with pytest.raises(Exception) as exc_info:
        await service.register(
            email="another@example.com",
            username="testuser",
            password="password123"
        )

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == "Username already exists"

    repo.create.assert_not_awaited()
    session.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_login_success(auth_service, user, monkeypatch):
    service, repo, session = auth_service

    repo.get_by_email.return_value = user

    verify_mock = Mock(return_value=True)
    access_mock = Mock(return_value="access_token")
    refresh_mock = Mock(return_value="refresh_token")

    monkeypatch.setattr(
        "app.services.auth.verify_password",
        verify_mock
    )
    monkeypatch.setattr(
        "app.services.auth.create_access_token",
        access_mock
    )
    monkeypatch.setattr(
        "app.services.auth.create_refresh_token",
        refresh_mock
    )

    result = await service.login(
        email="test@example.com",
        password="password123"
    )

    assert result == {
        "access_token": "access_token",
        "refresh_token": "refresh_token",
        "token_type": "bearer"
    }

    repo.get_by_email.assert_awaited_once_with("test@example.com")
    verify_mock.assert_called_once_with(
        "password123",
        user.hashed_password
    )
    access_mock.assert_called_once_with(
        user_id=user.id,
        role=user.role
    )
    refresh_mock.assert_called_once_with(user_id=user.id)


@pytest.mark.asyncio
async def test_login_user_not_found(auth_service):
    service, repo, session = auth_service

    repo.get_by_email.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        await service.login(
            email="unknown@example.com",
            password="password123"
        )

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Invalid email or password"

    repo.get_by_email.assert_awaited_once_with("unknown@example.com")



@pytest.mark.asyncio
async def test_login_inactive_user(auth_service, user):
    service, repo, session = auth_service

    user.is_active = False
    repo.get_by_email.return_value = user

    with pytest.raises(HTTPException) as exc_info:
        await service.login(
            email="test@example.com",
            password="password123"
        )

    assert exc_info.value.status_code == 403
    assert exc_info.value.detail == "Inactive user"

    repo.get_by_email.assert_awaited_once()


@pytest.mark.asyncio
async def test_login_invalid_password(auth_service, user, monkeypatch):
    service, repo, session = auth_service

    repo.get_by_email.return_value = user

    verify_mock = Mock(return_value=False)

    monkeypatch.setattr(
        "app.services.auth.verify_password",
        verify_mock
    )

    with pytest.raises(HTTPException) as exc_info:
        await service.login(
            email="test@example.com",
            password="wrong_password"
        )

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Invalid email or password"

    verify_mock.assert_called_once_with(
        "wrong_password",
        user.hashed_password
    )

@pytest.mark.asyncio
async def test_refresh_tokens_success(auth_service, user, monkeypatch):
    service, repo, session = auth_service

    repo.get_by_id.return_value = user

    decode_mock = Mock(return_value={
        "sub": "1",
        "type": "refresh"
    })
    verify_mock = Mock(return_value=True)
    access_mock = Mock(return_value="new_access_token")
    refresh_mock = Mock(return_value="new_refresh_token")

    monkeypatch.setattr("app.services.auth.decode_token", decode_mock)
    monkeypatch.setattr("app.services.auth.verify_token", verify_mock)
    monkeypatch.setattr("app.services.auth.create_access_token", access_mock)
    monkeypatch.setattr("app.services.auth.create_refresh_token", refresh_mock)

    result = await service.refresh_tokens("old_refresh_token")

    assert result == {
        "access_token": "new_access_token",
        "refresh_token": "new_refresh_token",
        "token_type": "bearer"
    }

    decode_mock.assert_called_once_with("old_refresh_token")
    verify_mock.assert_called_once_with(
        {"sub": "1", "type": "refresh"},
        "refresh"
    )
    repo.get_by_id.assert_awaited_once_with(1)
    access_mock.assert_called_once_with(user_id=user.id, role=user.role)
    refresh_mock.assert_called_once_with(user_id=user.id)


@pytest.mark.asyncio
async def test_refresh_tokens_invalid_token(auth_service, monkeypatch):
    service, repo, session = auth_service

    decode_mock = Mock(side_effect=JWTError("Invalid token"))

    monkeypatch.setattr(
        "app.services.auth.decode_token",
        decode_mock
    )

    with pytest.raises(HTTPException) as exc_info:
        await service.refresh_tokens("invalid_token")

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Invalid or expired refresh token"

    decode_mock.assert_called_once_with("invalid_token")

    repo.get_by_id.assert_not_awaited()

@pytest.mark.asyncio
async def test_refresh_tokens_missing_sub(auth_service, monkeypatch):
    service, repo, session = auth_service

    decode_mock = Mock(return_value={
        "type": "refresh"
    })

    monkeypatch.setattr(
        "app.services.auth.decode_token",
        decode_mock
    )

    with pytest.raises(HTTPException) as exc_info:
        await service.refresh_tokens("refresh_token")

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Invalid or expired refresh token"

    repo.get_by_id.assert_not_awaited()

@pytest.mark.asyncio
async def test_refresh_tokens_wrong_type(auth_service, monkeypatch):
    service, repo, session = auth_service

    payload = {
        "sub": "1",
        "type": "access"
    }

    decode_mock = Mock(return_value=payload)
    verify_mock = Mock(side_effect=JWTError("Invalid token type"))

    monkeypatch.setattr("app.services.auth.decode_token", decode_mock)
    monkeypatch.setattr("app.services.auth.verify_token", verify_mock)

    with pytest.raises(HTTPException) as exc_info:
        await service.refresh_tokens("access_token")

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Invalid or expired refresh token"

    verify_mock.assert_called_once_with(payload, "refresh")
    repo.get_by_id.assert_not_awaited()

@pytest.mark.asyncio
async def test_refresh_tokens_user_not_found(auth_service, monkeypatch):
    service, repo, session = auth_service

    repo.get_by_id.return_value = None

    decode_mock = Mock(return_value={
        "sub": "999",
        "type": "refresh"
    })

    verify_mock = Mock(return_value=True)

    monkeypatch.setattr("app.services.auth.decode_token", decode_mock)
    monkeypatch.setattr("app.services.auth.verify_token", verify_mock)

    with pytest.raises(HTTPException) as exc_info:
        await service.refresh_tokens("refresh_token")

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "User not found"

    repo.get_by_id.assert_awaited_once_with(999)

@pytest.mark.asyncio
async def test_refresh_tokens_inactive_user(auth_service, user, monkeypatch):
    service, repo, session = auth_service

    user.is_active = False
    repo.get_by_id.return_value = user

    decode_mock = Mock(return_value={
        "sub": "1",
        "type": "refresh"
    })

    verify_mock = Mock(return_value=True)

    monkeypatch.setattr("app.services.auth.decode_token", decode_mock)
    monkeypatch.setattr("app.services.auth.verify_token", verify_mock)

    with pytest.raises(HTTPException) as exc_info:
        await service.refresh_tokens("refresh_token")

    assert exc_info.value.status_code == 403
    assert exc_info.value.detail == "Inactive user"

    repo.get_by_id.assert_awaited_once_with(1)
