from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy import func, select

from app.database.models import ExerciseLog, User, WorkoutLog
from app.database.session import SessionLocal
from app.services.progress_service import get_recent_exercise_logs

router = Router()


@router.message(F.text == "Прогрес")
async def progress_handler(message: Message) -> None:
    with SessionLocal() as db:
        user = db.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        ).scalar_one_or_none()

        if not user:
            await message.answer("Спочатку натисни /start")
            return

        total_workouts = db.execute(
            select(func.count()).select_from(WorkoutLog).where(WorkoutLog.user_id == user.id)
        ).scalar() or 0

        total_exercises = db.execute(
            select(func.count()).select_from(ExerciseLog).where(ExerciseLog.user_id == user.id)
        ).scalar() or 0

        recent_logs = get_recent_exercise_logs(db, user.id, limit=5)

        text = [
            "Твій прогрес:\n",
            f"• Всього тренувань: {total_workouts}",
            f"• Всього записаних вправ: {total_exercises}",
            f"• Поточний стрік: {user.current_streak}",
            f"• Найкращий стрік: {user.best_streak}",
            "",
            "Останні вправи:",
        ]

        if recent_logs:
            for log in recent_logs:
                text.append(
                    f"• {log.exercise_name} — {log.weight:g} кг, {log.sets_done}×{log.reps_done}"
                )
        else:
            text.append("• Поки що нема записів")

    await message.answer("\n".join(text))