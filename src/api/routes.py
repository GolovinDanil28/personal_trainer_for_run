"""Маршруты API."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.models.database import get_db
from src.models.user import User
from src.models.training_plan import TrainingPlan
from src.models.workout import Workout
from src.models.wellbeing_log import WellbeingLog
from src.schemas import (
    UserCreate,
    UserResponse,
    TrainingPlanCreate,
    TrainingPlanResponse,
    WorkoutCreate,
    WorkoutResponse,
    WellbeingLogCreate,
    WellbeingLogResponse,
    AIPlanRecommendation,
)
from src.agent import ai_trainer

router = APIRouter()


# --- User endpoints ---
@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """Создать нового пользователя."""
    # Проверка на существование пользователя
    result = await db.execute(
        select(User).where(User.telegram_id == user_data.telegram_id)
    )
    existing_user = result.scalar_one_or_none()
    if existing_user:
        return existing_user

    user = User(
        telegram_id=user_data.telegram_id,
        name=user_data.name,
        phone=user_data.phone,
        goals=user_data.goals,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    """Получить пользователя по ID."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден"
        )
    return user


@router.get("/users/by-telegram/{telegram_id}", response_model=UserResponse)
async def get_user_by_telegram(
    telegram_id: int, db: AsyncSession = Depends(get_db)
):
    """Получить пользователя по Telegram ID."""
    result = await db.execute(
        select(User).where(User.telegram_id == telegram_id)
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден"
        )
    return user


# --- Training Plan endpoints ---
@router.post(
    "/training-plans",
    response_model=TrainingPlanResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_training_plan(
    plan_data: TrainingPlanCreate, db: AsyncSession = Depends(get_db)
):
    """Создать план тренировок."""
    plan = TrainingPlan(
        user_id=plan_data.user_id,
        plan_name=plan_data.plan_name,
        description=plan_data.description,
        plan_json=plan_data.plan_json,
        week_start=plan_data.week_start,
    )
    db.add(plan)
    await db.commit()
    await db.refresh(plan)
    return plan


@router.get("/training-plans/{plan_id}", response_model=TrainingPlanResponse)
async def get_training_plan(plan_id: int, db: AsyncSession = Depends(get_db)):
    """Получить план тренировок по ID."""
    result = await db.execute(
        select(TrainingPlan).where(TrainingPlan.id == plan_id)
    )
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="План не найден"
        )
    return plan


@router.get("/users/{user_id}/training-plans")
async def get_user_training_plans(
    user_id: int, db: AsyncSession = Depends(get_db)
):
    """Получить все планы тренировок пользователя."""
    result = await db.execute(
        select(TrainingPlan).where(
            TrainingPlan.user_id == user_id, TrainingPlan.status == "active"
        )
    )
    plans = result.scalars().all()
    return plans


# --- Workout endpoints ---
@router.post("/workouts", response_model=WorkoutResponse, status_code=status.HTTP_201_CREATED)
async def create_workout(
    workout_data: WorkoutCreate, db: AsyncSession = Depends(get_db)
):
    """Создать тренировку."""
    workout = Workout(
        user_id=workout_data.user_id,
        training_plan_id=workout_data.training_plan_id,
        workout_date=workout_data.workout_date,
        workout_type=workout_data.workout_type,
        exercises_json=workout_data.exercises_json,
        notes=workout_data.notes,
        status=workout_data.status,
    )
    db.add(workout)
    await db.commit()
    await db.refresh(workout)
    return workout


@router.get("/workouts/{workout_id}", response_model=WorkoutResponse)
async def get_workout(workout_id: int, db: AsyncSession = Depends(get_db)):
    """Получить тренировку по ID."""
    result = await db.execute(select(Workout).where(Workout.id == workout_id))
    workout = result.scalar_one_or_none()
    if not workout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Тренировка не найдена"
        )
    return workout


@router.get("/users/{user_id}/workouts")
async def get_user_workouts(
    user_id: int, db: AsyncSession = Depends(get_db)
):
    """Получить все тренировки пользователя."""
    result = await db.execute(
        select(Workout).where(Workout.user_id == user_id).order_by(Workout.workout_date)
    )
    workouts = result.scalars().all()
    return workouts


# --- Wellbeing Log endpoints ---
@router.post(
    "/wellbeing-logs",
    response_model=WellbeingLogResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_wellbeing_log(
    log_data: WellbeingLogCreate, db: AsyncSession = Depends(get_db)
):
    """Создать запись о самочувствии."""
    log = WellbeingLog(
        user_id=log_data.user_id,
        log_date=log_data.log_date,
        morning_energy=log_data.morning_energy,
        evening_energy=log_data.evening_energy,
        sleep_quality=log_data.sleep_quality,
        muscle_soreness=log_data.muscle_soreness,
        mood=log_data.mood,
        sleep_hours=log_data.sleep_hours,
        stress_level=log_data.stress_level,
        notes=log_data.notes,
    )
    db.add(log)
    await db.commit()
    await db.refresh(log)
    return log


@router.get("/users/{user_id}/wellbeing-logs")
async def get_user_wellbeing_logs(
    user_id: int, db: AsyncSession = Depends(get_db)
):
    """Получить все записи о самочувствии пользователя."""
    result = await db.execute(
        select(WellbeingLog)
        .where(WellbeingLog.user_id == user_id)
        .order_by(WellbeingLog.log_date.desc())
    )
    logs = result.scalars().all()
    return logs


# --- AI endpoints ---
@router.post("/ai/generate-plan", response_model=dict)
async def generate_training_plan(goals: dict, user_id: int, db: AsyncSession = Depends(get_db)):
    """Сгенерировать план тренировок с помощью AI."""
    recommendation = await ai_trainer.generate_training_plan(goals, user_id)
    return recommendation


@router.post("/ai/analyze-wellbeing", response_model=AIPlanRecommendation)
async def analyze_wellbeing(
    user_id: int, wellbeing_data: dict, db: AsyncSession = Depends(get_db)
):
    """Проанализировать самочувствие и получить рекомендации."""
    recommendation = await ai_trainer.analyze_wellbeing(user_id, wellbeing_data)
    return recommendation


@router.post("/ai/adjust-plan", response_model=dict)
async def adjust_training_plan(
    user_id: int,
    current_plan: dict,
    wellbeing_logs: list[dict],
    db: AsyncSession = Depends(get_db),
):
    """Корректировать план тренировок на основе самочувствия."""
    adjusted_plan = await ai_trainer.adjust_training_plan(
        user_id, current_plan, wellbeing_logs
    )
    return adjusted_plan
