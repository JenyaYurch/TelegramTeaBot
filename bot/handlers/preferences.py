"""
Preferences command handler.
Allows users to view and update their tea preferences.
"""

import logging
from typing import Dict

from telegram import Update
from telegram.ext import ContextTypes

from bot.config import get_config
from bot.services.user_service import UserService
from bot.utils.rate_limiter import rate_limiter
from bot.utils.security import InputValidator

logger = logging.getLogger(__name__)


async def preferences_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /preferences command.

    Usage:
      /preferences
      /preferences show
      /preferences clear
      /preferences category=green caffeine=low flavor=jasmine
    """
    user = update.effective_user
    user_id = str(user.id)

    allowed, error_msg = rate_limiter.is_allowed(user_id)
    if not allowed:
        await update.message.reply_text(f"⏳ {error_msg}")
        return

    args = context.args or []
    if not args or (len(args) == 1 and args[0].lower() in {"show", "view"}):
        await _show_preferences(update, context)
        return

    if len(args) == 1 and args[0].lower() == "clear":
        await _clear_preferences(update, context)
        return

    # Parse key=value pairs
    prefs = _parse_preferences_args(args)
    if not prefs:
        await update.message.reply_text(
            "❌ Неверный формат. Используйте:\n"
            "/preferences category=green caffeine=low flavor=jasmine"
        )
        return

    await _update_preferences(update, context, prefs)


def _parse_preferences_args(args: list[str]) -> Dict[str, str]:
    """Parse key=value pairs from command args."""
    prefs: Dict[str, str] = {}
    for arg in args:
        if "=" not in arg:
            continue
        key, value = arg.split("=", 1)
        key = InputValidator.sanitize_text(key.strip(), max_length=50)
        value = InputValidator.sanitize_text(value.strip(), max_length=100)
        if key and value:
            prefs[key] = value
    return prefs


def _get_user_service(context: ContextTypes.DEFAULT_TYPE) -> UserService:
    config = get_config()
    service = context.bot_data.get("user_service")
    if service is None:
        service = UserService(config)
        context.bot_data["user_service"] = service
    return service


async def _show_preferences(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    service = _get_user_service(context)
    prefs = await service.get_preferences(update.effective_user)

    if not prefs:
        await update.message.reply_text(
            "У вас пока нет сохранённых предпочтений.\n\n"
            "Пример:\n"
            "/preferences category=green caffeine=low flavor=jasmine"
        )
        return

    lines = [f"• {k}: {v}" for k, v in prefs.items()]
    text = "Ваши предпочтения:\n" + "\n".join(lines)
    await update.message.reply_text(text)


async def _clear_preferences(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    service = _get_user_service(context)
    await service.update_preferences(update.effective_user, {})
    await update.message.reply_text("✅ Предпочтения очищены.")


async def _update_preferences(update: Update, context: ContextTypes.DEFAULT_TYPE, prefs: Dict[str, str]) -> None:
    service = _get_user_service(context)
    await service.update_preferences(update.effective_user, prefs)

    lines = [f"• {k}: {v}" for k, v in prefs.items()]
    text = "✅ Сохранил предпочтения:\n" + "\n".join(lines)
    await update.message.reply_text(text)
