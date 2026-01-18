"""
Lightweight end-to-end test for Databricks RAG pipeline.

Usage:
  python scripts/e2e_test_rag.py --query "зелёный чай с жасмином"
"""

import argparse
import os
import sys
from typing import List

import httpx


def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        print(f"Missing env var: {name}")
        sys.exit(1)
    return value


def build_headers(token: str) -> dict:
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }


def embed_query(client: httpx.Client, host: str, headers: dict, endpoint: str, query: str) -> List[float]:
    url = f"{host}/api/2.0/serving-endpoints/{endpoint}/invocations"
    resp = client.post(url, headers=headers, json={"input": [query]})
    resp.raise_for_status()
    data = resp.json()
    return data["data"][0]["embedding"]


def vector_search(
    client: httpx.Client,
    host: str,
    headers: dict,
    index_name: str,
    query_vector: List[float],
    num_results: int = 5,
) -> List[str]:
    url = f"{host}/api/2.0/vector-search/indexes/{index_name}/query"
    payload = {
        "query_vector": query_vector,
        "num_results": num_results,
        "columns": ["chunk_id", "product_id"],
    }
    resp = client.post(url, headers=headers, json=payload)
    resp.raise_for_status()
    data = resp.json()
    rows = data.get("result", {}).get("data_array", [])
    product_ids = [row[1] for row in rows if len(row) > 1]
    return product_ids


def fetch_tea_details(
    client: httpx.Client,
    host: str,
    headers: dict,
    warehouse_id: str,
    product_ids: List[str],
) -> List[dict]:
    if not product_ids:
        return []
    ids = ", ".join([f"'{pid}'" for pid in product_ids])
    query = f"""
        SELECT product_id, name, subcategory, price, link
        FROM teabot.main.tea_catalog
        WHERE product_id IN ({ids})
        LIMIT 5
    """
    url = f"{host}/api/2.0/sql/statements"
    payload = {"warehouse_id": warehouse_id, "statement": query, "wait_timeout": "30s"}
    resp = client.post(url, headers=headers, json=payload)
    resp.raise_for_status()
    result = resp.json()
    if result["status"]["state"] != "SUCCEEDED":
        return []
    columns = [c["name"] for c in result["manifest"]["schema"]["columns"]]
    rows = result["result"]["data_array"]
    return [dict(zip(columns, row)) for row in rows]


def call_llm(client: httpx.Client, host: str, headers: dict, endpoint: str, query: str, teas: List[dict]) -> str:
    tea_list = "\n".join([f"- {t['name']} ({t.get('subcategory', '')})" for t in teas])
    messages = [
        {
            "role": "system",
            "content": "You are a tea expert. Provide a short recommendation.",
        },
        {
            "role": "user",
            "content": f"Query: {query}\n\nTeas:\n{tea_list}\n\nRecommend one.",
        },
    ]
    url = f"{host}/serving-endpoints/{endpoint}/invocations"
    resp = client.post(url, headers=headers, json={"messages": messages, "max_tokens": 200})
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", default="зелёный чай с жасмином")
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    host = require_env("DATABRICKS_HOST").rstrip("/")
    token = require_env("DATABRICKS_TOKEN")
    warehouse_id = require_env("DATABRICKS_WAREHOUSE_ID")
    embed_endpoint = os.getenv("DATABRICKS_EMBED_ENDPOINT", "databricks-bge-large-en")
    vs_index = require_env("DATABRICKS_VS_INDEX")
    llm_endpoint = os.getenv("DATABRICKS_LLM_ENDPOINT", "databricks-dbrx-instruct")

    headers = build_headers(token)

    with httpx.Client(timeout=60.0) as client:
        print("1) Embedding query...")
        query_vec = embed_query(client, host, headers, embed_endpoint, args.query)
        print(f"   Embedding length: {len(query_vec)}")

        print("2) Vector search...")
        product_ids = vector_search(client, host, headers, vs_index, query_vec, args.top_k)
        print(f"   Product IDs: {product_ids[:5]}")

        print("3) Fetch tea details...")
        teas = fetch_tea_details(client, host, headers, warehouse_id, product_ids)
        for tea in teas:
            print(f"   - {tea['name']} ({tea.get('subcategory', '')})")

        print("4) LLM recommendation...")
        llm_text = call_llm(client, host, headers, llm_endpoint, args.query, teas)
        print("\nLLM Response:\n")
        print(llm_text)


if __name__ == "__main__":
    main()
