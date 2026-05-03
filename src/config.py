"""Конфигурация приложения."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения из переменных окружения."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False
    )

    # Database
    database_url: str = "postgresql+asyncpg://user:password@localhost:5432/ai_fitness_trainer"
    async_database_url: str = "postgresql+asyncpg://user:password@localhost:5432/ai_fitness_trainer"

    # Redis (Celery)
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"

    # OpenAI API
    openai_api_key: str = ""

    # Telegram Bot
    telegram_bot_token: str = ""
    telegram_webhook_url: str = ""

    # Application
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    debug: bool = True
    log_level: str = "INFO"

    # API URL для бота
    api_base_url: str = "http://localhost:8000"


@lru_cache
def get_settings() -> Settings:
    """Получить настройки (кэшированный экземпляр)."""
    return Settings()
