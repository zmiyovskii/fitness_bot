from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_workout_list_kb(workout_code: str, exercises: list[dict]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for index, exercise in enumerate(exercises):
        builder.button(
            text=f"{index + 1}. {exercise['name']}",
            callback_data=f"exercise:{workout_code}:{index}",
        )

    builder.button(text="🏠 Назад в меню", callback_data="back_to_menu")
    builder.adjust(1)

    return builder.as_markup()


def get_exercise_kb(workout_code: str, index: int, total: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.button(text="✅ Записати вправу", callback_data=f"log_exercise:{workout_code}:{index}")

    if index > 0:
        builder.button(text="⬅️ Попередня", callback_data=f"exercise:{workout_code}:{index - 1}")

    if index < total - 1:
        builder.button(text="➡️ Наступна", callback_data=f"exercise:{workout_code}:{index + 1}")

    builder.button(text="📋 До списку вправ", callback_data=f"back_workout:{workout_code}")
    builder.button(text="🏠 Назад в меню", callback_data="back_to_menu")

    builder.adjust(1, 2, 1, 1)
    return builder.as_markup()


def get_finish_workout_kb(workout_code: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🏁 Завершити тренування", callback_data=f"finish:{workout_code}")
    builder.button(text="📋 До списку вправ", callback_data=f"back_workout:{workout_code}")
    builder.button(text="🏠 Назад в меню", callback_data="back_to_menu")
    builder.adjust(1)
    return builder.as_markup()


def get_after_log_kb(workout_code: str, index: int, total: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    if index < total - 1:
        builder.button(text="➡️ Наступна вправа", callback_data=f"exercise:{workout_code}:{index + 1}")
    else:
        builder.button(text="🏁 До завершення тренування", callback_data=f"finish_screen:{workout_code}")

    builder.button(text="📋 До списку вправ", callback_data=f"back_workout:{workout_code}")
    builder.button(text="🏠 Назад в меню", callback_data="back_to_menu")
    builder.adjust(1)
    return builder.as_markup()