"""Модель журнала самочувствия."""

from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, String, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column, ForeignKey

from .database import Base


class WellbeingLog(Base):
    """Модель записи о самочувствии пользователя."""

    __tablename__ = "wellbeing_logs"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id"), nullable=False, index=True
    )

    # Дата и время записи
    log_date: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    # Оценки по шкале 1-10
    morning_energy: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True
    )  # Энергия утром (1-10)
    evening_energy: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True
    )  # Энергия вечером (1-10)
    sleep_quality: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True
    )  # Качество сна (1-10)
    muscle_soreness: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True
    )  # Боль в мышцах (1-10, 10 - очень сильно)
    mood: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True
    )  # Настроение (1-10)

    # Дополнительные данные
    sleep_hours: Mapped[Optional[float]] = mapped_column(
        Integer, nullable=True
    )  # Часы сна
    stress_level: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True
    )  # Уровень стресса (1-10)

    # Комментарии пользователя
    notes: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Перетренированность (вычисляется AI)
    overtraining_risk: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True
    )  # low, medium, high

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    def __repr__(self) -> str:
        return f"<WellbeingLog(id={self.id}, user_id={self.user_id}, date={self.log_date})>"
