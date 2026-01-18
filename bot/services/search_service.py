"""
Search service for TeaBot.
Provides tea search functionality using existing PostgreSQL data
or Databricks Vector Search.
"""

import logging
from typing import Dict, List, Optional

from bot.config import Config
from bot.exceptions import SearchError
from .databricks_client import DatabricksClient

logger = logging.getLogger(__name__)


class SearchService:
    """
    Tea search service.
    
    In the walking skeleton, uses PostgreSQL for search.
    In production, will use Databricks Vector Search + LLM.
    """
    
    def __init__(self, config: Config, databricks_client: Optional[DatabricksClient] = None):
        self.config = config
        self.databricks = databricks_client
        self._db_session = None
    
    def _get_db_session(self):
        """Get or create database session for PostgreSQL fallback."""
        if self._db_session is None:
            try:
                from core.models_teashop import SessionLocal
                self._db_session = SessionLocal()
            except Exception as e:
                logger.warning(f"Could not create DB session: {e}")
        return self._db_session
    
    async def search(
        self,
        query: str,
        limit: int = 5,
        user_id: Optional[int] = None
    ) -> Dict:
        """
        Search for teas matching the query.
        
        Args:
            query: Search query text
            limit: Maximum number of results
            user_id: Optional user ID for personalization
            
        Returns:
            Dict with search results:
            {
                "teas": [...],
                "llm_response": "...",
                "source": "postgres" | "databricks"
            }
        """
        logger.info(f"Searching for: {query}")
        
        # For walking skeleton, use PostgreSQL search
        # In production, this will use Databricks Vector Search
        
        if self.config.mock_mode or not self.config.is_databricks_configured:
            return await self._search_postgres(query, limit)
        else:
            return await self._search_databricks(query, limit, user_id)
    
    async def _search_postgres(self, query: str, limit: int) -> Dict:
        """
        Simple text search in PostgreSQL.
        Used as fallback/mock mode.
        """
        session = self._get_db_session()
        
        if session is None:
            raise SearchError(
                "Database not available",
                user_message="Поиск временно недоступен."
            )
        
        try:
            from core.models_teashop import Tea
            
            # Simple ILIKE search on name and description
            search_pattern = f"%{query}%"
            
            results = (
                session.query(Tea)
                .filter(
                    (Tea.name.ilike(search_pattern)) |
                    (Tea.description.ilike(search_pattern)) |
                    (Tea.category.ilike(search_pattern)) |
                    (Tea.subcategory.ilike(search_pattern))
                )
                .filter(Tea.category == "Чай")  # Only tea category
                .limit(limit)
                .all()
            )
            
            teas = [
                {
                    "product_id": tea.product_id,
                    "name": tea.name,
                    "category": tea.category,
                    "subcategory": tea.subcategory,
                    "description": (tea.description or "")[:300],
                    "price": tea.price,
                    "image_url": tea.image_url,
                    "link": tea.link,
                }
                for tea in results
            ]
            
            # Generate simple response (no LLM in mock mode)
            if teas:
                response = self._generate_simple_response(query, teas)
            else:
                response = f"По запросу «{query}» ничего не найдено. Попробуйте другой запрос."
            
            return {
                "teas": teas,
                "llm_response": response,
                "source": "postgres",
                "query": query
            }
            
        except Exception as e:
            logger.error(f"PostgreSQL search error: {e}")
            raise SearchError(
                str(e),
                user_message="Ошибка при поиске. Попробуйте позже."
            )
    
    async def _search_databricks(
        self,
        query: str,
        limit: int,
        user_id: Optional[int]
    ) -> Dict:
        """
        Vector search using Databricks.
        Full RAG pipeline with embeddings and LLM.
        """
        # Step 1: Generate query embedding
        embeddings = await self.databricks.embed_texts(
            texts=[query],
            endpoint_name=self.config.databricks_embed_endpoint
        )
        query_vector = embeddings[0]
        
        # Step 2: Vector search
        search_response = await self.databricks.query_vector_search(
            index_name=self.config.databricks_vs_index,
            query_vector=query_vector,
            num_results=limit * 2  # Get more for filtering
        )
        
        # Step 3: Get tea details
        product_ids = [r["product_id"] for r in search_response.get("results", [])]
        
        if not product_ids:
            return {
                "teas": [],
                "llm_response": f"По запросу «{query}» ничего не найдено.",
                "source": "databricks",
                "query": query
            }
        
        # Fetch tea details from database (or Databricks SQL)
        teas = await self._fetch_tea_details(product_ids, limit)
        
        # Step 4: Generate LLM response
        llm_response = await self._generate_llm_response(query, teas, user_id)
        
        return {
            "teas": teas,
            "llm_response": llm_response,
            "source": "databricks",
            "query": query
        }
    
    async def _fetch_tea_details(
        self,
        product_ids: List[str],
        limit: int
    ) -> List[Dict]:
        """Fetch tea details by product IDs."""
        # Prefer Databricks SQL when configured
        if not self.config.mock_mode and self.config.is_databricks_configured:
            try:
                ids_str = ", ".join([f"'{pid}'" for pid in product_ids])
                rows = await self.databricks.execute_sql(
                    f"""
                    SELECT
                        product_id,
                        name,
                        category,
                        subcategory,
                        description,
                        price,
                        image_url,
                        link
                    FROM teabot.main.tea_catalog
                    WHERE product_id IN ({ids_str})
                    AND is_active = true
                    LIMIT {limit}
                    """
                )
                return [
                    {
                        "product_id": row.get("product_id"),
                        "name": row.get("name"),
                        "category": row.get("category"),
                        "subcategory": row.get("subcategory"),
                        "description": (row.get("description") or "")[:300],
                        "price": row.get("price"),
                        "image_url": row.get("image_url"),
                        "link": row.get("link"),
                    }
                    for row in rows
                ]
            except Exception as e:
                logger.error(f"Error fetching tea details from Databricks: {e}")

        session = self._get_db_session()
        if session is None:
            return []

        try:
            from core.models_teashop import Tea

            results = (
                session.query(Tea)
                .filter(Tea.product_id.in_(product_ids))
                .limit(limit)
                .all()
            )

            return [
                {
                    "product_id": tea.product_id,
                    "name": tea.name,
                    "category": tea.category,
                    "subcategory": tea.subcategory,
                    "description": (tea.description or "")[:300],
                    "price": tea.price,
                    "image_url": tea.image_url,
                    "link": tea.link,
                }
                for tea in results
            ]
        except Exception as e:
            logger.error(f"Error fetching tea details: {e}")
            return []
    
    async def _generate_llm_response(
        self,
        query: str,
        teas: List[Dict],
        user_id: Optional[int]
    ) -> str:
        """Generate LLM response for search results."""
        if not teas:
            return f"По запросу «{query}» ничего не найдено."
        
        # Build context
        tea_context = "\n".join([
            f"{i}. {tea['name']} ({tea['subcategory']}) - {tea['price']} BYN"
            for i, tea in enumerate(teas, 1)
        ])
        
        messages = [
            {
                "role": "system",
                "content": (
                    "Ты эксперт по чаю. Помоги пользователю выбрать чай. "
                    "Отвечай кратко (2-3 предложения), дружелюбно и информативно."
                )
            },
            {
                "role": "user",
                "content": f"Запрос: {query}\n\nНайденные чаи:\n{tea_context}\n\nДай краткую рекомендацию."
            }
        ]
        
        try:
            response = await self.databricks.call_foundation_model(
                endpoint_name=self.config.databricks_llm_endpoint,
                messages=messages,
                max_tokens=300
            )
            return response
        except Exception as e:
            logger.warning(f"LLM generation failed: {e}, using template")
            return self._generate_simple_response(query, teas)
    
    def _generate_simple_response(self, query: str, teas: List[Dict]) -> str:
        """Generate simple template response without LLM."""
        if not teas:
            return f"По запросу «{query}» ничего не найдено."
        
        response = f"🍵 Найдено по запросу «{query}»:\n\n"
        
        for i, tea in enumerate(teas[:3], 1):
            response += f"{i}. *{tea['name']}*\n"
            response += f"   {tea.get('subcategory', '')}"
            if tea.get('price'):
                response += f" — {tea['price']} BYN"
            response += "\n"
        
        if len(teas) > 3:
            response += f"\n_...и ещё {len(teas) - 3} результатов_"
        
        return response
    
    def close(self):
        """Close database session."""
        if self._db_session:
            self._db_session.close()
            self._db_session = None
