"""
Order tracking command handlers.
Allows users to track their tea orders and ratings.
"""

import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, MessageHandler, filters

from bot.utils.security import InputValidator
from bot.utils.rate_limiter import rate_limiter
from bot.config import get_config
from bot.services.user_service import UserService

logger = logging.getLogger(__name__)

# Conversation states
WAITING_FOR_TEA_NAME = 1
WAITING_FOR_TEA_SELECTION = 2


async def my_orders_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /my_orders command.
    Shows user's order history with ratings.
    """
    user = update.effective_user
    user_id = str(user.id)
    
    # Rate limiting
    allowed, error_msg = rate_limiter.is_allowed(user_id)
    if not allowed:
        await update.message.reply_text(f"⏳ {error_msg}")
        return
    
    try:
        # Get orders from database
        orders = await _get_user_orders(context, user, limit=10)
        
        if not orders:
            await update.message.reply_text(
                "📦 У вас пока нет сохранённых заказов.\n\n"
                "Чтобы добавить заказ:\n"
                "• Нажмите 🛒 *Заказал* после получения рекомендации\n"
                "• Или используйте /add\\_order для ручного добавления",
                parse_mode="Markdown"
            )
            return
        
        # Build orders list
        response = "📦 *Ваши заказы (последние 10):*\n\n"
        
        for i, order in enumerate(orders, 1):
            rating_str = f"⭐{order['rating']}" if order.get('rating') else "(не оценен)"
            date_str = order.get('ordered_at', '')
            if isinstance(date_str, datetime):
                date_str = date_str.strftime("%d.%m.%Y")
            
            response += f"{i}. *{order['tea_name']}* {rating_str}\n"
            response += f"   {date_str}\n\n"
        
        # Calculate stats
        rated_orders = [o for o in orders if o.get('rating')]
        if rated_orders:
            avg_rating = sum(o['rating'] for o in rated_orders) / len(rated_orders)
            response += "────────────────────────\n"
            response += f"Всего заказов: {len(orders)}\n"
            response += f"Средняя оценка: {avg_rating:.1f} ⭐\n"
        
        # Add buttons
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("➕ Добавить заказ", callback_data="add_order_start"),
                InlineKeyboardButton("📊 Статистика", callback_data="order_stats"),
            ]
        ])
        
        await update.message.reply_text(
            response,
            parse_mode="Markdown",
            reply_markup=keyboard
        )
        
    except Exception as e:
        logger.error(f"Error getting orders: {e}")
        await update.message.reply_text(
            "❌ Не удалось загрузить историю заказов. Попробуйте позже."
        )


async def add_order_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Handle /add_order command.
    Starts conversation to add a new order.
    
    Returns conversation state.
    """
    user = update.effective_user
    user_id = str(user.id)
    
    # Rate limiting
    allowed, error_msg = rate_limiter.is_allowed(user_id)
    if not allowed:
        await update.message.reply_text(f"⏳ {error_msg}")
        return ConversationHandler.END
    
    await update.message.reply_text(
        "📝 *Добавление заказа*\n\n"
        "Введите название чая, который вы заказывали:\n"
        "(или отправьте ссылку на чай с teashop.by)\n\n"
        "Для отмены введите /cancel",
        parse_mode="Markdown"
    )
    
    return WAITING_FOR_TEA_NAME


