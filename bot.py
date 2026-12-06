import os
import sqlite3
import logging
from datetime import datetime

from dotenv import load_dotenv
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# 1. KONFIGURASI
logging.basicConfig(level=logging.INFO)
load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
DB_NAME = "duitbot.db"

# 2. DATABASE
def siapkan_database():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transaksi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                jenis TEXT NOT NULL,
                jumlah INTEGER NOT NULL,
                keterangan TEXT NOT NULL,
                waktu TEXT NOT NULL
            )
        """)


# 3. FUNGSI BANTUAN
def rupiah(jumlah):
    return "Rp" + f"{jumlah:,}".replace(",", ".")


def simpan_transaksi(user_id, jenis, jumlah, keterangan):
    waktu = datetime.now().strftime("%d-%m-%Y %H:%M")

    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            """
            INSERT INTO transaksi
            (user_id, jenis, jumlah, keterangan, waktu)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, jenis, jumlah, keterangan, waktu),
        )

    return waktu

# 4. MENU TOMBOL
def buat_menu():
    keyboard = [
        ["💰 Catat Pemasukan", "💸 Catat Pengeluaran"],
        ["📊 Cek Saldo", "📜 Riwayat Transaksi"],
        ["❓ Bantuan"],
    ]

    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        is_persistent=True,
        input_field_placeholder="Pilih menu DuitBot..."
    )


# 5. PERINTAH START
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        ["💰 Catat Pemasukan", "💸 Catat Pengeluaran"],
        ["📊 Cek Saldo", "📜 Riwayat Transaksi"],
        ["❓ Bantuan"],
    ]

    menu = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        one_time_keyboard=False,
        input_field_placeholder="Pilih menu DuitBot..."
    )

    await update.effective_message.reply_text(
        "Halo! 👋 Selamat datang di DuitBot!\n\n"
        "Aku siap membantu mencatat keuanganmu.\n\n"
        "Silakan pilih tombol menu di bawah ini 💰",
        reply_markup=menu
    )


# 6. PERINTAH HELP
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pesan = (
        "📖 PANDUAN DUITBOT\n\n"
        "💰 Pemasukan:\n"
        "/masuk 500000 uang saku\n\n"
        "💸 Pengeluaran:\n"
        "/keluar 15000 makan siang\n\n"
        "📊 Saldo: /saldo\n"
        "📜 Riwayat: /riwayat\n\n"
        "Masukkan nominal sebagai angka tanpa titik."
    )

    await update.effective_message.reply_text(
        pesan,
        reply_markup=buat_menu()
    )


# 7. CATAT PEMASUKAN DAN PENGELUARAN
async def catat_transaksi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Pastikan nominal dan keterangan diisi
    if len(context.args) < 2:
        await update.effective_message.reply_text(
            "Format belum benar.\n\n"
            "Pemasukan: /masuk nominal keterangan\n"
            "Pengeluaran: /keluar nominal keterangan\n\n"
            "Contoh:\n"
            "/masuk 2500000 bulanan\n"
            "/keluar 15000 beli makan"
        )
        return

    # Ambil nominal tanpa batas 
    try:
        jumlah = int(context.args[0])
    except ValueError:
        await update.effective_message.reply_text(
            "Nominal harus berupa angka bulat.\n"
            "Contoh: /masuk 2000000 bulanan"
        )
        return

    # Nominal harus positif
    if jumlah <= 0:
        await update.effective_message.reply_text(
            "Nominal harus lebih dari 0."
        )
        return

    # Tentukan jenis transaksi
    perintah = update.effective_message.text.split()[0]
    jenis = "masuk" if perintah.startswith("/masuk") else "keluar"

    # Gabungkan keterangan
    keterangan = " ".join(context.args[1:])

    # Simpan ke database yang sudah ada
    user_id = update.effective_user.id
    simpan_transaksi(user_id, jenis, jumlah, keterangan)

    # Konfirmasi transaksi
    await update.effective_message.reply_text(
        f"Transaksi berhasil dicatat!\n\n"
        f"Jenis: {jenis.capitalize()}\n"
        f"Nominal: Rp{jumlah:,}\n"
        f"Keterangan: {keterangan}".replace(",", ".")
    )

