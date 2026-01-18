"""
Suggest command handler with RAG (Retrieval-Augmented Generation).
Provides personalized tea recommendations based on user preferences.
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from bot.utils.security import InputValidator
from bot.utils.rate_limiter import rate_limiter
from bot.services.rag_service import RAGService
from bot.config import get_config

logger = logging.getLogger(__name__)


async def suggest_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /suggest command.
    Provides personalized tea recommendations using RAG.
    
    Usage: /suggest [preferences]
    Example: /suggest зелёный чай с жасмином
             /suggest что-то новое
             /suggest (uses past orders for context)
    """
    user = update.effective_user
    user_id = str(user.id)
    
    # Rate limiting
    allowed, error_msg = rate_limiter.is_allowed(user_id)
    if not allowed:
        await update.message.reply_text(f"⏳ {error_msg}")
        return
    
    # Extract query from command arguments
    raw_query = " ".join(context.args) if context.args else ""
    
    # If no query provided, use generic suggestion request
    if not raw_query.strip():
        raw_query = "посоветуй чай на основе моих предпочтений"
    
    # Validate input
    is_valid, query, error = InputValidator.validate_search_query(raw_query)
    
    if not is_valid:
        await update.message.reply_text(
            f"❌ {error}\n\n"
            f"Использование: /suggest <предпочтения>\n"
            f"Пример: /suggest что-то бодрящее с цитрусовым вкусом"
        )
        return
    
    # Send "thinking..." message
    thinking_msg = await update.message.reply_text("🤔 Подбираю рекомендации...")
    
    try:
        # Get or create RAG service
        rag_service = context.bot_data.get("rag_service")
        
        if rag_service is None:
            config = get_config()
            rag_service = RAGService(config)
            context.bot_data["rag_service"] = rag_service
        
        # Get personalized recommendations
        result = await rag_service.get_recommendations(
            query=query,
            user_id=user.id,
            limit=3
        )
        
        # Delete "thinking..." message
        await thinking_msg.delete()
        
        # Handle no results
        if not result["teas"]:
            await update.message.reply_text(
                f"😔 Не удалось подобрать рекомендации.\n\n"
                f"Попробуйте уточнить запрос или используйте /search для поиска."
            )
            return
        
        # Send LLM response
        await update.message.reply_text(
            result["llm_response"],
            parse_mode="Markdown"
        )
        
        # Send tea cards with action buttons
        for tea in result["teas"]:
            await _send_recommendation_card(update, tea)
        
        # Log recommendation
        logger.info(
            f"Recommendation completed: user={user_id}, "
            f"query='{query}', results={len(result['teas'])}, "
            f"source={result.get('source', 'unknown')}"
        )
        
    except Exception as e:
        logger.error(f"Suggestion error: {e}")
        
        # Delete "thinking..." message
        try:
            await thinking_msg.delete()
        except Exception:
            pass
        
        await update.message.reply_text(
            "❌ Произошла ошибка при подборе рекомендаций. Попробуйте позже.\n\n"
            "Вы можете использовать /search для поиска чая."
        )


async def _send_recommendation_card(update: Update, tea: dict) -> None:
    """Send a tea recommendation card with action buttons."""
    
    # Build caption
    caption = f"🍵 *{tea['name']}*\n"
    
    if tea.get("subcategory"):
        caption += f"📦 {tea.get('category', '')} / {tea['subcategory']}\n"
    
    if tea.get("price"):
        caption += f"💰 {tea['price']} BYN\n"
    
    if tea.get("description"):
        # Truncate description
        desc = tea["description"][:150]
        if len(tea["description"]) > 150:
            desc += "..."
        caption += f"\n_{desc}_"
    
    # Build action keyboard
    product_id = tea.get("product_id", "unknown")
    
    buttons = [
        # First row: feedback buttons
        [
            InlineKeyboardButton("👍", callback_data=f"like_{product_id}"),
            InlineKeyboardButton("👎", callback_data=f"dislike_{product_id}"),
            InlineKeyboardButton("🛒 Заказал", callback_data=f"ordered_{product_id}"),
        ]
    ]
    
    # Second row: link to shop
    if tea.get("link"):
        buttons.append([
            InlineKeyboardButton("🔗 Открыть на teashop.by", url=tea["link"])
        ])
    
    keyboard = InlineKeyboardMarkup(buttons)
    
    # Send with image if available
    if tea.get("image_url"):
        try:
            await update.message.reply_photo(
                photo=tea["image_url"],
                caption=caption,
                parse_mode="Markdown",
                reply_markup=keyboard
            )
            return
        except Exception as e:
            logger.warning(f"Failed to send image: {e}")
    
    # Fallback to text message
    await update.message.reply_text(
        caption,
        parse_mode="Markdown",
        reply_markup=keyboard
    )
