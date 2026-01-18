"""
Configuration management for TeaBot.
Loads settings from environment variables.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


def _load_dotenv():
    """Load environment variables from .env file."""
    try:
        from dotenv import load_dotenv
        
        # Try env.env first (project convention), then .env
        env_file = Path("env.env")
        if not env_file.exists():
            env_file = Path(".env")
        
        if env_file.exists():
            load_dotenv(dotenv_path=env_file, override=False)
    except ImportError:
        pass  # python-dotenv not installed, use system env


# Load environment on module import
_load_dotenv()


@dataclass
class Config:
    """Application configuration."""
    
    # Telegram
    telegram_token: str
    admin_telegram_id: Optional[str] = None
    
    # Databricks
    databricks_host: Optional[str] = None
    databricks_token: Optional[str] = None
    databricks_warehouse_id: Optional[str] = None
    
    # Databricks Endpoints
    databricks_embed_endpoint: str = "databricks-bge-large-en"
    databricks_vs_endpoint: str = "teabot-vs-endpoint"
    databricks_vs_index: str = "teabot.main.tea_embeddings_index"
    databricks_llm_endpoint: str = "databricks-dbrx-instruct"
    
    # Database (fallback/mock mode)
    database_url: Optional[str] = None
    
    # Bot settings
    bot_language: str = "ru"
    fallback_enabled: bool = True
    mock_mode: bool = False  # Use mock instead of real Databricks
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "json"
    
    @classmethod
    def from_env(cls) -> "Config":
        """Create config from environment variables."""
        telegram_token = os.getenv("TELEGRAM_TOKEN")
        if not telegram_token:
            raise ValueError("TELEGRAM_TOKEN environment variable is required")
        
        # Determine if we should use mock mode
        databricks_host = os.getenv("DATABRICKS_HOST")
        databricks_token = os.getenv("DATABRICKS_TOKEN")
        mock_mode = os.getenv("MOCK_MODE", "false").lower() == "true"
        
        # Auto-enable mock mode if Databricks is not configured
        if not databricks_host or not databricks_token:
            mock_mode = True
        
        return cls(
            telegram_token=telegram_token,
            admin_telegram_id=os.getenv("ADMIN_TELEGRAM_ID"),
            databricks_host=databricks_host,
            databricks_token=databricks_token,
            databricks_warehouse_id=os.getenv("DATABRICKS_WAREHOUSE_ID"),
            databricks_embed_endpoint=os.getenv("DATABRICKS_EMBED_ENDPOINT", "teabot-embed-endpoint"),
            databricks_vs_endpoint=os.getenv("DATABRICKS_VS_ENDPOINT", "teabot-vs-endpoint"),
            databricks_vs_index=os.getenv("DATABRICKS_VS_INDEX", "teabot.main.tea_embeddings_index"),
            databricks_llm_endpoint=os.getenv("DATABRICKS_LLM_ENDPOINT", "databricks-dbrx-instruct"),
            database_url=os.getenv("DATABASE_URL"),
            bot_language=os.getenv("BOT_LANGUAGE", "ru"),
            fallback_enabled=os.getenv("FALLBACK_ENABLED", "true").lower() == "true",
            mock_mode=mock_mode,
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            log_format=os.getenv("LOG_FORMAT", "json"),
        )
    
    @property
    def is_databricks_configured(self) -> bool:
        """Check if Databricks is properly configured."""
        return bool(self.databricks_host and self.databricks_token)


# Global config instance (lazy loaded)
_config: Optional[Config] = None


def get_config() -> Config:
    """Get or create the global config instance."""
    global _config
    if _config is None:
        _config = Config.from_env()
    return _config
