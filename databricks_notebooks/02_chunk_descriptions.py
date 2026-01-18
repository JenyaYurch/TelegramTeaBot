# Databricks notebook source
# MAGIC %md
# MAGIC # Chunk Tea Descriptions
# MAGIC 
# MAGIC Splits tea descriptions into semantic chunks and writes them to `tea_chunks`.
# MAGIC 
# MAGIC **Schedule:** Run after 01_parse_catalog or whenever descriptions change.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Configuration

# COMMAND ----------

CATALOG_NAME = "teabot"
SCHEMA_NAME = "main"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 100
LIMIT = None  # Set to an int to process only a subset
SINCE_ISO = None  # e.g., "2026-01-10T00:00:00" to process updated items only

spark.sql(f"USE CATALOG {CATALOG_NAME}")
spark.sql(f"USE SCHEMA {SCHEMA_NAME}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Chunking Helpers

# COMMAND ----------

import re
from typing import List
from datetime import datetime
import pandas as pd
import time


ANCHORS: List[str] = [
    "Обзор",
    "Внешний вид.",
    "Заключение.",
    "Как заваривать",
]


def presegment_by_anchors(text: str) -> List[str]:
    """Split text so that known anchors start new segments."""
    if not text:
        return []
    pattern = r"(" + "|".join(re.escape(a) for a in ANCHORS) + r")"
    parts = re.split(pattern, text)
    if len(parts) == 1:
        return [text]

    segments: List[str] = []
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
    """Split text using a recursive, context-aware strategy."""
    separators = ["\n\n", "\n", ". ", " ", ""]

    def split_with_seps(text_block: str, seps: List[str]) -> List[str]:
        if len(text_block) <= chunk_size or not seps:
            return [text_block]

        sep = seps[0]
        if sep == "":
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
                prev = sep.join(current)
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

    normalized = re.sub(r"\s+", " ", text).strip()
    return [c for c in split_with_seps(normalized, separators) if c]


def parse_since(since: str | None) -> datetime | None:
    if not since:
        return None
    s = since.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(s).replace(tzinfo=None)
    except Exception:
        raise ValueError(
            "SINCE_ISO must be ISO-8601, e.g. 2026-01-10T00:00:00 or 2026-01-10T00:00:00Z"
        )


# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Load Descriptions

# COMMAND ----------

since_dt = parse_since(SINCE_ISO)

query = """
SELECT product_id, description, updated_at
FROM tea_catalog
WHERE description IS NOT NULL
"""

if since_dt is not None:
    query += f" AND updated_at >= TIMESTAMP '{since_dt.isoformat(sep=' ')}'"

if LIMIT:
    query += f" LIMIT {int(LIMIT)}"

tea_df = spark.sql(query)
print(f"Found {tea_df.count()} teas with descriptions")
display(tea_df.limit(5))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Create Chunks

# COMMAND ----------

tea_pd = tea_df.toPandas()

all_chunks = []
start_time = time.time()

for _, row in tea_pd.iterrows():
    product_id = row["product_id"]
    description = row["description"]
    if not product_id or not description:
        continue

    sections = presegment_by_anchors(description)
    chunks: List[str] = []
    for section in sections:
        chunks.extend(recursive_semantic_split(section, CHUNK_SIZE, CHUNK_OVERLAP))

    for idx, chunk_text in enumerate(chunks):
        all_chunks.append(
            {
                "product_id": product_id,
                "chunk_index": idx,
                "chunk_text": chunk_text,
                "chunk_type": "description",
            }
        )

print(f"✅ Generated {len(all_chunks)} chunks in {time.time() - start_time:.1f}s")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Replace Chunks in Delta Table

# COMMAND ----------

from pyspark.sql.functions import current_timestamp
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    IntegerType,
)

if not all_chunks:
    print("No chunks to write")
else:
    chunks_pd = pd.DataFrame(all_chunks)
    # Enforce schema to avoid Delta merge conflicts (e.g., chunk_index type)
    schema = StructType(
        [
            StructField("product_id", StringType(), False),
            StructField("chunk_index", IntegerType(), False),
            StructField("chunk_text", StringType(), False),
            StructField("chunk_type", StringType(), False),
        ]
    )
    chunks_df = spark.createDataFrame(chunks_pd, schema=schema)

    # Delete existing chunks for affected products
    product_ids = tea_pd["product_id"].dropna().unique().tolist()
    products_df = spark.createDataFrame(pd.DataFrame({"product_id": product_ids}))
    products_df.createOrReplaceTempView("chunk_products")

    spark.sql(
        """
        DELETE FROM tea_chunks
        WHERE product_id IN (SELECT product_id FROM chunk_products)
        """
    )

    # Insert new chunks
    chunks_df = chunks_df.withColumn("created_at", current_timestamp())
    chunks_df.write.mode("append").saveAsTable("tea_chunks")

    print(f"✅ Inserted {chunks_df.count()} chunks into tea_chunks")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Quick Check

# COMMAND ----------

display(
    spark.sql(
        """
        SELECT COUNT(*) AS total_chunks,
               COUNT(DISTINCT product_id) AS products_with_chunks
        FROM tea_chunks
        """
    )
)

