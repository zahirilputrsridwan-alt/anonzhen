"""Simple admin handlers (optional)."""
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler

from config import ADMIN_ID


def admin_router(app):
    # Basic admin command /stats
    app.add_handler(CommandHandler("stats", stats_handler))


async def stats_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if ADMIN_ID and user.id != ADMIN_ID:
        return
    db = context.bot_data.get("db")
    # Very simple: count users/messages
    cursor = await db._conn.execute("SELECT COUNT(*) FROM users")
    users_count = (await cursor.fetchone())[0]
    cursor = await db._conn.execute("SELECT COUNT(*) FROM messages")
    messages_count = (await cursor.fetchone())[0]
    await update.message.reply_text(f"Users: {users_count}\nMessages: {messages_count}")
