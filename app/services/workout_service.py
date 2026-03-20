from datetime import date

from app.data.workouts import WORKOUTS


def get_today_workout_code() -> str:
    # Просте чергування A / B
    return "A" if date.today().day % 2 == 0 else "B"


def get_today_workout() -> tuple[str, list[dict]]:
    code = get_today_workout_code()
    return code, WORKOUTS[code]


def get_workout_by_code(code: str) -> list[dict]:
    return WORKOUTS[code]