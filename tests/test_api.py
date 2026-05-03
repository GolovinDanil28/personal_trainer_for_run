"""Тесты API эндпоинтов."""

import pytest
from httpx import ASGITransport, AsyncClient
from datetime import datetime

from src.api.main import app


@pytest.mark.asyncio
async def test_root():
    """Тест корневого эндпоинта."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/")

    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "AI Fitness Trainer API"
    assert data["status"] == "running"


@pytest.mark.asyncio
async def test_health_check():
    """Тест эндпоинта здоровья."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_create_user(test_user_data):
    """Тест создания пользователя."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/api/v1/users", json=test_user_data)

    assert response.status_code == 201
    data = response.json()
    assert data["telegram_id"] == test_user_data["telegram_id"]
    assert data["name"] == test_user_data["name"]
    assert "id" in data
    assert "created_at" in data


@pytest.mark.asyncio
async def test_create_duplicate_user(test_user_data):
    """Тест создания дубликата пользователя."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # Первый запрос - создание
        response1 = await ac.post("/api/v1/users", json=test_user_data)
        assert response1.status_code == 201

        # Второй запрос - должен вернуть существующего
        response2 = await ac.post("/api/v1/users", json=test_user_data)
        assert response2.status_code == 201  # Возвращаем 201 как и раньше


@pytest.mark.asyncio
async def test_get_nonexistent_user():
    """Тест получения несуществующего пользователя."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/api/v1/users/999999")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_training_plan(test_plan_data):
    """Тест создания плана тренировок."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/api/v1/training-plans", json=test_plan_data)

    assert response.status_code == 201
    data = response.json()
    assert data["plan_name"] == test_plan_data["plan_name"]
    assert data["user_id"] == test_plan_data["user_id"]
    assert "id" in data


@pytest.mark.asyncio
async def test_create_workout():
    """Тест создания тренировки."""
    workout_data = {
        "user_id": 1,
        "workout_date": "2026-05-04T10:00:00",
        "workout_type": "easy",
        "exercises_json": {"distance_km": 5, "duration_min": 30},
        "status": "planned",
    }

    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/api/v1/workouts", json=workout_data)

    assert response.status_code == 201
    data = response.json()
    assert data["workout_type"] == workout_data["workout_type"]
    assert data["status"] == "planned"


@pytest.mark.asyncio
async def test_create_wellbeing_log():
    """Тест создания записи о самочувствии."""
    log_data = {
        "user_id": 1,
        "morning_energy": 7,
        "sleep_quality": 8,
        "mood": 6,
        "sleep_hours": 7.5,
    }

    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/api/v1/wellbeing-logs", json=log_data)

    assert response.status_code == 201
    data = response.json()
    assert data["morning_energy"] == log_data["morning_energy"]
    assert data["sleep_quality"] == log_data["sleep_quality"]
