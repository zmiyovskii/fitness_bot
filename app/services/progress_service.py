from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.database.models import ExerciseLog


def get_last_exercise_log(db: Session, user_id: int, exercise_name: str) -> ExerciseLog | None:
    return db.execute(
        select(ExerciseLog)
        .where(
            ExerciseLog.user_id == user_id,
            ExerciseLog.exercise_name == exercise_name,
        )
        .order_by(desc(ExerciseLog.logged_at))
    ).scalars().first()


def get_best_weight(db: Session, user_id: int, exercise_name: str) -> float | None:
    logs = db.execute(
        select(ExerciseLog)
        .where(
            ExerciseLog.user_id == user_id,
            ExerciseLog.exercise_name == exercise_name,
        )
        .order_by(desc(ExerciseLog.weight))
    ).scalars().all()

    if not logs:
        return None

    return logs[0].weight


def get_recent_exercise_logs(db: Session, user_id: int, limit: int = 5) -> list[ExerciseLog]:
    return db.execute(
        select(ExerciseLog)
        .where(ExerciseLog.user_id == user_id)
        .order_by(desc(ExerciseLog.logged_at))
        .limit(limit)
    ).scalars().all()