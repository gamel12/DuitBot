import sqlite3
from datetime import datetime

DB_NAME = "duitbot.db"


def siapkan_database():
    """Membuat tabel transaksi jika belum tersedia."""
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


def tambah_transaksi(user_id, jenis, jumlah, keterangan):
    """Menyimpan satu transaksi ke database."""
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


def ringkasan_saldo(user_id):
    """Menghitung total pemasukan dan pengeluaran pengguna."""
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

    return pemasukan, pengeluaran, pemasukan - pengeluaran


def ambil_riwayat(user_id, batas=5):
    """Mengambil transaksi terbaru pengguna."""
    with sqlite3.connect(DB_NAME) as conn:
        return conn.execute(
            """
            SELECT jenis, jumlah, keterangan, waktu
            FROM transaksi
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, batas),
        ).fetchall()


def rupiah(jumlah):
    """Mengubah angka menjadi format Rupiah."""
    return "Rp" + f"{jumlah:,}".replace(",", ".")
