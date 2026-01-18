"""
Start and help command handlers.
"""

import logging
from telegram import Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /start command.
    Greets the user and shows available commands.
    """
    user = update.effective_user
    first_name = user.first_name if user else "там"
    
    # Store language preference
    lang_code = user.language_code if user else "ru"
    context.user_data["lang_code"] = lang_code
    
    logger.info(f"User {user.id} ({user.username}) started the bot")
    
    greeting = (
        f"Привет, {first_name}! 👋\n\n"
        f"Я бот-помощник для выбора чая с сайта teashop.by 🍵\n\n"
        f"*Что я умею:*\n"
        f"• /search <запрос> — поиск чая\n"
        f"• /suggest — персонализированные рекомендации\n"
        f"• /my\\_orders — история заказов\n"
        f"• /help — полная справка\n\n"
        f"Попробуйте: /suggest зелёный чай с жасмином"
    )
    
    await update.message.reply_text(greeting, parse_mode="Markdown")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /help command.
    Shows detailed help about available commands.
    """
    help_text = (
        "🍵 *TeaBot — Помощник в выборе чая*\n\n"
        "*Основные команды:*\n"
        "/search <запрос> — поиск чая\n"
        "/suggest [предпочтения] — рекомендации\n\n"
        "*Управление заказами:*\n"
        "/my\\_orders — история заказов\n"
        "/add\\_order — добавить заказ вручную\n\n"
        "*Предпочтения:*\n"
        "/preferences — посмотреть/задать предпочтения\n\n"
        "*Примеры использования:*\n"
        "• /search пуэр\n"
        "• /search зелёный чай с жасмином\n"
        "• /suggest что-то бодрящее\n"
        "• /preferences category=green caffeine=low flavor=jasmine\n"
        "• /suggest (рекомендации по вашим предпочтениям)\n\n"
        "*Как работают рекомендации:*\n"
        "1. Нажимайте 👍/👎 на чаи\n"
        "2. Отмечайте заказы кнопкой 🛒 Заказал\n"
        "3. Ставьте оценки после дегустации\n\n"
        "Чем больше данных — тем лучше рекомендации! ⭐"
    )
    
    await update.message.reply_text(help_text, parse_mode="Markdown")
