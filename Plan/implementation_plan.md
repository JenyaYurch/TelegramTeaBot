# TeaBot RAG Application - Implementation Plan v2.0

## Project Overview

**Goal:** Build a Telegram bot that provides personalized tea recommendations based on the www.teashop.by catalog and user's previous orders using RAG (Retrieval-Augmented Generation) architecture.

**Core Technology Stack:**
- **Databricks Free Edition** - All ML/AI processing and data storage
- **Oracle Cloud Free Tier VM** - Telegram bot hosting (thin client)

---

## 1. Architecture Overview

### 1.1 High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                      ORACLE CLOUD FREE TIER VM                               │
│                      (Always Free - ARM Ampere)                              │
│                      1 OCPU, 2GB RAM, Ubuntu 22.04                           │
│                                                                              │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                     TELEGRAM BOT (Thin Client)                         │  │
│  │                                                                        │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐   │  │
│  │  │ Command     │  │ Databricks  │  │ Response    │  │ Fallback    │   │  │
│  │  │ Handlers    │  │ API Client  │  │ Formatter   │  │ Cache       │   │  │
│  │  │             │  │             │  │             │  │ (SQLite)    │   │  │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘   │  │
│  │                                                                        │  │
│  │  Dependencies: python-telegram-bot, httpx, aiosqlite                  │  │
│  │  NO heavy ML libraries (torch, transformers, numpy)                   │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ HTTPS REST API Calls
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                      DATABRICKS FREE EDITION                                 │
│                      (All ML Processing & Data Storage)                      │
│                                                                              │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                        SERVING LAYER                                   │  │
│  │                                                                        │  │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────┐    │  │
│  │  │ Model Serving   │  │ Vector Search   │  │ Foundation Model    │    │  │
│  │  │ Endpoint        │  │ Endpoint        │  │ APIs                │    │  │
│  │  │                 │  │                 │  │                     │    │  │
│  │  │ • Query embed   │  │ • Similarity    │  │ • DBRX / Llama     │    │  │
│  │  │ • Batch embed   │  │ • Top-K search  │  │ • Mixtral          │    │  │
│  │  │                 │  │ • Filtering     │  │ • Chat completion  │    │  │
│  │  └─────────────────┘  └─────────────────┘  └─────────────────────┘    │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                        DATA LAYER (Delta Tables)                       │  │
│  │                                                                        │  │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐      │  │
│  │  │ tea_catalog │ │ tea_chunks  │ │ users       │ │ orders      │      │  │
│  │  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘      │  │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐      │  │
│  │  │ embeddings  │ │ interactions│ │ feedback    │ │ reco_log    │      │  │
│  │  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘      │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                     PROCESSING LAYER (Jobs/Notebooks)                  │  │
│  │                                                                        │  │
│  │  • 01_parse_catalog      - Daily scrape teashop.by                    │  │
│  │  • 02_chunk_descriptions - Semantic chunking                          │  │
│  │  • 03_generate_embeddings - Batch embedding generation                │  │
│  │  • 04_sync_vector_index  - Update Vector Search                       │  │
│  │  • 05_export_cache       - Export fallback cache for Oracle VM        │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 1.2 RAG Pipeline Flow

```
User: "Посоветуй зелёный чай с жасмином"
                    │
                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 1: Oracle VM - Receive & Validate                                       │
│                                                                              │
│  • Telegram bot receives message                                            │
│  • Extract query text                                                       │
│  • Check Databricks health (with timeout)                                   │
│  • If Databricks unavailable → use fallback cache                           │
└─────────────────────────────────────────────────────────────────────────────┘
                    │
                    ▼ POST /serving-endpoints/{embed-endpoint}/invocations
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 2: Databricks - Generate Query Embedding                                │
│                                                                              │
│  Input:  {"instances": ["зелёный чай с жасмином"]}                          │
│  Output: {"predictions": [[0.12, -0.34, 0.56, ...]]}  # 384-dim vector      │
└─────────────────────────────────────────────────────────────────────────────┘
                    │
                    ▼ POST /vector-search/indexes/{index}/query
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 3: Databricks - Vector Similarity Search                                │
│                                                                              │
│  Input:  {                                                                  │
│            "query_vector": [0.12, -0.34, ...],                              │
│            "num_results": 20,                                               │
│            "columns": ["product_id", "name", "chunk", "category", "price"]  │
│          }                                                                  │
│  Output: Top 20 similar tea chunks with metadata                            │
└─────────────────────────────────────────────────────────────────────────────┘
                    │
                    ▼ (Optional) Re-ranking via Model Serving
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 4: Databricks - Re-rank Results (Optional)                              │
│                                                                              │
│  • Cross-encoder scoring for top 20 → top 5                                 │
│  • Or use Foundation Model for relevance scoring                            │
└─────────────────────────────────────────────────────────────────────────────┘
                    │
                    ▼ POST /serving-endpoints/{llm-endpoint}/invocations
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 5: Databricks - Generate LLM Response                                   │
│                                                                              │
│  Prompt: """                                                                │
│  Ты эксперт по чаю. Пользователь ищет: {query}                              │
│                                                                              │
│  Найденные чаи:                                                             │
│  1. {tea_1_name}: {tea_1_description}                                       │
│  2. {tea_2_name}: {tea_2_description}                                       │
│  ...                                                                        │
│                                                                              │
│  История заказов пользователя: {user_orders}                                │
│                                                                              │
│  Дай персонализированную рекомендацию с объяснением выбора.                 │
│  """                                                                        │
│                                                                              │
│  Output: Natural language recommendation with reasoning                      │
└─────────────────────────────────────────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 6: Oracle VM - Format & Send Response                                   │
│                                                                              │
│  • Format LLM response for Telegram                                         │
│  • Add inline buttons (Like, Order, Save)                                   │
│  • Send tea images with captions                                            │
│  • Log interaction to Databricks (async)                                    │
└─────────────────────────────────────────────────────────────────────────────┘
                    │
                    ▼
User receives personalized tea recommendation
```

---

## 2. Databricks Free Edition Configuration

### 2.1 Free Edition Resources

Based on [Databricks Free Edition limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations):

| Resource | Free Edition Limit | Our Usage |
|----------|-------------------|-----------|
| Vector Search | 1 endpoint, 1 unit | Tea embeddings index |
| Model Serving | Limited endpoints | Embedding model |
| Foundation Models | Available with limits | LLM for recommendations |
| SQL Warehouse | 1 warehouse, 2X-Small | Data queries |
| Jobs | 5 concurrent tasks | Daily ETL jobs |
| Compute | Serverless, small clusters | Notebooks |
| Apps | 1 app, 24h limit | NOT used (bot on Oracle) |

### 2.2 Delta Tables Schema

```sql
-- ============================================================================
-- CATALOG: teabot (or default catalog in Free Edition)
-- SCHEMA: main
-- ============================================================================

-- Tea Catalog: Core product information
CREATE TABLE tea_catalog (
    product_id STRING PRIMARY KEY,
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
    created_at TIMESTAMP DEFAULT current_timestamp(),
    updated_at TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA
TBLPROPERTIES ('delta.enableChangeDataFeed' = 'true');

-- Tea Chunks: Chunked descriptions for RAG
CREATE TABLE tea_chunks (
    chunk_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id STRING NOT NULL REFERENCES tea_catalog(product_id),
    chunk_text STRING NOT NULL,
    chunk_index INT,
    chunk_type STRING,  -- 'description', 'flavor', 'brewing'
    chunk_size INT,
    created_at TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA;

-- Tea Embeddings: Vector embeddings for similarity search
CREATE TABLE tea_embeddings (
    embedding_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    chunk_id BIGINT NOT NULL REFERENCES tea_chunks(chunk_id),
    product_id STRING NOT NULL,
    embedding ARRAY<FLOAT> NOT NULL,  -- 384-dim for MiniLM
    model_name STRING DEFAULT 'all-MiniLM-L6-v2',
    created_at TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA;

-- Users: Telegram user profiles
CREATE TABLE users (
    user_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    telegram_id STRING UNIQUE NOT NULL,
    username STRING,
    first_name STRING,
    language_code STRING DEFAULT 'ru',
    preferences MAP<STRING, STRING>,  -- {favorite_categories, price_range, flavors}
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT current_timestamp(),
    updated_at TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA;

-- Orders: User order history (for personalization)
CREATE TABLE orders (
    order_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(user_id),
    product_id STRING NOT NULL REFERENCES tea_catalog(product_id),
    quantity INT DEFAULT 1,
    rating INT,  -- 1-5, post-purchase rating
    comment STRING,
    ordered_at TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA;

-- Interactions: User behavior tracking
CREATE TABLE interactions (
    interaction_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(user_id),
    product_id STRING NOT NULL,
    action STRING NOT NULL,  -- 'view', 'click', 'save', 'dismiss', 'like', 'dislike'
    query_text STRING,
    source STRING,  -- 'search', 'recommend', 'browse'
    created_at TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA;

-- Feedback: Explicit user feedback
CREATE TABLE feedback (
    feedback_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(user_id),
    product_id STRING,
    rating INT,  -- 1-5
    comment STRING,
    feedback_type STRING,  -- 'product', 'recommendation', 'general'
    created_at TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA;

-- Recommendation Log: For analysis and learning
CREATE TABLE recommendation_log (
    log_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL,
    query_text STRING,
    candidate_ids ARRAY<STRING>,
    shown_ids ARRAY<STRING>,
    chosen_id STRING,
    scores MAP<STRING, FLOAT>,
    llm_response STRING,
    response_time_ms INT,
    created_at TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA;

-- Parse Runs: ETL job tracking
CREATE TABLE parse_runs (
    run_id STRING PRIMARY KEY,
    run_type STRING,  -- 'full', 'incremental'
    started_at TIMESTAMP,
    finished_at TIMESTAMP,
    items_parsed INT,
    items_inserted INT,
    items_updated INT,
    items_failed INT,
    status STRING,  -- 'running', 'success', 'failed'
    error_message STRING
)
USING DELTA;
```

### 2.3 Vector Search Index Configuration

```python
# Create Vector Search Index (run once in Databricks notebook)

from databricks.vector_search.client import VectorSearchClient

# Initialize client
vsc = VectorSearchClient()

# Create Vector Search endpoint (Free Edition: 1 endpoint allowed)
endpoint_name = "teabot-vs-endpoint"

try:
    vsc.create_endpoint(
        name=endpoint_name,
        endpoint_type="STANDARD"  # Free Edition supports STANDARD
    )
    print(f"Created endpoint: {endpoint_name}")
except Exception as e:
    print(f"Endpoint may already exist: {e}")

# Create Vector Search index from Delta table
index_name = "teabot.main.tea_embeddings_index"

vsc.create_delta_sync_index(
    endpoint_name=endpoint_name,
    index_name=index_name,
    source_table_name="teabot.main.tea_embeddings",
    pipeline_type="TRIGGERED",  # Manual sync, or "CONTINUOUS" if available
    primary_key="embedding_id",
    embedding_dimension=384,
    embedding_vector_column="embedding",
    # Columns to include in search results
    columns_to_sync=[
        "chunk_id",
        "product_id"
    ]
)

print(f"Created index: {index_name}")
```

### 2.4 Model Serving Endpoint for Embeddings

```python
# Deploy embedding model to Model Serving (Databricks notebook)

import mlflow
from sentence_transformers import SentenceTransformer

# Register embedding model to MLflow
model_name = "all-MiniLM-L6-v2"
model = SentenceTransformer(model_name)

class EmbeddingModelWrapper(mlflow.pyfunc.PythonModel):
    def load_context(self, context):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
    
    def predict(self, context, model_input):
        texts = model_input["text"].tolist()
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()

# Log model
with mlflow.start_run():
    mlflow.pyfunc.log_model(
        artifact_path="embedding_model",
        python_model=EmbeddingModelWrapper(),
        pip_requirements=[
            "sentence-transformers==2.2.2",
            "torch>=2.0.0"
        ],
        registered_model_name="teabot-embedding-model"
    )

# Deploy to serving endpoint (via UI or API)
# Endpoint name: teabot-embed-endpoint
```

---

## 3. Oracle Cloud Free Tier Setup

### 3.1 VM Configuration