# 8. CEK SALDO
async def saldo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    with sqlite3.connect(DB_NAME) as conn:
        hasil = conn.execute(
            """
            SELECT
                COALESCE(SUM(CASE WHEN jenis = 'masuk'
                    THEN jumlah ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN jenis = 'keluar'
                    THEN jumlah ELSE 0 END), 0)
            FROM transaksi
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()

    pemasukan, pengeluaran = hasil
    total = pemasukan - pengeluaran

    await update.effective_message.reply_text(
        "💰 RINGKASAN KEUANGAN\n\n"
        f"Total pemasukan: {rupiah(pemasukan)}\n"
        f"Total pengeluaran: {rupiah(pengeluaran)}\n"
        f"Saldo bersih: {rupiah(total)}",
        reply_markup=buat_menu()
    )


# Ringkasan keuangan
async def ringkasan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from datetime import datetime

    user_id = update.effective_user.id
    bulan_ini = datetime.now().strftime("%m-%Y")

    with sqlite3.connect(DB_NAME) as conn:
        hasil = conn.execute(
            """
            SELECT
                COALESCE(SUM(CASE WHEN jenis = 'masuk'
                    THEN jumlah ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN jenis = 'keluar'
                    THEN jumlah ELSE 0 END), 0)
            FROM transaksi
            WHERE user_id = ?
                AND substr(waktu, 4, 7) = ?
            """,
            (user_id, bulan_ini),
        ).fetchone()

    pemasukan, pengeluaran = hasil
    saldo_bersih = pemasukan - pengeluaran

    if pemasukan > 0:
        persentase = pengeluaran / pemasukan * 100
    else:
        persentase = 0

    await update.effective_message.reply_text(
        "📊 RINGKASAN BULANAN\n\n"
        f"📅 Periode: {datetime.now().strftime('%B %Y')}\n\n"
        f"💵 Pemasukan: {rupiah(pemasukan)}\n"
        f"💸 Pengeluaran: {rupiah(pengeluaran)}\n"
        f"💰 Saldo bersih: {rupiah(saldo_bersih)}\n"
        f"📈 Persentase pengeluaran: {persentase:.1f}%\n",
        reply_markup=buat_menu()
    )

# 9. RIWAYAT TRANSAKSI
async def riwayat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    with sqlite3.connect(DB_NAME) as conn:
        data = conn.execute(
            """
            SELECT jenis, jumlah, keterangan, waktu
            FROM transaksi
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 5
            """,
            (user_id,),
        ).fetchall()

    if not data:
        await update.effective_message.reply_text(
            "Belum ada transaksi. Yuk, catat transaksi pertamamu!",
            reply_markup=buat_menu()
        )
        return

    pesan = "📋 RIWAYAT TRANSAKSI\n\n"

    for jenis, jumlah, keterangan, waktu in data:
        tanda = "+" if jenis == "masuk" else "-"
        pesan += (
            f"{tanda}{rupiah(jumlah)} — {keterangan}\n"
            f"{waktu}\n\n"
        )

    await update.effective_message.reply_text(
        pesan,
        reply_markup=buat_menu()
    )


# 10. TOMBOL MENU
async def menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    teks = update.effective_message.text

    if teks == "💰 Catat Pemasukan":
        pesan = (
            "💰 CATAT PEMASUKAN\n\n"
            "Ketik contoh berikut di chat:\n"
            "/masuk 500000 uang saku"
        )
        await update.effective_message.reply_text(
            pesan, reply_markup=buat_menu()
        )

    elif teks == "💸 Catat Pengeluaran":
        pesan = (
            "💸 CATAT PENGELUARAN\n\n"
            "Ketik contoh berikut di chat:\n"
            "/keluar 15000 makan siang"
        )
        await update.effective_message.reply_text(
            pesan, reply_markup=buat_menu()
        )

    elif teks == "📊 Cek Saldo":
        await saldo(update, context)

    elif teks == "📜 Riwayat Transaksi":
        await riwayat(update, context)

    elif teks == "❓ Bantuan":
        await help_command(update, context)

    else:
        await update.effective_message.reply_text(
            "Aku belum mengenali pesan itu 😊\n"
            "Silakan pilih tombol menu atau ketik /help.",
            reply_markup=buat_menu()
        )


# 11. MENJALANKAN BOT
def main():
    if not TOKEN:
        raise ValueError("Token tidak ditemukan. Periksa file .env.")

    siapkan_database()

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("masuk", catat_transaksi))
    app.add_handler(CommandHandler("keluar", catat_transaksi))
    app.add_handler(CommandHandler("saldo", saldo))
    app.add_handler(CommandHandler("riwayat", riwayat))
    app.add_handler(CommandHandler("ringkasan", ringkasan))


    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            menu_handler
        )
    )

    print("DuitBot berjalan dengan database SQLite!")
    app.run_polling()


if __name__ == "__main__":
    main()
