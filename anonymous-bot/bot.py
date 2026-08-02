"""Anonymous Telegram Bot

Simple anonymous messaging bot using python-telegram-bot v22+, async and SQLite.

Repository: zahirilputrsridwan-alt/anonzhen
"""

import asyncio
import logging
from pathlib import Path

from telegram import __version__ as ptb_version
from telegram.ext import ApplicationBuilder

from utils.logger import setup_logging
from config import BOT_TOKEN, DATABASE_PATH
from database import Database

# Handlers
from handlers.start import start_router
from handlers.anonymous import anonymous_router
from handlers.reply import reply_router
from handlers.admin import admin_router


async def main() -> None:
    """Start the bot application."""
    setup_logging()
    logging.info("Starting Anonymous Bot (python-telegram-bot %s)", ptb_version)

    if not BOT_TOKEN:
        logging.error("BOT_TOKEN is not set. Please fill .env file based on .env.example")
        return

    # Ensure data directory exists
    Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)

    # Initialize DB
    db = Database(DATABASE_PATH)
    await db.setup()

    # Build application
    app = ApplicationBuilder().token(BOT_TOKEN).concurrent_updates(True).build()

    # Inject database into bot application for handlers to use
    app.bot_data["db"] = db

    # Register routers/handlers (each router is an add_to_application function)
    start_router(app)
    anonymous_router(app)
    reply_router(app)
    admin_router(app)

    # Run the bot until Ctrl-C
    logging.info("Bot is up. Press Ctrl-C to stop.")
    await app.run_polling()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot stopped by user")