| Setting | Value |
|---------|-------|
| Shape | VM.Standard.A1.Flex (ARM) |
| OCPUs | 1 |
| Memory | 2 GB |
| OS | Ubuntu 22.04 LTS |
| Boot Volume | 50 GB |
| Network | Public IP + Security Rules |

### 3.2 Security Rules (Ingress)

| Port | Protocol | Source | Purpose |
|------|----------|--------|---------|
| 22 | TCP | Your IP | SSH access |
| 443 | TCP | 0.0.0.0/0 | HTTPS (if webhooks needed) |

**Note:** For polling mode, no inbound rules needed except SSH.

### 3.3 Bot Deployment Script

```bash
#!/bin/bash
# setup_oracle_vm.sh - Run on fresh Oracle VM

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.11
sudo apt install -y python3.11 python3.11-venv python3-pip

# Create bot directory
mkdir -p ~/teabot
cd ~/teabot

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install minimal dependencies (NO heavy ML libraries)
pip install --upgrade pip
pip install \
    python-telegram-bot==20.7 \
    httpx==0.25.2 \
    aiosqlite==0.19.0 \
    python-dotenv==1.0.0 \
    tenacity==8.2.3

# Create environment file
cat > .env << 'EOF'
# Telegram
TELEGRAM_TOKEN=your_bot_token_here

# Databricks
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com
DATABRICKS_TOKEN=your_databricks_pat_token

# Endpoints
DATABRICKS_EMBED_ENDPOINT=teabot-embed-endpoint
DATABRICKS_VS_ENDPOINT=teabot-vs-endpoint
DATABRICKS_VS_INDEX=teabot.main.tea_embeddings_index
DATABRICKS_LLM_ENDPOINT=databricks-dbrx-instruct

# Bot Config
BOT_LANGUAGE=ru
FALLBACK_ENABLED=true
LOG_LEVEL=INFO
EOF

# Create systemd service
sudo tee /etc/systemd/system/teabot.service << 'EOF'
[Unit]
Description=TeaBot Telegram Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/teabot
Environment=PATH=/home/ubuntu/teabot/venv/bin
ExecStart=/home/ubuntu/teabot/venv/bin/python -m bot.main
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable teabot
sudo systemctl start teabot

echo "Bot setup complete! Check status with: sudo systemctl status teabot"
```

---

## 4. Project Structure

```
teabot/
├── bot/                              # Telegram bot (runs on Oracle VM)
│   ├── __init__.py
│   ├── main.py                       # Entry point, polling loop
│   ├── config.py                     # Configuration from env vars
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── start.py                  # /start, /help commands
│   │   ├── search.py                 # /search command
│   │   ├── suggest.py                # /suggest command (RAG)
│   │   ├── orders.py                 # /my_orders, /add_order
│   │   ├── preferences.py            # /preferences command
│   │   ├── feedback.py               # /feedback command
│   │   └── callbacks.py              # Inline button handlers
│   ├── services/
│   │   ├── __init__.py
│   │   ├── databricks_client.py      # Databricks API wrapper
│   │   ├── embedding_service.py      # Query embedding via Databricks
│   │   ├── search_service.py         # Vector Search queries
│   │   ├── llm_service.py            # Foundation Model API calls
│   │   └── user_service.py           # User data operations
│   ├── fallback/
│   │   ├── __init__.py
│   │   ├── cache.py                  # SQLite cache manager
│   │   └── offline_search.py         # Fallback search logic
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── formatters.py             # Response formatting
│   │   └── keyboards.py              # Inline keyboard builders
│   └── localization/
│       ├── ru.json
│       └── en.json
│
├── databricks_notebooks/             # Databricks notebooks (run in Databricks)
│   ├── 01_parse_catalog.py           # Scrape teashop.by
│   ├── 02_chunk_descriptions.py      # Semantic chunking
│   ├── 03_generate_embeddings.py     # Batch embedding generation
│   ├── 04_sync_vector_index.py       # Update Vector Search
│   ├── 05_export_fallback_cache.py   # Export cache for Oracle VM
│   └── 99_setup_infrastructure.py    # One-time setup (tables, indexes)
│
├── tests/
│   ├── unit/
│   │   ├── test_databricks_client.py
│   │   ├── test_fallback_cache.py
│   │   └── test_formatters.py
│   └── integration/
│       └── test_rag_pipeline.py
│
├── scripts/
│   ├── setup_oracle_vm.sh            # VM setup script
│   ├── deploy_bot.sh                 # Deployment script
│   └── sync_cache.py                 # Manual cache sync
│
├── .env.example                      # Environment template
├── requirements.txt                  # Python dependencies (minimal)
├── requirements-databricks.txt       # Dependencies for Databricks notebooks
└── README.md
```

---

## 5. Component Implementation

### 5.1 Databricks API Client

```python
# bot/services/databricks_client.py

import os
from typing import Any, Dict, List, Optional
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

class DatabricksClient:
    """
    Lightweight client for Databricks REST APIs.
    Used by the Telegram bot to call Databricks services.
    """
    
    def __init__(self):
        self.host = os.getenv("DATABRICKS_HOST").rstrip("/")
        self.token = os.getenv("DATABRICKS_TOKEN")
        self.timeout = httpx.Timeout(30.0, connect=10.0)
        
    @property
    def headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    async def health_check(self) -> bool:
        """Check if Databricks is accessible."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.host}/api/2.0/workspace/get-status",
                    headers=self.headers,
                    params={"path": "/"}
                )
                return response.status_code == 200
        except Exception:
            return False
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
    async def call_model_serving(
        self,
        endpoint_name: str,
        inputs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Call a Model Serving endpoint.
        
        Args:
            endpoint_name: Name of the serving endpoint
            inputs: Input data for the model
            
        Returns:
            Model predictions
        """
        url = f"{self.host}/serving-endpoints/{endpoint_name}/invocations"
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                url,
                headers=self.headers,
                json=inputs
            )
            response.raise_for_status()
            return response.json()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
    async def query_vector_search(
        self,
        index_name: str,
        query_vector: List[float],
        num_results: int = 10,
        filters: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Query Vector Search index.
        
        Args:
            index_name: Full name of the index (catalog.schema.index)
            query_vector: Query embedding vector
            num_results: Number of results to return
            filters: Optional filters
            
        Returns:
            Search results with scores and metadata
        """
        url = f"{self.host}/api/2.0/vector-search/indexes/{index_name}/query"
        
        payload = {
            "query_vector": query_vector,
            "num_results": num_results,
            "columns": ["chunk_id", "product_id"]
        }
        
        if filters:
            payload["filters"] = filters
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                url,
                headers=self.headers,
                json=payload
            )
            response.raise_for_status()
            return response.json()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
    async def call_foundation_model(
        self,
        endpoint_name: str,
        messages: List[Dict[str, str]],
        max_tokens: int = 500,
        temperature: float = 0.7
    ) -> str:
        """
        Call Foundation Model API for chat completion.
        
        Args:
            endpoint_name: Foundation model endpoint (e.g., databricks-dbrx-instruct)
            messages: Chat messages [{role, content}, ...]
            max_tokens: Maximum response tokens
            temperature: Sampling temperature
            
        Returns:
            Generated text response
        """
        url = f"{self.host}/serving-endpoints/{endpoint_name}/invocations"
        
        payload = {
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                url,
                headers=self.headers,
                json=payload
            )
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
    
    async def execute_sql(self, query: str) -> List[Dict]:
        """
        Execute SQL query via SQL Statement API.
        
        Args:
            query: SQL query string
            
        Returns:
            Query results as list of dicts
        """
        warehouse_id = os.getenv("DATABRICKS_WAREHOUSE_ID")
        url = f"{self.host}/api/2.0/sql/statements"
        
        payload = {
            "warehouse_id": warehouse_id,
            "statement": query,
            "wait_timeout": "30s"
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                url,
                headers=self.headers,
                json=payload
            )
            response.raise_for_status()
            result = response.json()
            
            # Parse result
            if result["status"]["state"] == "SUCCEEDED":
                columns = [col["name"] for col in result["manifest"]["schema"]["columns"]]
                rows = result["result"]["data_array"]
                return [dict(zip(columns, row)) for row in rows]
            else:
                raise Exception(f"Query failed: {result['status']}")
```

### 5.2 RAG Service

```python
# bot/services/rag_service.py

from typing import Dict, List, Optional
from .databricks_client import DatabricksClient
import os

class RAGService:
    """
    RAG pipeline orchestration.
    Combines embedding, search, and LLM generation.
    """
    
    def __init__(self, client: DatabricksClient):
        self.client = client
        self.embed_endpoint = os.getenv("DATABRICKS_EMBED_ENDPOINT")
        self.vs_index = os.getenv("DATABRICKS_VS_INDEX")
        self.llm_endpoint = os.getenv("DATABRICKS_LLM_ENDPOINT", "databricks-dbrx-instruct")
    
    async def get_recommendations(
        self,
        query: str,
        user_id: Optional[int] = None,
        num_results: int = 5,
        language: str = "ru"
    ) -> Dict:
        """
        Full RAG pipeline for tea recommendations.
        
        Args:
            query: User's search query
            user_id: Optional user ID for personalization
            num_results: Number of recommendations
            language: Response language
            
        Returns:
            {
                "llm_response": str,
                "teas": List[Dict],
                "query_time_ms": int
            }
        """
        import time
        start_time = time.time()
        
        # Step 1: Generate query embedding
        embedding = await self._embed_query(query)
        
        # Step 2: Vector search
        search_results = await self._search_similar(embedding, num_results * 2)
        
        # Step 3: Get full tea details
        product_ids = [r["product_id"] for r in search_results["results"]]
        teas = await self._get_tea_details(product_ids)
        
        # Step 4: Get user context (if available)
        user_context = None
        if user_id:
            user_context = await self._get_user_context(user_id)
        
        # Step 5: Generate LLM response
        llm_response = await self._generate_response(
            query=query,
            teas=teas[:num_results],
            user_context=user_context,
            language=language
        )
        
        elapsed_ms = int((time.time() - start_time) * 1000)
        
        return {
            "llm_response": llm_response,
            "teas": teas[:num_results],
            "query_time_ms": elapsed_ms
        }
    
    async def _embed_query(self, text: str) -> List[float]:
        """Generate embedding for query text."""
        result = await self.client.call_model_serving(
            endpoint_name=self.embed_endpoint,
            inputs={"instances": [{"text": text}]}
        )
        return result["predictions"][0]
    
    async def _search_similar(
        self,
        embedding: List[float],
        num_results: int
    ) -> Dict:
        """Search for similar tea chunks."""
        return await self.client.query_vector_search(
            index_name=self.vs_index,
            query_vector=embedding,
            num_results=num_results
        )
    
    async def _get_tea_details(self, product_ids: List[str]) -> List[Dict]:
        """Fetch full tea details from Delta table."""
        if not product_ids:
            return []
        
        ids_str = ", ".join([f"'{pid}'" for pid in product_ids])
        query = f"""
        SELECT 
            t.product_id,
            t.name,
            t.category,
            t.subcategory,
            t.description,
            t.price,
            t.image_url,
            t.link,
            t.flavor_tags
        FROM teabot.main.tea_catalog t
        WHERE t.product_id IN ({ids_str})
        AND t.is_active = true
        """
        
        return await self.client.execute_sql(query)
    
    async def _get_user_context(self, user_id: int) -> Optional[Dict]:
        """Get user preferences and order history."""
        query = f"""
        SELECT 
            u.preferences,
            COLLECT_LIST(
                STRUCT(t.name, o.rating, o.ordered_at)
            ) as recent_orders
        FROM teabot.main.users u
        LEFT JOIN teabot.main.orders o ON o.user_id = u.user_id
        LEFT JOIN teabot.main.tea_catalog t ON t.product_id = o.product_id
        WHERE u.user_id = {user_id}
        GROUP BY u.user_id, u.preferences
        """
        
        results = await self.client.execute_sql(query)
        return results[0] if results else None
    
    async def _generate_response(
        self,
        query: str,
        teas: List[Dict],
        user_context: Optional[Dict],
        language: str
    ) -> str:
        """Generate personalized recommendation using LLM."""
        
        # Build tea context
        tea_descriptions = []
        for i, tea in enumerate(teas, 1):
            desc = f"{i}. **{tea['name']}**\n"
            desc += f"   Категория: {tea['category']} / {tea['subcategory']}\n"
            desc += f"   Цена: {tea['price']} BYN\n"
            desc += f"   Описание: {tea['description'][:200]}...\n"
            tea_descriptions.append(desc)
        
        tea_context = "\n".join(tea_descriptions)
        
        # Build user context
        user_context_str = ""
        if user_context and user_context.get("recent_orders"):
            orders = user_context["recent_orders"][:5]
            order_list = ", ".join([o["name"] for o in orders if o.get("name")])
            user_context_str = f"\nПредыдущие заказы пользователя: {order_list}"
        
        # Build prompt
        if language == "ru":
            system_prompt = """Ты - эксперт по чаю и помощник в выборе чая из каталога teashop.by.
Твоя задача - дать персонализированную рекомендацию на основе запроса пользователя и найденных чаев.
Отвечай кратко (2-3 предложения), дружелюбно и информативно.
Объясни, почему рекомендуешь именно эти чаи."""
            
            user_prompt = f"""Запрос пользователя: {query}

Найденные чаи:
{tea_context}
{user_context_str}

Дай рекомендацию, какой чай лучше выбрать и почему."""
        else:
            system_prompt = """You are a tea expert helping users choose tea from teashop.by catalog.
Provide personalized recommendations based on the user's query and found teas.
Be concise (2-3 sentences), friendly, and informative.
Explain why you recommend these specific teas."""
            
            user_prompt = f"""User query: {query}

Found teas:
{tea_context}
{user_context_str}

Recommend which tea to choose and why."""
        
        # Call LLM
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        return await self.client.call_foundation_model(
            endpoint_name=self.llm_endpoint,
            messages=messages,
            max_tokens=300,
            temperature=0.7
        )
```

