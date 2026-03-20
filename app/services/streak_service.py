from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.database.models import User


def update_streak(user: User, db: Session) -> None:
    today = date.today()

    if user.last_completed_date == today:
        return

    if user.last_completed_date == today - timedelta(days=1):
        user.current_streak += 1
    else:
        user.current_streak = 1

    if user.current_streak > user.best_streak:
        user.best_streak = user.current_streak

    user.last_completed_date = today
    db.commit()