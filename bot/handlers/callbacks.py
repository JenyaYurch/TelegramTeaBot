"""
Callback query handlers for inline buttons.
Handles: like, dislike, ordered, ratings.
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from bot.utils.rate_limiter import rate_limiter
from bot.config import get_config
from bot.services.user_service import UserService

logger = logging.getLogger(__name__)


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Main callback query handler.
    Routes callbacks to appropriate handlers based on prefix.
    """
    query = update.callback_query
    data = query.data
    
    # Rate limiting (lighter limit for callbacks)
    user_id = str(query.from_user.id)
    allowed, error_msg = rate_limiter.is_allowed(user_id)
    if not allowed:
        await query.answer(error_msg, show_alert=True)
        return
    
    # Route to specific handler
    if data.startswith("like_"):
        await handle_like_callback(update, context)
    elif data.startswith("dislike_"):
        await handle_dislike_callback(update, context)
    elif data.startswith("ordered_"):
        await handle_ordered_callback(update, context)
    elif data.startswith("rate_"):
        await handle_rating_callback(update, context)
    elif data.startswith("add_order_"):
        await handle_add_order_callback(update, context)
    elif data.startswith("order_stats"):
        await handle_order_stats_callback(update, context)
    else:
        await query.answer("Неизвестная команда")
        logger.warning(f"Unknown callback: {data}")


async def handle_like_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle 'Like' button click."""
    query = update.callback_query
    await query.answer("👍 Отметил как понравившийся!")
    
    # Parse callback data: "like_{product_id}"
    product_id = query.data.replace("like_", "")
    user_id = query.from_user.id
    
    # Save interaction
    await _save_interaction(context, query.from_user, product_id, "like")
    
    # Update button to show it's been clicked
    try:
        # Get current keyboard
        current_keyboard = query.message.reply_markup.inline_keyboard
        
        # Update buttons (mark like as selected)
        new_buttons = []
        for row in current_keyboard:
            new_row = []
            for button in row:
                if button.callback_data and button.callback_data.startswith("like_"):
                    new_row.append(InlineKeyboardButton(
                        "👍 ✓",
                        callback_data=f"liked_{product_id}"  # Disabled
                    ))
                elif button.callback_data and button.callback_data.startswith("dislike_"):
                    new_row.append(InlineKeyboardButton(
                        "👎",
                        callback_data=f"disliked_{product_id}"  # Disabled
                    ))
                else:
                    new_row.append(button)
            new_buttons.append(new_row)
        
        await query.edit_message_reply_markup(
            reply_markup=InlineKeyboardMarkup(new_buttons)
        )
    except Exception as e:
        logger.warning(f"Could not update keyboard: {e}")


async def handle_dislike_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle 'Dislike' button click."""
    query = update.callback_query
    await query.answer("👎 Учту это в рекомендациях")
    
    # Parse callback data: "dislike_{product_id}"
    product_id = query.data.replace("dislike_", "")
    user_id = query.from_user.id
    
    # Save interaction
    await _save_interaction(context, query.from_user, product_id, "dislike")
    
    # Update button
    try:
        current_keyboard = query.message.reply_markup.inline_keyboard
        new_buttons = []
        for row in current_keyboard:
            new_row = []
            for button in row:
                if button.callback_data and button.callback_data.startswith("like_"):
                    new_row.append(InlineKeyboardButton(
                        "👍",
                        callback_data=f"liked_{product_id}"
                    ))
                elif button.callback_data and button.callback_data.startswith("dislike_"):
                    new_row.append(InlineKeyboardButton(
                        "👎 ✓",
                        callback_data=f"disliked_{product_id}"
                    ))
                else:
                    new_row.append(button)
            new_buttons.append(new_row)
        
        await query.edit_message_reply_markup(
            reply_markup=InlineKeyboardMarkup(new_buttons)
        )
    except Exception as e:
        logger.warning(f"Could not update keyboard: {e}")