### 5.3 Fallback Cache

```python
# bot/fallback/cache.py

import aiosqlite
import json
from typing import List, Dict, Optional
from pathlib import Path

class FallbackCache:
    """
    SQLite-based fallback cache for when Databricks is unavailable.
    Stores popular teas and basic search functionality.
    """
    
    def __init__(self, db_path: str = "fallback_cache.db"):
        self.db_path = db_path
    
    async def initialize(self):
        """Create cache tables if not exist."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS teas (
                    product_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    category TEXT,
                    subcategory TEXT,
                    description TEXT,
                    price REAL,
                    image_url TEXT,
                    link TEXT,
                    search_text TEXT,  -- Lowercase name + description for search
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            await db.execute("""
                CREATE TABLE IF NOT EXISTS popular_teas (
                    product_id TEXT PRIMARY KEY,
                    rank INTEGER,
                    FOREIGN KEY (product_id) REFERENCES teas(product_id)
                )
            """)
            
            await db.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    category TEXT PRIMARY KEY,
                    tea_count INTEGER
                )
            """)
            
            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_search_text 
                ON teas(search_text)
            """)
            
            await db.commit()
    
    async def search(self, query: str, limit: int = 5) -> List[Dict]:
        """Simple text search in cached teas."""
        query_lower = query.lower()
        
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("""
                SELECT product_id, name, category, subcategory, 
                       price, image_url, link, description
                FROM teas
                WHERE search_text LIKE ?
                ORDER BY 
                    CASE WHEN name LIKE ? THEN 0 ELSE 1 END,
                    name
                LIMIT ?
            """, (f"%{query_lower}%", f"%{query_lower}%", limit))
            
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
    
    async def get_popular(self, limit: int = 5) -> List[Dict]:
        """Get popular teas from cache."""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("""
                SELECT t.product_id, t.name, t.category, t.subcategory,
                       t.price, t.image_url, t.link, t.description
                FROM popular_teas p
                JOIN teas t ON t.product_id = p.product_id
                ORDER BY p.rank
                LIMIT ?
            """, (limit,))
            
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
    
    async def get_categories(self) -> List[Dict]:
        """Get category list."""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("""
                SELECT category, tea_count
                FROM categories
                ORDER BY tea_count DESC
            """)
            
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
    
    async def update_cache(self, teas: List[Dict], popular_ids: List[str]):
        """Update cache with fresh data from Databricks."""
        async with aiosqlite.connect(self.db_path) as db:
            # Clear and repopulate teas
            await db.execute("DELETE FROM teas")
            
            for tea in teas:
                search_text = f"{tea.get('name', '')} {tea.get('description', '')}".lower()
                await db.execute("""
                    INSERT INTO teas 
                    (product_id, name, category, subcategory, description, 
                     price, image_url, link, search_text)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    tea["product_id"],
                    tea.get("name"),
                    tea.get("category"),
                    tea.get("subcategory"),
                    tea.get("description"),
                    tea.get("price"),
                    tea.get("image_url"),
                    tea.get("link"),
                    search_text
                ))
            
            # Update popular teas
            await db.execute("DELETE FROM popular_teas")
            for rank, pid in enumerate(popular_ids):
                await db.execute(
                    "INSERT INTO popular_teas (product_id, rank) VALUES (?, ?)",
                    (pid, rank)
                )
            
            # Update categories
            await db.execute("DELETE FROM categories")
            await db.execute("""
                INSERT INTO categories (category, tea_count)
                SELECT category, COUNT(*) 
                FROM teas 
                GROUP BY category
            """)
            
            await db.commit()
```

### 5.4 Telegram Bot Main

```python
# bot/main.py

import asyncio
import logging
import os
from dotenv import load_dotenv

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
)

from bot.config import Config
from bot.handlers import start, search, suggest, orders, preferences, feedback, callbacks
from bot.services.databricks_client import DatabricksClient
from bot.fallback.cache import FallbackCache

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=getattr(logging, os.getenv("LOG_LEVEL", "INFO"))
)
logger = logging.getLogger(__name__)


async def post_init(application: Application) -> None:
    """Initialize services after application starts."""
    # Initialize Databricks client
    application.bot_data["databricks"] = DatabricksClient()
    
    # Initialize fallback cache
    cache = FallbackCache()
    await cache.initialize()
    application.bot_data["cache"] = cache
    
    # Check Databricks health
    client = application.bot_data["databricks"]
    is_healthy = await client.health_check()
    
    if is_healthy:
        logger.info("Databricks connection successful")
    else:
        logger.warning("Databricks unavailable - fallback mode enabled")
        application.bot_data["fallback_mode"] = True


def main() -> None:
    """Start the bot."""
    config = Config()
    
    # Build application
    application = (
        Application.builder()
        .token(config.telegram_token)
        .post_init(post_init)
        .build()
    )
    
    # Register handlers
    application.add_handler(CommandHandler("start", start.start_command))
    application.add_handler(CommandHandler("help", start.help_command))
    application.add_handler(CommandHandler("search", search.search_command))
    application.add_handler(CommandHandler("suggest", suggest.suggest_command))
    application.add_handler(CommandHandler("recommend", suggest.suggest_command))  # Alias
    application.add_handler(CommandHandler("my_orders", orders.my_orders_command))
    application.add_handler(CommandHandler("add_order", orders.add_order_command))
    application.add_handler(CommandHandler("preferences", preferences.preferences_command))
    application.add_handler(CommandHandler("feedback", feedback.feedback_command))
    
    # Callback query handler for inline buttons
    application.add_handler(CallbackQueryHandler(callbacks.handle_callback))
    
    # Message handler for conversation flows
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        suggest.handle_message
    ))
    
    # Start polling
    logger.info("Starting bot in polling mode...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
```

---

## 6. Enhanced Parser Service

### 6.1 Parser Enhancements Overview

**Current Status:** Basic parser implemented in `scripts/parser_teashop.py`

**Enhancements needed for RAG quality:**

| Enhancement | Purpose | Implementation |
|-------------|---------|----------------|
| Flavor tag extraction | Better search matching | Rule-based + LLM |
| Strength level classification | Filter by strength | Rule-based (1-5 scale) |
| Origin extraction | Geographic filtering | Regex + keyword matching |
| Delta detection | Efficient updates | Hash comparison |
| Error handling | Reliability | Tenacity retries |

### 6.2 Flavor Extractor

```python
# databricks_notebooks/utils/flavor_extractor.py

from typing import List, Dict, Optional

class FlavorExtractor:
    """
    Extract flavor tags from tea descriptions using rules + LLM.
    
    Two-stage approach:
    1. Rule-based keyword matching (fast, deterministic)
    2. LLM classification for ambiguous cases (optional, more accurate)
    """
    
    # Russian flavor keywords mapped to standard tags
    FLAVOR_KEYWORDS: Dict[str, List[str]] = {
        'цветочный': [
            'жасмин', 'роза', 'лаванда', 'хризантема', 'орхидея',
            'цветочный', 'цветы', 'цветок', 'флоральный'
        ],
        'фруктовый': [
            'яблоко', 'персик', 'ягоды', 'цитрус', 'лимон', 'апельсин',
            'грейпфрут', 'манго', 'личи', 'фруктовый', 'ягодный',
            'вишня', 'слива', 'абрикос', 'груша', 'тропический'
        ],
        'травяной': [
            'мята', 'ромашка', 'чабрец', 'шалфей', 'мелисса',
            'травяной', 'травы', 'луговой', 'полынь', 'зверобой'
        ],
        'ореховый': [
            'миндаль', 'фундук', 'каштан', 'грецкий', 'орех',
            'ореховый', 'поджаренный'
        ],
        'сладкий': [
            'мед', 'карамель', 'шоколад', 'ваниль', 'сладкий',
            'сахарный', 'патока', 'ириска', 'конфета'
        ],
        'дымный': [
            'копченый', 'дымок', 'дымный', 'торфяной', 'костер',
            'древесный', 'угольный', 'жареный'
        ],
        'свежий': [
            'свежий', 'бодрящий', 'освежающий', 'прохладный',
            'морозный', 'ментол', 'эвкалипт'
        ],
        'пряный': [
            'корица', 'имбирь', 'гвоздика', 'перец', 'кардамон',
            'пряный', 'специи', 'острый', 'жгучий', 'согревающий'
        ],
        'молочный': [
            'молоко', 'молочный', 'сливки', 'сливочный', 'кремовый',
            'масляный', 'нежный'
        ],
        'землистый': [
            'земля', 'землистый', 'почва', 'лес', 'мох', 'грибы',
            'влажный', 'петрикор'
        ],
        'морской': [
            'море', 'морской', 'водоросли', 'йод', 'соленый',
            'бриз', 'океан'
        ]
    }
    
    # English translations for API/search
    TAG_TRANSLATIONS: Dict[str, str] = {
        'цветочный': 'floral',
        'фруктовый': 'fruity',
        'травяной': 'herbal',
        'ореховый': 'nutty',
        'сладкий': 'sweet',
        'дымный': 'smoky',
        'свежий': 'fresh',
        'пряный': 'spicy',
        'молочный': 'milky',
        'землистый': 'earthy',
        'морской': 'marine'
    }
    
    def extract(self, description: str) -> List[str]:
        """
        Extract flavor tags from description using keyword matching.
        
        Args:
            description: Tea description text (Russian)
            
        Returns:
            List of flavor tags found in description
        """
        if not description:
            return []
        
        tags = []
        desc_lower = description.lower()
        
        for tag, keywords in self.FLAVOR_KEYWORDS.items():
            if any(kw in desc_lower for kw in keywords):
                tags.append(tag)
        
        return tags
    
    def extract_with_confidence(self, description: str) -> List[Dict[str, any]]:
        """
        Extract flavor tags with confidence scores.
        
        Returns:
            List of {tag, confidence, matched_keywords}
        """
        if not description:
            return []
        
        results = []
        desc_lower = description.lower()
        
        for tag, keywords in self.FLAVOR_KEYWORDS.items():
            matched = [kw for kw in keywords if kw in desc_lower]
            if matched:
                # More matches = higher confidence
                confidence = min(len(matched) / 3, 1.0)
                results.append({
                    'tag': tag,
                    'tag_en': self.TAG_TRANSLATIONS.get(tag, tag),
                    'confidence': confidence,
                    'matched_keywords': matched
                })
        
        # Sort by confidence
        results.sort(key=lambda x: x['confidence'], reverse=True)
        return results
    
    def extract_with_llm(
        self, 
        description: str, 
        llm_client,
        model: str = "databricks-dbrx-instruct"
    ) -> List[str]:
        """
        Extract flavor tags using LLM for better accuracy.
        Use for ambiguous descriptions or quality improvement.
        
        Args:
            description: Tea description
            llm_client: Databricks client for Foundation Model API
            model: LLM model to use
            
        Returns:
            List of flavor tags
        """
        available_tags = list(self.FLAVOR_KEYWORDS.keys())
        
        prompt = f"""Проанализируй описание чая и выбери подходящие вкусовые теги.

Описание чая:
{description}

Доступные теги: {', '.join(available_tags)}

Ответь только списком подходящих тегов через запятую, без пояснений.
Если ни один тег не подходит, ответь "нет тегов"."""
        
        response = llm_client.call_foundation_model(
            endpoint_name=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100,
            temperature=0.1
        )
        
        # Parse response
        if "нет тегов" in response.lower():
            return []
        
        extracted = []
        response_lower = response.lower()
        for tag in available_tags:
            if tag in response_lower:
                extracted.append(tag)
        
        return extracted
```

