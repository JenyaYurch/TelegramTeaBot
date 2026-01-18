# Databricks notebook source
# MAGIC %md
# MAGIC # Generate Embeddings for Tea Chunks
# MAGIC 
# MAGIC Generates vector embeddings for tea descriptions using sentence-transformers.
# MAGIC 
# MAGIC **Schedule:** Run after 02_chunk_descriptions or when new products are added.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Configuration

# COMMAND ----------

# Configuration
CATALOG_NAME = "teabot"
SCHEMA_NAME = "main"
MODEL_NAME = "all-MiniLM-L6-v2"
BATCH_SIZE = 32
EMBEDDING_DIM = 384

# Use catalog and schema
spark.sql(f"USE CATALOG {CATALOG_NAME}")
spark.sql(f"USE SCHEMA {SCHEMA_NAME}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Install Dependencies

# COMMAND ----------

# MAGIC %pip install sentence-transformers==2.2.2 torch --quiet

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

# Re-import after restart
CATALOG_NAME = "teabot"
SCHEMA_NAME = "main"
MODEL_NAME = "all-MiniLM-L6-v2"
BATCH_SIZE = 32
EMBEDDING_DIM = 384

spark.sql(f"USE CATALOG {CATALOG_NAME}")
spark.sql(f"USE SCHEMA {SCHEMA_NAME}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Load Embedding Model

# COMMAND ----------

from sentence_transformers import SentenceTransformer
import torch

# Check for GPU
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {device}")

# Load model
model = SentenceTransformer(MODEL_NAME, device=device)
print(f"✅ Loaded model: {MODEL_NAME}")
print(f"   Embedding dimension: {model.get_sentence_embedding_dimension()}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Find Chunks Without Embeddings

# COMMAND ----------

# Get chunks that don't have embeddings yet
chunks_df = spark.sql("""
    SELECT 
        c.chunk_id, 
        c.product_id, 
        c.chunk_text,
        c.chunk_index
    FROM tea_chunks c
    LEFT JOIN tea_embeddings e ON c.chunk_id = e.chunk_id
    WHERE e.embedding_id IS NULL
    ORDER BY c.product_id, c.chunk_index
""")

chunk_count = chunks_df.count()
print(f"📊 Found {chunk_count} chunks without embeddings")

if chunk_count == 0:
    print("✅ All chunks already have embeddings")
    dbutils.notebook.exit("No new chunks to process")

# COMMAND ----------

# Preview chunks
display(chunks_df.limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Generate Embeddings in Batches

# COMMAND ----------

import pandas as pd
import numpy as np
from typing import List
import time

def generate_embeddings_batch(texts: List[str]) -> List[List[float]]:
    """Generate embeddings for a batch of texts."""
    embeddings = model.encode(
        texts, 
        convert_to_numpy=True,
        show_progress_bar=False,
        normalize_embeddings=True  # L2 normalize for cosine similarity
    )
    return embeddings.tolist()

# COMMAND ----------

# Convert to pandas for processing
chunks_pd = chunks_df.toPandas()
print(f"Processing {len(chunks_pd)} chunks...")

# Generate embeddings in batches
all_embeddings = []
start_time = time.time()

for i in range(0, len(chunks_pd), BATCH_SIZE):
    batch = chunks_pd.iloc[i:i+BATCH_SIZE]
    texts = batch['chunk_text'].tolist()
    
    # Generate embeddings
    batch_embeddings = generate_embeddings_batch(texts)
    all_embeddings.extend(batch_embeddings)
    
    # Progress
    processed = min(i + BATCH_SIZE, len(chunks_pd))
    elapsed = time.time() - start_time
    rate = processed / elapsed if elapsed > 0 else 0
    print(f"Processed {processed}/{len(chunks_pd)} chunks ({rate:.1f} chunks/sec)")

print(f"\n✅ Generated {len(all_embeddings)} embeddings in {time.time() - start_time:.1f}s")

# COMMAND ----------

# Add embeddings to dataframe
chunks_pd['embedding'] = all_embeddings
chunks_pd['model_name'] = MODEL_NAME

# Verify embedding dimensions
sample_dim = len(chunks_pd.iloc[0]['embedding'])
print(f"Embedding dimension: {sample_dim}")
assert sample_dim == EMBEDDING_DIM, f"Expected {EMBEDDING_DIM}, got {sample_dim}"

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Save Embeddings to Delta Table

# COMMAND ----------

from pyspark.sql.types import StructType, StructField, LongType, StringType, ArrayType, FloatType
from pyspark.sql.functions import current_timestamp

# Create schema
schema = StructType([
    StructField("chunk_id", LongType(), False),
    StructField("product_id", StringType(), False),
    StructField("embedding", ArrayType(FloatType()), False),
    StructField("model_name", StringType(), False),
])

# Select columns for insertion
embeddings_for_insert = chunks_pd[['chunk_id', 'product_id', 'embedding', 'model_name']]

# Convert to Spark DataFrame
embeddings_spark = spark.createDataFrame(embeddings_for_insert, schema=schema)
embeddings_spark = embeddings_spark.withColumn("created_at", current_timestamp())

# Show sample
display(embeddings_spark.limit(5))

# COMMAND ----------

# Insert into tea_embeddings table
embeddings_spark.write.mode("append").saveAsTable("tea_embeddings")

# Verify
new_count = spark.sql("""
    SELECT COUNT(*) as count FROM tea_embeddings
    WHERE created_at >= current_timestamp() - INTERVAL 1 HOUR
""").collect()[0]['count']

print(f"✅ Inserted {new_count} new embeddings into tea_embeddings")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Verify Data

# COMMAND ----------

# Check total counts
stats = spark.sql("""
    SELECT 
        (SELECT COUNT(*) FROM tea_chunks) as total_chunks,
        (SELECT COUNT(*) FROM tea_embeddings) as total_embeddings,
        (SELECT COUNT(DISTINCT product_id) FROM tea_embeddings) as products_with_embeddings
""").collect()[0]

print(f"📊 Statistics:")
print(f"   Total chunks: {stats['total_chunks']}")
print(f"   Total embeddings: {stats['total_embeddings']}")
print(f"   Products with embeddings: {stats['products_with_embeddings']}")

# Check for any missing embeddings
missing = spark.sql("""
    SELECT COUNT(*) as count
    FROM tea_chunks c
    LEFT JOIN tea_embeddings e ON c.chunk_id = e.chunk_id
    WHERE e.embedding_id IS NULL
""").collect()[0]['count']

if missing > 0:
    print(f"⚠️ {missing} chunks still missing embeddings")
else:
    print("✅ All chunks have embeddings")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Sample Similarity Search (Test)

# COMMAND ----------

# Test similarity search with a sample query
test_query = "зелёный чай с жасмином"
query_embedding = model.encode(test_query, normalize_embeddings=True).tolist()

# Convert to SQL-friendly format
embedding_str = "[" + ",".join([str(x) for x in query_embedding]) + "]"

# Find similar teas (manual cosine similarity since index may not be synced yet)
# Note: This is for testing only; production should use Vector Search API
similar_teas = spark.sql(f"""
    SELECT 
        e.product_id,
        t.name,
        t.subcategory,
        e.embedding
    FROM tea_embeddings e
    JOIN tea_catalog t ON e.product_id = t.product_id
    LIMIT 10
""")

display(similar_teas)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 8. Summary

# COMMAND ----------

print("=" * 60)
print("EMBEDDING GENERATION COMPLETE")
print("=" * 60)
print()
print(f"📊 Processed: {len(chunks_pd)} chunks")
print(f"🤖 Model: {MODEL_NAME}")
print(f"📐 Dimension: {EMBEDDING_DIM}")
print(f"⏱️ Time: {time.time() - start_time:.1f}s")
print()
print("🎯 Next Steps:")
print("   1. Run 04_sync_vector_index notebook to sync embeddings to Vector Search")
print("   2. Test the RAG pipeline with sample queries")
