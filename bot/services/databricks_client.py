"""
Databricks API client for TeaBot.
Supports both real Databricks and mock mode for testing.
"""

import logging
import re
from typing import Any, Dict, List, Optional

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from bot.config import Config
from bot.exceptions import DatabricksError, DatabricksTimeoutError

logger = logging.getLogger(__name__)


class DatabricksClient:
    """
    Client for Databricks REST APIs.
    
    Supports:
    - Model Serving endpoints (embeddings)
    - Vector Search
    - Foundation Model APIs (LLM)
    - SQL Statement execution
    
    In mock mode, returns simulated responses for testing.
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.mock_mode = config.mock_mode
        
        if not self.mock_mode:
            self.host = config.databricks_host.rstrip("/")
            self.token = config.databricks_token
            self.timeout = httpx.Timeout(30.0, connect=10.0)
        
        logger.info(f"DatabricksClient initialized (mock_mode={self.mock_mode})")
    
    @property
    def headers(self) -> Dict[str, str]:
        """HTTP headers for Databricks API calls."""
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    async def health_check(self) -> bool:
        """
        Check if Databricks is accessible.
        
        Returns:
            True if healthy, False otherwise
        """
        if self.mock_mode:
            return True
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.host}/api/2.0/workspace/get-status",
                    headers=self.headers,
                    params={"path": "/"}
                )
                return response.status_code == 200
        except Exception as e:
            logger.warning(f"Databricks health check failed: {e}")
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
        if self.mock_mode:
            return self._mock_model_serving(endpoint_name, inputs)
        
        url = f"{self.host}/serving-endpoints/{endpoint_name}/invocations"
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json=inputs
                )
                response.raise_for_status()
                return response.json()
        except httpx.TimeoutException:
            raise DatabricksTimeoutError(f"Timeout calling {endpoint_name}")
        except httpx.HTTPStatusError as e:
            raise DatabricksError(f"HTTP error {e.response.status_code}: {e.response.text}")

    async def embed_texts(
        self,
        texts: List[str],
        endpoint_name: Optional[str] = None
    ) -> List[List[float]]:
        """
        Generate embeddings using Foundation Model API.

        Args:
            texts: List of input texts
            endpoint_name: Optional endpoint name (defaults to config)

        Returns:
            List of embeddings
        """
        if self.mock_mode:
            return [[0.1] * 1024 for _ in texts]

        endpoint = endpoint_name or self.config.databricks_embed_endpoint
        url = f"{self.host}/api/2.0/serving-endpoints/{endpoint}/invocations"

        payload = {"input": texts}

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json=payload
                )
                response.raise_for_status()
                data = response.json()

                # Foundation Model API returns {"data": [{"embedding": [...]}, ...]}
                if "data" in data:
                    return [item["embedding"] for item in data["data"]]

                # Fallback for custom model serving response
                if "predictions" in data:
                    return data["predictions"]

                raise DatabricksError(f"Unexpected embedding response: {data}")
        except httpx.TimeoutException:
            raise DatabricksTimeoutError("Timeout generating embeddings")
        except httpx.HTTPStatusError as e:
            raise DatabricksError(f"HTTP error {e.response.status_code}: {e.response.text}")
    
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
            index_name: Full name of the index
            query_vector: Query embedding vector
            num_results: Number of results to return
            filters: Optional filters
            
        Returns:
            Search results with scores and metadata
        """
        if self.mock_mode:
            return self._mock_vector_search(query_vector, num_results)
        
        url = f"{self.host}/api/2.0/vector-search/indexes/{index_name}/query"
        
        payload = {
            "query_vector": query_vector,
            "num_results": num_results,
            "columns": ["chunk_id", "product_id"]
        }
        
        if filters:
            payload["filters"] = filters
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json=payload
                )
                response.raise_for_status()
                data = response.json()

                # Normalize REST API response to {"results": [...]}
                if "results" in data:
                    return data

                result = data.get("result", {})
                rows = result.get("data_array", [])

                # Determine column names
                columns = []
                manifest = data.get("manifest", {})
                schema = manifest.get("schema", {})
                if "columns" in schema:
                    columns = [c.get("name") for c in schema.get("columns", [])]
                elif "data_columns" in result:
                    columns = result.get("data_columns", [])
                if not columns:
                    columns = payload["columns"]

                normalized = []
                for row in rows:
                    row_dict = dict(zip(columns, row))
                    normalized.append(row_dict)

                return {"results": normalized}
        except httpx.TimeoutException:
            raise DatabricksTimeoutError("Timeout querying vector search")
        except httpx.HTTPStatusError as e:
            raise DatabricksError(f"HTTP error {e.response.status_code}: {e.response.text}")
    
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
            endpoint_name: Foundation model endpoint
            messages: Chat messages [{role, content}, ...]
            max_tokens: Maximum response tokens
            temperature: Sampling temperature
            
        Returns:
            Generated text response
        """
        if self.mock_mode:
            return self._mock_foundation_model(messages)
        
        url = f"{self.host}/serving-endpoints/{endpoint_name}/invocations"
        
        payload = {
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
                return result["choices"][0]["message"]["content"]
        except httpx.TimeoutException:
            raise DatabricksTimeoutError("Timeout calling foundation model")
        except httpx.HTTPStatusError as e:
            raise DatabricksError(f"HTTP error {e.response.status_code}: {e.response.text}")
    
    async def execute_sql(
        self,
        query: str,
        params: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Execute SQL query via SQL Statement API.
        
        Args:
            query: SQL query with :param placeholders
            params: Parameter values
            
        Returns:
            Query results as list of dicts
        """
        if self.mock_mode:
            return self._mock_sql_query(query, params)
        
        # Build safe query
        safe_query = self._build_safe_query(query, params or {})
        
        warehouse_id = self.config.databricks_warehouse_id
        url = f"{self.host}/api/2.0/sql/statements"
        
        payload = {
            "warehouse_id": warehouse_id,
            "statement": safe_query,
            "wait_timeout": "30s"
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
                
                if result["status"]["state"] == "SUCCEEDED":
                    columns = [col["name"] for col in result["manifest"]["schema"]["columns"]]
                    rows = result["result"]["data_array"]
                    return [dict(zip(columns, row)) for row in rows]
                else:
                    raise DatabricksError(f"Query failed: {result['status']}")
        except httpx.TimeoutException:
            raise DatabricksTimeoutError("Timeout executing SQL")
        except httpx.HTTPStatusError as e:
            raise DatabricksError(f"HTTP error {e.response.status_code}: {e.response.text}")
    
    def _build_safe_query(self, query: str, params: Dict) -> str:
        """
        Build safe query by properly escaping parameters.
        Prevents SQL injection.
        """
        def escape_value(value):
            if value is None:
                return "NULL"
            elif isinstance(value, bool):
                return "TRUE" if value else "FALSE"
            elif isinstance(value, (int, float)):
                return str(value)
            elif isinstance(value, str):
                # Escape single quotes by doubling them
                escaped = value.replace("'", "''")
                # Remove dangerous patterns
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
    
    # =========================================================================
    # Mock methods for testing without Databricks
    # =========================================================================
    
    def _mock_model_serving(self, endpoint_name: str, inputs: Dict) -> Dict:
        """Return mock embedding response."""
        logger.debug(f"Mock model serving call: {endpoint_name}")
        
        # Return mock 1024-dimensional embedding (databricks-bge-large-en size)
        num_inputs = len(inputs.get("instances", [{"text": ""}]))
        mock_embeddings = [[0.1] * 1024 for _ in range(num_inputs)]
        
        return {"predictions": mock_embeddings}
    
    def _mock_vector_search(self, query_vector: List[float], num_results: int) -> Dict:
        """Return mock vector search results."""
        logger.debug(f"Mock vector search: {num_results} results")
        
        # Return mock product IDs (these should exist in the database)
        return {
            "results": [
                {"product_id": "1", "score": 0.95},
                {"product_id": "2", "score": 0.87},
                {"product_id": "3", "score": 0.82},
            ][:num_results]
        }
    
    def _mock_foundation_model(self, messages: List[Dict]) -> str:
        """Return mock LLM response."""
        logger.debug("Mock foundation model call")
        
        # Extract the user's query from messages
        user_query = ""
        for msg in messages:
            if msg.get("role") == "user":
                user_query = msg.get("content", "")[:100]
                break
        
        return (
            f"🍵 *Рекомендация (тестовый режим)*\n\n"
            f"На основе вашего запроса я подобрал несколько вариантов чая. "
            f"Обратите внимание на описания и выберите тот, который больше подходит вашим предпочтениям.\n\n"
            f"_Примечание: это тестовый ответ. Для полноценных рекомендаций настройте Databricks._"
        )
    
    def _mock_sql_query(self, query: str, params: Optional[Dict]) -> List[Dict]:
        """Return mock SQL results."""
        logger.debug(f"Mock SQL query: {query[:50]}...")
        
        # Return empty results in mock mode
        # Real data will come from PostgreSQL fallback
        return []