### 6.3 Strength Level Classifier

```python
# databricks_notebooks/utils/strength_classifier.py

from typing import Optional
import re

class StrengthClassifier:
    """
    Classify tea strength level on a 1-5 scale.
    
    Scale:
    1 - Very light (белый чай, некоторые зеленые)
    2 - Light (зеленый чай, желтый чай)
    3 - Medium (улун, некоторые красные)
    4 - Strong (черный чай, красный чай)
    5 - Very strong (пуэр шу, крепкий черный)
    """
    
    # Category-based default strength
    CATEGORY_STRENGTH: dict = {
        'белый чай': 1,
        'белый': 1,
        'желтый чай': 2,
        'желтый': 2,
        'зеленый чай': 2,
        'зеленый': 2,
        'улун': 3,
        'оолонг': 3,
        'красный чай': 4,
        'красный': 4,
        'черный чай': 4,
        'черный': 4,
        'пуэр': 5,
        'пуэр шу': 5,
        'пуэр шен': 3,
        'шу пуэр': 5,
        'шен пуэр': 3,
    }
    
    # Keywords that modify strength
    STRENGTH_MODIFIERS: dict = {
        'increase': ['крепкий', 'насыщенный', 'терпкий', 'выдержанный', 
                     'плотный', 'густой', 'мощный', 'сильный'],
        'decrease': ['нежный', 'мягкий', 'легкий', 'деликатный', 
                     'воздушный', 'тонкий', 'слабый']
    }
    
    def classify(
        self, 
        category: Optional[str], 
        subcategory: Optional[str],
        description: Optional[str]
    ) -> int:
        """
        Classify tea strength level.
        
        Args:
            category: Tea category (e.g., "Чай")
            subcategory: Tea subcategory (e.g., "Зеленый чай")
            description: Tea description
            
        Returns:
            Strength level 1-5
        """
        # Start with default
        strength = 3
        
        # Check subcategory first (more specific)
        if subcategory:
            subcat_lower = subcategory.lower()
            for cat_name, cat_strength in self.CATEGORY_STRENGTH.items():
                if cat_name in subcat_lower:
                    strength = cat_strength
                    break
        
        # Apply modifiers from description
        if description:
            desc_lower = description.lower()
            
            # Check for strength increase keywords
            increase_count = sum(
                1 for kw in self.STRENGTH_MODIFIERS['increase'] 
                if kw in desc_lower
            )
            
            # Check for strength decrease keywords
            decrease_count = sum(
                1 for kw in self.STRENGTH_MODIFIERS['decrease'] 
                if kw in desc_lower
            )
            
            # Adjust strength
            strength += (increase_count - decrease_count)
        
        # Clamp to valid range
        return max(1, min(5, strength))
    
    def get_strength_label(self, level: int) -> str:
        """Get human-readable strength label."""
        labels = {
            1: "Очень легкий",
            2: "Легкий", 
            3: "Средний",
            4: "Крепкий",
            5: "Очень крепкий"
        }
        return labels.get(level, "Средний")
```

### 6.4 Origin Extractor

```python
# databricks_notebooks/utils/origin_extractor.py

from typing import Optional, Tuple
import re

class OriginExtractor:
    """
    Extract tea origin (country/region) from description and name.
    """
    
    # Country/region patterns
    ORIGINS: dict = {
        'Китай': [
            'китай', 'chinese', 'china', 'юньнань', 'фуцзянь', 
            'аньхой', 'сычуань', 'хубэй', 'гуандун', 'тайвань',
            'уишань', 'хуаншань'
        ],
        'Индия': [
            'индия', 'india', 'indian', 'дарджилинг', 'ассам', 
            'нилгири', 'сикким', 'darjeeling', 'assam'
        ],
        'Япония': [
            'япония', 'japan', 'japanese', 'сидзуока', 'киото',
            'удзи', 'кагосима', 'матча', 'сенча', 'гёкуро'
        ],
        'Шри-Ланка': [
            'шри-ланка', 'цейлон', 'ceylon', 'sri lanka', 
            'нувара элия', 'ува', 'канди'
        ],
        'Тайвань': [
            'тайвань', 'taiwan', 'формоза', 'алишань', 
            'дун дин', 'ли шань'
        ],
        'Кения': [
            'кения', 'kenya', 'kenyan', 'африка', 'african'
        ],
        'Непал': [
            'непал', 'nepal', 'nepalese', 'гималаи'
        ],
        'Вьетнам': [
            'вьетнам', 'vietnam', 'vietnamese'
        ],
        'Грузия': [
            'грузия', 'georgia', 'georgian', 'аджария'
        ],
        'Россия': [
            'россия', 'краснодар', 'сочи', 'russian'
        ]
    }
    
    # Specific region patterns (for more detailed origin)
    REGIONS: dict = {
        'Юньнань': ['юньнань', 'yunnan'],
        'Фуцзянь': ['фуцзянь', 'fujian', 'уишань'],
        'Дарджилинг': ['дарджилинг', 'darjeeling'],
        'Ассам': ['ассам', 'assam'],
        'Алишань': ['алишань', 'alishan'],
        'Удзи': ['удзи', 'uji'],
    }
    
    def extract(
        self, 
        name: Optional[str], 
        description: Optional[str]
    ) -> Tuple[Optional[str], Optional[str]]:
        """
        Extract origin from tea name and description.
        
        Args:
            name: Tea name
            description: Tea description
            
        Returns:
            Tuple of (country, region) - either can be None
        """
        text = f"{name or ''} {description or ''}".lower()
        
        country = None
        region = None
        
        # Find country
        for country_name, keywords in self.ORIGINS.items():
            if any(kw in text for kw in keywords):
                country = country_name
                break
        
        # Find specific region
        for region_name, keywords in self.REGIONS.items():
            if any(kw in text for kw in keywords):
                region = region_name
                break
        
        return country, region
    
    def extract_full(
        self, 
        name: Optional[str], 
        description: Optional[str]
    ) -> str:
        """
        Extract full origin string.
        
        Returns:
            Origin string like "Китай, Юньнань" or "Индия" or None
        """
        country, region = self.extract(name, description)
        
        if country and region:
            return f"{country}, {region}"
        elif country:
            return country
        else:
            return None
```

### 6.5 Enhanced Parser with All Extractors

```python
# databricks_notebooks/utils/enhanced_parser.py

from typing import Dict, List, Optional
from .flavor_extractor import FlavorExtractor
from .strength_classifier import StrengthClassifier
from .origin_extractor import OriginExtractor

class EnhancedTeaParser:
    """
    Enhanced tea parser that extracts structured attributes
    from raw catalog data.
    """
    
    def __init__(self):
        self.flavor_extractor = FlavorExtractor()
        self.strength_classifier = StrengthClassifier()
        self.origin_extractor = OriginExtractor()
    
    def enrich_tea(self, tea: Dict) -> Dict:
        """
        Enrich raw tea data with extracted attributes.
        
        Args:
            tea: Raw tea dict with name, category, subcategory, description
            
        Returns:
            Enriched tea dict with flavor_tags, strength_level, origin
        """
        name = tea.get('name', '')
        category = tea.get('category', '')
        subcategory = tea.get('subcategory', '')
        description = tea.get('description', '')
        
        # Extract flavor tags
        flavor_tags = self.flavor_extractor.extract(description)
        
        # Classify strength
        strength_level = self.strength_classifier.classify(
            category, subcategory, description
        )
        
        # Extract origin
        origin = self.origin_extractor.extract_full(name, description)
        
        # Return enriched tea
        return {
            **tea,
            'flavor_tags': flavor_tags,
            'strength_level': strength_level,
            'origin': origin
        }
    
    def enrich_batch(self, teas: List[Dict]) -> List[Dict]:
        """Enrich a batch of teas."""
        return [self.enrich_tea(tea) for tea in teas]
```

### 6.6 Delta Detection for Efficient Updates

```python
# databricks_notebooks/utils/delta_detector.py

import hashlib
from typing import Dict, List, Set, Tuple

class DeltaDetector:
    """
    Detect changes in catalog data for efficient incremental updates.
    """
    
    HASH_FIELDS = ['name', 'description', 'price', 'category', 'subcategory']
    
    @staticmethod
    def compute_hash(tea: Dict) -> str:
        """Compute content hash for a tea product."""
        content = '|'.join(
            str(tea.get(field, '')) 
            for field in DeltaDetector.HASH_FIELDS
        )
        return hashlib.md5(content.encode()).hexdigest()
    
    def detect_changes(
        self,
        new_teas: List[Dict],
        existing_hashes: Dict[str, str]  # product_id -> hash
    ) -> Tuple[List[Dict], List[Dict], Set[str]]:
        """
        Detect new, updated, and unchanged items.
        
        Args:
            new_teas: List of newly parsed teas
            existing_hashes: Dict of product_id -> content_hash from DB
            
        Returns:
            Tuple of (new_items, updated_items, unchanged_ids)
        """
        new_items = []
        updated_items = []
        unchanged_ids = set()
        
        for tea in new_teas:
            product_id = tea.get('product_id')
            if not product_id:
                continue
            
            new_hash = self.compute_hash(tea)
            existing_hash = existing_hashes.get(product_id)
            
            if existing_hash is None:
                # New product
                tea['content_hash'] = new_hash
                new_items.append(tea)
            elif existing_hash != new_hash:
                # Updated product
                tea['content_hash'] = new_hash
                updated_items.append(tea)
            else:
                # Unchanged
                unchanged_ids.add(product_id)
        
        return new_items, updated_items, unchanged_ids
    
    def detect_deleted(
        self,
        new_product_ids: Set[str],
        existing_product_ids: Set[str]
    ) -> Set[str]:
        """Find products that were deleted from catalog."""
        return existing_product_ids - new_product_ids
```

---

## 7. Databricks Notebooks

### 6.1 Parse Catalog Notebook

