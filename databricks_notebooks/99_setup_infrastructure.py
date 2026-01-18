# Databricks notebook source
# MAGIC %md
# MAGIC # TeaBot Infrastructure Setup
# MAGIC 
# MAGIC One-time setup notebook for TeaBot RAG application.
# MAGIC 
# MAGIC **Run this notebook once to:**
# MAGIC 1. Create catalog and schema
# MAGIC 2. Create Delta tables
# MAGIC 3. Create Vector Search endpoint and index
# MAGIC 4. Configure embedding settings (using Databricks Foundation Model API)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Configuration

# COMMAND ----------

# Configuration
CATALOG_NAME = "teabot"
SCHEMA_NAME = "main"
VECTOR_SEARCH_ENDPOINT = "teabot-vs-endpoint"

# Embedding configuration - using Databricks Foundation Model API
EMBEDDING_ENDPOINT = "databricks-bge-large-en"
EMBEDDING_DIMENSION = 1024

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Create Catalog and Schema

# COMMAND ----------

# Create catalog (Unity Catalog required)
try:
    spark.sql(f"CREATE CATALOG IF NOT EXISTS {CATALOG_NAME}")
    print(f"✅ Catalog '{CATALOG_NAME}' created or exists")
except Exception as e:
    print(f"⚠️ Could not create catalog (may need admin rights): {e}")
    print("Using 'hive_metastore' as fallback")
    CATALOG_NAME = "hive_metastore"

# Use catalog
spark.sql(f"USE CATALOG {CATALOG_NAME}")

