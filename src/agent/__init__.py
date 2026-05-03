"""AI модуль с LangChain для генерации и корректировки планов тренировок."""

import json
from typing import Optional
from datetime import datetime, timedelta

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage, SystemMessage

from src.config import get_settings

settings = get_settings()


class AIFitnessTrainer:
    """AI-тренер для генерации и анализа планов тренировок."""

    def __init__(self):
        """Инициализация AI-тренера."""
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.7,
            openai_api_key=settings.openai_api_key,
        )

    async def generate_training_plan(
        self, goals: dict, user_id: int
    ) -> dict:
        """
        Сгенерировать план тренировок на основе целей пользователя.

        Args:
            goals: Словарь с целями (goal_type, target_distance, deadline, etc.)
            user_id: ID пользователя в БД

        Returns:
            Словарь с сгенерированным планом тренировок
        """
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "Ты — профессиональный тренер по бегу. Создай персонализированный план тренировок на основе целей пользователя. "
                    "Учитывай текущий уровень подготовки, цель и срок достижения. "
                    "План должен быть безопасным и прогрессивным, избегать перетренированности.",
                ),
                (
                    "human",
                    "Цели пользователя: {goals}\n"
                    "Создай план тренировок на 8-12 недель. "
                    "Формат ответа: JSON с ключами 'plan_name', 'description', 'weeks'. "
                    "Каждая неделя содержит 'week_number', 'week_start', 'workouts'. "
                    "Каждая тренировка: 'day', 'type', 'distance_km', 'duration_min', 'notes'.",
                ),
            ]
        )

        chain = prompt | self.llm

        response = await chain.ainvoke({"goals": json.dumps(goals, ensure_ascii=False)})
        content = response.content

        # Пытаемся извлечь JSON из ответа
        try:
            # Ищем JSON в ответе
            import re

            json_match = re.search(r"\{.*\}", content, re.DOTALL)
            if json_match:
                plan_data = json.loads(json_match.group())
            else:
                plan_data = json.loads(content)
        except json.JSONDecodeError:
            # Если не удалось распарсить, создаем базовый план
            plan_data = self._create_default_plan(goals)

        return {
            "success": True,
            "plan": plan_data,
            "message": "План тренировок успешно создан",
        }

    async def analyze_wellbeing(
        self, user_id: int, wellbeing_data: dict
    ) -> dict:
        """
        Проанализировать самочувствие пользователя и дать рекомендации.

        Args:
            user_id: ID пользователя
            wellbeing_data: Данные о самочувствии (энергия, сон, боль, настроение)

        Returns:
            Анализ и рекомендации
        """
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "Ты — тренер по бегу, специализирующийся на предотвращении перетренированности. "
                    "Анализируй самочувствие спортсмена и давай рекомендации по нагрузкам.",
                ),
                (
                    "human",
                    "Данные о самочувствии: {wellbeing_data}\n"
                    "Оцени риск перетренированности (low/medium/high) и дай рекомендации. "
                    "Формат: JSON с ключами 'overtraining_risk', 'analysis', 'recommendations'.",
                ),
            ]
        )

        chain = prompt | self.llm

        response = await chain.ainvoke(
            {"wellbeing_data": json.dumps(wellbeing_data, ensure_ascii=False)}
        )

        content = response.content

        try:
            import re

            json_match = re.search(r"\{.*\}", content, re.DOTALL)
            if json_match:
                analysis = json.loads(json_match.group())
            else:
                analysis = json.loads(content)
        except json.JSONDecodeError:
            analysis = self._create_default_analysis(wellbeing_data)

        return analysis

    async def adjust_training_plan(
        self, user_id: int, current_plan: dict, wellbeing_logs: list[dict]
    ) -> dict:
        """
        Корректировать план тренировок на основе истории самочувствия.

        Args:
            user_id: ID пользователя
            current_plan: Текущий план тренировок
            wellbeing_logs: История записей о самочувствии

        Returns:
            Корректированный план
        """
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "Ты — умный тренер, который адаптирует планы тренировок под состояние спортсмена. "
                    "Если есть признаки усталости или перетренированности — снижай нагрузку. "
                    "Если всё хорошо — можно увеличить интенсивность.",
                ),
                (
                    "human",
                    "Текущий план: {current_plan}\n"
                    "История самочувствия: {wellbeing_logs}\n"
                    "Скорректируй план на следующую неделю. "
                    "Формат: JSON с ключом 'adjusted_week' и списком тренировок.",
                ),
            ]
        )

        chain = prompt | self.llm

        response = await chain.ainvoke(
            {
                "current_plan": json.dumps(current_plan, ensure_ascii=False),
                "wellbeing_logs": json.dumps(wellbeing_logs, ensure_ascii=False),
            }
        )

        content = response.content

        try:
            import re

            json_match = re.search(r"\{.*\}", content, re.DOTALL)
            if json_match:
                adjusted = json.loads(json_match.group())
            else:
                adjusted = {"adjusted_week": current_plan.get("weeks", [])[-1] if current_plan.get("weeks") else []}

        return {
            "success": True,
            "adjusted_plan": adjusted,
            "message": "План успешно скорректирован",
        }

    def _create_default_plan(self, goals: dict) -> dict:
        """Создать базовый план, если AI не вернул JSON."""
        goal_type = goals.get("goal_type", "5k")
        target_distance = goals.get("target_distance", 5)

        weeks = []
        current_date = datetime.now()

        for week in range(8):
            week_start = current_date + timedelta(weeks=week)
            workouts = []

            # Базовая структура тренировок
            if week < 3:
                # Недели 1-3: база
                workouts = [
                    {"day": "monday", "type": "easy", "distance_km": 3 + week * 0.5, "duration_min": 25 + week * 3},
                    {"day": "wednesday", "type": "moderate", "distance_km": 4 + week * 0.5, "duration_min": 30 + week * 3},
                    {"day": "friday", "type": "easy", "distance_km": 3 + week * 0.3, "duration_min": 25 + week * 2},
                    {"day": "sunday", "type": "long", "distance_km": 5 + week, "duration_min": 40 + week * 5},
                ]
            elif week < 6:
                # Недели 4-6: интенсивность
                workouts = [
                    {"day": "monday", "type": "intervals", "distance_km": 5 + week * 0.3, "duration_min": 35 + week * 3},
                    {"day": "wednesday", "type": "tempo", "distance_km": 6 + week * 0.3, "duration_min": 40 + week * 3},
                    {"day": "friday", "type": "easy", "distance_km": 4, "duration_min": 30},
                    {"day": "sunday", "type": "long", "distance_km": 8 + week, "duration_min": 50 + week * 5},
                ]
            else:
                # Недели 7-8: пик и снижение
                if week == 6:
                    workouts = [
                        {"day": "monday", "type": "intervals", "distance_km": target_distance * 0.8, "duration_min": 45},
                        {"day": "wednesday", "type": "tempo", "distance_km": target_distance * 0.6, "duration_min": 40},
                        {"day": "friday", "type": "easy", "distance_km": 3, "duration_min": 25},
                        {"day": "sunday", "type": "race", "distance_km": target_distance, "duration_min": target_distance * 5},
                    ]
                else:
                    workouts = [
                        {"day": "monday", "type": "easy", "distance_km": 3, "duration_min": 25},
                        {"day": "wednesday", "type": "moderate", "distance_km": 4, "duration_min": 30},
                        {"day": "friday", "type": "rest", "distance_km": 0, "duration_min": 0},
                        {"day": "sunday", "type": "race", "distance_km": target_distance, "duration_min": target_distance * 5},
                    ]

            weeks.append({
                "week_number": week + 1,
                "week_start": week_start.strftime("%Y-%m-%d"),
                "workouts": workouts,
            })

        return {
            "plan_name": f"План для {target_distance} км",
            "description": f"8-недельный план подготовки к дистанции {target_distance} км",
            "weeks": weeks,
        }

    def _create_default_analysis(self, wellbeing_data: dict) -> dict:
        """Создать базовый анализ, если AI не вернул JSON."""
        # Простая эвристика
        scores = [
            wellbeing_data.get("morning_energy", 5),
            wellbeing_data.get("sleep_quality", 5),
            wellbeing_data.get("mood", 5),
        ]
        soreness = wellbeing_data.get("muscle_soreness", 1)

        avg_score = sum(scores) / len(scores)

        if avg_score < 5 or soreness > 7:
            risk = "high"
            recommendations = ["Снизьте нагрузку на этой неделе", "Уделите больше времени восстановлению", "Рассмотрите дополнительные дни отдыха"]
        elif avg_score < 7 or soreness > 5:
            risk = "medium"
            recommendations = ["Слегка снизьте интенсивность", "Следите за сном и питанием", "Добавьте дни активного восстановления"]
        else:
            risk = "low"
            recommendations = ["Вы в отличной форме", "Можете продолжать текущий план", "Не забывайте о разминке и заминке"]

        return {
            "overtraining_risk": risk,
            "analysis": f"Средний показатель самочувствия: {avg_score:.1f}/10",
            "recommendations": recommendations,
        }


# Глобальный экземпляр AI-тренера
ai_trainer = AIFitnessTrainer()