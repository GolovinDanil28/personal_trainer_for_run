#!/usr/bin/env python3
"""Скрипты для запуска приложения."""

import asyncio
import sys
import argparse


def run_api():
    """Запуск API сервера."""
    import uvicorn
    from src.config import get_settings

    settings = get_settings()
    uvicorn.run(
        "src.api.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )


def run_bot():
    """Запуск Telegram-бота."""
    from src.bot import main

    asyncio.run(main())


def run_celery_worker():
    """Запуск Celery worker."""
    import subprocess

    subprocess.run(
        [
            "celery",
            "-A",
            "src.tasks.celery_app",
            "worker",
            "--loglevel=info",
        ]
    )


def run_celery_beat():
    """Запуск Celery beat."""
    import subprocess

    subprocess.run(
        [
            "celery",
            "-A",
            "src.tasks.celery_app",
            "beat",
            "--loglevel=info",
        ]
    )


def main():
    """Основная функция."""
    parser = argparse.ArgumentParser(description="AI Fitness Trainer")
    parser.add_argument(
        "command",
        choices=["api", "bot", "worker", "beat", "all"],
        help="Команда для запуска",
    )

    args = parser.parse_args()

    if args.command == "api":
        run_api()
    elif args.command == "bot":
        run_bot()
    elif args.command == "worker":
        run_celery_worker()
    elif args.command == "beat":
        run_celery_beat()
    elif args.command == "all":
        print("Для запуска всех сервисов используйте Docker Compose или запускайте отдельно:")
        print("  python run.py api    - API сервер")
        print("  python run.py bot    - Telegram бот")
        print("  python run.py worker - Celery worker")
        print("  python run.py beat   - Celery beat")


if __name__ == "__main__":
    main()
