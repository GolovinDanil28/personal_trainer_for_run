"""Модель тренировки."""

import json
from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, String, DateTime, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, ForeignKey

from .database import Base


class Workout(Base):
    """Модель отдельной тренировки."""

    __tablename__ = "workouts"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id"), nullable=False, index=True
    )
    training_plan_id: Mapped[Optional[int]] = mapped_column(
        BigInteger, ForeignKey("training_plans.id"), nullable=True, index=True
    )

    workout_date: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    # Тип тренировки: easy, moderate, hard, intervals, tempo, long, recovery
    workout_type: Mapped[str] = mapped_column(String(50), nullable=True)

    # Фактические данные о тренировке
    exercises_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    # {
    #   "distance_km": 5.2,
    #   "duration_min": 32,
    #   "avg_pace_min_per_km": 6.15,
    #   "avg_heart_rate": 145,
    #   "calories": 320,
    #   "route": "park_loop"
    # }

    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Статус: planned, completed, missed, skipped
    status: Mapped[str] = mapped_column(String(50), default="planned", nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    def __repr__(self) -> str:
        return f"<Workout(id={self.id}, user_id={self.user_id}, date={self.workout_date}, type={self.workout_type})>"
