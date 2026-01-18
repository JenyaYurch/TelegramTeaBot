# Databricks notebook source
# MAGIC %md
# MAGIC # Sync Vector Search Index
# MAGIC 
# MAGIC Triggers synchronization of embeddings to Vector Search index.
# MAGIC 
# MAGIC **Schedule:** Run after 03_generate_embeddings or as needed.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Configuration

# COMMAND ----------

# Configuration
CATALOG_NAME = "teabot"
SCHEMA_NAME = "main"
VECTOR_SEARCH_ENDPOINT = "teabot-vs-endpoint"
VECTOR_SEARCH_INDEX = f"{CATALOG_NAME}.{SCHEMA_NAME}.tea_embeddings_index"

# Embedding configuration
EMBEDDING_ENDPOINT = "databricks-bge-large-en"
EMBEDDING_DIM = 1024

print(f"Index: {VECTOR_SEARCH_INDEX}")
print(f"Endpoint: {VECTOR_SEARCH_ENDPOINT}")
print(f"Embedding: {EMBEDDING_ENDPOINT} ({EMBEDDING_DIM}d)")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Check Current Index Status (REST API)

# COMMAND ----------

import requests

ctx = dbutils.notebook.entry_point.getDbutils().notebook().getContext()
api_url = ctx.apiUrl().get()
api_token = ctx.apiToken().get()

def _vs_request(method: str, path: str, payload: dict | None = None) -> dict:
    url = f"{api_url}{path}"
    headers = {
        "Authorization": f"Bearer {api_token}",
        "Content-Type": "application/json",
    }
    response = requests.request(method, url, headers=headers, json=payload, timeout=30)
    if response.status_code >= 400:
        raise RuntimeError(f"HTTP {response.status_code}: {response.text}")
    return response.json() if response.text else {}

def get_index_status() -> dict:
    return _vs_request("GET", f"/api/2.0/vector-search/indexes/{VECTOR_SEARCH_INDEX}")

def sync_index() -> None:
    _vs_request("POST", f"/api/2.0/vector-search/indexes/{VECTOR_SEARCH_INDEX}/sync")

def query_index(query_vector: list, num_results: int = 5) -> dict:
    payload = {
        "query_vector": query_vector,
        "num_results": num_results,
        "columns": ["chunk_id", "product_id"],
    }
    return _vs_request("POST", f"/api/2.0/vector-search/indexes/{VECTOR_SEARCH_INDEX}/query", payload)

# Get index status
try:
    index = get_index_status()
    status = index.get("status", {})
    print("📊 Index Status:")
    print(f"   Name: {index.get('name')}")
    print(f"   Status: {status}")
    if "num_elements" in index:
        print(f"   Elements: {index.get('num_elements')}")
except Exception as e:
    print(f"⚠️ Could not get index status: {e}")
    print("Index may not exist yet. Run 99_setup_infrastructure first.")
    dbutils.notebook.exit("Index not found")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Check Source Table Status

# COMMAND ----------

# Check embeddings count
embedding_stats = spark.sql(f"""
    SELECT 
        COUNT(*) as total_embeddings,
        COUNT(DISTINCT product_id) as total_products,
        MIN(created_at) as oldest_embedding,
        MAX(created_at) as newest_embedding
    FROM {CATALOG_NAME}.{SCHEMA_NAME}.tea_embeddings
""").collect()[0]

