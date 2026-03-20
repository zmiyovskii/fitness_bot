from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from sqlalchemy import select

from app.database.models import User
from app.database.session import SessionLocal
from app.keyboards.main_menu import get_main_menu
from app.services.workout_service import get_today_workout

router = Router()


@router.message(F.text == "Сьогоднішній план")
async def today_plan_handler(message: Message) -> None:
    code, exercises = get_today_workout()

    text = [f"Сьогодні тренування {code}:\n"]
    for i, ex in enumerate(exercises, start=1):
        text.append(f"{i}. {ex['name']} — {ex['sets']}×{ex['reps']}")

    await message.answer("\n".join(text))


@router.message(F.text == "Стрік")
async def streak_handler(message: Message) -> None:
    with SessionLocal() as db:
        user = db.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        ).scalar_one_or_none()

        if not user:
            await message.answer("Спочатку натисни /start")
            return

        current_streak = user.current_streak
        best_streak = user.best_streak

    await message.answer(
        f"Стрік:\n\n"
        f"• Зараз: {current_streak}\n"
        f"• Рекорд: {best_streak}"
    )


@router.callback_query(F.data == "back_to_menu")
async def back_to_menu_handler(callback: CallbackQuery) -> None:
    await callback.message.answer(
        "Повернув у головне меню.",
        reply_markup=get_main_menu(),
    )
    await callback.answer()