```python
# databricks_notebooks/01_parse_catalog.py
# Databricks notebook source

# MAGIC %md
# MAGIC # Parse Tea Catalog from teashop.by
# MAGIC 
# MAGIC This notebook scrapes the tea catalog and updates the Delta table.
# MAGIC Schedule: Daily at 03:00 UTC

# COMMAND ----------

# MAGIC %pip install requests beautifulsoup4 tenacity

# COMMAND ----------

import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re
import time
from tenacity import retry, stop_after_attempt, wait_exponential

# COMMAND ----------

# Configuration
BASE_URL = "https://www.teashop.by/shop/"
MAX_PAGES = 100
DELAY_SECONDS = 0.7

# COMMAND ----------

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
def fetch_page(session, url):
    """Fetch a page with retries."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept-Language": "ru,en;q=0.9",
    }
    response = session.get(url, headers=headers, timeout=15)
    response.raise_for_status()
    return response.text

# COMMAND ----------

def parse_catalog():
    """Parse full catalog from teashop.by."""
    session = requests.Session()
    teas = []
    page = 1
    
    while page <= MAX_PAGES:
        url = BASE_URL if page == 1 else f"{BASE_URL}page/{page}/"
        print(f"Parsing page {page}: {url}")
        
        try:
            html = fetch_page(session, url)
            soup = BeautifulSoup(html, 'html.parser')
            products = soup.select('.product-item')
            
            if not products:
                print(f"No products on page {page}, stopping")
                break
            
            for product in products:
                tea = parse_product(product, session)
                if tea:
                    teas.append(tea)
            
            page += 1
            time.sleep(DELAY_SECONDS)
            
        except Exception as e:
            print(f"Error on page {page}: {e}")
            break
    
    return teas

def parse_product(product, session):
    """Parse a single product from catalog page."""
    try:
        # Basic info from listing
        title_tag = product.select_one('div.title h3.title-container')
        name = title_tag.get_text(strip=True) if title_tag else None
        
        price_tag = product.select_one('span.price span.woocommerce-Price-amount bdi')
        price_text = price_tag.get_text(strip=True) if price_tag else None
        price = parse_price(price_text)
        
        image_tag = product.select_one('div.image img')
        image_url = image_tag['src'] if image_tag else None
        
        form_tag = product.select_one('form.variations_form')
        product_id = form_tag['data-product_id'] if form_tag else None
        
        link_tag = product.select_one('a')
        link = link_tag['href'] if link_tag else None
        
        # Fetch detail page for description and category
        category, subcategory, description = None, None, None
        if link:
            try:
                detail_html = fetch_page(session, link)
                detail_soup = BeautifulSoup(detail_html, 'html.parser')
                
                breadcrumbs = detail_soup.select('ul.breadcrumbs li a')
                if len(breadcrumbs) >= 2:
                    category = breadcrumbs[-2].get_text(strip=True)
                    subcategory = breadcrumbs[-1].get_text(strip=True)
                
                desc_div = detail_soup.select_one('div#tab-description')
                if desc_div:
                    description = desc_div.get_text(separator='\n', strip=True)
                
                time.sleep(0.3)
            except Exception as e:
                print(f"Error fetching detail {link}: {e}")
        
        return {
            'product_id': product_id,
            'name': name,
            'category': category,
            'subcategory': subcategory,
            'description': description,
            'price': price,
            'image_url': image_url,
            'link': link,
        }
    
    except Exception as e:
        print(f"Error parsing product: {e}")
        return None

def parse_price(price_text):
    """Parse price from text like '12,50 р.'"""
    if not price_text:
        return None
    s = re.sub(r'[^\d,.]', '', price_text)
    s = s.replace(',', '.')
    try:
        return float(s) if s else None
    except ValueError:
        return None

# COMMAND ----------

# Run parsing
print(f"Starting catalog parse at {datetime.now()}")
teas = parse_catalog()
print(f"Parsed {len(teas)} products")

# COMMAND ----------

# Convert to DataFrame and save to Delta
from pyspark.sql.types import StructType, StructField, StringType, FloatType
from pyspark.sql.functions import current_timestamp, lit

schema = StructType([
    StructField("product_id", StringType(), True),
    StructField("name", StringType(), True),
    StructField("category", StringType(), True),
    StructField("subcategory", StringType(), True),
    StructField("description", StringType(), True),
    StructField("price", FloatType(), True),
    StructField("image_url", StringType(), True),
    StructField("link", StringType(), True),
])

df = spark.createDataFrame(teas, schema)
df = df.filter(df.product_id.isNotNull())
df = df.withColumn("is_active", lit(True))
df = df.withColumn("created_at", current_timestamp())
df = df.withColumn("updated_at", current_timestamp())

# Merge into existing table (upsert)
df.createOrReplaceTempView("new_teas")

spark.sql("""
    MERGE INTO teabot.main.tea_catalog AS target
    USING new_teas AS source
    ON target.product_id = source.product_id
    WHEN MATCHED THEN UPDATE SET
        name = source.name,
        category = source.category,
        subcategory = source.subcategory,
        description = source.description,
        price = source.price,
        image_url = source.image_url,
        link = source.link,
        updated_at = current_timestamp()
    WHEN NOT MATCHED THEN INSERT *
""")

print(f"Catalog update complete at {datetime.now()}")

# COMMAND ----------

# Log run
run_id = f"parse_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
spark.sql(f"""
    INSERT INTO teabot.main.parse_runs
    VALUES (
        '{run_id}',
        'full',
        current_timestamp(),
        current_timestamp(),
        {len(teas)},
        {len(teas)},
        0,
        0,
        'success',
        NULL
    )
""")
```

### 6.2 Generate Embeddings Notebook

```python
# databricks_notebooks/03_generate_embeddings.py
# Databricks notebook source

# MAGIC %md
# MAGIC # Generate Embeddings for Tea Chunks
# MAGIC 
# MAGIC Generates embeddings for new/updated tea descriptions using Model Serving.

# COMMAND ----------

# MAGIC %pip install sentence-transformers

# COMMAND ----------

from sentence_transformers import SentenceTransformer
from pyspark.sql.functions import udf, col, current_timestamp
from pyspark.sql.types import ArrayType, FloatType
import mlflow

# COMMAND ----------

# Configuration
MODEL_NAME = "all-MiniLM-L6-v2"
BATCH_SIZE = 100

# COMMAND ----------

# Load model
model = SentenceTransformer(MODEL_NAME)
print(f"Loaded model: {MODEL_NAME}")

# COMMAND ----------

# Get chunks without embeddings
chunks_df = spark.sql("""
    SELECT c.chunk_id, c.product_id, c.chunk_text
    FROM teabot.main.tea_chunks c
    LEFT JOIN teabot.main.tea_embeddings e ON c.chunk_id = e.chunk_id
    WHERE e.embedding_id IS NULL
""")

chunk_count = chunks_df.count()
print(f"Found {chunk_count} chunks without embeddings")

# COMMAND ----------

if chunk_count > 0:
    # Convert to pandas for batch processing
    chunks_pd = chunks_df.toPandas()
    
    # Generate embeddings in batches
    embeddings = []
    for i in range(0, len(chunks_pd), BATCH_SIZE):
        batch = chunks_pd.iloc[i:i+BATCH_SIZE]
        texts = batch['chunk_text'].tolist()
        batch_embeddings = model.encode(texts, convert_to_numpy=True)
        embeddings.extend(batch_embeddings.tolist())
        print(f"Processed {min(i+BATCH_SIZE, len(chunks_pd))}/{len(chunks_pd)}")
    
    # Add embeddings to dataframe
    chunks_pd['embedding'] = embeddings
    chunks_pd['model_name'] = MODEL_NAME
    
    # Convert back to Spark and save
    embeddings_df = spark.createDataFrame(chunks_pd[['chunk_id', 'product_id', 'embedding', 'model_name']])
    embeddings_df = embeddings_df.withColumn("created_at", current_timestamp())
    
    # Append to embeddings table
    embeddings_df.write.mode("append").saveAsTable("teabot.main.tea_embeddings")
    
    print(f"Generated and saved {len(embeddings)} embeddings")
else:
    print("No new chunks to process")

# COMMAND ----------

# Log to MLflow
with mlflow.start_run(run_name=f"embedding_generation_{datetime.now().strftime('%Y%m%d')}"):
    mlflow.log_param("model", MODEL_NAME)
    mlflow.log_metric("chunks_processed", chunk_count)
    mlflow.log_metric("embedding_dim", 384)
```

---

## 7. Implementation Roadmap

### Phase 1: Infrastructure Setup (Week 1)

| Task | Status | Owner |
|------|--------|-------|
| Create Databricks Free Edition account | TODO | - |
| Create Oracle Cloud Free Tier account | TODO | - |
| Setup Delta tables schema | TODO | - |
| Test teashop.by access from Databricks | TODO | - |
| Create Vector Search endpoint | TODO | - |
| Deploy embedding model to Model Serving | TODO | - |

### Phase 2: Data Pipeline (Week 2)

| Task | Status | Owner |
|------|--------|-------|
| Implement catalog parser notebook | TODO | - |
| Implement chunking notebook | TODO | - |
| Implement embedding generation notebook | TODO | - |
| Sync Vector Search index | TODO | - |
| Schedule daily jobs | TODO | - |

### Phase 3: Bot Development (Week 3)

| Task | Status | Owner |
|------|--------|-------|
| Setup Oracle VM with Ubuntu | TODO | - |
| Implement Databricks client | TODO | - |
| Implement RAG service | TODO | - |
| Implement basic commands (/start, /help) | TODO | - |
| Implement /search command | TODO | - |
| Implement /suggest command | TODO | - |

### Phase 4: Features & Polish (Week 4)

| Task | Status | Owner |
|------|--------|-------|
| Implement fallback cache | TODO | - |
| Implement order tracking | TODO | - |
| Implement user preferences | TODO | - |
| Implement feedback collection | TODO | - |
| Add inline keyboards | TODO | - |
| Setup systemd service | TODO | - |

### Phase 5: Testing & Launch (Week 5)

| Task | Status | Owner |
|------|--------|-------|
| End-to-end testing | TODO | - |
| Performance optimization | TODO | - |
| Monitoring setup | TODO | - |
| Documentation | TODO | - |
| Launch | TODO | - |

---

## 8. Order History Tracking

User order history is essential for personalization. Since teashop.by has no public API, we track orders through user interactions within the bot.

### 8.1 Order Data Sources

| Source | How it Works | User Effort |
|--------|--------------|-------------|
| "I Ordered" button | Click button after viewing recommendation | Low |
| `/add_order` command | Manually add past orders | Medium |
| Rating after order | Confirm + rate when asked | Low |

### 8.2 User Flow: "I Ordered" Button

```
┌─────────────────────────────────────────────────────────────────┐
│  User: /suggest зеленый чай с жасмином                          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Bot shows recommendation with inline buttons:                   │
│                                                                  │
│  🍵 Жасминовый Чун Хао Ван                                       │
│  Категория: Чай / Зеленый чай                                    │
│  Цена: 15.90 BYN                                                 │
│  Нежный жасминовый аромат, сладковатый вкус...                   │
│                                                                  │
│  ┌─────────┐ ┌─────────┐ ┌─────────────┐ ┌─────────────┐        │
│  │ 👍 Like │ │ 👎 Skip │ │ 🛒 Ordered  │ │ 💾 Save     │        │
│  └─────────┘ └─────────┘ └─────────────┘ └─────────────┘        │
│  ┌────────────────────────────────────────────────────┐         │
│  │ 🔗 Open on teashop.by                              │         │
│  └────────────────────────────────────────────────────┘         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ User clicks "🛒 Ordered"
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Bot: ✅ Добавил "Жасминовый Чун Хао Ван" в историю заказов!     │
│                                                                  │
│  Оцените чай, когда попробуете:                                  │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────────┐            │
│  │ ⭐1 │ │ ⭐2 │ │ ⭐3 │ │ ⭐4 │ │ ⭐5 │ │ Позже   │            │
│  └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────────┘            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ User clicks "⭐4" (after trying the tea)
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Bot: Спасибо за оценку! 🍵                                      │
│  Учту ваши предпочтения в следующих рекомендациях.              │
└─────────────────────────────────────────────────────────────────┘
```

### 8.3 User Flow: /add_order Command

```
┌─────────────────────────────────────────────────────────────────┐
│  User: /add_order                                                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Bot: Введите название чая, который вы заказывали:               │
│  (или отправьте ссылку на чай с teashop.by)                     │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ User: Пуэр Шу прессованный
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Bot: Нашел похожие чаи:                                         │
│                                                                  │
│  1. Пуэр Шу прессованный "Черный дракон"                        │
│  2. Пуэр Шу рассыпной "Гун Тин"                                 │
│  3. Пуэр Шу мини-точа                                           │
│                                                                  │
│  Выберите номер или введите другое название:                    │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌──────────┐                           │
│  │  1  │ │  2  │ │  3  │ │ Отмена   │                           │
│  └─────┘ └─────┘ └─────┘ └──────────┘                           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ User clicks "1"
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Bot: ✅ Добавил "Пуэр Шу прессованный Черный дракон"            │
│                                                                  │
│  Как вам этот чай?                                              │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────────┐            │
│  │ ⭐1 │ │ ⭐2 │ │ ⭐3 │ │ ⭐4 │ │ ⭐5 │ │ Не пил  │            │
│  └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────────┘            │
└─────────────────────────────────────────────────────────────────┘
```

### 8.4 User Flow: /my_orders Command

```
┌─────────────────────────────────────────────────────────────────┐
│  User: /my_orders                                                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Bot: 📦 Ваши заказы (последние 10):                             │
│                                                                  │
│  1. Жасминовый Чун Хао Ван ⭐4                                   │
│     18.01.2026                                                   │
│                                                                  │
│  2. Пуэр Шу "Черный дракон" ⭐5                                  │
│     15.01.2026                                                   │
│                                                                  │
│  3. Да Хун Пао (не оценен)                                      │
│     10.01.2026                                                   │
│                                                                  │
│  ────────────────────────────────────                           │
│  Всего заказов: 3                                               │
│  Средняя оценка: 4.5 ⭐                                          │
│                                                                  │
│  ┌─────────────────┐ ┌─────────────────┐                        │
│  │ ➕ Добавить     │ │ 📊 Статистика   │                        │
│  └─────────────────┘ └─────────────────┘                        │
└─────────────────────────────────────────────────────────────────┘
```

