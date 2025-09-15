from __future__ import annotations

import argparse
from statistics import mean
from typing import List, Tuple

from sqlalchemy import desc

from core.models_teashop import SessionLocal, DescriptionChunk


def fetch_lengths(product_id: str | None, limit: int | None) -> List[Tuple[int, int]]:
    session = SessionLocal()
    try:
        q = session.query(DescriptionChunk.id, DescriptionChunk.chunk_size)
        if product_id:
            q = q.filter(DescriptionChunk.product_id == product_id)
        q = q.order_by(desc(DescriptionChunk.id))
        if limit:
            q = q.limit(limit)
        rows = q.all()
        return [(rid, (size or 0)) for rid, size in rows]
    finally:
        session.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--product-id", type=str, default=None)
    parser.add_argument("--limit", type=int, default=50)
    args = parser.parse_args()

    rows = fetch_lengths(args.product_id, args.limit)
    if not rows:
        print("No chunks found")
        return

    sizes = [size for _, size in rows]
    print(f"Chunks: {len(rows)} | min={min(sizes)} max={max(sizes)} mean={int(mean(sizes))}")
    for rid, size in rows:
        print(f"id={rid} size={size}")


if __name__ == "__main__":
    main()


