from datetime import time

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message
from sqlalchemy import select

from app.database.models import User
from app.database.session import SessionLocal
from app.keyboards.settings_kb import get_settings_kb

router = Router()


class SettingsStates(StatesGroup):
    waiting_for_reminder_time = State()


def format_time_value(value: time | None) -> str:
    if not value:
        return "не задано"
    return value.strftime("%H:%M")


@router.message(F.text == "Налаштування")
async def settings_handler(message: Message) -> None:
    with SessionLocal() as db:
        user = db.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        ).scalar_one_or_none()

        if not user:
            await message.answer("Спочатку натисни /start")
            return

        reminder_time_text = format_time_value(user.reminder_time)

    await message.answer(
        "Налаштування бота:",
        reply_markup=get_settings_kb(
            reminders_enabled=user.reminders_enabled,
            reminder_time_text=reminder_time_text,
        ),
    )


@router.callback_query(F.data == "toggle_reminders")
async def toggle_reminders_handler(callback: CallbackQuery) -> None:
    with SessionLocal() as db:
        user = db.execute(
            select(User).where(User.telegram_id == callback.from_user.id)
        ).scalar_one_or_none()

        if not user:
            await callback.answer("Спочатку натисни /start", show_alert=True)
            return

        user.reminders_enabled = not user.reminders_enabled
        db.commit()
        db.refresh(user)

        reminder_time_text = format_time_value(user.reminder_time)

    await callback.message.edit_text(
        "Налаштування бота:",
        reply_markup=get_settings_kb(
            reminders_enabled=user.reminders_enabled,
            reminder_time_text=reminder_time_text,
        ),
    )
    await callback.answer("Оновлено")


@router.callback_query(F.data == "change_reminder_time")
async def change_reminder_time_handler(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(SettingsStates.waiting_for_reminder_time)
    await callback.message.answer(
        "Введи новий час нагадування у форматі HH:MM\n"
        "Наприклад: 18:30"
    )
    await callback.answer()


@router.message(SettingsStates.waiting_for_reminder_time)
async def save_reminder_time_handler(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip()

    try:
        hour_str, minute_str = raw.split(":")
        hour = int(hour_str)
        minute = int(minute_str)

        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            raise ValueError

        new_time = time(hour=hour, minute=minute)
    except Exception:
        await message.answer(
            "Неправильний формат.\n"
            "Напиши так: 18:30"
        )
        return

    with SessionLocal() as db:
        user = db.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        ).scalar_one_or_none()

        if not user:
            await message.answer("Спочатку натисни /start")
            await state.clear()
            return

        user.reminder_time = new_time
        db.commit()
        db.refresh(user)

        reminder_time_text = format_time_value(user.reminder_time)

    await message.answer(
        f"Час нагадування змінено на {reminder_time_text}",
        reply_markup=get_settings_kb(
            reminders_enabled=user.reminders_enabled,
            reminder_time_text=reminder_time_text,
        ),
    )
    await state.clear()