### 8.5 Order Tracking Implementation

```python
# bot/handlers/callbacks.py (order button handler)

async def handle_ordered_callback(
    update: Update, 
    context: ContextTypes.DEFAULT_TYPE
):
    """Handle 'I Ordered' button click."""
    query = update.callback_query
    await query.answer()
    
    # Parse callback data: "ordered_{product_id}"
    product_id = query.data.split("_")[1]
    user_id = await get_or_create_user(query.from_user)
    
    # Save order to Databricks
    client = context.bot_data["databricks"]
    await client.execute_sql(f"""
        INSERT INTO teabot.main.orders 
        (user_id, product_id, quantity, ordered_at)
        VALUES ({user_id}, '{product_id}', 1, current_timestamp())
    """)
    
    # Log interaction
    await client.execute_sql(f"""
        INSERT INTO teabot.main.interactions
        (user_id, product_id, action, created_at)
        VALUES ({user_id}, '{product_id}', 'order', current_timestamp())
    """)
    
    # Ask for rating
    keyboard = [
        [
            InlineKeyboardButton("⭐1", callback_data=f"rate_{product_id}_1"),
            InlineKeyboardButton("⭐2", callback_data=f"rate_{product_id}_2"),
            InlineKeyboardButton("⭐3", callback_data=f"rate_{product_id}_3"),
            InlineKeyboardButton("⭐4", callback_data=f"rate_{product_id}_4"),
            InlineKeyboardButton("⭐5", callback_data=f"rate_{product_id}_5"),
        ],
        [InlineKeyboardButton("Позже", callback_data=f"rate_{product_id}_later")]
    ]
    
    await query.edit_message_reply_markup(reply_markup=None)
    await query.message.reply_text(
        "✅ Добавил в историю заказов!\n\n"
        "Оцените чай, когда попробуете:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
```

### 8.6 How Orders Improve Recommendations

```python
# In RAG service - user context building

async def _get_user_context(self, user_id: int) -> Dict:
    """Get user's order history and preferences for personalization."""
    
    result = await self.client.execute_sql(f"""
        WITH user_stats AS (
            SELECT 
                o.user_id,
                COLLECT_LIST(STRUCT(
                    t.name,
                    t.category,
                    t.subcategory,
                    o.rating,
                    o.ordered_at
                )) as orders,
                AVG(o.rating) as avg_rating,
                COUNT(*) as total_orders
            FROM teabot.main.orders o
            JOIN teabot.main.tea_catalog t ON t.product_id = o.product_id
            WHERE o.user_id = {user_id}
            GROUP BY o.user_id
        ),
        favorite_categories AS (
            SELECT 
                o.user_id,
                t.category,
                COUNT(*) as order_count,
                AVG(o.rating) as category_rating
            FROM teabot.main.orders o
            JOIN teabot.main.tea_catalog t ON t.product_id = o.product_id
            WHERE o.user_id = {user_id}
            GROUP BY o.user_id, t.category
            ORDER BY order_count DESC, category_rating DESC
            LIMIT 3
        )
        SELECT 
            us.orders,
            us.avg_rating,
            us.total_orders,
            COLLECT_LIST(fc.category) as favorite_categories
        FROM user_stats us
        LEFT JOIN favorite_categories fc ON us.user_id = fc.user_id
        GROUP BY us.orders, us.avg_rating, us.total_orders
    """)
    
    return result[0] if result else None
```

### 8.7 LLM Prompt with Order History

```python
# Example prompt sent to Foundation Model

user_prompt = f"""
Запрос пользователя: {query}

Найденные чаи:
1. Жасминовый Чун Хао Ван - зеленый чай с жасмином, 15.90 BYN
2. Моли Хуа Ча - жасминовый чай, 12.50 BYN
3. Би Ло Чунь с жасмином - премиум зеленый, 22.00 BYN

История заказов пользователя:
- Пуэр Шу "Черный дракон" ⭐5 (любит крепкие чаи)
- Да Хун Пао ⭐4 (пробовал улуны)
- Молочный улун ⭐3 (средняя оценка)

Любимые категории: Пуэр, Улун

Дай персонализированную рекомендацию, учитывая что пользователь 
предпочитает крепкие чаи, но сейчас ищет зеленый с жасмином.
"""
```

---

## 9. Environment Variables

### Oracle VM (.env)

```bash
# Telegram Bot
TELEGRAM_TOKEN=your_bot_token_here

# Databricks Connection
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com
DATABRICKS_TOKEN=your_databricks_personal_access_token
DATABRICKS_WAREHOUSE_ID=your_sql_warehouse_id

# Databricks Endpoints
DATABRICKS_EMBED_ENDPOINT=teabot-embed-endpoint
DATABRICKS_VS_ENDPOINT=teabot-vs-endpoint
DATABRICKS_VS_INDEX=teabot.main.tea_embeddings_index
DATABRICKS_LLM_ENDPOINT=databricks-dbrx-instruct

# Bot Configuration
BOT_LANGUAGE=ru
FALLBACK_ENABLED=true
CACHE_UPDATE_INTERVAL_HOURS=24

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json

# Monitoring & Alerts
ADMIN_TELEGRAM_ID=your_telegram_id_for_alerts
```

### Databricks Secrets

```bash
# Store in Databricks Secret Scope
databricks secrets create-scope teabot

# No external secrets needed - all processing is internal
```

---

## 10. Security

### 10.1 Security Priority Overview

| Security Concern | Risk Level | Status |
|-----------------|------------|--------|
| SQL Injection | **Critical** | Must fix |
| Input Validation | **High** | Must implement |
| Rate Limiting | **High** | Must implement |
| Token Security | **High** | Environment vars |
| User Data Protection | **Medium** | Minimal PII |

### 10.2 SQL Injection Prevention

**Problem:** Avoid using f-strings for SQL queries - this is vulnerable!

```python
# ❌ BAD - SQL Injection Vulnerable
query = f"SELECT * FROM users WHERE telegram_id = '{user_input}'"

# Attack example:
# user_input = "'; DROP TABLE users; --"
```

**Solution:** Always use parameterized queries.

```python
# bot/services/databricks_client.py

class DatabricksClient:
    """Secure Databricks client with parameterized queries."""
    
    async def execute_sql_safe(
        self, 
        query: str, 
        params: dict = None
    ) -> List[Dict]:
        """
        Execute SQL query with parameterized values.
        
        Args:
            query: SQL query with :param_name placeholders
            params: Dict of parameter values
            
        Example:
            await client.execute_sql_safe(
                "SELECT * FROM users WHERE telegram_id = :tid",
                {"tid": "123456"}
            )
        """
        safe_query = self._build_safe_query(query, params or {})
        return await self._execute_statement(safe_query)
    
    def _build_safe_query(self, query: str, params: dict) -> str:
        """Build safe query by properly escaping parameters."""
        import re
        
        def escape_value(value):
            if value is None:
                return "NULL"
            elif isinstance(value, bool):
                return "TRUE" if value else "FALSE"
            elif isinstance(value, (int, float)):
                return str(value)
            elif isinstance(value, str):
                escaped = value.replace("'", "''")
                escaped = re.sub(r'[;\-\-]', '', escaped)
                return f"'{escaped}'"
            elif isinstance(value, list):
                escaped_items = [escape_value(v) for v in value]
                return f"ARRAY({', '.join(escaped_items)})"
            else:
                raise ValueError(f"Unsupported type: {type(value)}")
        
        result = query
        for param_name, param_value in params.items():
            placeholder = f":{param_name}"
            safe_value = escape_value(param_value)
            result = result.replace(placeholder, safe_value)
        
        return result
```

### 10.3 Input Validation & Sanitization

```python
# bot/utils/security.py

import re
from typing import Optional

class InputValidator:
    """Validate and sanitize user input."""
    
    MAX_QUERY_LENGTH = 200
    MAX_COMMENT_LENGTH = 500
    
    @staticmethod
    def sanitize_text(text: str, max_length: int = 200) -> str:
        """Sanitize text input by removing dangerous characters."""
        if not text:
            return ""
        
        text = text[:max_length]
        text = text.replace('\x00', '')
        
        # Remove SQL-dangerous patterns
        dangerous_patterns = [r'--', r';', r'\/\*', r'\*\/', r'\\']
        for pattern in dangerous_patterns:
            text = re.sub(pattern, '', text)
        
        return ' '.join(text.split()).strip()
    
    @staticmethod
    def validate_search_query(query: str) -> tuple[bool, str, Optional[str]]:
        """Validate search query. Returns (is_valid, sanitized, error)."""
        if not query or not query.strip():
            return False, "", "Пожалуйста, введите поисковый запрос"
        
        sanitized = InputValidator.sanitize_text(query, 200)
        
        if len(sanitized) < 2:
            return False, "", "Запрос слишком короткий (минимум 2 символа)"
        
        return True, sanitized, None
    
    @staticmethod
    def validate_rating(rating: any) -> tuple[bool, int, Optional[str]]:
        """Validate rating value (1-5)."""
        try:
            rating_int = int(rating)
            if 1 <= rating_int <= 5:
                return True, rating_int, None
            return False, 0, "Оценка должна быть от 1 до 5"
        except (ValueError, TypeError):
            return False, 0, "Неверный формат оценки"
```

### 10.4 Rate Limiting

```python
# bot/utils/rate_limiter.py

import time
from collections import defaultdict
from typing import Optional

class RateLimiter:
    """Simple in-memory rate limiter per user."""
    
    def __init__(self, requests_per_minute: int = 10, requests_per_hour: int = 100):
        self.requests_per_minute = requests_per_minute
        self.requests_per_hour = requests_per_hour
        self.request_history: dict[str, list[float]] = defaultdict(list)
    
    def is_allowed(self, user_id: str) -> tuple[bool, Optional[str]]:
        """Check if user is allowed to make a request."""
        now = time.time()
        history = self.request_history[user_id]
        
        # Clean old entries
        history[:] = [ts for ts in history if now - ts < 3600]
        
        # Check per-minute limit
        recent = [ts for ts in history if now - ts < 60]
        if len(recent) >= self.requests_per_minute:
            wait = 60 - (now - recent[0])
            return False, f"Слишком много запросов. Подождите {int(wait)} сек."
        
        # Check per-hour limit
        if len(history) >= self.requests_per_hour:
            return False, "Достигнут лимит запросов. Попробуйте позже."
        
        history.append(now)
        return True, None

# Global instance
rate_limiter = RateLimiter(requests_per_minute=10, requests_per_hour=100)
```

### 10.5 Token Security Checklist

| Token/Secret | Storage | Rotation |
|--------------|---------|----------|
| TELEGRAM_TOKEN | .env file, never in code | If compromised |
| DATABRICKS_TOKEN | .env file, minimal scope PAT | Every 90 days |

```bash
# .env file permissions (Oracle VM)
chmod 600 .env
chown ubuntu:ubuntu .env
```

---

## 11. Error Handling Strategy

### 11.1 Circuit Breaker Pattern

**Problem with simple retries:**
```
Request → Retry → Retry → Retry → Fallback (slow, wastes resources)
```

**Circuit Breaker approach:**
```
Request → Circuit Check → If OPEN → Immediate Fallback (fast)
                        → If CLOSED → Try Request → Success/Fail
                        → If HALF-OPEN → Test Request → Close/Open
```

