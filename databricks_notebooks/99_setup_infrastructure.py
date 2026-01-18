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
    currency STRING DEFAULT 'BYN',
    packaging STRING,
    weight STRING,
    image_url STRING,
    link STRING,
    flavor_tags ARRAY<STRING>,
    strength_level INT,
    origin STRING,
    is_active BOOLEAN DEFAULT true,
    content_hash STRING,
    created_at TIMESTAMP DEFAULT current_timestamp(),
    updated_at TIMESTAMP DEFAULT current_timestamp(),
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
    chunk_type STRING DEFAULT 'description',
    created_at TIMESTAMP DEFAULT current_timestamp(),
    CONSTRAINT tea_chunks_pk PRIMARY KEY (chunk_id),
    CONSTRAINT tea_chunks_product_fk FOREIGN KEY (product_id) REFERENCES tea_catalog(product_id)
)
USING DELTA
""")
print("✅ Created table: tea_chunks")

# COMMAND ----------

# Tea Embeddings: Vector embeddings for similarity search
spark.sql("""
CREATE TABLE IF NOT EXISTS tea_embeddings (
    embedding_id BIGINT GENERATED ALWAYS AS IDENTITY,
    chunk_id BIGINT NOT NULL,
    product_id STRING NOT NULL,
    embedding ARRAY<FLOAT> NOT NULL,
    model_name STRING DEFAULT 'all-MiniLM-L6-v2',
    created_at TIMESTAMP DEFAULT current_timestamp(),
    CONSTRAINT tea_embeddings_pk PRIMARY KEY (embedding_id),
    CONSTRAINT tea_embeddings_chunk_fk FOREIGN KEY (chunk_id) REFERENCES tea_chunks(chunk_id)
)
USING DELTA
""")
print("✅ Created table: tea_embeddings")

# COMMAND ----------

# Users: Telegram user profiles
spark.sql("""
CREATE TABLE IF NOT EXISTS users (
    user_id BIGINT GENERATED ALWAYS AS IDENTITY,
    telegram_id STRING UNIQUE NOT NULL,
    username STRING,
    first_name STRING,
    last_name STRING,
    language_code STRING DEFAULT 'ru',
    preferences MAP<STRING, STRING>,
    created_at TIMESTAMP DEFAULT current_timestamp(),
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
    quantity INT DEFAULT 1,
    rating INT,
    ordered_at TIMESTAMP DEFAULT current_timestamp(),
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
    created_at TIMESTAMP DEFAULT current_timestamp(),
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
    created_at TIMESTAMP DEFAULT current_timestamp(),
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
    created_at TIMESTAMP DEFAULT current_timestamp(),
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
# MAGIC ## 4. Create Vector Search Endpoint and Index

# COMMAND ----------

from databricks.vector_search.client import VectorSearchClient

vsc = VectorSearchClient()

# Create Vector Search endpoint (Free Edition: 1 endpoint allowed)
try:
    vsc.create_endpoint(
        name=VECTOR_SEARCH_ENDPOINT,
        endpoint_type="STANDARD"
    )
    print(f"✅ Created Vector Search endpoint: {VECTOR_SEARCH_ENDPOINT}")
except Exception as e:
    if "already exists" in str(e).lower():
        print(f"ℹ️ Vector Search endpoint '{VECTOR_SEARCH_ENDPOINT}' already exists")
    else:
        print(f"⚠️ Error creating endpoint: {e}")

# COMMAND ----------

# Wait for endpoint to be ready
import time

def wait_for_endpoint(endpoint_name, timeout=300):
    """Wait for Vector Search endpoint to be ready."""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            endpoint = vsc.get_endpoint(endpoint_name)
            status = endpoint.get("endpoint_status", {}).get("state")
            if status == "ONLINE":
                return True
            print(f"Endpoint status: {status}, waiting...")
            time.sleep(30)
        except Exception as e:
            print(f"Checking endpoint: {e}")
            time.sleep(10)
    return False

if wait_for_endpoint(VECTOR_SEARCH_ENDPOINT):
    print(f"✅ Endpoint {VECTOR_SEARCH_ENDPOINT} is online")
else:
    print(f"⚠️ Endpoint not ready after timeout")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Create Vector Search Index
# MAGIC 
# MAGIC **Note:** The index will be created but won't have data until embeddings are generated.

# COMMAND ----------

# Create Vector Search index from Delta table
index_name = f"{CATALOG_NAME}.{SCHEMA_NAME}.tea_embeddings_index"
source_table = f"{CATALOG_NAME}.{SCHEMA_NAME}.tea_embeddings"

try:
    vsc.create_delta_sync_index(
        endpoint_name=VECTOR_SEARCH_ENDPOINT,
        index_name=index_name,
        source_table_name=source_table,
        pipeline_type="TRIGGERED",  # Manual sync
        primary_key="embedding_id",
        embedding_dimension=384,  # all-MiniLM-L6-v2 dimension
        embedding_vector_column="embedding",
        columns_to_sync=[
            "chunk_id",
            "product_id"
        ]
    )
    print(f"✅ Created Vector Search index: {index_name}")
except Exception as e:
    if "already exists" in str(e).lower():
        print(f"ℹ️ Vector Search index '{index_name}' already exists")
    else:
        print(f"⚠️ Error creating index: {e}")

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

# Log model to MLflow
with mlflow.start_run(run_name="teabot-embedding-model"):
    mlflow.pyfunc.log_model(
        artifact_path="embedding_model",
        python_model=EmbeddingModelWrapper(),
        pip_requirements=[
            "sentence-transformers==2.2.2",
            "torch>=2.0.0"
        ],
        input_example=example_input,
        registered_model_name=EMBEDDING_MODEL_NAME
    )
    print(f"✅ Registered model: {EMBEDDING_MODEL_NAME}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7. Deploy Model to Serving Endpoint
# MAGIC 
# MAGIC **Note:** Model serving deployment can be done via UI or API.
# MAGIC The cell below creates the serving endpoint configuration.

# COMMAND ----------

from mlflow.deployments import get_deploy_client

# Get latest model version
client = mlflow.MlflowClient()
versions = client.search_model_versions(f"name='{EMBEDDING_MODEL_NAME}'")
latest_version = max([int(v.version) for v in versions])

print(f"Latest model version: {latest_version}")

# COMMAND ----------

# Deploy to Model Serving (if not already deployed)
# Note: This may require the serving endpoint to be created via UI first on Free Edition

deploy_config = {
    "name": EMBEDDING_SERVING_ENDPOINT,
    "config": {
        "served_entities": [
            {
                "entity_name": EMBEDDING_MODEL_NAME,
                "entity_version": str(latest_version),
                "workload_size": "Small",
                "scale_to_zero_enabled": True
            }
        ]
    }
}

print("📋 Serving endpoint configuration:")
print(f"   Endpoint name: {EMBEDDING_SERVING_ENDPOINT}")
print(f"   Model: {EMBEDDING_MODEL_NAME} v{latest_version}")
print(f"   Workload size: Small")
print(f"   Scale to zero: Enabled")
print()
print("To deploy via UI:")
print("1. Go to Serving → Create serving endpoint")
print("2. Select model: teabot-embedding-model")
print("3. Choose workload size: Small")
print("4. Enable scale to zero")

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
print(f"   • Model: {EMBEDDING_MODEL_NAME}")
print(f"   • Endpoint: {EMBEDDING_SERVING_ENDPOINT} (deploy via UI)")
print()
print("🎯 Next Steps:")
print("   1. Run 01_parse_catalog notebook to populate tea_catalog")
print("   2. Run 02_chunk_descriptions notebook to create chunks")
print("   3. Run 03_generate_embeddings notebook to generate embeddings")
print("   4. Run 04_sync_vector_index notebook to sync the index")
print("   5. Deploy embedding model endpoint via Serving UI")
