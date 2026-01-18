"""
RAG (Retrieval-Augmented Generation) Service for TeaBot.
Provides personalized tea recommendations using vector search and LLM.
"""

import logging
from typing import Dict, List, Optional

from bot.config import Config
from bot.exceptions import SearchError, LLMError
from bot.utils.circuit_breaker import (
    CircuitBreaker,
    create_embedding_breaker,
    create_vector_search_breaker,
    create_llm_breaker,
)
from .databricks_client import DatabricksClient

logger = logging.getLogger(__name__)


class RAGService:
    """
    RAG service for personalized tea recommendations.
    
    Pipeline:
    1. Get user context (past orders, preferences)
    2. Generate query embedding
    3. Vector search for similar teas
    4. Re-rank results based on user preferences
    5. Generate LLM response with personalized explanation
    """
    
    def __init__(self, config: Config, databricks_client: Optional[DatabricksClient] = None):
        self.config = config
        
        # Initialize Databricks client
        if databricks_client:
            self.databricks = databricks_client
        else:
            self.databricks = DatabricksClient(config)
        
        # Initialize circuit breakers
        self._embedding_breaker = create_embedding_breaker()
        self._vector_search_breaker = create_vector_search_breaker()
        self._llm_breaker = create_llm_breaker()
        
        # Database session for local queries
        self._db_session = None
    
    def _get_db_session(self):
        """Get or create database session."""
        if self._db_session is None:
            try:
                from core.models_teashop import SessionLocal
                self._db_session = SessionLocal()
            except Exception as e:
                logger.warning(f"Could not create DB session: {e}")
        return self._db_session
    
    async def get_recommendations(
        self,
        query: str,
        user_id: Optional[int] = None,
        limit: int = 3
    ) -> Dict:
        """
        Get personalized tea recommendations.
        
        Args:
            query: User's request/preferences
            user_id: Telegram user ID for personalization
            limit: Maximum number of recommendations
            
        Returns:
            Dict with recommendations:
            {
                "teas": [...],
                "llm_response": "...",
                "source": "rag" | "fallback",
                "user_context": {...}
            }
        """
        logger.info(f"Getting recommendations: query='{query}', user_id={user_id}")
        
        # Step 1: Get user context
        user_context = await self._get_user_context(user_id) if user_id else {}
        
        # Step 2-4: RAG pipeline with circuit breakers
        if self.config.mock_mode or not self.config.is_databricks_configured:
            # Fallback to simple search
            return await self._fallback_recommendations(query, user_context, limit)
        
        try:
            # Step 2: Generate query embedding
            query_vector = await self._embed_query_with_breaker(query)
            
            if query_vector is None:
                logger.warning("Embedding failed, using fallback")
                return await self._fallback_recommendations(query, user_context, limit)
            
            # Step 3: Vector search
            search_results = await self._vector_search_with_breaker(query_vector, limit * 2)
            
            if not search_results:
                logger.warning("Vector search failed, using fallback")
                return await self._fallback_recommendations(query, user_context, limit)
            
            # Step 4: Get tea details and re-rank
            teas = await self._get_and_rerank_teas(search_results, user_context, limit)
            
            if not teas:
                return await self._fallback_recommendations(query, user_context, limit)
            
            # Step 5: Generate LLM response
            llm_response = await self._generate_response_with_breaker(
                query, teas, user_context
            )
            
            return {
                "teas": teas,
                "llm_response": llm_response,
                "source": "rag",
                "user_context": user_context,
                "query": query
            }
            
        except Exception as e:
            logger.error(f"RAG pipeline error: {e}")
            return await self._fallback_recommendations(query, user_context, limit)
    
    async def _get_user_context(self, user_id: int) -> Dict:
        """Get user's order history and preferences."""
        context = {
            "orders": [],
            "favorite_categories": [],
            "average_rating": None
        }
        
        # Prefer Databricks if configured
        if not self.config.mock_mode and self.config.is_databricks_configured:
            try:
                # Resolve internal user_id by telegram_id
                rows = await self.databricks.execute_sql(
                    """
                    SELECT user_id
                    FROM teabot.main.users
                    WHERE telegram_id = :telegram_id
                    """,
                    params={"telegram_id": str(user_id)},
                )
                if not rows:
                    return context
                internal_user_id = rows[0]["user_id"]

                orders = await self.databricks.execute_sql(
                    """
                    SELECT
                        t.name,
                        t.subcategory,
                        o.rating,
                        o.ordered_at
                    FROM teabot.main.orders o
                    LEFT JOIN teabot.main.tea_catalog t ON t.product_id = o.product_id
                    WHERE o.user_id = :user_id
                    ORDER BY o.ordered_at DESC
                    LIMIT 5
                    """,
                    params={"user_id": internal_user_id},
                )

                favorites = await self.databricks.execute_sql(
                    """
                    SELECT t.subcategory, COUNT(*) AS cnt
                    FROM teabot.main.orders o
                    JOIN teabot.main.tea_catalog t ON t.product_id = o.product_id
                    WHERE o.user_id = :user_id
                    GROUP BY t.subcategory
                    ORDER BY cnt DESC
                    LIMIT 3
                    """,
                    params={"user_id": internal_user_id},
                )

                stats = await self.databricks.execute_sql(
                    """
                    SELECT AVG(rating) AS avg_rating
                    FROM teabot.main.orders
                    WHERE user_id = :user_id AND rating IS NOT NULL
                    """,
                    params={"user_id": internal_user_id},
                )

                context["orders"] = orders
                context["favorite_categories"] = [f["subcategory"] for f in favorites if f.get("subcategory")]
                context["average_rating"] = stats[0]["avg_rating"] if stats and stats[0]["avg_rating"] is not None else None
                # Include stored preferences if present
                prefs_rows = await self.databricks.execute_sql(
                    """
                    SELECT preferences
                    FROM teabot.main.users
                    WHERE user_id = :user_id
                    """,
                    params={"user_id": internal_user_id},
                )
                if prefs_rows and prefs_rows[0].get("preferences"):
                    context["preferences"] = prefs_rows[0]["preferences"]
                return context
            except Exception as e:
                logger.warning(f"Failed to get Databricks user context: {e}")

        # Fallback to local DB (optional)
        session = self._get_db_session()
        if session is None:
            return context

        try:
            # Local DB user context not implemented
            return context
        except Exception as e:
            logger.warning(f"Failed to get user context: {e}")

        return context
    
    async def _embed_query_with_breaker(self, query: str) -> Optional[List[float]]:
        """Generate query embedding with circuit breaker."""
        try:
            result = await self._embedding_breaker.call(
                func=self._embed_query,
                fallback=lambda: None,
                query=query
            )
            return result
        except Exception as e:
            logger.warning(f"Embedding with breaker failed: {e}")
            return None
    
    async def _embed_query(self, query: str) -> List[float]:
        """Generate query embedding."""
        embeddings = await self.databricks.embed_texts(
            texts=[query],
            endpoint_name=self.config.databricks_embed_endpoint
        )
        return embeddings[0]
    
    async def _vector_search_with_breaker(
        self,
        query_vector: List[float],
        limit: int
    ) -> List[Dict]:
        """Vector search with circuit breaker."""
        try:
            result = await self._vector_search_breaker.call(
                func=self._vector_search,
                fallback=lambda: [],
                query_vector=query_vector,
                limit=limit
            )
            return result
        except Exception as e:
            logger.warning(f"Vector search with breaker failed: {e}")
            return []
    
    async def _vector_search(self, query_vector: List[float], limit: int) -> List[Dict]:
        """Perform vector search."""
        response = await self.databricks.query_vector_search(
            index_name=self.config.databricks_vs_index,
            query_vector=query_vector,
            num_results=limit
        )
        return response.get("results", [])
    
    async def _get_and_rerank_teas(
        self,
        search_results: List[Dict],
        user_context: Dict,
        limit: int
    ) -> List[Dict]:
        """Get tea details and re-rank based on user preferences."""
        product_ids = [r.get("product_id") for r in search_results if r.get("product_id")]
        
        if not product_ids:
            return []
        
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
                    """
                )

                teas = []
                for row in rows:
                    tea_dict = {
                        "product_id": row.get("product_id"),
                        "name": row.get("name"),
                        "category": row.get("category"),
                        "subcategory": row.get("subcategory"),
                        "description": (row.get("description") or "")[:300],
                        "price": row.get("price"),
                        "image_url": row.get("image_url"),
                        "link": row.get("link"),
                    }
                    tea_dict["relevance_score"] = self._calculate_relevance(
                        tea_dict, user_context
                    )
                    teas.append(tea_dict)

                teas.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
                return teas[:limit]
            except Exception as e:
                logger.error(f"Error getting tea details from Databricks: {e}")

        # Fallback to local DB
        session = self._get_db_session()
        if session is None:
            return []

        try:
            from core.models_teashop import Tea

            results = (
                session.query(Tea)
                .filter(Tea.product_id.in_(product_ids))
                .all()
            )

            teas = []
            for tea in results:
                tea_dict = {
                    "product_id": tea.product_id,
                    "name": tea.name,
                    "category": tea.category,
                    "subcategory": tea.subcategory,
                    "description": (tea.description or "")[:300],
                    "price": tea.price,
                    "image_url": tea.image_url,
                    "link": tea.link,
                }
                tea_dict["relevance_score"] = self._calculate_relevance(
                    tea_dict, user_context
                )
                teas.append(tea_dict)

            teas.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
            return teas[:limit]

        except Exception as e:
            logger.error(f"Error getting tea details: {e}")
            return []
    
    def _calculate_relevance(self, tea: Dict, user_context: Dict) -> float:
        """Calculate relevance score based on user preferences."""
        score = 1.0
        
        # Boost if category matches user's favorites
        favorite_categories = user_context.get("favorite_categories", [])
        if tea.get("subcategory") in favorite_categories:
            score *= 1.5
        
        # Could add more relevance factors here
        
        return score
    
    async def _generate_response_with_breaker(
        self,
        query: str,
        teas: List[Dict],
        user_context: Dict
    ) -> str:
        """Generate LLM response with circuit breaker."""
        try:
            result = await self._llm_breaker.call(
                func=self._generate_llm_response,
                fallback=lambda: self._generate_template_response(query, teas, user_context),
                query=query,
                teas=teas,
                user_context=user_context
            )
            return result
        except Exception as e:
            logger.warning(f"LLM with breaker failed: {e}")
            return self._generate_template_response(query, teas, user_context)
    
    async def _generate_llm_response(
        self,
        query: str,
        teas: List[Dict],
        user_context: Dict
    ) -> str:
        """Generate personalized response using LLM."""
        # Build context
        tea_list = "\n".join([
            f"{i}. {tea['name']} ({tea.get('subcategory', 'Чай')}) - {tea.get('price', '?')} BYN"
            for i, tea in enumerate(teas, 1)
        ])
        
        # Build user history context
        user_history = ""
        if user_context.get("orders"):
            recent_orders = user_context["orders"][:3]
            user_history = "\n".join([
                f"- {o['name']} (оценка: {o.get('rating', 'нет')})"
                for o in recent_orders
            ])
        
        system_prompt = (
            "Ты эксперт по чаю и помощник в выборе напитков. "
            "Дай краткую (2-3 предложения) персонализированную рекомендацию. "
            "Объясни, почему эти чаи подходят пользователю. "
            "Будь дружелюбным и используй эмодзи умеренно."
        )
        
        user_prompt = f"Запрос: {query}\n\n"
        user_prompt += f"Подобранные чаи:\n{tea_list}\n\n"
        
        if user_history:
            user_prompt += f"История заказов пользователя:\n{user_history}\n\n"

        prefs = user_context.get("preferences")
        if prefs:
            prefs_text = ", ".join([f"{k}={v}" for k, v in prefs.items()])
            user_prompt += f"Предпочтения пользователя: {prefs_text}\n\n"
        
        user_prompt += "Дай краткую рекомендацию."
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        response = await self.databricks.call_foundation_model(
            endpoint_name=self.config.databricks_llm_endpoint,
            messages=messages,
            max_tokens=300,
            temperature=0.7
        )
        
        return response
    
    def _generate_template_response(
        self,
        query: str,
        teas: List[Dict],
        user_context: Dict
    ) -> str:
        """Generate template response without LLM."""
        if not teas:
            return f"😔 По запросу «{query}» не удалось подобрать рекомендации."
        
        response = f"🍵 *Рекомендации по запросу «{query}»:*\n\n"
        
        for i, tea in enumerate(teas, 1):
            response += f"{i}. *{tea['name']}*\n"
            if tea.get("subcategory"):
                response += f"   {tea['subcategory']}"
            if tea.get("price"):
                response += f" — {tea['price']} BYN"
            response += "\n"
        
        response += "\n_Нажмите 🛒 Заказал, когда закажете чай, чтобы улучшить рекомендации._"
        
        return response
    
    async def _fallback_recommendations(
        self,
        query: str,
        user_context: Dict,
        limit: int
    ) -> Dict:
        """Fallback to simple PostgreSQL search."""
        session = self._get_db_session()
        
        if session is None:
            return {
                "teas": [],
                "llm_response": "😔 Сервис временно недоступен. Попробуйте позже.",
                "source": "error",
                "query": query
            }
        
        try:
            from core.models_teashop import Tea
            
            # Simple text search
            search_pattern = f"%{query}%"
            
            results = (
                session.query(Tea)
                .filter(
                    (Tea.name.ilike(search_pattern)) |
                    (Tea.description.ilike(search_pattern)) |
                    (Tea.subcategory.ilike(search_pattern))
                )
                .filter(Tea.category == "Чай")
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
            
            response = self._generate_template_response(query, teas, user_context)
            
            return {
                "teas": teas,
                "llm_response": response,
                "source": "fallback",
                "user_context": user_context,
                "query": query
            }
            
        except Exception as e:
            logger.error(f"Fallback search error: {e}")
            return {
                "teas": [],
                "llm_response": "😔 Произошла ошибка. Попробуйте позже.",
                "source": "error",
                "query": query
            }
    
    def get_circuit_status(self) -> Dict:
        """Get status of all circuit breakers."""
        return {
            "embedding": self._embedding_breaker.get_stats(),
            "vector_search": self._vector_search_breaker.get_stats(),
            "llm": self._llm_breaker.get_stats()
        }
    
    def close(self):
        """Close resources."""
        if self._db_session:
            self._db_session.close()
            self._db_session = None
