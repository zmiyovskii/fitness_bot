from app.bot import bot, dp
from app.database.init_db import init_db
from app.handlers import start, menu, workouts, settings, progress, body_weight
from app.scheduler.reminders import setup_scheduler


async def on_startup() -> None:
    init_db()
    setup_scheduler(bot)


def register_routers() -> None:
    dp.include_router(start.router)
    dp.include_router(menu.router)
    dp.include_router(workouts.router)
    dp.include_router(settings.router)
    dp.include_router(progress.router)
    dp.include_router(body_weight.router)


async def main() -> None:
    register_routers()
    await on_startup()
    await dp.start_polling(bot)