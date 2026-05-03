"""Основной файл Telegram-бота."""

import asyncio
import logging
from datetime import datetime

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder

from src.config import get_settings

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()

# Инициализация бота
bot = Bot(token=settings.telegram_bot_token)
dp = Dispatcher()


# --- Состояния FSM ---
class TrainingPlanState(StatesGroup):
    """Состояния для создания плана тренировок."""

    waiting_for_goal = State()
    waiting_for_distance = State()
    waiting_for_deadline = State()


class WellbeingState(StatesGroup):
    """Состояния для отчёта о самочувствии."""

    waiting_for_morning_energy = State()
    waiting_for_sleep_quality = State()
    waiting_for_mood = State()
    waiting_for_notes = State()


# --- Клавиатуры ---
def get_main_keyboard() -> types.ReplyKeyboardMarkup:
    """Главная клавиатура бота."""
    builder = ReplyKeyboardBuilder()
    builder.button(text="🏃 Мои планы")
    builder.button(text="📊 Отчёт о самочувствии")
    builder.button(text="💡 Рекомендации")
    builder.button(text="ℹ️ О боте")
    builder.adjust(2, 2)
    return types.ReplyKeyboardMarkup(
        keyboard=builder.button_list,
        resize_keyboard=True,
    )


def get_goal_keyboard() -> types.ReplyKeyboardMarkup:
    """Клавиатура выбора цели."""
    builder = ReplyKeyboardBuilder()
    builder.button(text="🎯 5 км")
    builder.button(text="🎯 10 км")
    builder.button(text="🎯 Полумарафон")
    builder.button(text="🎯 Марафон")
    builder.button(text="🎯 Поддержание формы")
    builder.adjust(2, 2, 1)
    return types.ReplyKeyboardMarkup(
        keyboard=builder.button_list,
        resize_keyboard=True,
    )


# --- Обработчики команд ---
@dp.message(Command("start"))
async def cmd_start(message: Message):
    """Обработчик команды /start."""
    await message.answer(
        "👋 Привет! Я твой персональный AI-тренер по бегу!\n\n"
        "Я помогу тебе:\n"
        "• Составить персональный план тренировок\n"
        "• Отслеживать прогресс\n"
        "• Избежать перетренированности\n"
        "• Дойти до цели безопасно\n\n"
        "Нажми на кнопку ниже, чтобы начать:",
        reply_markup=get_main_keyboard(),
    )


@dp.message(Command("help"))
async def cmd_help(message: Message):
    """Обработчик команды /help."""
    await message.answer(
        "📚 Доступные команды:\n"
        "/start - начать работу\n"
        "/plan - создать новый план тренировок\n"
        "/wellbeing - отчитаться о самочувствии\n"
        "/progress - посмотреть прогресс\n"
        "/settings - настройки\n"
        "/help - эта справка",
    )


@dp.message(Command("plan"))
async def cmd_plan(message: Message, state: FSMContext):
    """Начало создания плана тренировок."""
    await message.answer(
        "🎯 Какую цель ты хочешь достичь?\n"
        "Выбери из списка:",
        reply_markup=get_goal_keyboard(),
    )
    await state.set_state(TrainingPlanState.waiting_for_goal)


@dp.message(Command("wellbeing"))
async def cmd_wellbeing(message: Message, state: FSMContext):
    """Начало отчёта о самочувствии."""
    await message.answer(
        "💪 Расскажи о своём самочувствии сегодня.\n\n"
        "Оцени по шкале от 1 до 10:\n"
        "1 - очень плохо, 10 - отлично\n\n"
        "Как ты себя чувствовал(а) утром? (энергия, бодрость)"
    )
    await state.set_state(WellbeingState.waiting_for_morning_energy)


@dp.message(Command("progress"))
async def cmd_progress(message: Message):
    """Показать прогресс пользователя."""
    # Здесь будет запрос к API для получения прогресса
    await message.answer(
        "📊 Твой прогресс будет доступен здесь.\n\n"
        "Для этого нужно:\n"
        "1. Создать план тренировок\n"
        "2. Отмечать completed тренировки\n"
        "3. Регулярно отчитываться о самочувствии"
    )


# --- Обработчики сообщений ---
@dp.message(TrainingPlanState.waiting_for_goal)
async def process_goal(message: Message, state: FSMContext):
    """Обработка выбора цели."""
    goal = message.text

    await state.update_data(goal=goal)

    await message.answer(
        "Отлично! 🎯\n"
        "Сколько километров ты хочешь пробежать?\n"
        "Напиши число (например: 5, 10, 21, 42)"
    )
    await state.set_state(TrainingPlanState.waiting_for_distance)


@dp.message(TrainingPlanState.waiting_for_distance)
async def process_distance(message: Message, state: FSMContext):
    """Обработка ввода дистанции."""
    try:
        distance = float(message.text)
    except ValueError:
        await message.answer("Пожалуйста, веди число (например: 5, 10, 21):")
        return

    await state.update_data(distance=distance)

    await message.answer(
        f"Отлично! Ты хочешь пробежать {distance} км.\n"
        "Когда ты хочешь достичь этой цели?\n"
        "Напиши количество недель (например: 8, 10, 12):"
    )
    await state.set_state(TrainingPlanState.waiting_for_deadline)


