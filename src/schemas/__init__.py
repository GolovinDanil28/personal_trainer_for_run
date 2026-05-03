"""Pydantic схемы для валидации данных."""

from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, Field


# --- User schemas ---
class UserBase(BaseModel):
    """Базовая схема пользователя."""

    name: Optional[str] = Field(None, max_length=255, description="Имя пользователя")
    phone: Optional[str] = Field(None, max_length=20, description="Телефон")
    goals: Optional[dict] = Field(None, description="Цели пользователя")


class UserCreate(UserBase):
    """Схема создания пользователя."""

    telegram_id: int = Field(..., description="ID пользователя Telegram")


class UserResponse(UserBase):
    """Схема ответа пользователя."""

    id: int
    telegram_id: int
    created_at: datetime
    is_active: bool

    class Config:
        from_attributes = True


# --- Training Plan schemas ---
class TrainingPlanBase(BaseModel):
    """Базовая схема плана тренировок."""

    plan_name: str = Field(..., max_length=255, description="Название плана")
    description: Optional[str] = Field(None, description="Описание плана")
    plan_json: dict = Field(..., description="JSON структура плана")


class TrainingPlanCreate(TrainingPlanBase):
    """Схема создания плана тренировок."""

    user_id: int = Field(..., description="ID пользователя")
    week_start: Optional[datetime] = Field(None, description="Дата начала недели")


class TrainingPlanResponse(TrainingPlanBase):
    """Схема ответа плана тренировок."""

    id: int
    user_id: int
    week_start: datetime
    week_end: Optional[datetime]
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# --- Workout schemas ---
class WorkoutBase(BaseModel):
    """Базовая схема тренировки."""

    workout_type: Optional[str] = Field(None, description="Тип тренировки")
    exercises_json: Optional[dict] = Field(None, description="Данные о тренировке")
    notes: Optional[str] = Field(None, max_length=500, description="Заметки")
    status: str = Field(default="planned", description="Статус")


class WorkoutCreate(WorkoutBase):
    """Схема создания тренировки."""

    user_id: int = Field(..., description="ID пользователя")
    training_plan_id: Optional[int] = Field(None, description="ID плана тренировок")
    workout_date: datetime = Field(..., description="Дата тренировки")


class WorkoutResponse(WorkoutBase):
    """Схема ответа тренировки."""

    id: int
    user_id: int
    training_plan_id: Optional[int]
    workout_date: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# --- Wellbeing Log schemas ---
class WellbeingLogBase(BaseModel):
    """Базовая схема журнала самочувствия."""

    morning_energy: Optional[int] = Field(None, ge=1, le=10, description="Энергия утром")
    evening_energy: Optional[int] = Field(None, ge=1, le=10, description="Энергия вечером")
    sleep_quality: Optional[int] = Field(None, ge=1, le=10, description="Качество сна")
    muscle_soreness: Optional[int] = Field(None, ge=1, le=10, description="Боль в мышцах")
    mood: Optional[int] = Field(None, ge=1, le=10, description="Настроение")
    sleep_hours: Optional[float] = Field(None, description="Часы сна")
    stress_level: Optional[int] = Field(None, ge=1, le=10, description="Уровень стресса")
    notes: Optional[str] = Field(None, max_length=500, description="Комментарии")


class WellbeingLogCreate(WellbeingLogBase):
    """Схема создания записи о самочувствии."""

    user_id: int = Field(..., description="ID пользователя")
    log_date: Optional[datetime] = Field(None, description="Дата записи")


class WellbeingLogResponse(WellbeingLogBase):
    """Схема ответа журнала самочувствия."""

    id: int
    user_id: int
    log_date: datetime
    overtraining_risk: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# --- AI Response schemas ---
class AIPlanRecommendation(BaseModel):
    """Рекомендация AI для плана тренировок."""

    recommendation: str = Field(..., description="Текст рекомендации")
    adjusted_plan: Optional[dict] = Field(None, description="Корректированный план")
    overtraining_risk: Optional[str] = Field(None, description="Риск перетренированности")


class WellbeingAnalysis(BaseModel):
    """Анализ самочувствия от AI."""

    analysis: str = Field(..., description="Текст анализа")
    recommendations: list[str] = Field(..., description="Рекомендации")
    adjusted_training: Optional[dict] = Field(None, description="Корректировки тренировок")
