from __future__ import annotations

from sqlalchemy import text

from core.db import create_engine_from_env


def main() -> None:
    engine = create_engine_from_env()
    with engine.begin() as conn:
        conn.execute(text("ALTER TABLE teashop.embedding_vectors ADD COLUMN IF NOT EXISTS normalized_embedding JSON"))
    print("Column normalized_embedding ensured on teashop.embedding_vectors")


if __name__ == "__main__":
    main()


