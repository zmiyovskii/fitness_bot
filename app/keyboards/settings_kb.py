from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_settings_kb(reminders_enabled: bool, reminder_time_text: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    status_text = "🔔 Нагадування: увімкнено" if reminders_enabled else "🔕 Нагадування: вимкнено"

    builder.button(text=status_text, callback_data="toggle_reminders")
    builder.button(text=f"🕒 Час: {reminder_time_text}", callback_data="change_reminder_time")
    builder.button(text="🏠 Назад в меню", callback_data="back_to_menu")

    builder.adjust(1)
    return builder.as_markup()


def get_remind_later_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.button(text="▶️ Почати тренування", callback_data="start_today_workout")
    builder.button(text="⏰ Нагадати через 10 хв", callback_data="remind_in_10")
    builder.button(text="❌ Пропустити сьогодні", callback_data="skip_today_reminder")

    builder.adjust(1)
    return builder.as_markup()