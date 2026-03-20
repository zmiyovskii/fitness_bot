from dataclasses import dataclass
import os

from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    bot_token: str
    database_url: str = "sqlite:///fitness_bot.db"


settings = Settings(
    bot_token=os.getenv("BOT_TOKEN", ""),
)

if not settings.bot_token:
    raise ValueError("BOT_TOKEN not found in .env")