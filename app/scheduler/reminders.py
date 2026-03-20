from datetime import datetime, timedelta

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select

from app.database.models import User
from app.database.session import SessionLocal
from app.keyboards.settings_kb import get_remind_later_kb
from app.services.workout_service import get_today_workout


scheduler = AsyncIOScheduler()


async def send_training_reminders(bot: Bot) -> None:
    now = datetime.now().time().replace(second=0, microsecond=0)

    with SessionLocal() as db:
        users = db.execute(
            select(User).where(
                User.reminders_enabled.is_(True),
                User.reminder_time == now,
            )
        ).scalars().all()

    code, _ = get_today_workout()

    for user in users:
        try:
            await bot.send_message(
                user.telegram_id,
                f"Час тренування, бро.\n"
                f"Сьогодні в тебе тренування {code}.",
                reply_markup=get_remind_later_kb(),
            )
        except Exception:
            pass


async def send_delayed_reminder(bot: Bot, telegram_id: int) -> None:
    code, _ = get_today_workout()

    try:
        await bot.send_message(
            telegram_id,
            f"Нагадую ще раз.\n"
            f"Сьогодні в тебе тренування {code}. Не зливайся 😄",
            reply_markup=get_remind_later_kb(),
        )
    except Exception:
        pass


def schedule_reminder_in_10_minutes(bot: Bot, telegram_id: int) -> None:
    run_at = datetime.now() + timedelta(minutes=10)

    scheduler.add_job(
        send_delayed_reminder,
        trigger="date",
        run_date=run_at,
        args=[bot, telegram_id],
        id=f"remind_10_{telegram_id}_{int(run_at.timestamp())}",
        replace_existing=False,
    )


def setup_scheduler(bot: Bot) -> None:
    scheduler.add_job(send_training_reminders, "interval", minutes=1, args=[bot])
    scheduler.start()