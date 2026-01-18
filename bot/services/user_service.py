"""
User data service for TeaBot.
Handles users, orders, interactions, and ratings in Databricks Delta tables.
"""

import logging
from typing import Dict, List, Optional

from bot.config import Config
from bot.services.databricks_client import DatabricksClient

logger = logging.getLogger(__name__)


class UserService:
    """Service for user and order data operations."""

    def __init__(self, config: Config, databricks_client: Optional[DatabricksClient] = None):
        self.config = config
        self.databricks = databricks_client or DatabricksClient(config)

    async def get_or_create_user(self, telegram_user) -> Optional[int]:
        """Ensure a user exists and return user_id."""
        if self.config.mock_mode or not self.config.is_databricks_configured:
            return None

        telegram_id = str(telegram_user.id)
        username = telegram_user.username or ""
        first_name = telegram_user.first_name or ""
        last_name = telegram_user.last_name or ""
        language_code = telegram_user.language_code or "ru"

        # Upsert user
        await self.databricks.execute_sql(
            """
            MERGE INTO teabot.main.users AS t
            USING (
                SELECT
                    :telegram_id AS telegram_id,
                    :username AS username,
                    :first_name AS first_name,
                    :last_name AS last_name,
                    :language_code AS language_code
            ) AS s
            ON t.telegram_id = s.telegram_id
            WHEN MATCHED THEN UPDATE SET
                t.username = s.username,
                t.first_name = s.first_name,
                t.last_name = s.last_name,
                t.language_code = s.language_code,
                t.last_active_at = current_timestamp()
            WHEN NOT MATCHED THEN INSERT (
                telegram_id,
                username,
                first_name,
                last_name,
                language_code,
                created_at,
                last_active_at
            ) VALUES (
                s.telegram_id,
                s.username,
                s.first_name,
                s.last_name,
                s.language_code,
                current_timestamp(),
                current_timestamp()
            )
            """,
            params={
                "telegram_id": telegram_id,
                "username": username,
                "first_name": first_name,
                "last_name": last_name,
                "language_code": language_code,
            },
        )

        # Fetch user_id
        rows = await self.databricks.execute_sql(
            """
            SELECT user_id
            FROM teabot.main.users
            WHERE telegram_id = :telegram_id
            """,
            params={"telegram_id": telegram_id},
        )

        if not rows:
            return None
        return int(rows[0]["user_id"])

    async def get_preferences(self, telegram_user) -> Dict[str, str]:
        """Fetch user preferences map."""
        if self.config.mock_mode or not self.config.is_databricks_configured:
            return {}

        user_id = await self.get_or_create_user(telegram_user)
        if not user_id:
            return {}

        rows = await self.databricks.execute_sql(
            """
            SELECT preferences
            FROM teabot.main.users
            WHERE user_id = :user_id
            """,
            params={"user_id": user_id},
        )
        if not rows:
            return {}
        return rows[0].get("preferences") or {}

    async def update_preferences(self, telegram_user, preferences: Dict[str, str]) -> None:
        """Update user preferences map."""
        if self.config.mock_mode or not self.config.is_databricks_configured:
            logger.info("Mock preferences update: user=%s prefs=%s", telegram_user.id, preferences)
            return

        user_id = await self.get_or_create_user(telegram_user)
        if not user_id:
            return

        # Build MAP literal for Databricks SQL
        map_items = []
        for key, value in preferences.items():
            safe_key = str(key).replace("'", "''")
            safe_value = str(value).replace("'", "''")
            map_items.append(f"'{safe_key}'")
            map_items.append(f"'{safe_value}'")

        map_literal = "map(" + ", ".join(map_items) + ")" if map_items else "map()"

        await self.databricks.execute_sql(
            f"""
            UPDATE teabot.main.users
            SET preferences = {map_literal},
                last_active_at = current_timestamp()
            WHERE user_id = :user_id
            """,
            params={"user_id": user_id},
        )

    async def save_interaction(self, telegram_user, product_id: str, action: str) -> None:
        """Save user interaction."""
        if self.config.mock_mode or not self.config.is_databricks_configured:
            logger.info("Mock interaction: user=%s product=%s action=%s", telegram_user.id, product_id, action)
            return

        user_id = await self.get_or_create_user(telegram_user)
        if not user_id:
            return

        await self.databricks.execute_sql(
            """
            INSERT INTO teabot.main.interactions (user_id, product_id, action, created_at)
            VALUES (:user_id, :product_id, :action, current_timestamp())
            """,
            params={
                "user_id": user_id,
                "product_id": product_id,
                "action": action,
            },
        )

    async def save_order(self, telegram_user, product_id: str, rating: Optional[int] = None) -> None:
        """Save user order."""
        if self.config.mock_mode or not self.config.is_databricks_configured:
            logger.info("Mock order: user=%s product=%s rating=%s", telegram_user.id, product_id, rating)
            return

        user_id = await self.get_or_create_user(telegram_user)
        if not user_id:
            return

        await self.databricks.execute_sql(
            """
            INSERT INTO teabot.main.orders (user_id, product_id, quantity, rating, ordered_at, rated_at)
            VALUES (
                :user_id,
                :product_id,
                1,
                :rating,
                current_timestamp(),
                CASE WHEN :rating IS NULL THEN NULL ELSE current_timestamp() END
            )
            """,
            params={
                "user_id": user_id,
                "product_id": product_id,
                "rating": rating,
            },
        )

    async def save_rating(self, telegram_user, product_id: str, rating: int) -> None:
        """Save rating for an order and feedback."""
        if self.config.mock_mode or not self.config.is_databricks_configured:
            logger.info("Mock rating: user=%s product=%s rating=%s", telegram_user.id, product_id, rating)
            return

        user_id = await self.get_or_create_user(telegram_user)
        if not user_id:
            return

        # Update latest order for this product
        await self.databricks.execute_sql(
            """
            UPDATE teabot.main.orders
            SET rating = :rating, rated_at = current_timestamp()
            WHERE order_id IN (
                SELECT order_id
                FROM teabot.main.orders
                WHERE user_id = :user_id AND product_id = :product_id
                ORDER BY ordered_at DESC
                LIMIT 1
            )
            """,
            params={
                "user_id": user_id,
                "product_id": product_id,
                "rating": rating,
            },
        )

        # Insert feedback entry
        await self.databricks.execute_sql(
            """
            INSERT INTO teabot.main.feedback (user_id, product_id, rating, created_at)
            VALUES (:user_id, :product_id, :rating, current_timestamp())
            """,
            params={
                "user_id": user_id,
                "product_id": product_id,
                "rating": rating,
            },
        )

    async def get_user_orders(self, telegram_user, limit: int = 10) -> List[Dict]:
        """Get user's recent orders with tea names."""
        if self.config.mock_mode or not self.config.is_databricks_configured:
            return []

        user_id = await self.get_or_create_user(telegram_user)
        if not user_id:
            return []

        rows = await self.databricks.execute_sql(
            """
            SELECT
                o.product_id,
                t.name AS tea_name,
                o.rating,
                o.ordered_at
            FROM teabot.main.orders o
            LEFT JOIN teabot.main.tea_catalog t ON t.product_id = o.product_id
            WHERE o.user_id = :user_id
            ORDER BY o.ordered_at DESC
            LIMIT :limit
            """,
            params={"user_id": user_id, "limit": limit},
        )
        return rows

    async def get_order_stats(self, telegram_user) -> Dict:
        """Get aggregated order stats for user."""
        if self.config.mock_mode or not self.config.is_databricks_configured:
            return {
                "total_orders": 0,
                "rated_orders": 0,
                "average_rating": None,
                "favorite_category": None,
                "top_rated": None,
            }

        user_id = await self.get_or_create_user(telegram_user)
        if not user_id:
            return {
                "total_orders": 0,
                "rated_orders": 0,
                "average_rating": None,
                "favorite_category": None,
                "top_rated": None,
            }

        stats = await self.databricks.execute_sql(
            """
            SELECT
                COUNT(*) AS total_orders,
                COUNT(rating) AS rated_orders,
                AVG(rating) AS average_rating
            FROM teabot.main.orders
            WHERE user_id = :user_id
            """,
            params={"user_id": user_id},
        )

        favorite = await self.databricks.execute_sql(
            """
            SELECT t.subcategory, COUNT(*) AS cnt
            FROM teabot.main.orders o
            JOIN teabot.main.tea_catalog t ON t.product_id = o.product_id
            WHERE o.user_id = :user_id
            GROUP BY t.subcategory
            ORDER BY cnt DESC
            LIMIT 1
            """,
            params={"user_id": user_id},
        )

        top_rated = await self.databricks.execute_sql(
            """
            SELECT t.name, o.rating
            FROM teabot.main.orders o
            JOIN teabot.main.tea_catalog t ON t.product_id = o.product_id
            WHERE o.user_id = :user_id AND o.rating IS NOT NULL
            ORDER BY o.rating DESC, o.ordered_at DESC
            LIMIT 1
            """,
            params={"user_id": user_id},
        )

        return {
            "total_orders": stats[0]["total_orders"] if stats else 0,
            "rated_orders": stats[0]["rated_orders"] if stats else 0,
            "average_rating": float(stats[0]["average_rating"]) if stats and stats[0]["average_rating"] is not None else None,
            "favorite_category": favorite[0]["subcategory"] if favorite else None,
            "top_rated": top_rated[0] if top_rated else None,
        }
