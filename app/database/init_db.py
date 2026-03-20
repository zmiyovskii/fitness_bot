from app.database.base import Base
from app.database.models import User, WorkoutLog, ExerciseLog, BodyWeightLog
from app.database.session import engine


def init_db() -> None:
    Base.metadata.create_all(bind=engine)