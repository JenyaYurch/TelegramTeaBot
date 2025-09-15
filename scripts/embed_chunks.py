from __future__ import annotations

import argparse
import logging
from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer

from sqlalchemy import select

from core.models_teashop import SessionLocal, DescriptionChunk, EmbeddingVector


logger = logging.getLogger(__name__)
logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO)


def fetch_chunks_without_embeddings(session, limit: int | None) -> List[DescriptionChunk]:
    subq = select(EmbeddingVector.chunk_id)
    q = session.query(DescriptionChunk).filter(~DescriptionChunk.id.in_(subq))
    if limit:
        q = q.limit(limit)
    return q.all()


def embed_texts(model_name: str, texts: List[str]) -> List[List[float]]:
    model = SentenceTransformer(model_name)
    vectors = model.encode(texts, convert_to_numpy=True, show_progress_bar=True, batch_size=64)
    if isinstance(vectors, list):
        return [list(vec) for vec in vectors]
    assert isinstance(vectors, np.ndarray)
    return [vec.astype(float).tolist() for vec in vectors]


def l2_normalize(vecs: List[List[float]]) -> List[List[float]]:
    arr = np.array(vecs, dtype=float)
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return (arr / norms).tolist()


def upsert_embeddings(model_name: str, limit: int | None) -> int:
    session = SessionLocal()
    total = 0
    try:
        chunks = fetch_chunks_without_embeddings(session, limit)
        if not chunks:
            logger.info("No chunks found without embeddings.")
            return 0
        texts = [c.chunk or "" for c in chunks]
        vectors = embed_texts(model_name, texts)
        normalized = l2_normalize(vectors)
        for chunk, vector, nvec in zip(chunks, vectors, normalized):
            session.add(
                EmbeddingVector(chunk_id=chunk.id, embedding=vector, normalized_embedding=nvec)
            )
            total += 1
        session.commit()
        return total
    finally:
        session.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, default="sentence-transformers/all-MiniLM-L6-v2")
    parser.add_argument("--limit", type=int, default=100)
    args = parser.parse_args()

    total = upsert_embeddings(args.model, args.limit)
    print(f"Embeddings inserted: {total}")


if __name__ == "__main__":
    main()


