"""Тесты AI-модуля."""

import pytest
from src.agent import ai_trainer


@pytest.mark.asyncio
async def test_create_default_plan():
    """Тест создания базового плана."""
    goals = {"goal_type": "5k", "target_distance": 5}
    plan = ai_trainer._create_default_plan(goals)

    assert "plan_name" in plan
    assert "description" in plan
    assert "weeks" in plan
    assert len(plan["weeks"]) == 8
    assert plan["weeks"][0]["week_number"] == 1


@pytest.mark.asyncio
async def test_create_default_analysis():
    """Тест создания базового анализа."""
    wellbeing_data = {
        "morning_energy": 8,
        "sleep_quality": 7,
        "mood": 8,
        "muscle_soreness": 2,
    }

    analysis = ai_trainer._create_default_analysis(wellbeing_data)

    assert "overtraining_risk" in analysis
    assert "analysis" in analysis
    assert "recommendations" in analysis
    assert analysis["overtraining_risk"] in ["low", "medium", "high"]


@pytest.mark.asyncio
async def test_analyze_wellbeing_high_risk():
    """Тест анализа с высоким риском перетренированности."""
    wellbeing_data = {
        "morning_energy": 2,
        "sleep_quality": 3,
        "mood": 2,
        "muscle_soreness": 9,
    }

    analysis = ai_trainer._create_default_analysis(wellbeing_data)

    assert analysis["overtraining_risk"] == "high"


@pytest.mark.asyncio
async def test_analyze_wellbeing_low_risk():
    """Тест анализа с низким риском перетренированности."""
    wellbeing_data = {
        "morning_energy": 9,
        "sleep_quality": 9,
        "mood": 9,
        "muscle_soreness": 1,
    }

    analysis = ai_trainer._create_default_analysis(wellbeing_data)

    assert analysis["overtraining_risk"] == "low"
