"""
storage.py  -  [Anggota 1] Project Lead, Penyimpanan Data & Integrasi

Isi file:
  A. Tampilan bersama  : warna, judul, pesan sukses/gagal, format tanggal
  B. Penyimpanan data  : load_jadwal(), save_jadwal(jadwal)
  C. Validasi input    : validasi_tanggal(teks), validasi_jam(teks)
  D. Bantuan input     : minta_tanggal(), minta_jam(), minta_angka(), tanya_ya_tidak()
"""

import json
import os
import sys
from datetime import datetime

# jadwal.json selalu disimpan di folder yang sama dengan program ini,
# walaupun program dijalankan dari folder lain.
FOLDER_PROGRAM = os.path.dirname(os.path.abspath(__file__))
NAMA_FILE = os.path.join(FOLDER_PROGRAM, "jadwal.json")


# =====================================================================
# A. TAMPILAN BERSAMA (dipakai oleh semua modul)
# =====================================================================

LEBAR = 60
NAMA_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
NAMA_BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
              "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]

# Warna hanya dipakai di terminal asli (IDLE tidak mendukung kode warna).
PAKAI_WARNA = sys.stdout.isatty() and "idlelib" not in sys.modules
if PAKAI_WARNA and os.name == "nt":
    os.system("")  # mengaktifkan kode warna di terminal Windows


def warnai(teks, kode):
    """Membungkus teks dengan kode warna ANSI. Contoh kode: "32" = hijau."""
    if PAKAI_WARNA:
        return "\033[" + kode + "m" + teks + "\033[0m"
    return teks


def tampilkan_judul(teks):
    print()
    print(warnai("═" * LEBAR, "36"))
    print(warnai(teks.center(LEBAR), "1;36"))
    print(warnai("═" * LEBAR, "36"))


def pesan_sukses(teks):
    print(warnai("  [OK] " + teks, "32"))


def pesan_gagal(teks):
    print(warnai("  [X]  " + teks, "31"))


def pesan_info(teks):
    print(warnai("  [!]  " + teks, "33"))


def format_tanggal(teks_tanggal):
    """Mengubah "2026-12-10" menjadi "Kamis, 10 Des 2026"."""
    tanggal = datetime.strptime(teks_tanggal, "%Y-%m-%d")
    hari = NAMA_HARI[tanggal.weekday()]
    bulan = NAMA_BULAN[tanggal.month - 1]
    return f"{hari}, {tanggal.day:02d} {bulan} {tanggal.year}"


# =====================================================================
# B. PENYIMPANAN DATA
# =====================================================================

def amankan_file_rusak():
    """Mengganti nama file yang rusak agar isinya tidak tertimpa."""
    waktu = datetime.now().strftime("%Y%m%d_%H%M%S")
    nama_cadangan = os.path.join(FOLDER_PROGRAM, f"jadwal_rusak_{waktu}.json")
    os.replace(NAMA_FILE, nama_cadangan)
    pesan_info("File jadwal.json rusak. Isinya diamankan ke:")
    print("       " + nama_cadangan)


def load_jadwal():
    """Membaca jadwal.json dan mengembalikannya sebagai dictionary."""
    try:
        with open(NAMA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return {}  # program baru pertama kali dijalankan
    except (json.JSONDecodeError, UnicodeDecodeError):
        amankan_file_rusak()
        return {}

    if not isinstance(data, dict):
        amankan_file_rusak()
        return {}
    return data


def save_jadwal(jadwal):
    """Menulis seluruh isi dictionary jadwal ke jadwal.json."""
    # Tulis ke file sementara dulu, baru ganti file asli. Kalau program
    # mati di tengah penulisan, data lama tetap utuh.
    file_sementara = NAMA_FILE + ".tmp"
    with open(file_sementara, "w", encoding="utf-8") as file:
        json.dump(jadwal, file, indent=4, ensure_ascii=False)
    os.replace(file_sementara, NAMA_FILE)


# =====================================================================
# C. VALIDASI FORMAT INPUT
# =====================================================================

def validasi_tanggal(teks):
    """True jika teks adalah tanggal asli berformat persis YYYY-MM-DD."""
    try:
        hasil = datetime.strptime(teks, "%Y-%m-%d")
    except ValueError:
        return False  # contoh: 2026-02-30 atau "besok"
    # strptime masih menerima "2026-1-5", jadi formatnya dicocokkan lagi.
    return hasil.strftime("%Y-%m-%d") == teks


def validasi_jam(teks):
    """True jika teks adalah jam asli berformat persis HH:MM (24 jam)."""
    try:
        hasil = datetime.strptime(teks, "%H:%M")
    except ValueError:
        return False  # contoh: 25:99
    # "8:00" harus ditolak, karena sebagai teks "8:00" > "10:00".
    return hasil.strftime("%H:%M") == teks


# =====================================================================
# D. BANTUAN INPUT (mengulang pertanyaan sampai jawabannya benar)
#    Jika pengguna hanya menekan Enter, hasilnya None (artinya batal).
# =====================================================================

def minta_tanggal(pesan="  Tanggal (YYYY-MM-DD)   : "):
    while True:
        teks = input(pesan).strip()
        if teks == "":
            return None
        if validasi_tanggal(teks):
            return teks
        pesan_gagal("Tanggal tidak valid. Contoh yang benar: 2026-12-10")


def minta_jam(pesan):
    while True:
        teks = input(pesan).strip()
        if teks == "":
            return None
        if validasi_jam(teks):
            return teks
        pesan_gagal("Jam tidak valid. Pakai format HH:MM, contoh: 08:00")


def minta_angka(pesan, minimal, maksimal):
    while True:
        teks = input(pesan).strip()
        if teks == "":
            return None
        try:
            angka = int(teks)
        except ValueError:
            pesan_gagal("Masukkan angka, bukan huruf atau simbol.")
            continue
        if minimal <= angka <= maksimal:
            return angka
        pesan_gagal(f"Angka harus antara {minimal} sampai {maksimal}.")


def tanya_ya_tidak(pesan):
    return input(pesan).strip().lower() == "y"
