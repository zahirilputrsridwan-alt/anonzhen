"""Handlers to create anonymous messages (text/photo/video)."""
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, Message
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters, CallbackQueryHandler

from states.anonymous import CHOOSING_TYPE, SENDING_TEXT, SENDING_PHOTO, SENDING_VIDEO
from keyboards.inline import type_selection_keyboard, initial_user_keyboard


def anonymous_router(app):
    """Register anonymous conversation handlers."""
    conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(choose_type_handler, pattern=r"^anon_start:")],
        states={
            CHOOSING_TYPE: [CallbackQueryHandler(type_selected_handler, pattern=r"^anon_type:")],
            SENDING_TEXT: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_text_handler)],
            SENDING_PHOTO: [MessageHandler(filters.PHOTO & ~filters.COMMAND, receive_photo_handler)],
            SENDING_VIDEO: [MessageHandler(filters.VIDEO & ~filters.COMMAND, receive_video_handler)],
        },
        fallbacks=[CallbackQueryHandler(cancel_handler, pattern=r"^cancel$")],
        per_chat=False,
        per_user=True,
    )
    app.add_handler(conv)


async def choose_type_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data.split(":", 1)
    if len(data) != 2:
        await query.edit_message_text("Data tidak valid")
        return ConversationHandler.END
    receiver_id = data[1]
    # Save receiver in user_data
    context.user_data["receiver_id"] = int(receiver_id)

    await query.edit_message_text("Pilih jenis pesan yang ingin dikirim.", reply_markup=type_selection_keyboard(receiver_id))
    return CHOOSING_TYPE


async def type_selected_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    payload = query.data.split(":")
    # Format: anon_type:{kind}:{receiver_id}
    if len(payload) < 3:
        await query.edit_message_text("Data tidak valid")
        return ConversationHandler.END
    kind = payload[1]
    receiver_id = int(payload[2])
    context.user_data["receiver_id"] = receiver_id

    if kind == "text":
        await query.edit_message_text("Silakan kirim pesan anonim.")
        return SENDING_TEXT
    elif kind == "photo":
        await query.edit_message_text("Silakan kirim foto Anda. Caption (opsional) akan diteruskan.")
        return SENDING_PHOTO
    elif kind == "video":
        await query.edit_message_text("Silakan kirim video Anda. Caption (opsional) akan diteruskan.")
        return SENDING_VIDEO
    else:
        await query.edit_message_text("Jenis tidak dikenali.")
        return ConversationHandler.END


async def receive_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text
    receiver_id = context.user_data.get("receiver_id")
    db = context.bot_data.get("db")

    # Save message
    message_id = await db.save_message(sender_id=user.id, receiver_id=receiver_id, message_type="text", content=text)

    # Forward to receiver
    sent = await context.bot.send_message(
        chat_id=receiver_id,
        text=f"📩 Pesan Anonim Baru\n\n💬\n\n{text}",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("💬 Balas Anonim", callback_data=f"reply_to:{message_id}")]]),
    )

    await db.update_telegram_message_id(message_id, sent.message_id)

    await update.message.reply_text("Pesan anonim telah dikirim.")
    return ConversationHandler.END


async def receive_photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    photo = update.message.photo[-1]
    caption = update.message.caption or ""
    receiver_id = context.user_data.get("receiver_id")
    db = context.bot_data.get("db")

    # Save message with file_id
    message_id = await db.save_message(sender_id=user.id, receiver_id=receiver_id, message_type="photo", content=caption, file_id=photo.file_id)

    # Send to receiver
    sent = await context.bot.send_photo(
        chat_id=receiver_id,
        photo=photo.file_id,
        caption=f"📷 Foto Anonim\n\nCaption:\n{caption}",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("💬 Balas Anonim", callback_data=f"reply_to:{message_id}")]]),
    )

    await db.update_telegram_message_id(message_id, sent.message_id)

    await update.message.reply_text("Foto anonim telah dikirim.")
    return ConversationHandler.END


async def receive_video_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    video = update.message.video
    caption = update.message.caption or ""
    receiver_id = context.user_data.get("receiver_id")
    db = context.bot_data.get("db")

    # Save message with file_id
    message_id = await db.save_message(sender_id=user.id, receiver_id=receiver_id, message_type="video", content=caption, file_id=video.file_id)

    # Send to receiver
    sent = await context.bot.send_video(
        chat_id=receiver_id,
        video=video.file_id,
        caption=f"🎥 Video Anonim\n\nCaption:\n{caption}",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("💬 Balas Anonim", callback_data=f"reply_to:{message_id}")]]),
    )

    await db.update_telegram_message_id(message_id, sent.message_id)

    await update.message.reply_text("Video anonim telah dikirim.")
    return ConversationHandler.END


async def cancel_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("Dibatalkan.")
    return ConversationHandler.END

