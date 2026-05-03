"""Основной файл приложения FastAPI."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config import get_settings
from src.models.database import init_db, close_db, get_db
from src.api.routes import router as api_router

settings = get_settings()


def create_app() -> FastAPI:
    """Создание и конфигурация приложения FastAPI."""

    app = FastAPI(
        title="AI Fitness Trainer API",
        description="API для персонального AI-тренера по бегу",
        version="0.1.0",
        debug=settings.debug,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # В production заменить на конкретные домены
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Включение маршрутов
    app.include_router(api_router, prefix="/api/v1")

    # Хуки жизненного цикла
    @app.on_event("startup")
    async def startup_event():
        """Выполняется при запуске приложения."""
        await init_db()
        app.state.settings = settings

    @app.on_event("shutdown")
    async def shutdown_event():
        """Выполняется при остановке приложения."""
        await close_db()

    return app


app = create_app()


@app.get("/")
async def root():
    """Корневой эндпоинт."""
    return {
        "service": "AI Fitness Trainer API",
        "version": "0.1.0",
        "status": "running",
    }


@app.get("/health")
async def health_check():
    """Эндпоинт для проверки здоровья."""
    return {"status": "healthy"}