**State Diagram:**
```
                    ┌─────────────────────────────────────────┐
                    │                                         │
                    ▼                                         │
┌──────────────────────────────────┐                         │
│           CLOSED                  │                         │
│    (Normal operation)             │                         │
│                                   │                         │
│  • Requests pass through          │                         │
│  • Track failure count            │                         │
│  • Reset count on success         │                         │
└──────────────────────────────────┘                         │
        │                                                     │
        │ Failure threshold exceeded                          │
        │ (e.g., 5 failures in 60s)                          │
        ▼                                                     │
┌──────────────────────────────────┐                         │
│            OPEN                   │                         │
│    (Fast fail, use fallback)      │                         │
│                                   │                         │
│  • Reject requests immediately    │                         │
│  • Return fallback response       │                         │
│  • Start recovery timer           │                         │
└──────────────────────────────────┘                         │
        │                                                     │
        │ Recovery timeout elapsed                            │
        │ (e.g., 30 seconds)                                 │
        ▼                                                     │
┌──────────────────────────────────┐                         │
│          HALF-OPEN                │                         │
│    (Testing recovery)             │─────────────────────────┘
│                                   │  Success → CLOSED
│  • Allow limited test requests    │
│  • Success → Close circuit        │
│  • Failure → Reopen circuit       │──┐
└──────────────────────────────────┘  │
        │                              │
        │ Test request failed          │
        ▼                              │
┌──────────────────────────────────┐  │
│            OPEN                   │◄─┘
│    (Back to fast fail)            │
└──────────────────────────────────┘
```

**Implementation:**

```python
# bot/utils/circuit_breaker.py

import time
import asyncio
import logging
from enum import Enum
from typing import Callable, Any, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

class CircuitState(Enum):
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Fast fail, use fallback
    HALF_OPEN = "half_open"  # Testing recovery


@dataclass
class CircuitBreakerConfig:
    """Configuration for circuit breaker."""
    failure_threshold: int = 5       # Failures before opening
    success_threshold: int = 2       # Successes to close from half-open
    timeout_seconds: float = 30.0    # Time before trying again
    window_seconds: float = 60.0     # Window for counting failures


class CircuitBreaker:
    """
    Circuit breaker for Databricks API calls.
    
    Prevents cascading failures by failing fast when service is down,
    then periodically testing for recovery.
    
    Usage:
        breaker = CircuitBreaker("databricks")
        
        result = await breaker.call(
            func=databricks_client.query_vector_search,
            fallback=lambda: fallback_cache.search(query),
            query_vector=embedding,
            num_results=10
        )
    """
    
    def __init__(
        self,
        name: str,
        config: CircuitBreakerConfig = None
    ):
        self.name = name
        self.config = config or CircuitBreakerConfig()
        
        self._state = CircuitState.CLOSED
        self._failure_count = 0
        self._success_count = 0
        self._last_failure_time: Optional[float] = None
        self._opened_at: Optional[float] = None
        self._failures_in_window: list[float] = []
        self._lock = asyncio.Lock()
    
    @property
    def state(self) -> CircuitState:
        return self._state
    
    @property
    def is_closed(self) -> bool:
        return self._state == CircuitState.CLOSED
    
    @property
    def is_open(self) -> bool:
        return self._state == CircuitState.OPEN
    
    async def call(
        self,
        func: Callable,
        fallback: Callable = None,
        *args,
        **kwargs
    ) -> Any:
        """
        Execute function with circuit breaker protection.
        
        Args:
            func: Async function to call
            fallback: Fallback function if circuit is open or call fails
            *args, **kwargs: Arguments for func
            
        Returns:
            Result from func or fallback
            
        Raises:
            Exception if no fallback and circuit is open/call fails
        """
        async with self._lock:
            await self._check_state_transition()
        
        # If circuit is OPEN, use fallback immediately
        if self._state == CircuitState.OPEN:
            logger.warning(f"Circuit '{self.name}' is OPEN, using fallback")
            if fallback:
                return await self._execute_fallback(fallback)
            raise CircuitOpenError(f"Circuit '{self.name}' is open")
        
        # Try to execute the function
        try:
            result = await func(*args, **kwargs)
            await self._on_success()
            return result
            
        except Exception as e:
            await self._on_failure(e)
            
            # Use fallback if available
            if fallback:
                logger.info(f"Circuit '{self.name}' call failed, using fallback")
                return await self._execute_fallback(fallback)
            raise
    
    async def _execute_fallback(self, fallback: Callable) -> Any:
        """Execute fallback function (sync or async)."""
        if asyncio.iscoroutinefunction(fallback):
            return await fallback()
        return fallback()
    
    async def _check_state_transition(self):
        """Check if state should transition based on timeouts."""
        now = time.time()
        
        if self._state == CircuitState.OPEN:
            # Check if timeout has elapsed → transition to HALF_OPEN
            if self._opened_at and (now - self._opened_at) >= self.config.timeout_seconds:
                logger.info(f"Circuit '{self.name}' transitioning to HALF_OPEN")
                self._state = CircuitState.HALF_OPEN
                self._success_count = 0
        
        elif self._state == CircuitState.CLOSED:
            # Clean old failures outside the window
            self._failures_in_window = [
                t for t in self._failures_in_window 
                if (now - t) < self.config.window_seconds
            ]
    
    async def _on_success(self):
        """Handle successful call."""
        async with self._lock:
            if self._state == CircuitState.HALF_OPEN:
                self._success_count += 1
                logger.debug(f"Circuit '{self.name}' half-open success {self._success_count}/{self.config.success_threshold}")
                
                if self._success_count >= self.config.success_threshold:
                    logger.info(f"Circuit '{self.name}' CLOSED (recovered)")
                    self._state = CircuitState.CLOSED
                    self._failure_count = 0
                    self._failures_in_window = []
                    self._opened_at = None
            
            elif self._state == CircuitState.CLOSED:
                # Reset failure count on success
                self._failure_count = 0
    
    async def _on_failure(self, error: Exception):
        """Handle failed call."""
        async with self._lock:
            now = time.time()
            
            if self._state == CircuitState.HALF_OPEN:
                # Any failure in half-open state → reopen
                logger.warning(f"Circuit '{self.name}' REOPENED (test failed): {error}")
                self._state = CircuitState.OPEN
                self._opened_at = now
            
            elif self._state == CircuitState.CLOSED:
                self._failure_count += 1
                self._failures_in_window.append(now)
                self._last_failure_time = now
                
                # Check if threshold exceeded
                if len(self._failures_in_window) >= self.config.failure_threshold:
                    logger.warning(
                        f"Circuit '{self.name}' OPENED "
                        f"({len(self._failures_in_window)} failures in {self.config.window_seconds}s)"
                    )
                    self._state = CircuitState.OPEN
                    self._opened_at = now
    
    def get_stats(self) -> dict:
        """Get circuit breaker statistics."""
        return {
            "name": self.name,
            "state": self._state.value,
            "failure_count": self._failure_count,
            "failures_in_window": len(self._failures_in_window),
            "last_failure": self._last_failure_time,
            "opened_at": self._opened_at,
        }
    
    async def reset(self):
        """Manually reset circuit to closed state."""
        async with self._lock:
            self._state = CircuitState.CLOSED
            self._failure_count = 0
            self._success_count = 0
            self._failures_in_window = []
            self._opened_at = None
            logger.info(f"Circuit '{self.name}' manually reset to CLOSED")


class CircuitOpenError(Exception):
    """Raised when circuit is open and no fallback provided."""
    pass
```

**Integration with Databricks Client:**

```python
# bot/services/databricks_client.py

from bot.utils.circuit_breaker import CircuitBreaker, CircuitBreakerConfig

class DatabricksClient:
    def __init__(self):
        self.host = os.getenv("DATABRICKS_HOST")
        self.token = os.getenv("DATABRICKS_TOKEN")
        
        # Circuit breakers for different services
        self.circuit_breakers = {
            "embedding": CircuitBreaker(
                "embedding",
                CircuitBreakerConfig(
                    failure_threshold=3,
                    timeout_seconds=30,
                    window_seconds=60
                )
            ),
            "vector_search": CircuitBreaker(
                "vector_search",
                CircuitBreakerConfig(
                    failure_threshold=3,
                    timeout_seconds=30,
                    window_seconds=60
                )
            ),
            "llm": CircuitBreaker(
                "llm",
                CircuitBreakerConfig(
                    failure_threshold=5,      # LLM can be flaky
                    timeout_seconds=60,       # Longer recovery
                    window_seconds=120
                )
            ),
            "sql": CircuitBreaker(
                "sql",
                CircuitBreakerConfig(
                    failure_threshold=3,
                    timeout_seconds=30,
                    window_seconds=60
                )
            ),
        }
    
    async def call_model_serving_with_breaker(
        self,
        endpoint_name: str,
        inputs: dict,
        fallback: Callable = None
    ) -> dict:
        """Call model serving with circuit breaker protection."""
        breaker = self.circuit_breakers["embedding"]
        
        return await breaker.call(
            func=self._call_model_serving_internal,
            fallback=fallback,
            endpoint_name=endpoint_name,
            inputs=inputs
        )
    
    async def query_vector_search_with_breaker(
        self,
        index_name: str,
        query_vector: list,
        num_results: int = 10,
        fallback: Callable = None
    ) -> dict:
        """Query vector search with circuit breaker protection."""
        breaker = self.circuit_breakers["vector_search"]
        
        return await breaker.call(
            func=self._query_vector_search_internal,
            fallback=fallback,
            index_name=index_name,
            query_vector=query_vector,
            num_results=num_results
        )
    
    def get_circuit_status(self) -> dict:
        """Get status of all circuit breakers."""
        return {
            name: breaker.get_stats() 
            for name, breaker in self.circuit_breakers.items()
        }
```

**Updated RAG Service with Circuit Breaker:**

```python
# bot/services/rag_service.py

class RAGService:
    async def get_recommendations(self, query: str, user_id: int = None) -> dict:
        """Get recommendations with circuit breaker protection."""
        
        # Step 1: Embed query (with circuit breaker + fallback)
        try:
            embedding = await self.client.call_model_serving_with_breaker(
                endpoint_name=self.embed_endpoint,
                inputs={"instances": [{"text": query}]},
                fallback=None  # No fallback for embedding - need it for search
            )
            query_vector = embedding["predictions"][0]
        except CircuitOpenError:
            # Circuit open - go straight to fallback cache
            logger.warning("Embedding circuit open, using fallback cache")
            return await self._fallback_search(query)
        
        # Step 2: Vector search (with circuit breaker + fallback)
        search_results = await self.client.query_vector_search_with_breaker(
            index_name=self.vs_index,
            query_vector=query_vector,
            num_results=20,
            fallback=lambda: self._fallback_search(query)
        )
        
        # Step 3: Get tea details
        teas = await self._get_tea_details(search_results)
        
        # Step 4: LLM generation (with circuit breaker + template fallback)
        llm_breaker = self.client.circuit_breakers["llm"]
        
        llm_response = await llm_breaker.call(
            func=self._generate_llm_response,
            fallback=lambda: self._generate_template_response(teas),
            query=query,
            teas=teas
        )
        
        return {
            "llm_response": llm_response,
            "teas": teas[:5],
            "circuit_status": self.client.get_circuit_status()
        }
    
    async def _fallback_search(self, query: str) -> dict:
        """Fallback to local SQLite cache."""
        cache = self.fallback_cache
        results = await cache.search(query, limit=5)
        
        return {
            "llm_response": "🔄 *Режим офлайн*\n\n" + self._generate_template_response(results),
            "teas": results,
            "degraded": True,
            "mode": "fallback_cache"
        }
```

**Benefits of Circuit Breaker:**

| Scenario | Without Circuit Breaker | With Circuit Breaker |
|----------|------------------------|---------------------|
| Databricks down | 3 retries × 10s = 30s delay | Immediate fallback (~10ms) |
| Intermittent failures | Constant retries | Opens after threshold, auto-recovers |
| Cascading failures | All requests affected | Fast fail protects system |
| Recovery detection | Manual intervention | Automatic via HALF_OPEN state |

**Monitoring Circuit State:**

```python
# Add to health check
async def check_health(self, databricks_client) -> dict:
    circuit_status = databricks_client.get_circuit_status()
    
    # Alert if any circuit is open
    open_circuits = [
        name for name, stats in circuit_status.items()
        if stats["state"] == "open"
    ]
    
    if open_circuits:
        await send_admin_alert(
            f"⚠️ Circuits OPEN: {', '.join(open_circuits)}",
            level="warning"
        )
    
    return {
        "circuits": circuit_status,
        "healthy": len(open_circuits) == 0
    }
```

### 11.2 Error Types Hierarchy

