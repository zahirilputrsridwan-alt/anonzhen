"""Handlers for /start and initial menus."""
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler

from keyboards.inline import main_start_keyboard, user_start_keyboard, owner_menu_keyboard
from utils.helpers import extract_start_payload


def start_router(app):
    """Register start handlers on application."""
    app.add_handler(CallbackQueryHandler(start_button_handler, pattern=r"^start_"))
    app.add_handler(CallbackQueryHandler(view_link_handler, pattern=r"^view_link$"))
    app.add_handler(CallbackQueryHandler(copy_link_handler, pattern=r"^copy_link$"))
    app.add_handler(CallbackQueryHandler(help_handler, pattern=r"^help$"))
    app.add_handler(CallbackQueryHandler(cancel_handler, pattern=r"^cancel$"))
    app.add_handler(CallbackQueryHandler(start_from_link_handler, pattern=r"^open_link:"))


async def start_from_link_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """When a user presses inline start from within the bot (rare), handle opening as if /start=..."""
    await start_button_handler(update, context)


async def start_button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Generic handler when user opened bot via link (CallbackQuery with data start_).

    We expect callback_data in format: start_{receiver_id} or open_link:{receiver_id}
    """
    query = update.callback_query
    await query.answer()
    data = query.data or ""
    # parse receiver id
    if data.startswith("open_link:"):
        receiver_id = data.split(":", 1)[1]
    elif data.startswith("start_"):
        receiver_id = data.split("start_", 1)[1]
    else:
        await query.edit_message_text("Terjadi kesalahan: data tidak valid.")
        return

    # Show initial anonymous menu
    text = "Kirimkan saya pesan anonim atau hadiah:"
    kb = user_start_keyboard(receiver_id)
    try:
        await query.edit_message_text(text, reply_markup=kb)
    except Exception:
        await query.message.reply_text(text, reply_markup=kb)


async def view_link_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    bot = context.bot
    me = await bot.get_me()
    user = query.from_user
    link = f"https://t.me/{me.username}?start={user.id}"
    await query.message.reply_text(f"Tautan anonim Anda:\n{link}")


async def copy_link_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    bot = context.bot
    me = await bot.get_me()
    user = query.from_user
    link = f"https://t.me/{me.username}?start={user.id}"
    # For simplicity we send the link so user can copy it
    await query.message.reply_text(f"Silakan salin tautan berikut:\n{link}")


async def help_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    text = (
        "Bantuan:\n\n" "Gunakan link anonim Anda untuk menerima pesan anonim.\n"
        "Contoh: https://t.me/BOT_USERNAME?start=USER_ID\n\n"
        "Fitur yang tersedia: teks, foto, video, dan balas anonim."
    )
    await query.message.reply_text(text)


async def cancel_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("Dibatalkan.")

