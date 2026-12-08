"""
fitur_pencarian.py  -  [Anggota 3] Algoritma Pencari Waktu Luang

Isi file:
  temukan_hari_kosong() : algoritma counter untuk N hari kosong beruntun
  temukan_jam_kosong()  : algoritma cek jam luang per tanggal
  cari_hari_kosong()    : input + tampilan untuk pencarian hari
  cari_jam_kosong()     : input + tampilan untuk pencarian jam
"""

from datetime import datetime, timedelta

from storage import (tampilkan_judul, pesan_sukses, pesan_gagal, pesan_info,
                     format_tanggal, minta_jam, minta_angka, tanya_ya_tidak)

HARI_PER_BULAN = 30
MAKS_HARI = 3650          # batas aman: sekitar 10 tahun ke depan
BARIS_PER_TAMPILAN = 15   # hasil panjang tidak langsung ditumpahkan semua


# =====================================================================
# ALGORITMA (hanya menghitung, tanpa input/print)
# =====================================================================

def temukan_hari_kosong(jadwal, rentang, target, awal_pencarian):
    """
    Mencari semua rentang berisi `target` hari kosong berturut-turut.
    Mengembalikan list berisi pasangan (tanggal_awal, tanggal_akhir).
    """
    hasil = []
    counter = 0  # banyaknya hari kosong beruntun sampai tanggal ini

    for i in range(rentang):
        tanggal = awal_pencarian + timedelta(days=i)
        kunci = tanggal.strftime("%Y-%m-%d")

        if not jadwal.get(kunci):  # tanggal tidak ada ATAU list-nya kosong
            counter += 1
        else:
            counter = 0            # rentetan putus karena ada kegiatan

        if counter >= target:
            tanggal_awal = tanggal - timedelta(days=target - 1)
            hasil.append((tanggal_awal.strftime("%Y-%m-%d"), kunci))

    return hasil


def jam_tersedia(daftar_kegiatan, mulai, selesai):
    """True jika tidak ada kegiatan yang memakai jam mulai-selesai."""
    for item in daftar_kegiatan:
        if item["harian"]:
            return False
        if mulai < item["selesai"] and selesai > item["mulai"]:
            return False  # beririsan
    return True


def temukan_jam_kosong(jadwal, rentang, mulai, selesai, awal_pencarian):
    """
    Mencari tanggal yang jam mulai-selesai-nya masih luang.
    Mengembalikan list berisi pasangan (tanggal, keterangan).
    """
    hasil = []

    for i in range(rentang):
        tanggal = awal_pencarian + timedelta(days=i)
        kunci = tanggal.strftime("%Y-%m-%d")
        daftar = jadwal.get(kunci, [])

        if len(daftar) == 0:
            hasil.append((kunci, "kosong seharian"))
        elif jam_tersedia(daftar, mulai, selesai):
            hasil.append((kunci, f"ada {len(daftar)} kegiatan di jam lain"))

    return hasil


# =====================================================================
# BANTUAN INPUT & TAMPILAN
# =====================================================================

