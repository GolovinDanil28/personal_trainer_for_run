"""Фикстуры для тестов."""

import pytest
import asyncio
from typing import AsyncGenerator, Generator

import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

from src.api.main import app
from src.models.database import Base, get_db
from src.config import get_settings

# Тестовая конфигурация БД
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Создание цикла событий для тестов."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Создание тестовой сессии БД."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    async with async_session() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Создание тестового HTTP клиента."""

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def test_user_data():
    """Тестовые данные пользователя."""
    return {
        "telegram_id": 123456789,
        "name": "Test User",
        "goals": {"goal_type": "5k", "target_distance": 5, "deadline": "2026-06-01"},
    }


@pytest.fixture
def test_plan_data(user_id: int = 1):
    """Тестовые данные плана тренировок."""
    return {
        "user_id": user_id,
        "plan_name": "Test Plan",
        "description": "Тестовый план",
        "plan_json": {
            "weeks": [
                {
                    "week_number": 1,
                    "week_start": "2026-05-04",
                    "workouts": [
                        {
                            "day": "monday",
                            "type": "easy",
                            "distance_km": 3,
                            "duration_min": 25,
                        }
                    ],
                }
            ]
        },
    }
