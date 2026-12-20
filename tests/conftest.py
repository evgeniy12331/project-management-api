import os

import pytest_asyncio

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
)

from app.models.base import Base
import app.models  # Регистрируем все модели в Base.metadata

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise RuntimeError("TEST_DATABASE_URL is not set")

@pytest_asyncio.fixture
async def test_engine():
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False
    )

    # Создаём таблицы
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    yield engine

    # Удаляем таблицы после теста
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)

    await engine.dispose()

@pytest_asyncio.fixture
async def db_session(test_engine):
    async with test_engine.connect() as connection:
        transaction = await connection.begin()

        session = AsyncSession(
            bind=connection,
            expire_on_commit=False
        )

        try:
            yield session
        finally:
            await session.close()
            await transaction.rollback()