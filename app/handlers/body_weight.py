from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message
from sqlalchemy import select

from app.database.models import BodyWeightLog, User
from app.database.session import SessionLocal
from app.services.body_weight_service import get_last_body_weight, get_recent_body_weights

router = Router()


class BodyWeightStates(StatesGroup):
    waiting_for_weight = State()


@router.message(F.text == "Моя вага")
async def my_weight_handler(message: Message, state: FSMContext) -> None:
    with SessionLocal() as db:
        user = db.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        ).scalar_one_or_none()

        if not user:
            await message.answer("Спочатку натисни /start")
            return

        last_weight = get_last_body_weight(db, user.id)
        recent_weights = get_recent_body_weights(db, user.id, limit=5)

    text = ["Вага тіла:\n"]

    if last_weight:
        text.append(f"• Остання вага: {last_weight.weight:g} кг")
    else:
        text.append("• Поки що нема записів")

    text.append("")
    text.append("Останні записи:")

    if recent_weights:
        for item in recent_weights:
            text.append(f"• {item.weight:g} кг")
    else:
        text.append("• Немає")

    text.append("")
    text.append("Напиши нову вагу числом. Наприклад: 58.4")

    await state.set_state(BodyWeightStates.waiting_for_weight)
    await message.answer("\n".join(text))


@router.message(BodyWeightStates.waiting_for_weight)
async def save_body_weight_handler(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").replace(",", ".").strip()

    try:
        weight = float(raw)
        if weight <= 0:
            raise ValueError
    except Exception:
        await message.answer("Напиши нормальне число. Наприклад: 58 або 58.4")
        return

    with SessionLocal() as db:
        user = db.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        ).scalar_one_or_none()

        if not user:
            await message.answer("Спочатку натисни /start")
            await state.clear()
            return

        last_weight = get_last_body_weight(db, user.id)

        new_log = BodyWeightLog(user_id=user.id, weight=weight)
        db.add(new_log)
        db.commit()

    text = [f"Вагу записано: {weight:g} кг"]

    if last_weight:
        diff = weight - last_weight.weight
        if diff > 0:
            text.append(f"Зміна від минулого разу: +{diff:g} кг")
        elif diff < 0:
            text.append(f"Зміна від минулого разу: {diff:g} кг")
        else:
            text.append("Вага не змінилась")

    await message.answer("\n".join(text))
    await state.clear()