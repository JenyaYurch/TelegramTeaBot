"""
Search command handler.
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from bot.utils.security import InputValidator
from bot.services.search_service import SearchService
from bot.config import get_config

logger = logging.getLogger(__name__)


async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /search command.
    Searches for teas matching the user's query.
    
    Usage: /search <query>
    Example: /search зелёный чай с жасмином
    """
    # Extract query from command arguments
    raw_query = " ".join(context.args) if context.args else ""
    
    # Validate input
    is_valid, query, error = InputValidator.validate_search_query(raw_query)
    
    if not is_valid:
        await update.message.reply_text(
            f"❌ {error}\n\n"
            f"Использование: /search <запрос>\n"
            f"Пример: /search пуэр"
        )
        return
    
    # Send "searching..." message
    searching_msg = await update.message.reply_text("🔍 Ищу...")
    
    try:
        # Get or create search service
        search_service = context.bot_data.get("search_service")
        
        if search_service is None:
            config = get_config()
            search_service = SearchService(config)
            context.bot_data["search_service"] = search_service
        
        # Perform search
        result = await search_service.search(query, limit=5)
        
        # Delete "searching..." message
        await searching_msg.delete()
        
        # Send results
        if not result["teas"]:
            await update.message.reply_text(
                f"😔 По запросу «{query}» ничего не найдено.\n\n"
                f"Попробуйте изменить запрос или использовать другие ключевые слова."
            )
            return
        
        # Send LLM/template response
        await update.message.reply_text(
            result["llm_response"],
            parse_mode="Markdown"
        )
        
        # Send individual tea cards
        for tea in result["teas"][:3]:
            await _send_tea_card(update, tea)
        
        # Log search
        logger.info(
            f"Search completed: query='{query}', "
            f"results={len(result['teas'])}, "
            f"source={result['source']}"
        )
        
    except Exception as e:
        logger.error(f"Search error: {e}")
        
        # Delete "searching..." message
        try:
            await searching_msg.delete()
        except Exception:
            pass
        
        await update.message.reply_text(
            "❌ Произошла ошибка при поиске. Попробуйте позже."
        )


async def _send_tea_card(update: Update, tea: dict) -> None:
    """Send a single tea card with image and buttons."""
    
    # Build caption
    caption = f"*{tea['name']}*\n"
    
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
    
    # Build keyboard
    buttons = []
    
    if tea.get("link"):
        buttons.append([
            InlineKeyboardButton("🔗 Открыть на teashop.by", url=tea["link"])
        ])
    
    # Future buttons (not implemented in walking skeleton)
    # buttons.append([
    #     InlineKeyboardButton("👍", callback_data=f"like_{tea['product_id']}"),
    #     InlineKeyboardButton("👎", callback_data=f"dislike_{tea['product_id']}"),
    #     InlineKeyboardButton("🛒 Заказал", callback_data=f"ordered_{tea['product_id']}"),
    # ])
    
    keyboard = InlineKeyboardMarkup(buttons) if buttons else None
    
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
