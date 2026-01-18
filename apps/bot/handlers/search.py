from __future__ import annotations

import os
from typing import List, Tuple

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from sentence_transformers import SentenceTransformer, CrossEncoder
import numpy as np

from core.models_teashop import SessionLocal, EmbeddingVector, DescriptionChunk, Tea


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
	scores = mat @ q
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
			Tea.image_url,
			Tea.link,
		)
		.join(Tea, Tea.product_id == DescriptionChunk.product_id)
		.filter(DescriptionChunk.id.in_(ids))
		.all()
	)
	enriched = []
	for cid, pid, chunk, name, cat, subcat, image_url, link in rows:
		if cat == "Чай":
			enriched.append(
				{
					"chunk_id": cid,
					"product_id": pid,
					"score": round(by_id.get(cid, 0.0), 4),
					"name": name,
					"category": cat,
					"subcategory": subcat,
					"image_url": image_url,
					"link": link,
					"preview": (chunk or "")[:200].replace("\n", " ") + ("..." if chunk and len(chunk) > 200 else ""),
				}
			)
	enriched.sort(key=lambda x: x["score"], reverse=True)
	return enriched


async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
	# Parse query
	query = " ".join(context.args) if context.args else ""
	if not query:
		await update.message.reply_text("Usage: /search <query>")
		return

	bi_model = os.getenv("RETRIEVAL_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
	rerank_model = os.getenv("RERANK_MODEL", "")
	pre_k = int(os.getenv("RETRIEVAL_PRE_K", "30"))
	final_k = int(os.getenv("RETRIEVAL_TOP_K", "5"))

	qvec = embed_and_normalize(bi_model, query)

	session = SessionLocal()
	try:
		corpus = fetch_all_normalized(session)
		initial = topk_similar(qvec, corpus, max(pre_k, final_k))
		items = enrich_results(session, initial)

		if rerank_model and items:
			cross = CrossEncoder(rerank_model)
			pairs = [(query, it["preview"]) for it in items]
			scores = cross.predict(pairs)
			for it, s in zip(items, scores):
				it["rerank_score"] = float(s)
			items.sort(key=lambda x: x.get("rerank_score", 0.0), reverse=True)

		items = items[:final_k]

		if not items:
			await update.message.reply_text("No results")
			return

		# Send results with image (if available) and inline link
		for it in items:
			caption = f"{it['name']}\n[{it['category']} / {it['subcategory']}]\nScore: {it.get('rerank_score', it['score']):.3f}\n{it['preview']}"
			buttons = []
			if it.get("link"):
				buttons.append([InlineKeyboardButton(text="Open", url=it["link"])])
			markup = InlineKeyboardMarkup(buttons) if buttons else None
			if it.get("image_url"):
				try:
					await update.message.reply_photo(photo=it["image_url"], caption=caption, reply_markup=markup)
				except Exception:
					await update.message.reply_text(caption, reply_markup=markup)
			else:
				await update.message.reply_text(caption, reply_markup=markup)
	finally:
		session.close()
