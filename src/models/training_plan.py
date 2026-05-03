"""Модель плана тренировок."""

import json
from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, String, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column, ForeignKey

from .database import Base


class TrainingPlan(Base):
    """Модель плана тренировок пользователя."""

    __tablename__ = "training_plans"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id"), nullable=False, index=True
    )
    plan_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # JSON структура плана:
    # {
    #   "weeks": [
    #     {
    #       "week_number": 1,
    #       "week_start": "2026-05-04",
    #       "workouts": [
    #         {"day": "monday", "type": "easy", "distance_km": 5, "duration_min": 30},
    #         {"day": "wednesday", "type": "intervals", "distance_km": 6, "duration_min": 45},
    #         {"day": "saturday", "type": "long", "distance_km": 12, "duration_min": 90}
    #       ]
    #     }
    #   ]
    # }
    plan_json: Mapped[dict] = mapped_column(JSON, nullable=False)

    week_start: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    week_end: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    status: Mapped[str] = mapped_column(
        String(50), default="active", nullable=False
    )  # active, completed, archived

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
        return f"<TrainingPlan(id={self.id}, user_id={self.user_id}, plan_name={self.plan_name})>"
