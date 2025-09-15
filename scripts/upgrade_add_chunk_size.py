from __future__ import annotations

from sqlalchemy import text

from core.db import create_engine_from_env


def main() -> None:
    engine = create_engine_from_env()
    with engine.begin() as conn:
        conn.execute(text("ALTER TABLE teashop.description_chunks ADD COLUMN IF NOT EXISTS chunk_size INTEGER"))
    print("Column chunk_size ensured on teashop.description_chunks")


if __name__ == "__main__":
    main()


