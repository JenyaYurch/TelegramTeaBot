import logging
import os
import json
from typing import Final, Dict

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from apps.bot.handlers.search import search_command
from core.db import create_engine_from_env, test_connection


LOG_LEVEL: Final[int] = int(os.getenv("LOG_LEVEL", "20"))  # INFO default
logging.basicConfig(
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    level=LOG_LEVEL,
)
logger = logging.getLogger(__name__)


def load_locale(lang_code: str) -> Dict[str, str]:
    # Map Telegram language codes to our locales
    code = (lang_code or "en").lower()
    if code.startswith("ru"):
        fname = "apps/bot/localization/ru.json"
    else:
        fname = "apps/bot/localization/en.json"
    with open(fname, "r", encoding="utf-8") as f:
        return json.load(f)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command. Detect and store language in memory."""
    user = update.effective_user
    lang_code = (user.language_code if user else None) or "en"
    context.user_data["lang_code"] = lang_code
    locale = load_locale(lang_code)
    first_name = user.first_name if user else "there"
    greeting = locale["start_greeting"].format(name=first_name)
    await update.message.reply_text(greeting)


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help command with localization."""
    lang_code = context.user_data.get("lang_code", "en")
    locale = load_locale(lang_code)
    await update.message.reply_text(locale["help_text"])


def get_token() -> str:
    token = os.getenv("TELEGRAM_TOKEN")
    if not token:
        raise RuntimeError(
            "TELEGRAM_TOKEN is not set. Please provide it in your environment or .env file."
        )
    return token


def main() -> None:
    token = get_token()

    # Test DB connection at startup (logs only)
    try:
        engine = create_engine_from_env()
        db_ver = test_connection(engine)
        logger.info("Connected to DB: %s", db_ver)
    except Exception as exc:
        logger.warning("DB connection test failed: %s", exc)
    app = Application.builder().token(token).build()

    # Register command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("search", search_command))

    logger.info("Starting bot polling...")
    app.run_polling(close_loop=False)


if __name__ == "__main__":
    main()


