import os
from dataclasses import dataclass
from pathlib import Path

try:
    # Load variables from local env file so os.getenv can see them
    from dotenv import load_dotenv  # type: ignore

    # Prefer env.env per project convention; fallback to .env if present
    env_file = "env.env" if Path("env.env").exists() else ".env"
    load_dotenv(dotenv_path=env_file, override=False)
except Exception:
    # If python-dotenv is not installed, proceed with system env only
    pass


@dataclass(frozen=True)
class Settings:
    database_url: str
    telegram_token: str | None


def load_settings() -> Settings:
    database_url = os.getenv(
        "DATABASE_URL", os.getenv("DB_URL", "postgresql://postgres:48fo27cl@localhost:5432/postgres")
    )
    telegram_token = os.getenv("TELEGRAM_TOKEN")
    return Settings(database_url=database_url, telegram_token=telegram_token)


