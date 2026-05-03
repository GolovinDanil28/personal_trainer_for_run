"""Конфигурация и инициализация Celery приложения."""

import os
from celery import Celery
from celery.schedules import crontab

from src.config import get_settings

settings = get_settings()

# Установка переменных окружения для Celery
os.environ.setdefault("CELERY_BROKER_URL", settings.celery_broker_url)
os.environ.setdefault("CELERY_RESULT_BACKEND", settings.celery_result_backend)

app = Celery(
    "ai_fitness_trainer",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["src.tasks.training_tasks"],
)

# Настройки времени (для timezone)
app.conf.timezone = "Europe/Moscow"
app.conf.enable_utc = True

# Расписание задач (Celery Beat)
app.conf.beat_schedule = {
    # Отправка напоминаний о тренировках каждый день в 7 утра
    "send-daily-reminders": {
        "task": "src.tasks.training_tasks.generate_weekly_reminder",
        "schedule": crontab(hour=7, minute=0),
        "args": (),
    },
    # Анализ самочувствия раз в неделю (понедельник в 9 утра)
    "analyze-wellbeing-weekly": {
        "task": "src.tasks.training_tasks.analyze_user_wellbeing",
        "schedule": crontab(hour=9, minute=0, day_of_week=1),
        "args": (),
    },
    # Корректировка планов раз в две недели (понедельник в 10 утра)
    "update-training-plan-biweekly": {
        "task": "src.tasks.training_tasks.update_training_plan",
        "schedule": crontab(hour=10, minute=0, day_of_week=1),
        "args": (),
    },
}

# Настройки сериализации
app.conf.task_serializer = "json"
app.conf.result_serializer = "json"
app.conf.accept_content = ["json"]

# Настройки таймаутов
app.conf.task_time_limit = 300  # 5 минут
app.conf.task_soft_time_limit = 240  # 4 минуты