print(f"📊 Source Table (tea_embeddings):")
print(f"   Total embeddings: {embedding_stats['total_embeddings']}")
print(f"   Total products: {embedding_stats['total_products']}")
print(f"   Oldest: {embedding_stats['oldest_embedding']}")
print(f"   Newest: {embedding_stats['newest_embedding']}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Trigger Index Sync

# COMMAND ----------

import time

def sync_index_and_wait(timeout_seconds=600):
    """Trigger index sync and wait for completion."""
    print("🔄 Triggering index sync...")
    
    try:
        sync_index()
        print("   Sync triggered successfully")
    except Exception as e:
        if "already in progress" in str(e).lower():
            print("   Sync already in progress")
        else:
            print(f"   Warning: {e}")
    
    # Wait for sync to complete
    start_time = time.time()
    while time.time() - start_time < timeout_seconds:
        try:
            index = get_index_status()
            status = index.get("status", {})
            state = status.get("detailed_state", status.get("state", "UNKNOWN"))
            
            if state in ["ONLINE", "READY"]:
                print(f"✅ Index sync complete! Status: {state}")
                return True
            elif state in [
                "PROVISIONING",
                "SYNCING",
                "PENDING",
                "ONLINE_UPDATING_PIPELINE_RESOURCES",
                "ONLINE_TRIGGERED_UPDATE",
                "ONLINE_NO_PENDING_UPDATE",
            ]:
                elapsed = int(time.time() - start_time)
                print(f"   Status: {state} (elapsed: {elapsed}s)")
                time.sleep(30)
            else:
                print(f"⚠️ Unexpected status: {state}")
                time.sleep(30)
                
        except Exception as e:
            print(f"   Error checking status: {e}")
            time.sleep(30)
    
    print(f"⚠️ Timeout after {timeout_seconds}s")
    return False

# COMMAND ----------

# Trigger sync
sync_result = sync_index_and_wait(timeout_seconds=600)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Verify Index

# COMMAND ----------

# Get updated index info
try:
    index = get_index_status()
    print("📊 Updated Index Status:")
    print(f"   Status: {index.get('status')}")
    if index:
        print(f"   Details: {index}")
except Exception as e:
    print(f"⚠️ Could not verify index: {e}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Test Vector Search

# COMMAND ----------

# Test query
test_query = "зелёный чай с жасмином"

# Generate query embedding using Databricks Foundation Model API
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()

response = w.serving_endpoints.query(
    name=EMBEDDING_ENDPOINT,
    input=[test_query]
)
query_embedding = response.data[0].embedding

print(f"🔍 Testing search with query: '{test_query}'")
print(f"   Embedding dimension: {len(query_embedding)}")

# COMMAND ----------

# Search using the index (REST API)
try:
    results = query_index(query_embedding, num_results=5)
    print(f"\n✅ Search Results (top 5):")
    for i, row in enumerate(results.get("result", {}).get("data_array", [])):
        print(f"   {i+1}. Product ID: {row[1]}, Chunk ID: {row[0]}")
except Exception as e:
    print(f"⚠️ Search test failed: {e}")
    print("This may be expected if index is still syncing")

# COMMAND ----------

# Get product names for results
if 'results' in dir() and results.get("result", {}).get("data_array"):
    product_ids = [row[1] for row in results["result"]["data_array"]]
    product_ids_str = ", ".join([f"'{pid}'" for pid in product_ids])
    
    products = spark.sql(f"""
        SELECT product_id, name, subcategory
        FROM {CATALOG_NAME}.{SCHEMA_NAME}.tea_catalog
        WHERE product_id IN ({product_ids_str})
    """)
    
    print(f"\n🍵 Matching Teas:")
    display(products)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Summary

# COMMAND ----------

print("=" * 60)
print("VECTOR SEARCH INDEX SYNC COMPLETE")
print("=" * 60)
print()
print(f"📍 Endpoint: {VECTOR_SEARCH_ENDPOINT}")
print(f"📇 Index: {VECTOR_SEARCH_INDEX}")
print(f"📊 Source embeddings: {embedding_stats['total_embeddings']}")
print()

if sync_result:
    print("✅ Index is synced and ready for queries")
else:
    print("⚠️ Index may still be syncing")

print()
print("🎯 API Usage:")
print("   POST /api/2.0/vector-search/indexes/{index}/query")
print("   {")
print('     "query_vector": [0.1, 0.2, ...],')
print('     "num_results": 10,')
print('     "columns": ["chunk_id", "product_id"]')
print("   }")
