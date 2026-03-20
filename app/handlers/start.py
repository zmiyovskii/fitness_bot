from datetime import time

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from sqlalchemy import select

from app.database.models import User
from app.database.session import SessionLocal
from app.keyboards.main_menu import get_main_menu

router = Router()


@router.message(CommandStart())
async def start_handler(message: Message) -> None:
    with SessionLocal() as db:
        existing_user = db.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        ).scalar_one_or_none()

        if not existing_user:
            user = User(
                telegram_id=message.from_user.id,
                username=message.from_user.username,
                first_name=message.from_user.first_name,
                reminder_time=time(hour=18, minute=0),
                reminders_enabled=True,
            )
            db.add(user)
            db.commit()

    await message.answer(
        "Бро, бот готовий.\n\n"
        "Тут буде тренування, стрік, прогрес і нагадування.\n"
        "Тицяй кнопку нижче.",
        reply_markup=get_main_menu(),
    )