async def handle_ordered_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle 'I Ordered' button click."""
    query = update.callback_query
    
    # Parse callback data: "ordered_{product_id}"
    product_id = query.data.replace("ordered_", "")
    user_id = query.from_user.id
    
    # Get tea name from message
    tea_name = _extract_tea_name(query.message)
    
    # Save order
    await _save_order(context, query.from_user, product_id)
    await _save_interaction(context, query.from_user, product_id, "order")
    
    await query.answer("✅ Добавлено в историю заказов!")
    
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
            InlineKeyboardButton("Оценю позже", callback_data=f"rate_{product_id}_later")
        ]
    ])
    
    # Update message with rating request
    await query.edit_message_reply_markup(reply_markup=keyboard)
    
    # Send confirmation message
    await query.message.reply_text(
        f"✅ *{tea_name}* добавлен в историю заказов!\n\n"
        "Оцените чай, когда попробуете:",
        parse_mode="Markdown"
    )


async def handle_rating_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle rating button click."""
    query = update.callback_query
    
    # Parse callback data: "rate_{product_id}_{rating}"
    parts = query.data.split("_")
    if len(parts) < 3:
        await query.answer("Ошибка")
        return
    
    product_id = parts[1]
    rating_str = parts[2]
    user_id = query.from_user.id
    
    if rating_str == "later":
        await query.answer("Хорошо, оцените позже!")
        # Remove rating buttons
        try:
            # Keep only the link button if present
            current_keyboard = query.message.reply_markup.inline_keyboard
            new_buttons = [
                row for row in current_keyboard
                if any(b.url for b in row)  # Keep rows with URL buttons
            ]
            if new_buttons:
                await query.edit_message_reply_markup(
                    reply_markup=InlineKeyboardMarkup(new_buttons)
                )
            else:
                await query.edit_message_reply_markup(reply_markup=None)
        except Exception:
            pass
        return
    
    # Parse rating
    try:
        rating = int(rating_str)
        if not 1 <= rating <= 5:
            raise ValueError("Invalid rating")
    except ValueError:
        await query.answer("Неверная оценка")
        return
    
    # Save rating
    await _save_rating(context, query.from_user, product_id, rating)
    
    # Rating emoji
    stars = "⭐" * rating
    await query.answer(f"Спасибо за оценку! {stars}")
    
    # Update message
    try:
        # Keep only the link button
        current_keyboard = query.message.reply_markup.inline_keyboard
        new_buttons = [
            row for row in current_keyboard
            if any(b.url for b in row)
        ]
        if new_buttons:
            await query.edit_message_reply_markup(
                reply_markup=InlineKeyboardMarkup(new_buttons)
            )
        else:
            await query.edit_message_reply_markup(reply_markup=None)
    except Exception:
        pass
    
    await query.message.reply_text(
        f"Спасибо за оценку {stars}!\n"
        "Учту это в следующих рекомендациях. 🍵"
    )


async def handle_add_order_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle add_order related callbacks."""
    query = update.callback_query
    data = query.data
    
    if data == "add_order_start":
        await query.answer()
        await query.message.reply_text(
            "📝 *Добавление заказа*\n\n"
            "Введите название чая, который вы заказывали:\n"
            "(или отправьте ссылку на чай с teashop.by)\n\n"
            "Для отмены введите /cancel",
            parse_mode="Markdown"
        )


async def handle_order_stats_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle order statistics callback."""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    # Get statistics
    stats = await _get_order_stats(context, query.from_user)
    
    response = "📊 *Ваша статистика:*\n\n"
    response += f"Всего заказов: {stats.get('total_orders', 0)}\n"
    response += f"Оценено: {stats.get('rated_orders', 0)}\n"
    
    if stats.get('average_rating'):
        response += f"Средняя оценка: {stats['average_rating']:.1f} ⭐\n"
    
    if stats.get('favorite_category'):
        response += f"\nЛюбимая категория: {stats['favorite_category']}\n"
    
    if stats.get('top_rated'):
        response += f"\n🏆 Лучший чай: {stats['top_rated']['name']} ({stats['top_rated']['rating']}⭐)"
    
    await query.message.reply_text(response, parse_mode="Markdown")


# Helper functions

def _extract_tea_name(message) -> str:
    """Extract tea name from message text/caption."""
    text = message.caption or message.text or ""
    
    # Try to extract name from markdown format "*Name*"
    import re
    match = re.search(r'\*([^*]+)\*', text)
    if match:
        return match.group(1)
    
    # Fallback: first line
    lines = text.split('\n')
    if lines:
        return lines[0].strip('🍵 ').strip()
    
    return "Чай"


def _get_user_service(context: ContextTypes.DEFAULT_TYPE) -> UserService:
    config = get_config()
    service = context.bot_data.get("user_service")
    if service is None:
        service = UserService(config)
        context.bot_data["user_service"] = service
    return service


async def _save_interaction(
    context: ContextTypes.DEFAULT_TYPE,
    telegram_user,
    product_id: str,
    action: str
) -> None:
    """Save user interaction to Databricks."""
    service = _get_user_service(context)
    await service.save_interaction(telegram_user, product_id, action)


async def _save_order(
    context: ContextTypes.DEFAULT_TYPE,
    telegram_user,
    product_id: str
) -> None:
    """Save order to Databricks."""
    service = _get_user_service(context)
    await service.save_order(telegram_user, product_id)


async def _save_rating(
    context: ContextTypes.DEFAULT_TYPE,
    telegram_user,
    product_id: str,
    rating: int
) -> None:
    """Save rating to Databricks."""
    service = _get_user_service(context)
    await service.save_rating(telegram_user, product_id, rating)


async def _get_order_stats(context: ContextTypes.DEFAULT_TYPE, telegram_user) -> dict:
    """Get order statistics for user."""
    service = _get_user_service(context)
    return await service.get_order_stats(telegram_user)