async def handle_tea_name_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle tea name input during add_order conversation."""
    user = update.effective_user
    raw_text = update.message.text
    
    # Check for cancel
    if raw_text.lower() in ["/cancel", "отмена"]:
        await update.message.reply_text("❌ Добавление заказа отменено.")
        return ConversationHandler.END
    
    # Validate input
    is_valid, tea_query, error = InputValidator.validate_search_query(raw_text)
    
    if not is_valid:
        await update.message.reply_text(
            f"❌ {error}\n"
            "Попробуйте ввести название ещё раз или /cancel для отмены."
        )
        return WAITING_FOR_TEA_NAME
    
    # Search for matching teas
    try:
        matches = await _search_teas_by_name(tea_query, limit=5)
        
        if not matches:
            await update.message.reply_text(
                f"😔 Не нашёл чай «{tea_query}».\n"
                "Попробуйте другое название или /cancel для отмены."
            )
            return WAITING_FOR_TEA_NAME
        
        # Store matches in context for selection
        context.user_data["add_order_matches"] = matches
        
        # Build selection keyboard
        buttons = []
        for i, tea in enumerate(matches, 1):
            button_text = f"{i}. {tea['name'][:30]}"
            buttons.append([
                InlineKeyboardButton(button_text, callback_data=f"select_tea_{tea['product_id']}")
            ])
        
        buttons.append([
            InlineKeyboardButton("❌ Отмена", callback_data="add_order_cancel")
        ])
        
        keyboard = InlineKeyboardMarkup(buttons)
        
        response = f"🔍 Найдено по запросу «{tea_query}»:\n\n"
        for i, tea in enumerate(matches, 1):
            response += f"{i}. *{tea['name']}*\n"
            if tea.get("subcategory"):
                response += f"   {tea['subcategory']}\n"
        
        response += "\nВыберите чай из списка:"
        
        await update.message.reply_text(
            response,
            parse_mode="Markdown",
            reply_markup=keyboard
        )
        
        return WAITING_FOR_TEA_SELECTION
        
    except Exception as e:
        logger.error(f"Error searching teas: {e}")
        await update.message.reply_text(
            "❌ Произошла ошибка при поиске. Попробуйте позже."
        )
        return ConversationHandler.END


async def handle_tea_selection(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle tea selection callback during add_order conversation."""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    if data == "add_order_cancel":
        await query.edit_message_text("❌ Добавление заказа отменено.")
        return ConversationHandler.END
    
    if not data.startswith("select_tea_"):
        return WAITING_FOR_TEA_SELECTION
    
    product_id = data.replace("select_tea_", "")
    user = query.from_user
    
    # Find selected tea
    matches = context.user_data.get("add_order_matches", [])
    selected_tea = next((t for t in matches if t["product_id"] == product_id), None)
    
    if not selected_tea:
        await query.edit_message_text("❌ Чай не найден. Попробуйте ещё раз с /add_order")
        return ConversationHandler.END
    
    # Save order
    try:
        await _save_order(context, user, selected_tea)
        
        # Clear matches from context
        context.user_data.pop("add_order_matches", None)
        
        # Ask for rating
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("⭐1", callback_data=f"rate_{product_id}_1"),
                InlineKeyboardButton("⭐2", callback_data=f"rate_{product_id}_2"),
                InlineKeyboardButton("⭐3", callback_data=f"rate_{product_id}_3"),
                InlineKeyboardButton("⭐4", callback_data=f"rate_{product_id}_4"),
                InlineKeyboardButton("⭐5", callback_data=f"rate_{product_id}_5"),
            ],
            [
                InlineKeyboardButton("Не пробовал ещё", callback_data=f"rate_{product_id}_later")
            ]
        ])
        
        await query.edit_message_text(
            f"✅ Добавил *{selected_tea['name']}* в историю заказов!\n\n"
            "Как вам этот чай?",
            parse_mode="Markdown",
            reply_markup=keyboard
        )
        
        return ConversationHandler.END
        
    except Exception as e:
        logger.error(f"Error saving order: {e}")
        await query.edit_message_text(
            "❌ Не удалось сохранить заказ. Попробуйте позже."
        )
        return ConversationHandler.END


async def cancel_add_order(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancel add_order conversation."""
    await update.message.reply_text("❌ Добавление заказа отменено.")
    context.user_data.pop("add_order_matches", None)
    return ConversationHandler.END


# Helper functions

def _get_user_service(context: ContextTypes.DEFAULT_TYPE) -> UserService:
    config = get_config()
    service = context.bot_data.get("user_service")
    if service is None:
        service = UserService(config)
        context.bot_data["user_service"] = service
    return service


async def _get_user_orders(context: ContextTypes.DEFAULT_TYPE, user, limit: int = 10) -> list:
    """Get user's orders from Databricks."""
    service = _get_user_service(context)
    return await service.get_user_orders(user, limit=limit)


async def _search_teas_by_name(query: str, limit: int = 5) -> list:
    """Search teas by name."""
    try:
        from core.models_teashop import Tea, SessionLocal
        
        session = SessionLocal()
        search_pattern = f"%{query}%"
        
        results = (
            session.query(Tea)
            .filter(
                (Tea.name.ilike(search_pattern)) |
                (Tea.description.ilike(search_pattern))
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
                "price": tea.price,
                "link": tea.link,
            }
            for tea in results
        ]
        
        session.close()
        return teas
        
    except Exception as e:
        logger.error(f"Error searching teas: {e}")
        return []


async def _save_order(context: ContextTypes.DEFAULT_TYPE, user, tea: dict) -> None:
    """Save order to Databricks."""
    service = _get_user_service(context)
    await service.save_order(user, tea.get("product_id"))


def get_add_order_conversation_handler() -> ConversationHandler:
    """Create conversation handler for /add_order command."""
    from telegram.ext import CallbackQueryHandler
    
    return ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex(r"^/add_order"), add_order_command),
        ],
        states={
            WAITING_FOR_TEA_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_tea_name_input),
                MessageHandler(filters.Regex(r"^/cancel"), cancel_add_order),
            ],
            WAITING_FOR_TEA_SELECTION: [
                CallbackQueryHandler(handle_tea_selection, pattern=r"^select_tea_|^add_order_cancel"),
            ],
        },
        fallbacks=[
            MessageHandler(filters.Regex(r"^/cancel"), cancel_add_order),
        ],
        name="add_order_conversation",
        persistent=False,
    )
