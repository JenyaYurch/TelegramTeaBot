from __future__ import annotations

import argparse
import logging
import re
from typing import Iterable, List
from datetime import datetime

from core.models_teashop import SessionLocal, Tea, DescriptionChunk


logger = logging.getLogger(__name__)
logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO)

ANCHORS: List[str] = [
    "Обзор",
    "Внешний вид.",
    "Заключение.",
    "Как заваривать",
]


def presegment_by_anchors(text: str) -> List[str]:
    """Split text so that known anchors start new segments.

    The anchors are kept as part of the following segment to preserve context.
    """
    if not text:
        return []
    pattern = r"(" + "|".join(re.escape(a) for a in ANCHORS) + r")"
    parts = re.split(pattern, text)
    if len(parts) == 1:
        return [text]

    segments: List[str] = []
    i = 0
    # If text starts without an anchor, start with that part
    if parts[0].strip():
        segments.append(parts[0])
    i = 1
    while i < len(parts):
        anchor = parts[i]
        following = parts[i + 1] if i + 1 < len(parts) else ""
        segment = (anchor + "\n" + following).strip()
        if segment:
            segments.append(segment)
        i += 2
    return segments


def recursive_semantic_split(text: str, chunk_size: int, chunk_overlap: int) -> List[str]:
    """Split text using a recursive, context-aware strategy.

    The splitter tries increasingly finer separators to stay within chunk_size,
    while keeping some overlap to preserve context.
    """
    separators = ["\n\n", "\n", ". ", " ", ""]

    def split_with_seps(text_block: str, seps: List[str]) -> List[str]:
        if len(text_block) <= chunk_size or not seps:
            return [text_block]

        sep = seps[0]
        if sep == "":
            # Hard split at chunk_size with overlap
            chunks: List[str] = []
            start = 0
            while start < len(text_block):
                end = min(start + chunk_size, len(text_block))
                chunks.append(text_block[start:end])
                if end == len(text_block):
                    break
                start = max(end - chunk_overlap, start + 1)
            return chunks

        parts = text_block.split(sep)
        current: List[str] = []
        current_len = 0
        chunks: List[str] = []

        def flush_current():
            nonlocal current, current_len
            if current:
                chunk_text = sep.join(current).strip()
                if chunk_text:
                    chunks.extend(split_with_seps(chunk_text, seps[1:]))
            current = []
            current_len = 0

        for part in parts:
            token = (sep if current else "") + part
            if current_len + len(token) > chunk_size and current:
                # finalize current, then start new with overlap
                prev = sep.join(current)
                # apply overlap by appending tail of prev to next start
                tail_len = min(chunk_overlap, len(prev))
                tail = prev[-tail_len:]
                flush_current()
                if tail:
                    current = [tail + part]
                    current_len = len(tail) + len(part)
                else:
                    current = [part]
                    current_len = len(part)
            else:
                current.append(part)
                current_len += len(token)

        flush_current()
        return chunks

    # Normalize whitespace a bit for stability
    normalized = re.sub(r"\s+", " ", text).strip()
    return [c for c in split_with_seps(normalized, separators) if c]


def _parse_since(since: str | None) -> datetime | None:
    if not since:
        return None
    s = since.strip()
    # Support 'Z' suffix as UTC
    if s.endswith('Z'):
        s = s[:-1] + '+00:00'
    try:
        return datetime.fromisoformat(s).replace(tzinfo=None)
    except Exception:
        raise ValueError("--since must be ISO-8601, e.g. 2025-09-15T00:00:00 or 2025-09-15T00:00:00Z")


def chunk_descriptions(chunk_size: int, chunk_overlap: int, limit: int | None, dry_run: bool, since: str | None) -> int:
    session = SessionLocal()
    total_chunks = 0
    try:
        q = session.query(Tea).filter(Tea.description.isnot(None))
        since_dt = _parse_since(since)
        if since_dt is not None:
            q = q.filter(Tea.updated_at >= since_dt)
        if limit:
            q = q.limit(limit)
        teas: Iterable[Tea] = q.all()

        for tea in teas:
            if not tea.product_id or not tea.description:
                continue
            # First, segment on domain anchors to preserve logical sections
            sections = presegment_by_anchors(tea.description)
            chunks: List[str] = []
            for section in sections:
                chunks.extend(recursive_semantic_split(section, chunk_size, chunk_overlap))
            logger.info("%s -> %d chunks", tea.product_id, len(chunks))

            if dry_run:
                total_chunks += len(chunks)
                continue

            # Remove existing chunks for this product_id, then insert fresh
            session.query(DescriptionChunk).filter(DescriptionChunk.product_id == tea.product_id).delete()
            for chunk_text in chunks:
                session.add(DescriptionChunk(product_id=tea.product_id, chunk=chunk_text, chunk_size=len(chunk_text)))
            total_chunks += len(chunks)
        if not dry_run:
            session.commit()
    finally:
        session.close()
    return total_chunks


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--chunk-size", type=int, default=500)
    parser.add_argument("--chunk-overlap", type=int, default=100)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--since", type=str, default=None, help="ISO-8601 timestamp filter for Tea.updated_at")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    total = chunk_descriptions(
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
        limit=args.limit,
        dry_run=args.dry_run,
        since=args.since,
    )
    print(f"Chunks processed: {total}")


if __name__ == "__main__":
    main()


