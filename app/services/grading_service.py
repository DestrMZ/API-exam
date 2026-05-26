from __future__ import annotations

PASSING_PERCENT = 75.0


def score_percent(correct: int, total: int) -> float:
    if total <= 0:
        return 0.0
    return 100.0 * correct / total


def grade_for_percent(percent: float) -> str:
    if percent < 75:
        return "неудовлетворительно"
    if percent < 85:
        return "удовлетворительно"
    if percent < 95:
        return "хорошо"
    return "отлично"


def calculate_grade(score: int, total: int) -> tuple[float, str, bool]:
    percent = score_percent(score, total)
    return percent, grade_for_percent(percent), percent >= PASSING_PERCENT
