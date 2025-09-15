from __future__ import annotations

import argparse
import logging
from typing import List, Tuple

import numpy as np
from sentence_transformers import SentenceTransformer, CrossEncoder

from sqlalchemy import select

from core.models_teashop import SessionLocal, EmbeddingVector, DescriptionChunk, Tea


logger = logging.getLogger(__name__)
logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO)


def embed_and_normalize(model_name: str, text: str) -> List[float]:
    model = SentenceTransformer(model_name)
    vec = model.encode([text], convert_to_numpy=True, show_progress_bar=False)[0]
    norm = np.linalg.norm(vec)
    if norm == 0:
        return vec.astype(float).tolist()
    return (vec / norm).astype(float).tolist()


def fetch_all_normalized(session) -> List[Tuple[int, List[float]]]:
    rows = (
        session.query(EmbeddingVector.chunk_id, EmbeddingVector.normalized_embedding)
        .filter(EmbeddingVector.normalized_embedding.isnot(None))
        .all()
    )
    results: List[Tuple[int, List[float]]] = []
    for chunk_id, nvec in rows:
        if isinstance(nvec, list):
            results.append((chunk_id, nvec))
    return results


def topk_similar(query_vec: List[float], corpus: List[Tuple[int, List[float]]], k: int) -> List[Tuple[int, float]]:
    if not corpus:
        return []
    mat = np.array([v for _, v in corpus], dtype=float)
    q = np.array(query_vec, dtype=float)
    scores = mat @ q  # cosine similarity due to normalization
    idx = np.argsort(-scores)[:k]
    return [(corpus[i][0], float(scores[i])) for i in idx]


def enrich_results(session, results: List[Tuple[int, float]]):
    if not results:
        return []
    by_id = {cid: score for cid, score in results}
    ids = list(by_id.keys())
    rows = (
        session.query(
            DescriptionChunk.id,
            DescriptionChunk.product_id,
            DescriptionChunk.chunk,
            Tea.name,
            Tea.category,
            Tea.subcategory,
        )
        .join(Tea, Tea.product_id == DescriptionChunk.product_id)
        .filter(DescriptionChunk.id.in_(ids))
        .all()
    )
    enriched = []
    for cid, pid, chunk, name, cat, subcat in rows:
        enriched.append(
            {
                "chunk_id": cid,
                "product_id": pid,
                "score": round(by_id.get(cid, 0.0), 4),
                "name": name,
                "category": cat,
                "subcategory": subcat,
                "preview": (chunk or "")[:200].replace("\n", " ") + ("..." if chunk and len(chunk) > 200 else ""),
            }
        )
    # sort by score desc
    enriched.sort(key=lambda x: x["score"], reverse=True)
    return enriched


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", type=str, required=True)
    parser.add_argument("--k", type=int, default=10, help="final results to return")
    parser.add_argument("--model", type=str, default="sentence-transformers/all-MiniLM-L6-v2", help="bi-encoder for retrieval")
    parser.add_argument("--pre-k", type=int, default=50, help="initial candidates to retrieve before reranking")
    parser.add_argument("--rerank-model", type=str, default="", help="optional cross-encoder to rerank, e.g. cross-encoder/ms-marco-MiniLM-L-6-v2")
    args = parser.parse_args()

    qvec = embed_and_normalize(args.model, args.query)

    session = SessionLocal()
    try:
        corpus = fetch_all_normalized(session)
        initial_k = max(args.k, args.pre_k)
        topk = topk_similar(qvec, corpus, initial_k)
        enriched = enrich_results(session, topk)

        if args.rerank_model and enriched:
            cross = CrossEncoder(args.rerank_model)
            pairs = [(args.query, e["preview"]) for e in enriched]
            scores = cross.predict(pairs)
            for e, s in zip(enriched, scores):
                e["rerank_score"] = float(s)
            enriched.sort(key=lambda x: x.get("rerank_score", 0.0), reverse=True)
            enriched = enriched[: args.k]
        else:
            enriched = enriched[: args.k]
        if not enriched:
            print("No results")
            return
        for item in enriched:
            disp = item.get('rerank_score', item['score'])
            print(f"score={disp:.4f} pid={item['product_id']} chunk_id={item['chunk_id']} | {item['name']} [{item['category']} / {item['subcategory']}]\n  {item['preview']}\n")
    finally:
        session.close()


if __name__ == "__main__":
    main()


