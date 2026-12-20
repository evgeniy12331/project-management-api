import pytest

from app.repositories.user import UserRepository


@pytest.mark.asyncio
async def test_create_user(db_session):
    repo = UserRepository(db_session)

    user = await repo.create(
        email="test@example.com",
        username="testuser",
        hashed_password="hashed_password"
    )

    assert user.id is not None
    assert user.email == "test@example.com"
    assert user.username == "testuser"
    assert user.hashed_password == "hashed_password"


@pytest.mark.asyncio
async def test_get_by_id(db_session):
    repo = UserRepository(db_session)

    created_user = await repo.create(
        email="id@example.com",
        username="iduser",
        hashed_password="hashed"
    )

    user = await repo.get_by_id(created_user.id)

    assert user is not None
    assert user.id == created_user.id


@pytest.mark.asyncio
async def test_get_by_email(db_session):
    repo = UserRepository(db_session)

    await repo.create(
        email="email@example.com",
        username="emailuser",
        hashed_password="hashed"
    )

    user = await repo.get_by_email("email@example.com")

    assert user is not None
    assert user.email == "email@example.com"


@pytest.mark.asyncio
async def test_get_by_username(db_session):
    repo = UserRepository(db_session)

    await repo.create(
        email="username@example.com",
        username="usernameuser",
        hashed_password="hashed"
    )

    user = await repo.get_by_username("usernameuser")

    assert user is not None
    assert user.username == "usernameuser"


@pytest.mark.asyncio
async def test_get_all(db_session):
    repo = UserRepository(db_session)

    await repo.create(
        email="first@example.com",
        username="firstuser",
        hashed_password="hashed"
    )

    await repo.create(
        email="second@example.com",
        username="seconduser",
        hashed_password="hashed"
    )

    users = await repo.get_all()

    assert len(users) == 2
    assert users[0].username == "firstuser"
    assert users[1].username == "seconduser"


@pytest.mark.asyncio
async def test_update_user(db_session):
    repo = UserRepository(db_session)

    user = await repo.create(
        email="old@example.com",
        username="olduser",
        hashed_password="hashed"
    )

    updated_user = await repo.update(
        user,
        email="new@example.com",
        username="newuser"
    )

    assert updated_user.email == "new@example.com"
    assert updated_user.username == "newuser"


@pytest.mark.asyncio
async def test_update_invalid_field(db_session):
    repo = UserRepository(db_session)

    user = await repo.create(
        email="invalid@example.com",
        username="invaliduser",
        hashed_password="hashed"
    )

    with pytest.raises(ValueError):
        await repo.update(user, unknown_field="value")


@pytest.mark.asyncio
async def test_delete_user(db_session):
    repo = UserRepository(db_session)

    user = await repo.create(
        email="delete@example.com",
        username="deleteuser",
        hashed_password="hashed"
    )

    user_id = user.id

    await repo.delete(user)

    deleted_user = await repo.get_by_id(user_id)

    assert deleted_user is None