def minta_rentang():
    """Menanyakan rentang pencarian. Mengembalikan jumlah hari atau None."""
    print("\n  Rentang pencarian ke depan:")
    print("    1. 1 bulan  (30 hari)")
    print("    2. 2 bulan  (60 hari)")
    print("    3. Beberapa bulan (isi sendiri)")
    print("    4. Jumlah hari bebas")
    pilihan = minta_angka("  Pilih (1-4)            : ", 1, 4)

    if pilihan == 1:
        return HARI_PER_BULAN
    if pilihan == 2:
        return 2 * HARI_PER_BULAN
    if pilihan == 3:
        bulan = minta_angka("  Berapa bulan?          : ",
                            1, MAKS_HARI // HARI_PER_BULAN)
        if bulan is None:
            return None
        return bulan * HARI_PER_BULAN
    if pilihan == 4:
        return minta_angka("  Berapa hari?           : ", 1, MAKS_HARI)
    return None


def tampilkan_bertahap(daftar_baris):
    """Menampilkan sebagian hasil dulu, sisanya jika pengguna mau."""
    for baris in daftar_baris[:BARIS_PER_TAMPILAN]:
        print(baris)

    sisa = len(daftar_baris) - BARIS_PER_TAMPILAN
    if sisa > 0:
        if tanya_ya_tidak(f"\n  Tampilkan {sisa} hasil lainnya? (y/n): "):
            for baris in daftar_baris[BARIS_PER_TAMPILAN:]:
                print(baris)


# =====================================================================
# FITUR UTAMA
# =====================================================================

def cari_hari_kosong(jadwal):
    """Mencari 1 hari atau beberapa hari kosong berturut-turut."""
    tampilkan_judul("CARI HARI KOSONG")
    pesan_info("Tekan Enter tanpa mengetik apa pun untuk batal.")

    rentang = minta_rentang()
    if rentang is None:
        pesan_info("Pencarian dibatalkan.")
        return
    target = minta_angka("  Butuh berapa hari kosong beruntun? : ", 1, rentang)
    if target is None:
        pesan_info("Pencarian dibatalkan.")
        return

    hasil = temukan_hari_kosong(jadwal, rentang, target, datetime.today())

    print(f"\n  Hasil: {target} hari kosong beruntun dalam {rentang} hari ke depan")
    print("  " + "─" * 56)
    if len(hasil) == 0:
        pesan_gagal("Tidak ditemukan. Coba perbesar rentang atau kurangi N.")
        return

    daftar_baris = []
    for nomor, (awal, akhir) in enumerate(hasil, start=1):
        if target == 1:
            teks = format_tanggal(awal)
        else:
            teks = f"{format_tanggal(awal)}  s/d  {format_tanggal(akhir)}"
        daftar_baris.append(f"  {nomor:>3}. {teks}")

    pesan_sukses(f"Ditemukan {len(hasil)} rekomendasi waktu luang.\n")
    tampilkan_bertahap(daftar_baris)


def cari_jam_kosong(jadwal):
    """Mencari tanggal yang luang pada jam tertentu."""
    tampilkan_judul("CARI JAM KOSONG")
    pesan_info("Tekan Enter tanpa mengetik apa pun untuk batal.")

    rentang = minta_rentang()
    if rentang is None:
        pesan_info("Pencarian dibatalkan.")
        return

    print()
    mulai = minta_jam("  Jam mulai diinginkan   (HH:MM): ")
    if mulai is None:
        pesan_info("Pencarian dibatalkan.")
        return
    selesai = minta_jam("  Jam selesai diinginkan (HH:MM): ")
    if selesai is None:
        pesan_info("Pencarian dibatalkan.")
        return
    if mulai >= selesai:
        pesan_gagal("Jam mulai harus lebih awal daripada jam selesai.")
        return

    sekarang = datetime.today()
    hasil = temukan_jam_kosong(jadwal, rentang, mulai, selesai, sekarang)

    print(f"\n  Hasil: jam {mulai}-{selesai} dalam {rentang} hari ke depan")
    print("  " + "─" * 56)
    if len(hasil) == 0:
        pesan_gagal("Tidak ada tanggal yang luang pada jam tersebut.")
        return

    hari_ini = sekarang.strftime("%Y-%m-%d")
    jam_sekarang = sekarang.strftime("%H:%M")
    daftar_baris = []
    for nomor, (tanggal, keterangan) in enumerate(hasil, start=1):
        if tanggal == hari_ini and mulai <= jam_sekarang:
            keterangan = "hari ini, jam mulainya sudah lewat"
        daftar_baris.append(
            f"  {nomor:>3}. {format_tanggal(tanggal):<22} - {keterangan}")

    pesan_sukses(f"Ditemukan {len(hasil)} tanggal yang tersedia.\n")
    tampilkan_bertahap(daftar_baris)