# Create schema
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA_NAME}")
spark.sql(f"USE SCHEMA {SCHEMA_NAME}")
print(f"✅ Using {CATALOG_NAME}.{SCHEMA_NAME}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Create Delta Tables

# COMMAND ----------

# Tea Catalog: Core product information
spark.sql("""
CREATE TABLE IF NOT EXISTS tea_catalog (
    product_id STRING,
    name STRING NOT NULL,
    category STRING,
    subcategory STRING,
    description STRING,
    price DECIMAL(10, 2),
    currency STRING,
    packaging STRING,
    weight STRING,
    image_url STRING,
    link STRING,
    flavor_tags ARRAY<STRING>,
    strength_level INT,
    origin STRING,
    is_active BOOLEAN,
    content_hash STRING,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    CONSTRAINT tea_catalog_pk PRIMARY KEY (product_id)
)
USING DELTA
TBLPROPERTIES ('delta.enableChangeDataFeed' = 'true')
""")
print("✅ Created table: tea_catalog")

# COMMAND ----------

# Tea Chunks: Chunked descriptions for RAG
spark.sql("""
CREATE TABLE IF NOT EXISTS tea_chunks (
    chunk_id BIGINT GENERATED ALWAYS AS IDENTITY,
    product_id STRING NOT NULL,
    chunk_index INT NOT NULL,
    chunk_text STRING NOT NULL,
    chunk_type STRING,
    created_at TIMESTAMP,
    CONSTRAINT tea_chunks_pk PRIMARY KEY (chunk_id),
    CONSTRAINT tea_chunks_product_fk FOREIGN KEY (product_id) REFERENCES tea_catalog(product_id)
)
USING DELTA
""")
print("✅ Created table: tea_chunks")

# COMMAND ----------

# Tea Embeddings: Vector embeddings for similarity search
# Note: Change Data Feed is required for Vector Search index
spark.sql("""
CREATE TABLE IF NOT EXISTS tea_embeddings (
    embedding_id BIGINT GENERATED ALWAYS AS IDENTITY,
    chunk_id BIGINT NOT NULL,
    product_id STRING NOT NULL,
    embedding ARRAY<FLOAT> NOT NULL,
    model_name STRING,
    created_at TIMESTAMP,
    CONSTRAINT tea_embeddings_pk PRIMARY KEY (embedding_id),
    CONSTRAINT tea_embeddings_chunk_fk FOREIGN KEY (chunk_id) REFERENCES tea_chunks(chunk_id)
)
USING DELTA
TBLPROPERTIES ('delta.enableChangeDataFeed' = 'true')
""")
print("✅ Created table: tea_embeddings")

# COMMAND ----------

# Users: Telegram user profiles
spark.sql("""
CREATE TABLE IF NOT EXISTS users (
    user_id BIGINT GENERATED ALWAYS AS IDENTITY,
    telegram_id STRING NOT NULL,
    username STRING,
    first_name STRING,
    last_name STRING,
    language_code STRING,
    preferences MAP<STRING, STRING>,
    created_at TIMESTAMP,
    last_active_at TIMESTAMP,
    CONSTRAINT users_pk PRIMARY KEY (user_id)
)
USING DELTA
""")
print("✅ Created table: users")

# COMMAND ----------

# Orders: User order history (for personalization)
spark.sql("""
CREATE TABLE IF NOT EXISTS orders (
    order_id BIGINT GENERATED ALWAYS AS IDENTITY,
    user_id BIGINT NOT NULL,
    product_id STRING NOT NULL,
    quantity INT,
    rating INT,
    ordered_at TIMESTAMP,
    rated_at TIMESTAMP,
    CONSTRAINT orders_pk PRIMARY KEY (order_id),
    CONSTRAINT orders_user_fk FOREIGN KEY (user_id) REFERENCES users(user_id),
    CONSTRAINT orders_product_fk FOREIGN KEY (product_id) REFERENCES tea_catalog(product_id)
)
USING DELTA
""")
print("✅ Created table: orders")

# COMMAND ----------

# Interactions: User behavior tracking
spark.sql("""
CREATE TABLE IF NOT EXISTS interactions (
    interaction_id BIGINT GENERATED ALWAYS AS IDENTITY,
    user_id BIGINT NOT NULL,
    product_id STRING NOT NULL,
    action STRING NOT NULL,
    created_at TIMESTAMP,
    CONSTRAINT interactions_pk PRIMARY KEY (interaction_id),
    CONSTRAINT interactions_user_fk FOREIGN KEY (user_id) REFERENCES users(user_id)
)
USING DELTA
""")
print("✅ Created table: interactions")

# COMMAND ----------

# Feedback: Explicit user feedback
spark.sql("""
CREATE TABLE IF NOT EXISTS feedback (
    feedback_id BIGINT GENERATED ALWAYS AS IDENTITY,
    user_id BIGINT NOT NULL,
    product_id STRING,
    recommendation_id STRING,
    rating INT,
    comment STRING,
    created_at TIMESTAMP,
    CONSTRAINT feedback_pk PRIMARY KEY (feedback_id),
    CONSTRAINT feedback_user_fk FOREIGN KEY (user_id) REFERENCES users(user_id)
)
USING DELTA
""")
print("✅ Created table: feedback")

# COMMAND ----------

# Recommendation Log: For analysis and learning
spark.sql("""
CREATE TABLE IF NOT EXISTS recommendation_log (
    log_id BIGINT GENERATED ALWAYS AS IDENTITY,
    recommendation_id STRING,
    user_id BIGINT NOT NULL,
    query_text STRING,
    recommended_products ARRAY<STRING>,
    retrieved_products ARRAY<STRING>,
    llm_response STRING,
    response_time_ms INT,
    created_at TIMESTAMP,
    CONSTRAINT recommendation_log_pk PRIMARY KEY (log_id)
)
USING DELTA
""")
print("✅ Created table: recommendation_log")

# COMMAND ----------

# Parse Runs: ETL job tracking
spark.sql("""
CREATE TABLE IF NOT EXISTS parse_runs (
    run_id STRING,
    run_type STRING,
    started_at TIMESTAMP,
    finished_at TIMESTAMP,
    status STRING,
    products_parsed INT,
    products_added INT,
    products_updated INT,
    error_message STRING,
    CONSTRAINT parse_runs_pk PRIMARY KEY (run_id)
)
USING DELTA
""")
print("✅ Created table: parse_runs")

# COMMAND ----------

# Show all created tables
display(spark.sql("SHOW TABLES"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Vector Search Endpoint and Index (Manual Setup)
# MAGIC 
# MAGIC **Note:** The Vector Search Python API (`databricks.vector_search`) is not available on serverless clusters.
# MAGIC Create the endpoint and index via the Databricks UI instead.
# MAGIC 
# MAGIC ### Manual Steps:
# MAGIC 1. **Compute** → **Vector Search** → **Create endpoint**
# MAGIC    - Name: `teabot-vs-endpoint`
# MAGIC    - Type: Standard
# MAGIC 2. Wait for endpoint status to become **ONLINE**
# MAGIC 3. **Catalog** → `teabot.main.tea_embeddings` → **Create vector search index**
# MAGIC    - Index name: `tea_embeddings_index`
# MAGIC    - Primary key: `embedding_id`
# MAGIC    - Embedding column: `embedding`
# MAGIC    - Embedding dimension: `1024` (databricks-bge-large-en)
# MAGIC    - Sync mode: Triggered
# MAGIC 
# MAGIC ### Resources:
# MAGIC - Endpoint: `teabot-vs-endpoint`
# MAGIC - Index: `teabot.main.tea_embeddings_index`

# COMMAND ----------

# Vector Search configuration (for reference in other notebooks)
VECTOR_INDEX_NAME = f"{CATALOG_NAME}.{SCHEMA_NAME}.tea_embeddings_index"

print("=" * 50)
print("VECTOR SEARCH CONFIGURATION")
print("=" * 50)
print(f"Endpoint:          {VECTOR_SEARCH_ENDPOINT}")
print(f"Index:             {VECTOR_INDEX_NAME}")
print(f"Source table:      {CATALOG_NAME}.{SCHEMA_NAME}.tea_embeddings")
print(f"Primary key:       embedding_id")
print(f"Embedding column:  embedding")
print(f"Embedding dim:     {EMBEDDING_DIMENSION} ({EMBEDDING_ENDPOINT})")
print(f"Sync mode:         Triggered (manual)")
print()
print("✅ Vector Search endpoint and index created via UI")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Embedding Configuration
# MAGIC 
# MAGIC Using **Databricks Foundation Model API** for embeddings:
# MAGIC - Endpoint: `databricks-bge-large-en`
# MAGIC - Dimensions: 1024
# MAGIC - No custom model deployment required
# MAGIC 
# MAGIC ### Usage Example:
# MAGIC ```python
# MAGIC from databricks.sdk import WorkspaceClient
# MAGIC 
# MAGIC w = WorkspaceClient()
# MAGIC response = w.serving_endpoints.query(
# MAGIC     name="databricks-bge-large-en",
# MAGIC     input=["Your text to embed"]
# MAGIC )
# MAGIC embeddings = response.data[0].embedding  # 1024 dimensions
# MAGIC ```

# COMMAND ----------

# Embedding configuration
print("=" * 50)
print("EMBEDDING CONFIGURATION")
print("=" * 50)
print()
print(f"Endpoint:    {EMBEDDING_ENDPOINT}")
print(f"Dimensions:  {EMBEDDING_DIMENSION}")
print("Provider:    Databricks Foundation Model API")
print()
print("✅ No custom model deployment required - ready to use!")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Summary

# COMMAND ----------

print("=" * 60)
print("TEABOT INFRASTRUCTURE SETUP COMPLETE")
print("=" * 60)
print()
print("📦 Delta Tables Created:")
print(f"   • {CATALOG_NAME}.{SCHEMA_NAME}.tea_catalog")
print(f"   • {CATALOG_NAME}.{SCHEMA_NAME}.tea_chunks")
print(f"   • {CATALOG_NAME}.{SCHEMA_NAME}.tea_embeddings")
print(f"   • {CATALOG_NAME}.{SCHEMA_NAME}.users")
print(f"   • {CATALOG_NAME}.{SCHEMA_NAME}.orders")
print(f"   • {CATALOG_NAME}.{SCHEMA_NAME}.interactions")
print(f"   • {CATALOG_NAME}.{SCHEMA_NAME}.feedback")
print(f"   • {CATALOG_NAME}.{SCHEMA_NAME}.recommendation_log")
print(f"   • {CATALOG_NAME}.{SCHEMA_NAME}.parse_runs")
print()
print("🔍 Vector Search:")
print(f"   • Endpoint: {VECTOR_SEARCH_ENDPOINT}")
print(f"   • Index: {CATALOG_NAME}.{SCHEMA_NAME}.tea_embeddings_index")
print()
print("🤖 Embeddings:")
print(f"   • Endpoint: {EMBEDDING_ENDPOINT}")
print(f"   • Dimensions: {EMBEDDING_DIMENSION}")
print()
print("🎯 Next Steps:")
print("   1. Run 01_parse_catalog notebook to populate tea_catalog")
print("   2. Run 02_chunk_descriptions notebook to create chunks")
print("   3. Run 03_generate_embeddings notebook to generate embeddings")
print("   4. Run 04_sync_vector_index notebook to sync the index")
