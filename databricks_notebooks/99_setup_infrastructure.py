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
# MAGIC 4. Register embedding model

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Configuration

# COMMAND ----------

# Configuration
CATALOG_NAME = "teabot"
SCHEMA_NAME = "main"
VECTOR_SEARCH_ENDPOINT = "teabot-vs-endpoint"
EMBEDDING_MODEL_NAME = "teabot-embedding-model"
EMBEDDING_SERVING_ENDPOINT = "teabot-embed-endpoint"

# Unity Catalog model path (catalog.schema.model_name format)
UC_MODEL_NAME = f"{CATALOG_NAME}.{SCHEMA_NAME}.{EMBEDDING_MODEL_NAME}"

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
# MAGIC ### Manual Steps Completed:
# MAGIC 1. **Compute** → **Vector Search** → **Create endpoint**
# MAGIC    - Name: `teabot-vs-endpoint`
# MAGIC    - Type: Standard
# MAGIC 2. Wait for endpoint status to become **ONLINE**
# MAGIC 3. **Catalog** → `teabot.main.tea_embeddings` → **Create vector search index**
# MAGIC    - Index name: `tea_embeddings_index`
# MAGIC    - Primary key: `embedding_id`
# MAGIC    - Embedding column: `embedding`
# MAGIC    - Embedding dimension: `384`
# MAGIC    - Sync mode: Triggered
# MAGIC 
# MAGIC ### Created Resources:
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
print(f"Embedding dim:     384 (all-MiniLM-L6-v2)")
print(f"Sync mode:         Triggered (manual)")
print()
print("✅ Vector Search endpoint and index created via UI")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Embedding Model Setup
# MAGIC 
# MAGIC **IMPORTANT:** MLflow operations are NOT supported on serverless clusters.
# MAGIC 
# MAGIC ### Option A: Use Foundation Model API (Recommended)
# MAGIC Instead of deploying a custom embedding model, use Databricks Foundation Model APIs:
# MAGIC - `databricks-bge-large-en` (1024 dimensions)
# MAGIC - `databricks-gte-large-en` (1024 dimensions)  
# MAGIC - Or external: OpenAI `text-embedding-ada-002`
# MAGIC 
# MAGIC ### Option B: Deploy Custom Model on ML Cluster
# MAGIC Run the embedding model registration on an **ML Runtime cluster** (not serverless):
# MAGIC 1. Create a new cluster with ML Runtime
# MAGIC 2. Run the code cell below on that cluster
# MAGIC 3. Register the model to Unity Catalog

# COMMAND ----------

# Print embedding model configuration for reference
print("=" * 50)
print("EMBEDDING MODEL CONFIGURATION")
print("=" * 50)
print()
print("Option A: Use Databricks Foundation Model API (Recommended)")
print("   No custom model needed - use built-in embedding endpoints:")
print("   • databricks-bge-large-en (1024 dim)")
print("   • databricks-gte-large-en (1024 dim)")
print()
print("Option B: Custom Model (requires ML cluster)")
print(f"   • Model name: {UC_MODEL_NAME}")
print("   • Base model: all-MiniLM-L6-v2")
print("   • Dimensions: 384")
print()
print("⚠️  MLflow logging skipped (not supported on serverless clusters)")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Code for ML Cluster (Option B)
# MAGIC 
# MAGIC Copy and run this on an ML Runtime cluster if you need a custom embedding model:
# MAGIC 
# MAGIC ```python
# MAGIC import mlflow
# MAGIC import pandas as pd
# MAGIC 
# MAGIC class EmbeddingModelWrapper(mlflow.pyfunc.PythonModel):
# MAGIC     def load_context(self, context):
# MAGIC         from sentence_transformers import SentenceTransformer
# MAGIC         self.model = SentenceTransformer("all-MiniLM-L6-v2")
# MAGIC     
# MAGIC     def predict(self, context, model_input):
# MAGIC         if isinstance(model_input, pd.DataFrame):
# MAGIC             texts = model_input["text"].tolist()
# MAGIC         else:
# MAGIC             texts = list(model_input)
# MAGIC         return self.model.encode(texts, convert_to_numpy=True).tolist()
# MAGIC 
# MAGIC # Set Unity Catalog as model registry
# MAGIC mlflow.set_registry_uri("databricks-uc")
# MAGIC 
# MAGIC with mlflow.start_run():
# MAGIC     mlflow.pyfunc.log_model(
# MAGIC         artifact_path="embedding_model",
# MAGIC         python_model=EmbeddingModelWrapper(),
# MAGIC         pip_requirements=["sentence-transformers==2.2.2", "torch>=2.0.0"],
# MAGIC         input_example=pd.DataFrame({"text": ["test"]}),
# MAGIC         registered_model_name="teabot.main.teabot-embedding-model"
# MAGIC     )
# MAGIC ```

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Embedding Endpoint Options
# MAGIC 
# MAGIC ### Option A: Use Foundation Model API (Recommended - No Setup Required)
# MAGIC 
# MAGIC Databricks provides built-in embedding endpoints. No model deployment needed:
# MAGIC 
# MAGIC ```python
# MAGIC # Example usage in your code:
# MAGIC from databricks.sdk import WorkspaceClient
# MAGIC 
# MAGIC w = WorkspaceClient()
# MAGIC response = w.serving_endpoints.query(
# MAGIC     name="databricks-bge-large-en",
# MAGIC     input=["Your text to embed"]
# MAGIC )
# MAGIC embeddings = response.data[0].embedding  # 1024 dimensions
# MAGIC ```
# MAGIC 
# MAGIC ### Option B: Deploy Custom Model Serving Endpoint
# MAGIC 
# MAGIC If you registered a custom model on an ML cluster:
# MAGIC 1. Go to **Serving** → **Create serving endpoint**
# MAGIC 2. Select model: `teabot.main.teabot-embedding-model`
# MAGIC 3. Choose workload size: **Small**
# MAGIC 4. Enable **Scale to zero**

# COMMAND ----------

# Embedding endpoint configuration
print("=" * 50)
print("EMBEDDING ENDPOINT OPTIONS")
print("=" * 50)
print()
print("Option A: Foundation Model API (Recommended)")
print("   • Endpoint: databricks-bge-large-en")
print("   • Dimensions: 1024")
print("   • No deployment required - ready to use!")
print()
print("Option B: Custom Model Endpoint")
print(f"   • Endpoint name: {EMBEDDING_SERVING_ENDPOINT}")
print(f"   • Model: {UC_MODEL_NAME}")
print("   • Dimensions: 384")
print("   • Requires: ML cluster for model registration")
print()
print("📝 For this project, we recommend Option A (Foundation Model API)")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 8. Summary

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
print("   • Option A: databricks-bge-large-en (Foundation Model API - recommended)")
print(f"   • Option B: {UC_MODEL_NAME} (requires ML cluster)")
print()
print("🎯 Next Steps:")
print("   1. Run 01_parse_catalog notebook to populate tea_catalog")
print("   2. Run 02_chunk_descriptions notebook to create chunks")
print("   3. Run 03_generate_embeddings notebook to generate embeddings")
print("   4. Run 04_sync_vector_index notebook to sync the index")
