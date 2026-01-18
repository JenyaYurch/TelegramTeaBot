"""
TeaBot - Telegram bot for tea recommendations.
Main entry point.

Features:
- /start, /help - Basic commands
- /search <query> - Search teas
- /suggest [preferences] - RAG-powered recommendations
- /my_orders - View order history
- /add_order - Add past orders
- Inline buttons: Like, Dislike, Ordered, Ratings

Components:
- Rate limiting (10/min, 100/hour per user)
- Circuit breakers for external services
- Input validation (SQL injection prevention)
- Graceful error handling
"""

import logging
import sys
from typing import Optional

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

from bot.config import get_config, Config
from bot.handlers import (
    start_command,
    help_command,
    search_command,
    suggest_command,
    my_orders_command,
    get_add_order_conversation_handler,
    preferences_command,
    handle_callback,
)
from bot.exceptions import TeaBotError


def setup_logging(config: Config) -> logging.Logger:
    """Configure logging based on config."""
    log_level = getattr(logging, config.log_level.upper(), logging.INFO)
    
    # Use simple format for development
    if config.log_format == "json":
        log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    else:
        log_format = "%(asctime)s - %(levelname)s - %(message)s"
    
    logging.basicConfig(
        format=log_format,
        level=log_level,
        stream=sys.stdout
    )
    
    # Reduce noise from httpx
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    
    return logging.getLogger(__name__)


async def error_handler(update: Optional[Update], context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Global error handler.
    Logs errors and sends user-friendly messages.
    """
    logger = logging.getLogger(__name__)
    error = context.error
    
    # Log the error
    user_id = "unknown"
    if update:
        if update.effective_user:
            user_id = update.effective_user.id
    
    logger.error(f"Error for user {user_id}: {type(error).__name__} - {error}")
    
    # Determine user message
    if isinstance(error, TeaBotError):
        user_message = error.user_message
    else:
        user_message = "Произошла ошибка. Попробуйте позже."
    
    # Send message to user
    if update:
        try:
            if update.callback_query:
                await update.callback_query.answer(user_message, show_alert=True)
            elif update.effective_message:
                await update.effective_message.reply_text(f"❌ {user_message}")
        except Exception:
            pass  # Can't reply


async def post_init(application: Application) -> None:
    """Initialize services after application starts."""
    logger = logging.getLogger(__name__)
    config = get_config()
    
    logger.info("TeaBot starting...")
    logger.info(f"Mock mode: {config.mock_mode}")
    logger.info(f"Databricks configured: {config.is_databricks_configured}")
    
    # Store config in bot_data
    application.bot_data["config"] = config
    
    # Test database connection
    if config.database_url:
        try:
            from core.db import create_engine_from_env, test_connection
            engine = create_engine_from_env()
            db_version = test_connection(engine)
            logger.info(f"Database connected: {db_version[:50]}...")
        except Exception as e:
            logger.warning(f"Database connection failed: {e}")
    
    # Set bot commands
    commands = [
        ("start", "Начать работу с ботом"),
        ("help", "Показать справку"),
        ("search", "Поиск чая по названию"),
        ("suggest", "Получить рекомендации"),
        ("my_orders", "История заказов"),
        ("add_order", "Добавить заказ вручную"),
        ("preferences", "Настроить предпочтения"),
    ]
    
    try:
        from telegram import BotCommand
        await application.bot.set_my_commands([
            BotCommand(cmd, desc) for cmd, desc in commands
        ])
        logger.info("Bot commands set successfully")
    except Exception as e:
        logger.warning(f"Could not set bot commands: {e}")


async def post_shutdown(application: Application) -> None:
    """Cleanup on shutdown."""
    logger = logging.getLogger(__name__)
    
    # Close services
    for service_name in ["search_service", "rag_service"]:
        service = application.bot_data.get(service_name)
        if service and hasattr(service, "close"):
            service.close()
            logger.info(f"{service_name} closed")
    
    logger.info("TeaBot shutdown complete")


def main() -> None:
    """Start the bot."""
    # Load config
    try:
        config = get_config()
    except ValueError as e:
        print(f"Configuration error: {e}")
        print("Please set TELEGRAM_TOKEN environment variable")
        sys.exit(1)
    
    # Setup logging
    logger = setup_logging(config)
    
    logger.info("=" * 50)
    logger.info("TeaBot v0.2 - Walking Skeleton + Features")
    logger.info("=" * 50)
    logger.info("Features: search, suggest, orders, rate limiting, circuit breaker")
    
    # Build application
    application = (
        Application.builder()
        .token(config.telegram_token)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )
    
    # Register command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("search", search_command))
    application.add_handler(CommandHandler("suggest", suggest_command))
    application.add_handler(CommandHandler("recommend", suggest_command))  # Alias
    application.add_handler(CommandHandler("my_orders", my_orders_command))
    application.add_handler(CommandHandler("preferences", preferences_command))
    
    # Add conversation handler for /add_order
    application.add_handler(get_add_order_conversation_handler())
    
    # Register callback handler for inline buttons
    application.add_handler(CallbackQueryHandler(handle_callback))
    
    # Register error handler
    application.add_error_handler(error_handler)
    
    # Start polling
    logger.info("Starting bot in polling mode...")
    logger.info("Press Ctrl+C to stop")
    
    application.run_polling(
        allowed_updates=Update.ALL_TYPES,
        close_loop=False
    )


if __name__ == "__main__":
    main()
