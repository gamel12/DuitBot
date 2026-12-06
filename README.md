# DuitBot

Bot Telegram untuk mencatat pemasukan dan pengeluaran pribadi. Dibuat dengan Python, python-telegram-bot, dan SQLite.

## Fitur
- Catat pemasukan dan pengeluaran per pengguna (`/masuk`, `/keluar`)
- Cek saldo, riwayat 5 transaksi terakhir, dan ringkasan bulanan
- Menu tombol interaktif dan validasi nominal

## Perintah
| Perintah | Contoh |
|---|---|
| `/masuk <nominal> <keterangan>` | `/masuk 500000 uang saku` |
| `/keluar <nominal> <keterangan>` | `/keluar 15000 makan siang` |
| `/saldo` | total pemasukan, pengeluaran, saldo |
| `/riwayat` | 5 transaksi terakhir |
| `/ringkasan` | ringkasan bulan berjalan |

## Menjalankan
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # isi TELEGRAM_BOT_TOKEN dari @BotFather
python bot.py
```
Database `duitbot.db` dibuat otomatis saat bot pertama kali dijalankan.
