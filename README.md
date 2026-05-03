# AI Fitness Trainer Agent

Персональный AI-тренер для бега. Помогает составлять планы тренировок, отслеживать прогресс и избегать перетренированности.

## Основные возможности

- 📋 Генерация персонализированных планов тренировок
- ⏰ Напоминания о тренировках через Telegram-бота
- 📊 Отслеживание самочувствия (сон, усталость, настроение)
- 🤖 AI-корректировка планов на основе прогресса
- 📈 Анализ прогресса и рекомендаций

## Технологический стек

- **Backend:** FastAPI
- **Database:** PostgreSQL + SQLAlchemy + Alembic
- **Telegram Bot:** aiogram 3.x
- **Task Queue:** Celery + Redis
- **AI:** LangChain + OpenAI API
- **Validation:** Pydantic

## Быстрый старт

### 1. Установка зависимостей

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

```bash
cp .env.example .env

### 3. Настройка базы данных

```bash
# Создайте базу данных PostgreSQL
createdb ai_fitness_trainer

# Запустите миграции
alembic upgrade head
```

### 4. Запуск приложения

```bash
# API сервер
uvicorn src.api.main:app --reload

# Celery worker
celery -A src.tasks.celery_app worker --loglevel=info

# Celery beat (планировщик)
celery -A src.tasks.celery_app beat --loglevel=info

# Telegram бот
python src/bot/main.py
```

## Структура проекта

```
.
├── src/
│   ├── api/          # FastAPI эндпоинты
│   ├── bot/          # Telegram бот
│   ├── agent/        # AI модули LangChain
│   ├── models/       # SQLAlchemy модели
│   ├── tasks/        # Celery задачи
│   └── schemas/      # Pydantic схемы
├── tests/            # Тесты
├── scripts/          # Вспомогательные скрипты
└── alembic/          # Миграции базы данных
```

## Разработка

### Запуск тестов

```bash
pytest
```

### Лinting и типизация

```bash
ruff check .
mypy src/
```

## Лицензия

MIT
