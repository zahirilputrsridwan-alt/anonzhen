"""Handlers for owner to reply anonymously to senders."""
from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler, CallbackQueryHandler, MessageHandler, filters

from states.anonymous import REPLYING


def reply_router(app):
    conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(init_reply_handler, pattern=r"^reply_to:")],
        states={REPLYING: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_reply_handler)]},
        fallbacks=[],
        per_chat=False,
        per_user=True,
    )
    app.add_handler(conv)


async def init_reply_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data.split(":", 1)
    if len(data) != 2:
        await query.edit_message_text("Data tidak valid")
        return ConversationHandler.END
    message_id = int(data[1])
    db = context.bot_data.get("db")
    row = await db.get_message(message_id)
    if not row:
        await query.edit_message_text("Pesan tidak ditemukan di database.")
        return ConversationHandler.END

    # row indices: (id, sender_id, receiver_id, ...)
    _, sender_id, receiver_id, *_ = row
    # Ensure only the intended receiver can reply
    if query.from_user.id != receiver_id:
        await query.answer("Anda tidak berhak membalas pesan ini.", show_alert=True)
        return ConversationHandler.END

    # Ask for reply
    context.user_data["reply_message_id"] = message_id
    await query.message.reply_text("Ketik balasan Anda.")
    return REPLYING


async def receive_reply_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text
    db = context.bot_data.get("db")
    message_id = context.user_data.get("reply_message_id")
    if not message_id:
        await update.message.reply_text("Terjadi kesalahan: tidak ada pesan untuk dibalas.")
        return ConversationHandler.END

    row = await db.get_message(message_id)
    if not row:
        await update.message.reply_text("Pesan asli tidak ditemukan.")
        return ConversationHandler.END

    _, sender_id, receiver_id, *_ = row

    # Send reply to original sender
    sent = await context.bot.send_message(chat_id=sender_id, text=f"📩 Balasan Anonim\n\n{text}")

    # Save reply in DB (reply_to points to original message id)
    await db.save_message(sender_id=user.id, receiver_id=sender_id, message_type="text", content=text, reply_to=message_id, telegram_message_id=sent.message_id)

    await update.message.reply_text("Balasan anonim telah dikirim.")
    return ConversationHandler.END

