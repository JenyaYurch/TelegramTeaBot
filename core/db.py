from __future__ import annotations

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from infra.config import load_settings


def create_engine_from_env(echo: bool = False) -> Engine:
    settings = load_settings()
    return create_engine(settings.database_url, echo=echo, future=True)


def test_connection(engine: Engine) -> str:
    with engine.connect() as conn:
        version = conn.execute(text("select version()")).scalar()
    return str(version)