```python
# bot/exceptions.py

class TeaBotError(Exception):
    """Base exception for TeaBot."""
    def __init__(self, message: str, user_message: str = None):
        super().__init__(message)
        self.user_message = user_message or "Произошла ошибка. Попробуйте позже."

class DatabricksError(TeaBotError):
    """Databricks API errors."""
    pass

class DatabricksTimeoutError(DatabricksError):
    """Databricks timeout - triggers fallback."""
    def __init__(self, message: str = "Databricks timeout"):
        super().__init__(message, "Сервис временно недоступен. Использую кэш.")

class ValidationError(TeaBotError):
    """Input validation errors."""
    pass

class LLMError(TeaBotError):
    """LLM generation errors."""
    def __init__(self, message: str = "LLM error"):
        super().__init__(message, "Не удалось сгенерировать рекомендацию.")
```

### 11.2 Centralized Error Handler

```python
# bot/middleware/error_handler.py

import logging
from telegram import Update
from telegram.ext import ContextTypes
from bot.exceptions import TeaBotError
from bot.services.alert_service import send_admin_alert

logger = logging.getLogger(__name__)

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Global error handler - logs, alerts admin, sends user message."""
    error = context.error
    user_id = update.effective_user.id if update.effective_user else "unknown"
    
    logger.error(f"Error for user {user_id}: {type(error).__name__} - {error}")
    
    # Determine user message
    if isinstance(error, TeaBotError):
        user_message = error.user_message
    elif isinstance(error, TimeoutError):
        user_message = "Сервис не отвечает. Попробуйте позже."
        context.bot_data["fallback_mode"] = True
    else:
        user_message = "Произошла ошибка. Мы уже работаем над исправлением."
        await send_admin_alert(f"🚨 Unexpected error: {type(error).__name__}\nUser: {user_id}")
    
    if update.effective_message:
        await update.effective_message.reply_text(f"❌ {user_message}")

# Register: application.add_error_handler(error_handler)
```

### 11.3 Graceful Degradation Levels

| Level | Condition | Behavior |
|-------|-----------|----------|
| 1. Full RAG | Databricks healthy | Vector Search + LLM |
| 2. Vector only | LLM timeout | Search results, template response |
| 3. Fallback cache | Databricks down | SQLite local search |
| 4. Error message | All failed | Friendly error to user |

---

## 12. Logging Architecture

### 12.1 Structured JSON Logging

```python
# bot/utils/logging_config.py

import logging
import json
import sys
from datetime import datetime

class JSONFormatter(logging.Formatter):
    """JSON formatter for structured logging."""
    
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Add extra fields if present
        for field in ["user_id", "request_id", "action", "response_time_ms"]:
            if hasattr(record, field):
                log_data[field] = getattr(record, field)
        
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        return json.dumps(log_data, ensure_ascii=False)

def setup_logging(log_level: str = "INFO", json_format: bool = True):
    """Configure logging."""
    root = logging.getLogger()
    root.setLevel(getattr(logging, log_level.upper()))
    root.handlers = []
    
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter() if json_format else 
                         logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
    root.addHandler(handler)
```

### 12.2 Request Logging Decorator

```python
# bot/middleware/request_logger.py

import time
import uuid
import logging
from functools import wraps

logger = logging.getLogger(__name__)

def log_request(func):
    """Decorator to log command requests with timing."""
    @wraps(func)
    async def wrapper(update, context, *args, **kwargs):
        request_id = str(uuid.uuid4())[:8]
        user_id = str(update.effective_user.id) if update.effective_user else "unknown"
        start = time.time()
        
        logger.info(f"Request started: {func.__name__}", 
                    extra={"request_id": request_id, "user_id": user_id, "action": func.__name__})
        
        try:
            result = await func(update, context, *args, **kwargs)
            elapsed = int((time.time() - start) * 1000)
            logger.info(f"Request completed: {func.__name__}",
                       extra={"request_id": request_id, "response_time_ms": elapsed})
            return result
        except Exception as e:
            logger.error(f"Request failed: {func.__name__}",
                        extra={"request_id": request_id, "error_type": type(e).__name__})
            raise
    return wrapper
```

---

## 13. Testing Strategy

### 13.1 Test Structure (Essential Tests Only)

```
tests/
├── conftest.py              # Shared fixtures
├── unit/
│   ├── test_input_validator.py
│   ├── test_flavor_extractor.py
│   └── test_rate_limiter.py
└── integration/
    └── test_rag_pipeline.py
```

### 13.2 Core Unit Tests

```python
# tests/unit/test_input_validator.py

import pytest
from bot.utils.security import InputValidator

class TestInputValidator:
    def test_sanitize_removes_sql_injection(self):
        dangerous = "'; DROP TABLE users; --"
        sanitized = InputValidator.sanitize_text(dangerous)
        assert ";" not in sanitized
        assert "--" not in sanitized
    
    def test_sanitize_preserves_russian(self):
        text = "Зелёный чай с жасмином"
        assert InputValidator.sanitize_text(text) == text
    
    def test_validate_query_empty_fails(self):
        is_valid, _, _ = InputValidator.validate_search_query("")
        assert not is_valid
    
    def test_validate_rating_valid_range(self):
        for rating in range(1, 6):
            is_valid, value, _ = InputValidator.validate_rating(rating)
            assert is_valid and value == rating
```

### 13.3 Integration Test for RAG Pipeline

```python
# tests/integration/test_rag_pipeline.py

import pytest
from unittest.mock import AsyncMock

@pytest.mark.asyncio
async def test_full_pipeline_success():
    """Test RAG pipeline with mocked Databricks."""
    client = AsyncMock()
    client.call_model_serving.return_value = {"predictions": [[0.1] * 384]}
    client.query_vector_search.return_value = {"results": [{"product_id": "123"}]}
    client.execute_sql_safe.return_value = [{"name": "Test Tea", "price": 10}]
    client.call_foundation_model.return_value = "Рекомендую Test Tea"
    
    from bot.services.rag_service import RAGService
    service = RAGService(client)
    result = await service.get_recommendations("зеленый чай")
    
    assert "llm_response" in result
    assert len(result["teas"]) > 0
```

### 13.4 Running Tests

```bash
pip install pytest pytest-asyncio
pytest tests/ -v
pytest tests/ --cov=bot --cov-report=html
```

---

## 14. Monitoring & Alerting

### 14.1 Telegram Alerts to Admin

```python
# bot/services/alert_service.py

import os
import httpx
import logging

logger = logging.getLogger(__name__)

class AlertService:
    """Send alerts to admin via Telegram."""
    
    def __init__(self):
        self.admin_id = os.getenv("ADMIN_TELEGRAM_ID")
        self.bot_token = os.getenv("TELEGRAM_TOKEN")
    
    async def send_alert(self, message: str, level: str = "warning"):
        if not self.admin_id:
            return
        
        emoji = {"info": "ℹ️", "warning": "⚠️", "error": "🚨"}.get(level, "📢")
        
        try:
            async with httpx.AsyncClient() as client:
                await client.post(
                    f"https://api.telegram.org/bot{self.bot_token}/sendMessage",
                    json={"chat_id": self.admin_id, "text": f"{emoji} TeaBot: {message}"}
                )
        except Exception as e:
            logger.error(f"Failed to send alert: {e}")

alert_service = AlertService()

async def send_admin_alert(message: str, level: str = "error"):
    await alert_service.send_alert(message, level)
```

### 14.2 Health Check

```python
# bot/services/health_check.py

class HealthChecker:
    async def check(self, databricks_client, cache) -> dict:
        try:
            db_ok = await databricks_client.health_check()
        except:
            db_ok = False
        
        return {
            "healthy": db_ok,
            "databricks": "ok" if db_ok else "down",
            "cache": "ok" if cache else "missing"
        }
```

### 14.3 Alert Conditions

| Condition | Alert Level | Message |
|-----------|-------------|---------|
| Databricks down 2+ checks | Error | "Databricks unavailable" |
| Fallback mode activated | Warning | "Running in fallback mode" |
| Unexpected exception | Error | Error details |
| System recovered | Info | "System recovered" |

---

## 15. User Data & Privacy

### 15.1 Data Deletion Command

```python
# bot/handlers/privacy.py

async def delete_my_data_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /delete_my_data - delete all user data."""
    keyboard = [[
        InlineKeyboardButton("✅ Да, удалить", callback_data="confirm_delete"),
        InlineKeyboardButton("❌ Отмена", callback_data="cancel_delete")
    ]]
    
    await update.message.reply_text(
        "⚠️ Это удалит все ваши данные:\n"
        "• Профиль и настройки\n"
        "• Историю заказов\n"
        "• Отзывы и оценки\n\n"
        "Продолжить?",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def handle_delete_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query.data == "confirm_delete":
        telegram_id = str(query.from_user.id)
        client = context.bot_data["databricks"]
        
        # Delete from all tables
        for table in ["interactions", "orders", "feedback"]:
            await client.execute_sql_safe(
                f"DELETE FROM teabot.main.{table} WHERE user_id IN "
                "(SELECT user_id FROM teabot.main.users WHERE telegram_id = :tid)",
                {"tid": telegram_id}
            )
        await client.execute_sql_safe(
            "DELETE FROM teabot.main.users WHERE telegram_id = :tid",
            {"tid": telegram_id}
        )
        
        await query.edit_message_text("✅ Все данные удалены.")
    else:
        await query.edit_message_text("Отменено.")
```

### 15.2 Data Retention

| Data | Retention | Auto-cleanup |
|------|-----------|--------------|
| User profile | Until deletion | No |
| Orders | Until deletion | No |
| Interactions | 90 days | Scheduled job |
| Search logs | 30 days | Scheduled job |

---

## 16. Backup & Deployment

### 16.1 Backup Strategy

| Component | Method | Notes |
|-----------|--------|-------|
| Delta Tables | Delta Time Travel | Built-in 30 days |
| SQLite Cache | Regenerated | Not critical |
| Config | Git | Manual backup |

### 16.2 Simple Deployment Script

```bash
#!/bin/bash
# scripts/deploy.sh

case "$1" in
    deploy)
        ssh oracle-vm "cp -r ~/teabot ~/teabot_backup"
        rsync -avz --exclude='.env' ./bot/ oracle-vm:~/teabot/bot/
        ssh oracle-vm "sudo systemctl restart teabot"
        ;;
    rollback)
        ssh oracle-vm "rm -rf ~/teabot && mv ~/teabot_backup ~/teabot"
        ssh oracle-vm "sudo systemctl restart teabot"
        ;;
    logs)
        ssh oracle-vm "sudo journalctl -u teabot -f"
        ;;
esac
```

---

## 17. Dependencies

### Oracle VM (requirements.txt)

```
# Minimal dependencies - NO ML libraries
python-telegram-bot==20.7
httpx==0.25.2
aiosqlite==0.19.0
python-dotenv==1.0.0
tenacity==8.2.3

# Testing (dev only)
pytest==7.4.0
pytest-asyncio==0.21.0
pytest-cov==4.1.0
```

### Databricks Notebooks (requirements-databricks.txt)

```
# For notebooks only
requests==2.31.0
beautifulsoup4==4.12.0
sentence-transformers==2.2.2
tenacity==8.2.3
```

---

## 18. Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Bot response time | < 3 seconds | 95th percentile |
| Search relevance (MRR@5) | > 0.5 | Weekly evaluation |
| Daily active users | 10+ | Telegram analytics |
| Recommendation click rate | > 30% | Interaction logs |
| Fallback usage | < 5% | Cache hit logs |
| Uptime | > 99% | Health checks |

---

## 19. Risk Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| Databricks quota exceeded | High | Fallback cache, rate limiting |
| teashop.by blocks scraping | High | Respectful scraping, cache data |
| Oracle VM downtime | Medium | Systemd auto-restart, monitoring |
| LLM response quality | Medium | Prompt engineering, feedback loop |
| Vector Search limits | Low | One index is sufficient |
| SQL injection | Critical | Parameterized queries |
| Rate limit abuse | Medium | Per-user rate limiting |

---

## 20. Next Steps

1. **Immediate:** Create Databricks and Oracle Cloud accounts
2. **This week:** Test teashop.by accessibility from Databricks
3. **Next:** Setup infrastructure (tables, endpoints, VM)
4. **Then:** Implement and test RAG pipeline
5. **Finally:** Deploy bot and monitor

---

*Document Version: 2.0*
*Created: January 18, 2026*
*Last Updated: January 18, 2026*
*Architecture: Databricks Free Edition + Oracle Cloud Free Tier*
