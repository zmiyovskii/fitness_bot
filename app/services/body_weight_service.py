from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.database.models import BodyWeightLog


def get_last_body_weight(db: Session, user_id: int) -> BodyWeightLog | None:
    return db.execute(
        select(BodyWeightLog)
        .where(BodyWeightLog.user_id == user_id)
        .order_by(desc(BodyWeightLog.logged_at))
    ).scalars().first()


def get_recent_body_weights(db: Session, user_id: int, limit: int = 5) -> list[BodyWeightLog]:
    return db.execute(
        select(BodyWeightLog)
        .where(BodyWeightLog.user_id == user_id)
        .order_by(desc(BodyWeightLog.logged_at))
        .limit(limit)
    ).scalars().all()