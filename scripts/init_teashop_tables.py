from __future__ import annotations

from core.models_teashop import init_db


def main() -> None:
    init_db()
    print("teashop tables ensured.")


if __name__ == "__main__":
    main()


