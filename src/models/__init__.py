"""Инициализация SQLAlchemy моделей."""

from .user import User
from .training_plan import TrainingPlan
from .workout import Workout
from .wellbeing_log import WellbeingLog

__all__ = ["User", "TrainingPlan", "Workout", "WellbeingLog"]
