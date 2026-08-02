from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def user_start_keyboard(receiver_id: int | str):
    buttons = [
        [InlineKeyboardButton("✉️ Kirim Pesan Anonim", callback_data=f"anon_start:{receiver_id}")],
        [InlineKeyboardButton("🎁 Kirim Hadiah Anonim", callback_data="feature_soon")],
    ]
    return InlineKeyboardMarkup(buttons)


def main_start_keyboard():
    # For /start without payload
    buttons = [
        [InlineKeyboardButton("🔗 Salin Tautan", callback_data="copy_link"), InlineKeyboardButton("📩 Lihat Tautan", callback_data="view_link")],
        [InlineKeyboardButton("ℹ️ Bantuan", callback_data="help")],
    ]
    return InlineKeyboardMarkup(buttons)


def type_selection_keyboard(receiver_id: int | str):
    buttons = [
        [InlineKeyboardButton("💬 Kirim Teks", callback_data=f"anon_type:text:{receiver_id}")],
        [InlineKeyboardButton("📷 Kirim Foto", callback_data=f"anon_type:photo:{receiver_id}")],
        [InlineKeyboardButton("🎥 Kirim Video", callback_data=f"anon_type:video:{receiver_id}")],
        [InlineKeyboardButton("❌ Batal", callback_data="cancel")],
    ]
    return InlineKeyboardMarkup(buttons)

