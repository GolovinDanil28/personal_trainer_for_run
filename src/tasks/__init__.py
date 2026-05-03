"""Инициализация Celery задач."""

from .celery_app import app as celery_app
from .training_tasks import generate_weekly_reminder, analyze_user_wellbeing, update_training_plan

__all__ = ["celery_app", "generate_weekly_reminder", "analyze_user_wellbeing", "update_training_plan"]