@dp.message(TrainingPlanState.waiting_for_deadline)
async def process_deadline(message: Message, state: FSMContext):
    """Обработка дедлайна и создание плана."""
    try:
        weeks = int(message.text)
    except ValueError:
        await message.answer("Пожалуйста, веди число недель:")
        return

    data = await state.get_data()

    await message.answer("⏳ Я создаю твой персональный план тренировок...")

    # Здесь должен быть вызов API для создания плана
    # Для MVP — имитация
    await state.clear()

    await message.answer(
        f"✅ План создан!\n\n"
        f"Цель: {data.get('goal')}\n"
        f"Дистанция: {data.get('distance')} км\n"
        f"Срок: {weeks} недель\n\n"
        "Ты можешь найти свой план в разделе 'Мои планы'.\n"
        "Не забудь отмечать completed тренировки и отчитываться о самочувствии!",
        reply_markup=get_main_keyboard(),
    )


@dp.message(WellbeingState.waiting_for_morning_energy)
async def process_morning_energy(message: Message, state: FSMContext):
    """Обработка энергии утром."""
    try:
        energy = int(message.text)
        if not 1 <= energy <= 10:
            raise ValueError
    except ValueError:
        await message.answer("Пожалуйста, веди число от 1 до 10:")
        return

    await state.update_data(morning_energy=energy)

    await message.answer(
        "Какое было качество сна? (1-10)"
    )
    await state.set_state(WellbeingState.waiting_for_sleep_quality)


@dp.message(WellbeingState.waiting_for_sleep_quality)
async def process_sleep_quality(message: Message, state: FSMContext):
    """Обработка качества сна."""
    try:
        quality = int(message.text)
        if not 1 <= quality <= 10:
            raise ValueError
    except ValueError:
        await message.answer("Пожалуйста, веди число от 1 до 10:")
        return

    await state.update_data(sleep_quality=quality)

    await message.answer(
        "Какое у тебя сейчас настроение? (1-10)"
    )
    await state.set_state(WellbeingState.waiting_for_mood)


@dp.message(WellbeingState.waiting_for_mood)
async def process_mood(message: Message, state: FSMContext):
    """Обработка настроения."""
    try:
        mood = int(message.text)
        if not 1 <= mood <= 10:
            raise ValueError
    except ValueError:
        await message.answer("Пожалуйста, веди число от 1 до 10:")
        return

    await state.update_data(mood=mood)

    await message.answer(
        "Есть ли что-то ещё, что ты хочешь добавить?\n"
        "Напиши комментарий или отправь /skip чтобы пропустить:"
    )
    await state.set_state(WellbeingState.waiting_for_notes)


@dp.message(WellbeingState.waiting_for_notes)
async def process_notes(message: Message, state: FSMContext):
    """Завершение отчёта о самочувствии."""
    data = await state.get_data()

    notes = message.text if message.text != "/skip" else ""

    await state.clear()

    # Здесь должен быть вызов API для сохранения записи
    # Для MVP — имитация

    await message.answer(
        "✅ Отчёт сохранён!\n\n"
        f"Утренняя энергия: {data.get('morning_energy')}/10\n"
        f"Качество сна: {data.get('sleep_quality')}/10\n"
        f"Настроение: {data.get('mood')}/10\n\n"
        "Спасибо! Эти данные помогут мне адаптировать твой план тренировок.",
        reply_markup=get_main_keyboard(),
    )


# Обработчик кнопок главной клавиатуры
@dp.message(F.text == "🏃 Мои планы")
async def button_my_plans(message: Message):
    """Обработка кнопки 'Мои планы'."""
    await message.answer(
        "📋 Здесь будут твои планы тренировок.\n\n"
        "Чтобы создать новый план, напиши /plan"
    )


@dp.message(F.text == "📊 Отчёт о самочувствии")
async def button_wellbeing(message: Message):
    """Обработка кнопки 'Отчёт о самочувствии'."""
    await cmd_wellbeing(message, FSMContext(dp.storage))


@dp.message(F.text == "💡 Рекомендации")
async def button_recommendations(message: Message):
    """Обработка кнопки 'Рекомендации'."""
    await message.answer(
        "💡 Мои рекомендации:\n\n"
        "• Регулярно отчитывайся о самочувствии\n"
        "• Не пропускай дни отдыха\n"
        "• Слушай своё тело\n"
        "• Пей достаточно воды\n"
        "• Высыпайся (7-9 часов)\n\n"
        "Хочешь получить персональные рекомендации? Отчитайся о самочувствии!"
    )


@dp.message(F.text == "ℹ️ О боте")
async def button_about(message: Message):
    """Обработка кнопки 'О боте'."""
    await message.answer(
        "🏃‍♂️ AI Fitness Trainer — твой персональный тренер по бегу.\n\n"
        "Версия: 0.1.0 (MVP)\n\n"
        "Этот бот использует искусственный интеллект для:\n"
        "• Создания персонализированных планов\n"
        "• Анализа самочувствия\n"
        "• Предотвращения перетренированности\n"
        "• Адаптации плана под твой прогресс"
    )


# --- Запуск бота ---
async def main():
    """Основная функция запуска бота."""
    if not settings.telegram_bot_token:
        logger.warning("TELEGRAM_BOT_TOKEN не установлен. Бот не будет запущен.")
        return

    logger.info("Запуск Telegram-бота...")

    # Удаление webhook если он был установлен
    await bot.delete_webhook(drop_pending_updates=True)

    # Запуск поллинга
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
