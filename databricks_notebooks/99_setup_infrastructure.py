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
# MAGIC ## 6. Register Embedding Model

# COMMAND ----------

import mlflow
from mlflow.models.signature import infer_signature
import pandas as pd
import numpy as np

# COMMAND ----------

# Define embedding model wrapper
class EmbeddingModelWrapper(mlflow.pyfunc.PythonModel):
    """Wrapper for sentence-transformers embedding model."""
    
    def load_context(self, context):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
    
    def predict(self, context, model_input):
        if isinstance(model_input, pd.DataFrame):
            texts = model_input["text"].tolist()
        elif isinstance(model_input, dict):
            texts = model_input.get("text", [])
            if isinstance(texts, str):
                texts = [texts]
        else:
            texts = list(model_input)
        
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()

# COMMAND ----------

# Create example input/output for signature
example_input = pd.DataFrame({"text": ["зелёный чай с жасмином", "пуэр шу"]})
example_output = [[0.1] * 384, [0.2] * 384]  # 384-dim embeddings

# Log model to MLflow (as artifact only - registration not supported on serverless clusters)
with mlflow.start_run(run_name="teabot-embedding-model"):
    mlflow.pyfunc.log_model(
        artifact_path="embedding_model",
        python_model=EmbeddingModelWrapper(),
        pip_requirements=[
            "sentence-transformers==2.2.2",
            "torch>=2.0.0"
        ],
        input_example=example_input
    )
    print(f"✅ Logged model as artifact: {EMBEDDING_MODEL_NAME}")
    print(f"⚠️  Model registration skipped (not supported on serverless clusters)")
    print(f"   To register the model, use a supported cluster or the Databricks UI")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Deploy Model to Serving Endpoint
# MAGIC 
# MAGIC **Note:** Model serving deployment can be done via UI or API.
# MAGIC The cell below creates the serving endpoint configuration.

# COMMAND ----------

# MAGIC %md
# MAGIC **Note:** Model serving deployment requires the model to be registered in Unity Catalog.
# MAGIC Since model registration is not supported on serverless clusters, register manually via UI:
# MAGIC 
# MAGIC ### Register Model to Unity Catalog (Required Steps):
# MAGIC 1. Go to **Experiments** (left sidebar) → Find experiment **teabot-embedding-model**
# MAGIC 2. Click on the run → Go to **Artifacts** tab
# MAGIC 3. Select the `embedding_model` artifact
# MAGIC 4. Click **Register model** button
# MAGIC 5. Select **Unity Catalog** (not Workspace - legacy is disabled)
# MAGIC 6. Set catalog: `teabot`, schema: `main`, model name: `teabot-embedding-model`
# MAGIC    - Full path will be: `teabot.main.teabot-embedding-model`
# MAGIC 7. Click **Register**
# MAGIC 
# MAGIC ### Alternative: Use a supported cluster
# MAGIC Run the registration code on an ML cluster with Unity Catalog enabled.

# COMMAND ----------

# Get latest model version (only if model is registered in Unity Catalog)
try:
    from mlflow.deployments import get_deploy_client
    client = mlflow.MlflowClient()
    # Search for Unity Catalog model (catalog.schema.model format)
    versions = client.search_model_versions(f"name='{UC_MODEL_NAME}'")
    if versions:
        latest_version = max([int(v.version) for v in versions])
        print(f"✅ Model registered in Unity Catalog: {UC_MODEL_NAME}")
        print(f"✅ Latest model version: {latest_version}")
        
        deploy_config = {
            "name": EMBEDDING_SERVING_ENDPOINT,
            "config": {
                "served_entities": [
                    {
                        "entity_name": UC_MODEL_NAME,
                        "entity_version": str(latest_version),
                        "workload_size": "Small",
                        "scale_to_zero_enabled": True
                    }
                ]
            }
        }
        
        print("📋 Serving endpoint configuration:")
        print(f"   Endpoint name: {EMBEDDING_SERVING_ENDPOINT}")
        print(f"   Model: {UC_MODEL_NAME} v{latest_version}")
        print(f"   Workload size: Small")
        print(f"   Scale to zero: Enabled")
    else:
        print(f"⚠️  Model '{UC_MODEL_NAME}' is not registered yet in Unity Catalog")
        print("   Follow the registration steps in the markdown cell above")
except Exception as e:
    print(f"⚠️  Could not access Unity Catalog model registry: {e}")
    print("   This is expected on serverless clusters")

print()
print("📝 To deploy model serving endpoint via UI:")
print(f"1. First register the model to Unity Catalog as: {UC_MODEL_NAME}")
print("2. Go to Serving → Create serving endpoint")
print(f"3. Select model: {UC_MODEL_NAME}")
print("4. Choose workload size: Small")
print("5. Enable scale to zero")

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
print("🤖 Model Serving:")
print(f"   • Unity Catalog Model: {UC_MODEL_NAME}")
print(f"   • Endpoint: {EMBEDDING_SERVING_ENDPOINT} (deploy via UI)")
print()
print("🎯 Next Steps:")
print("   1. Register embedding model to Unity Catalog via Experiments UI")
print("   2. Run 01_parse_catalog notebook to populate tea_catalog")
print("   3. Run 02_chunk_descriptions notebook to create chunks")
print("   4. Run 03_generate_embeddings notebook to generate embeddings")
print("   5. Run 04_sync_vector_index notebook to sync the index")
print("   6. Deploy embedding model endpoint via Serving UI")
