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
# MAGIC ## 1. Check Current Index Status

# COMMAND ----------

from databricks.vector_search.client import VectorSearchClient

vsc = VectorSearchClient()

# Get index status
try:
    index = vsc.get_index(
        endpoint_name=VECTOR_SEARCH_ENDPOINT,
        index_name=VECTOR_SEARCH_INDEX
    )
    
    print("📊 Index Status:")
    print(f"   Name: {index.name}")
    print(f"   Status: {index.status}")
    
    if hasattr(index, 'num_elements'):
        print(f"   Elements: {index.num_elements}")
    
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

def sync_index_and_wait(index, timeout_seconds=600):
    """Trigger index sync and wait for completion."""
    print("🔄 Triggering index sync...")
    
    try:
        # Trigger sync
        index.sync()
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
            # Refresh index status
            index = vsc.get_index(
                endpoint_name=VECTOR_SEARCH_ENDPOINT,
                index_name=VECTOR_SEARCH_INDEX
            )
            
            status = index.status.get("detailed_state", index.status.get("state", "UNKNOWN"))
            
            if status in ["ONLINE", "READY"]:
                print(f"✅ Index sync complete! Status: {status}")
                return True
            elif status in ["PROVISIONING", "SYNCING", "PENDING"]:
                elapsed = int(time.time() - start_time)
                print(f"   Status: {status} (elapsed: {elapsed}s)")
                time.sleep(30)
            else:
                print(f"⚠️ Unexpected status: {status}")
                time.sleep(30)
                
        except Exception as e:
            print(f"   Error checking status: {e}")
            time.sleep(30)
    
    print(f"⚠️ Timeout after {timeout_seconds}s")
    return False

# COMMAND ----------

# Trigger sync
sync_result = sync_index_and_wait(index, timeout_seconds=600)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Verify Index

# COMMAND ----------

# Get updated index info
try:
    index = vsc.get_index(
        endpoint_name=VECTOR_SEARCH_ENDPOINT,
        index_name=VECTOR_SEARCH_INDEX
    )
    
    print("📊 Updated Index Status:")
    print(f"   Status: {index.status}")
    
    # Get index description for more details
    desc = index.describe()
    if desc:
        print(f"   Details: {desc}")
        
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

# Search using the index
try:
    results = index.similarity_search(
        query_vector=query_embedding,
        columns=["chunk_id", "product_id"],
        num_results=5
    )
    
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
