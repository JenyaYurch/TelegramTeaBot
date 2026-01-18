# Databricks notebook source
# MAGIC %md
# MAGIC # Generate Embeddings for Tea Chunks
# MAGIC 
# MAGIC Generates vector embeddings for tea descriptions using **Databricks Foundation Model API**.
# MAGIC 
# MAGIC **Model:** `databricks-bge-large-en` (1024 dimensions)
# MAGIC 
# MAGIC **Schedule:** Run after 02_chunk_descriptions or when new products are added.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Configuration

# COMMAND ----------

# Configuration
CATALOG_NAME = "teabot"
SCHEMA_NAME = "main"

# Embedding configuration - using Databricks Foundation Model API
EMBEDDING_ENDPOINT = "databricks-bge-large-en"
EMBEDDING_DIM = 1024
BATCH_SIZE = 20  # API batch size

# Use catalog and schema
spark.sql(f"USE CATALOG {CATALOG_NAME}")
spark.sql(f"USE SCHEMA {SCHEMA_NAME}")

print(f"✅ Configuration loaded")
print(f"   Catalog: {CATALOG_NAME}.{SCHEMA_NAME}")
print(f"   Embedding endpoint: {EMBEDDING_ENDPOINT}")
print(f"   Embedding dimension: {EMBEDDING_DIM}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Setup Databricks SDK

# COMMAND ----------

from databricks.sdk import WorkspaceClient
from typing import List
import time

# Initialize Databricks client
w = WorkspaceClient()

print("✅ Databricks SDK initialized")

# COMMAND ----------

# Test embedding endpoint
test_response = w.serving_endpoints.query(
    name=EMBEDDING_ENDPOINT,
    input=["тест"]
)

test_dim = len(test_response.data[0].embedding)
print(f"✅ Embedding endpoint working")
print(f"   Test dimension: {test_dim}")

assert test_dim == EMBEDDING_DIM, f"Expected {EMBEDDING_DIM}, got {test_dim}"

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Find Chunks Without Embeddings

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
# MAGIC ## 3. Generate Embeddings in Batches

# COMMAND ----------

import pandas as pd

def generate_embeddings_batch(texts: List[str]) -> List[List[float]]:
    """Generate embeddings using Databricks Foundation Model API."""
    response = w.serving_endpoints.query(
        name=EMBEDDING_ENDPOINT,
        input=texts
    )
    return [item.embedding for item in response.data]

# COMMAND ----------

# Convert to pandas for processing
chunks_pd = chunks_df.toPandas()
print(f"Processing {len(chunks_pd)} chunks...")

# Generate embeddings in batches
all_embeddings = []
start_time = time.time()
errors = []

for i in range(0, len(chunks_pd), BATCH_SIZE):
    batch = chunks_pd.iloc[i:i+BATCH_SIZE]
    texts = batch['chunk_text'].tolist()
    
    try:
        # Generate embeddings via API
        batch_embeddings = generate_embeddings_batch(texts)
        all_embeddings.extend(batch_embeddings)
    except Exception as e:
        print(f"⚠️ Error at batch {i}: {e}")
        errors.append((i, str(e)))
        # Add empty embeddings for failed batch
        all_embeddings.extend([[0.0] * EMBEDDING_DIM] * len(texts))
    
    # Progress
    processed = min(i + BATCH_SIZE, len(chunks_pd))
    elapsed = time.time() - start_time
    rate = processed / elapsed if elapsed > 0 else 0
    
    # Print every 5 batches
    if (i // BATCH_SIZE) % 5 == 0 or processed == len(chunks_pd):
        print(f"Processed {processed}/{len(chunks_pd)} chunks ({rate:.1f} chunks/sec)")
    
    # Small delay to avoid rate limiting
    time.sleep(0.1)

print(f"\n✅ Generated {len(all_embeddings)} embeddings in {time.time() - start_time:.1f}s")

if errors:
    print(f"⚠️ {len(errors)} batches had errors")

# COMMAND ----------

# Add embeddings to dataframe
chunks_pd['embedding'] = all_embeddings
chunks_pd['model_name'] = EMBEDDING_ENDPOINT

# Verify embedding dimensions
sample_dim = len(chunks_pd.iloc[0]['embedding'])
print(f"Embedding dimension: {sample_dim}")
assert sample_dim == EMBEDDING_DIM, f"Expected {EMBEDDING_DIM}, got {sample_dim}"

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Save Embeddings to Delta Table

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
# MAGIC ## 5. Verify Data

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
# MAGIC ## 6. Test Similarity Search

# COMMAND ----------

# Test similarity search with a sample query
test_query = "зелёный чай с жасмином"

# Generate query embedding
query_response = w.serving_endpoints.query(
    name=EMBEDDING_ENDPOINT,
    input=[test_query]
)
query_embedding = query_response.data[0].embedding

print(f"Query: '{test_query}'")
print(f"Embedding dimension: {len(query_embedding)}")

# COMMAND ----------

# Find similar teas (preview - actual search will use Vector Search index)
similar_teas = spark.sql(f"""
    SELECT 
        e.product_id,
        t.name,
        t.subcategory,
        t.price
    FROM tea_embeddings e
    JOIN tea_catalog t ON e.product_id = t.product_id
    WHERE t.is_active = true
    LIMIT 10
""")

print("\n📋 Sample teas with embeddings:")
display(similar_teas)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Summary

# COMMAND ----------

elapsed_time = time.time() - start_time

print("=" * 60)
print("EMBEDDING GENERATION COMPLETE")
print("=" * 60)
print()
print(f"📊 Processed: {len(chunks_pd)} chunks")
print(f"🤖 Model: {EMBEDDING_ENDPOINT}")
print(f"📐 Dimension: {EMBEDDING_DIM}")
print(f"⏱️ Time: {elapsed_time:.1f}s")
print(f"📈 Rate: {len(chunks_pd) / elapsed_time:.1f} chunks/sec")
print()
print("🎯 Next Steps:")
print("   1. Run 04_sync_vector_index notebook to sync embeddings to Vector Search")
print("   2. Test the RAG pipeline with sample queries")
