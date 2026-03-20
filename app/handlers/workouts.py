from datetime import date, datetime

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message
from sqlalchemy import func, select

from app.data.workouts import WORKOUTS
from app.database.models import ExerciseLog, User, WorkoutLog
from app.database.session import SessionLocal
from app.keyboards.workout_kb import (
    get_after_log_kb,
    get_exercise_kb,
    get_finish_workout_kb,
    get_workout_list_kb,
)
from app.scheduler.reminders import schedule_reminder_in_10_minutes
from app.services.progress_service import get_best_weight, get_last_exercise_log
from app.services.streak_service import update_streak
from app.services.workout_service import get_today_workout

router = Router()


class ExerciseLogStates(StatesGroup):
    waiting_for_weight = State()


@router.message(F.text == "Почати тренування")
async def start_workout_handler(message: Message) -> None:
    code, exercises = get_today_workout()

    await message.answer(
        f"Тренування {code}\n"
        f"Full body без ніг.\n\n"
        f"Обери вправу:",
        reply_markup=get_workout_list_kb(code, exercises),
    )


@router.callback_query(F.data == "start_today_workout")
async def start_today_workout_callback(callback: CallbackQuery) -> None:
    code, exercises = get_today_workout()

    await callback.message.answer(
        f"Тренування {code}\n"
        f"Full body без ніг.\n\n"
        f"Обери вправу:",
        reply_markup=get_workout_list_kb(code, exercises),
    )
    await callback.answer()


@router.callback_query(F.data == "remind_in_10")
async def remind_in_10_handler(callback: CallbackQuery) -> None:
    schedule_reminder_in_10_minutes(callback.bot, callback.from_user.id)

    await callback.message.answer("Окей, нагадаю через 10 хв.")
    await callback.answer("Нагадування поставив")


@router.callback_query(F.data == "skip_today_reminder")
async def skip_today_reminder_handler(callback: CallbackQuery) -> None:
    await callback.message.answer("Добре, сьогодні пропускаємо.")
    await callback.answer("Скасовано")


@router.callback_query(F.data.startswith("exercise:"))
async def exercise_detail_handler(callback: CallbackQuery) -> None:
    _, workout_code, index_str = callback.data.split(":")
    index = int(index_str)

    exercises = WORKOUTS[workout_code]
    exercise = exercises[index]
    total = len(exercises)

    text = (
        f"{exercise['name']}\n\n"
        f"Підходи: {exercise['sets']}\n"
        f"Повтори: {exercise['reps']}\n\n"
        f"Як робити:\n{exercise['details']}\n\n"
        f"Вправа {index + 1} з {total}"
    )

    await callback.message.edit_text(
        text,
        reply_markup=get_exercise_kb(workout_code, index, total),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("back_workout:"))
async def back_to_workout_handler(callback: CallbackQuery) -> None:
    _, workout_code = callback.data.split(":")
    exercises = WORKOUTS[workout_code]

    await callback.message.edit_text(
        f"Тренування {workout_code}\n"
        f"Full body без ніг.\n\n"
        f"Обери вправу:",
        reply_markup=get_workout_list_kb(workout_code, exercises),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("log_exercise:"))
async def log_exercise_handler(callback: CallbackQuery, state: FSMContext) -> None:
    _, workout_code, index_str = callback.data.split(":")
    index = int(index_str)

    exercise = WORKOUTS[workout_code][index]

    await state.set_state(ExerciseLogStates.waiting_for_weight)
    await state.update_data(workout_code=workout_code, index=index)

    await callback.message.answer(
        f"Введи вагу для вправи:\n"
        f"{exercise['name']}\n\n"
        f"Наприклад: 20\n"
        f"Якщо без ваги — напиши 0"
    )
    await callback.answer()


@router.message(ExerciseLogStates.waiting_for_weight)
async def save_exercise_weight_handler(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").replace(",", ".").strip()

    try:
        weight = float(raw)
        if weight < 0:
            raise ValueError
    except Exception:
        await message.answer("Напиши нормальне число. Наприклад: 20 або 7.5")
        return

    data = await state.get_data()
    workout_code = data["workout_code"]
    index = data["index"]

    exercise = WORKOUTS[workout_code][index]
    total = len(WORKOUTS[workout_code])

    sets_done = int(exercise["sets"])
    reps_done = exercise["reps"]

    with SessionLocal() as db:
        user = db.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        ).scalar_one_or_none()

        if not user:
            await message.answer("Спочатку натисни /start")
            await state.clear()
            return

        previous_log = get_last_exercise_log(db, user.id, exercise["name"])
        best_weight = get_best_weight(db, user.id, exercise["name"])

        log = ExerciseLog(
            user_id=user.id,
            workout_code=workout_code,
            exercise_name=exercise["name"],
            sets_done=sets_done,
            reps_done=reps_done,
            weight=weight,
        )
        db.add(log)
        db.commit()

    text = [
        "Вправу записано:",
        f"• {exercise['name']}",
        f"• Вага: {weight:g} кг",
        f"• Схема: {sets_done}×{reps_done}",
    ]

    if previous_log:
        diff = weight - previous_log.weight
        if diff > 0:
            text.append(f"• Прогрес від минулого разу: +{diff:g} кг")
        elif diff < 0:
            text.append(f"• Менше від минулого разу: {diff:g} кг")
        else:
            text.append("• Та сама вага, що й минулого разу")

    if best_weight is not None:
        if weight > best_weight:
            text.append("• Новий особистий рекорд по вазі")
        else:
            text.append(f"• Найкраща вага досі: {best_weight:g} кг")
    else:
        text.append("• Це твій перший запис по цій вправі")

    await message.answer(
        "\n".join(text),
        reply_markup=get_after_log_kb(workout_code, index, total),
    )

    await state.clear()


@router.callback_query(F.data.startswith("finish_screen:"))
async def finish_screen_handler(callback: CallbackQuery) -> None:
    _, workout_code = callback.data.split(":")

    await callback.message.edit_text(
        "Всі вправи вже записані.\n"
        "Тисни завершити тренування.",
        reply_markup=get_finish_workout_kb(workout_code),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("finish:"))
async def finish_workout_handler(callback: CallbackQuery) -> None:
    _, workout_code = callback.data.split(":")

    today_start = datetime.combine(date.today(), datetime.min.time())
    tomorrow_start = datetime.combine(date.today(), datetime.max.time())

    with SessionLocal() as db:
        user = db.execute(
            select(User).where(User.telegram_id == callback.from_user.id)
        ).scalar_one_or_none()

        if not user:
            await callback.answer("Спочатку натисни /start", show_alert=True)
            return

        exercises_count_today = db.execute(
            select(func.count()).select_from(ExerciseLog).where(
                ExerciseLog.user_id == user.id,
                ExerciseLog.workout_code == workout_code,
                ExerciseLog.logged_at >= today_start,
            )
        ).scalar() or 0

        if exercises_count_today == 0:
            await callback.answer("Ти ще не записав жодної вправи", show_alert=True)
            return

        log = WorkoutLog(user_id=user.id, workout_code=workout_code)
        db.add(log)
        db.commit()

        update_streak(user, db)

        current_streak = user.current_streak
        best_streak = user.best_streak

    await callback.message.answer(
        "Тренування завершено, козаче.\n\n"
        f"• Записано вправ: {exercises_count_today}\n"
        f"• Поточний стрік: {current_streak}\n"
        f"• Рекорд: {best_streak}\n"
        "• Прогрес збережено"
    )
    await callback.answer("Тренування збережено")