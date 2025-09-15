from __future__ import annotations

from sqlalchemy import text

from core.db import create_engine_from_env


def main() -> None:
    engine = create_engine_from_env()
    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS teashop"))
    print("Schema 'teashop' ensured.")


if __name__ == "__main__":
    main()


