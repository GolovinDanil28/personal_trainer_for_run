"""Задачи Celery для планирования тренировок и напоминаний."""

import asyncio
from datetime import datetime, timedelta
from typing import Optional

from celery import Task
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.tasks.celery_app import app
from src.models.database import async_session_maker
from src.models.user import User
from src.models.training_plan import TrainingPlan
from src.models.workout import Workout
from src.models.wellbeing_log import WellbeingLog
from src.agent import ai_trainer
from src.config import get_settings

settings = get_settings()


class AsyncTask(Task):
    """Базовый класс для асинхронных задач Celery."""

    __abstract__ = True

    def __call__(self, *args, **kwargs):
        """Обёртка для запуска асинхронной функции."""
        return asyncio.run(self.run(*args, **kwargs))


@app.task(base=AsyncTask)
async def generate_weekly_reminder() -> dict:
    """
    Задача: Отправить напоминания о тренировках на неделю.

    Находит всех активных пользователей, их планы тренировок
    и отправляет напоминания через Telegram-бота.
    """
    async with async_session_maker() as session:
        # Получаем всех активных пользователей
        result = await session.execute(select(User).where(User.is_active == True))
        users = result.scalars().all()

        reminders_sent = 0

        for user in users:
            # Получаем активный план тренировок
            plan_result = await session.execute(
                select(TrainingPlan)
                .where(TrainingPlan.user_id == user.id, TrainingPlan.status == "active")
                .order_by(TrainingPlan.week_start.desc())
            )
            plan = plan_result.scalar_one_or_none()

            if plan:
                # Получаем тренировки на текущую неделю
                now = datetime.now()
                week_start = now - timedelta(days=now.weekday())
                week_end = week_start + timedelta(days=6)

                workout_result = await session.execute(
                    select(Workout)
                    .where(
                        Workout.user_id == user.id,
                        Workout.workout_date >= week_start,
                        Workout.workout_date <= week_end,
                        Workout.status == "planned",
                    )
                )
                workouts = workout_result.scalars().all()

                if workouts:
                    # Здесь должна быть логика отправки сообщения в Telegram
                    # Для MVP просто считаем, что напоминание отправлено
                    reminders_sent += 1

                    # Обновляем статус тренировок (можно добавить позже)
                    # workout.status = "notified"

        return {
            "status": "success",
            "reminders_sent": reminders_sent,
            "timestamp": datetime.utcnow().isoformat(),
        }


@app.task(base=AsyncTask)
async def analyze_user_wellbeing(user_id: Optional[int] = None) -> dict:
    """
    Задача: Проанализировать самочувствие пользователей и дать рекомендации.

    Args:
        user_id: Если указан, анализирует конкретного пользователя.
                 Если None, анализирует всех активных пользователей.
    """
    async with async_session_maker() as session:
        if user_id:
            result = await session.execute(select(User).where(User.id == user_id))
            users = [result.scalar_one()]
        else:
            result = await session.execute(select(User).where(User.is_active == True))
            users = result.scalars().all()

        analyses = []

        for user in users:
            # Получаем последние записи о самочувствии (последние 7 дней)
            week_ago = datetime.now() - timedelta(days=7)

            log_result = await session.execute(
                select(WellbeingLog)
                .where(
                    WellbeingLog.user_id == user.id,
                    WellbeingLog.log_date >= week_ago,
                )
                .order_by(WellbeingLog.log_date.desc())
            )
            logs = log_result.scalars().all()

            if logs:
                # Формируем данные для анализа
                wellbeing_data = {
                    "morning_energy": sum(l.morning_energy or 5 for l in logs) / len(logs),
                    "evening_energy": sum(l.evening_energy or 5 for l in logs) / len(logs),
                    "sleep_quality": sum(l.sleep_quality or 5 for l in logs) / len(logs),
                    "muscle_soreness": sum(l.muscle_soreness or 3 for l in logs) / len(logs),
                    "mood": sum(l.mood or 5 for l in logs) / len(logs),
                    "sleep_hours": sum(l.sleep_hours or 7 for l in logs) / len(logs),
                    "stress_level": sum(l.stress_level or 5 for l in logs) / len(logs),
                }

                # Вызываем AI для анализа
                analysis = await ai_trainer.analyze_wellbeing(user.id, wellbeing_data)

                # Обновляем риск перетренированности в последних записях
                for log in logs[:3]:  # Обновляем последние 3 записи
                    log.overtraining_risk = analysis.get("overtraining_risk", "unknown")

                await session.commit()

                analyses.append({
                    "user_id": user.id,
                    "telegram_id": user.telegram_id,
                    "analysis": analysis,
                })

        return {
            "status": "success",
            "users_analyzed": len(analyses),
            "analyses": analyses,
            "timestamp": datetime.utcnow().isoformat(),
        }


@app.task(base=AsyncTask)
async def update_training_plan(user_id: Optional[int] = None) -> dict:
    """
    Задача: Скорректировать планы тренировок на основе самочувствия.

    Args:
        user_id: Если указан, корректирует план конкретного пользователя.
    """
    async with async_session_maker() as session:
        if user_id:
            result = await session.execute(select(User).where(User.id == user_id))
            users = [result.scalar_one()]
        else:
            result = await session.execute(select(User).where(User.is_active == True))
            users = result.scalars().all()

        updates = []

        for user in users:
            # Получаем активный план
            plan_result = await session.execute(
                select(TrainingPlan)
                .where(TrainingPlan.user_id == user.id, TrainingPlan.status == "active")
                .order_by(TrainingPlan.week_start.desc())
            )
            plan = plan_result.scalar_one_or_none()

            if not plan:
                continue

            # Получаем историю самочувствия
            two_weeks_ago = datetime.now() - timedelta(days=14)

            log_result = await session.execute(
                select(WellbeingLog)
                .where(
                    WellbeingLog.user_id == user.id,
                    WellbeingLog.log_date >= two_weeks_ago,
                )
            )
            logs = log_result.scalars().all()

            wellbeing_logs = [
                {
                    "date": log.log_date.isoformat(),
                    "morning_energy": log.morning_energy,
                    "evening_energy": log.evening_energy,
                    "sleep_quality": log.sleep_quality,
                    "muscle_soreness": log.muscle_soreness,
                    "mood": log.mood,
                }
                for log in logs
            ]

            if wellbeing_logs and plan.plan_json:
                # Вызываем AI для корректировки плана
                adjusted_plan = await ai_trainer.adjust_training_plan(
                    user.id, plan.plan_json, wellbeing_logs
                )

                if adjusted_plan.get("success"):
                    plan.plan_json = adjusted_plan.get("adjusted_plan", plan.plan_json)
                    plan.updated_at = datetime.now()
                    await session.commit()

                    updates.append({
                        "user_id": user.id,
                        "plan_id": plan.id,
                        "adjusted": True,
                    })

        return {
            "status": "success",
            "plans_updated": len(updates),
            "updates": updates,
            "timestamp": datetime.utcnow().isoformat(),
        }


@app.task
def test_task() -> dict:
    """Тестовая задача для проверки работы Celery."""
    return {
        "status": "success",
        "message": "Celery работает корректно!",
        "timestamp": datetime.utcnow().isoformat(),
    }
