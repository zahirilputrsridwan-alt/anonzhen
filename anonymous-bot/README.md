# Anonymous Telegram Bot (Anonymous-Bot)

Proyek ini adalah Telegram Anonymous Bot sederhana untuk penggunaan pribadi, siap dijalankan di Termux.

Fitur singkat:
- Mengirim pesan anonim (teks, foto, video) ke pemilik tautan
- Balas anonim dari penerima ke pengirim asli
- Menyimpan catatan di SQLite

Persyaratan
- Python 3.12
- Termux (atau sistem Linux lain)

Instalasi (Termux)

1. Update paket dan install Python & git

   pkg update && pkg upgrade -y
   pkg install git python -y

2. Clone repo

   git clone https://github.com/zahirilputrsridwan-alt/anonzhen.git
   cd anonzhen/anonymous-bot

3. Pasang dependensi

   pip install -r requirements.txt

4. Salin file env dan isi token

   cp .env.example .env
   # Edit .env dan masukkan BOT_TOKEN dan ADMIN_ID

5. Jalankan bot

   python bot.py

Catatan
- Pastikan BOT_TOKEN diisi dengan token BotFather.
- Gunakan link berbentuk: https://t.me/BOT_USERNAME?start=USER_ID untuk mengirim pesan anonim ke USER_ID.

