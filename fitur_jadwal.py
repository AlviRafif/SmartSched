"""
fitur_jadwal.py  -  Alvi 

Isi file:
  cek_bentrok()      : menentukan boleh atau tidaknya kegiatan baru masuk
  tambah_kegiatan()  : menambah kegiatan harian penuh / jam spesifik
  lihat_jadwal()     : menampilkan semua agenda terurut tanggal
  hapus_kegiatan()   : menghapus kegiatan berdasarkan nomor urut
"""

from datetime import datetime

from storage import (tampilkan_judul, pesan_sukses, pesan_gagal, pesan_info,
                     format_tanggal, warnai, minta_tanggal, minta_jam,
                     minta_angka, tanya_ya_tidak)


# =====================================================================
# LOGIKA BIAR GA BENTROK
# =====================================================================

def cek_bentrok(jadwal, tanggal, harian, mulai=None, selesai=None):
    """
    Memeriksa apakah kegiatan baru bertabrakan dengan jadwal lama.

    Mengembalikan dua nilai:
      (True,  "alasan ditolak")  jika bentrok / tidak sah
      (False, "")                jika aman
    """
    # Syarat dasar kegiatan jam: mulai harus lebih awal dari selesai
    if not harian and mulai >= selesai:
        return True, "Jam mulai harus lebih awal daripada jam selesai."

    for lama in jadwal.get(tanggal, []):
        # Aturan 1: tanggal sudah dipakai harian penuh -> tolak apa pun
        if lama["harian"]:
            return True, f"Tanggal ini sudah penuh seharian: {lama['kegiatan']}."

        rincian = f"{lama['kegiatan']} ({lama['mulai']}-{lama['selesai']})"

        # Aturan 2: mau harian penuh, tetapi sudah ada kegiatan jam -> tolak
        if harian:
            return True, f"Tidak bisa seharian penuh, sudah ada {rincian}."

        # Aturan 3: sama-sama jam -> cek irisan waktu
        if mulai < lama["selesai"] and selesai > lama["mulai"]:
            return True, f"Jam bertabrakan dengan {rincian}."

    return False, ""


# =====================================================================
# BANTUAN TAMPILAN
# =====================================================================

def urutan_jam(kegiatan):
    """Kunci pengurutan: kegiatan harian di atas, sisanya menurut jam mulai."""
    if kegiatan["harian"]:
        return ""
    return kegiatan["mulai"]


def keterangan_jarak(tanggal):
    """Mengembalikan keterangan seperti "hari ini" atau "3 hari lagi"."""
    tujuan = datetime.strptime(tanggal, "%Y-%m-%d").date()
    selisih = (tujuan - datetime.today().date()).days
    if selisih < 0:
        return "sudah lewat"
    if selisih == 0:
        return "hari ini"
    if selisih == 1:
        return "besok"
    return f"{selisih} hari lagi"


def tampilkan_tanggal(tanggal, daftar_kegiatan):
    """Mencetak satu tanggal beserta kegiatannya yang diberi nomor."""
    kepala = f"{format_tanggal(tanggal)}  [{tanggal}]"
    print()
    print(warnai("  " + kepala, "1;33") + f"  ({keterangan_jarak(tanggal)})")
    print("  " + "─" * 56)
    for nomor, item in enumerate(daftar_kegiatan, start=1):
        if item["harian"]:
            waktu = "Seharian penuh"
        else:
            waktu = f"{item['mulai']} - {item['selesai']}"
        print(f"    {nomor}. {waktu:<16} {item['kegiatan']}")


def tampilkan_semua(jadwal):
    """Mencetak seluruh jadwal. Mengembalikan jumlah kegiatan."""
    total = 0
    for tanggal in sorted(jadwal.keys()):
        if jadwal[tanggal]:  # lewati tanggal dengan list kosong
            tampilkan_tanggal(tanggal, jadwal[tanggal])
            total += len(jadwal[tanggal])
    return total


# =====================================================================
# FITUR UTAMA
# =====================================================================

def tambah_kegiatan(jadwal):
    """Menambah kegiatan. Mengembalikan True jika data berubah."""
    tampilkan_judul("TAMBAH KEGIATAN")
    pesan_info("Tekan Enter tanpa mengetik apa pun untuk batal.")

    nama = input("\n  Nama kegiatan          : ").strip()
    if nama == "":
        pesan_info("Penambahan dibatalkan.")
        return False

    tanggal = minta_tanggal()
    if tanggal is None:
        pesan_info("Penambahan dibatalkan.")
        return False
    if keterangan_jarak(tanggal) == "sudah lewat":
        pesan_info("Perhatian: tanggal ini sudah lewat.")
    if jadwal.get(tanggal):
        print("\n  Jadwal yang sudah ada di tanggal ini:")
        tampilkan_tanggal(tanggal, jadwal[tanggal])

    print("\n  Jenis jadwal:")
    print("    1 = Harian Penuh")
    print("    2 = Jam Spesifik")
    jenis = minta_angka("  Pilih jenis (1/2)      : ", 1, 2)
    if jenis is None:
        pesan_info("Penambahan dibatalkan.")
        return False

    harian = (jenis == 1)
    mulai = None
    selesai = None
    if not harian:
        mulai = minta_jam("  Jam mulai   (HH:MM)    : ")
        if mulai is None:
            pesan_info("Penambahan dibatalkan.")
            return False
        selesai = minta_jam("  Jam selesai (HH:MM)    : ")
        if selesai is None:
            pesan_info("Penambahan dibatalkan.")
            return False

    bentrok, alasan = cek_bentrok(jadwal, tanggal, harian, mulai, selesai)
    if bentrok:
        pesan_gagal("DITOLAK. " + alasan)
        return False

    kegiatan_baru = {"kegiatan": nama, "harian": harian,
                     "mulai": mulai, "selesai": selesai}
    if tanggal not in jadwal:
        jadwal[tanggal] = []
    jadwal[tanggal].append(kegiatan_baru)
    jadwal[tanggal].sort(key=urutan_jam)

    pesan_sukses(f"'{nama}' ditambahkan pada {format_tanggal(tanggal)}.")
    return True


def lihat_jadwal(jadwal):
    """Menampilkan seluruh agenda, diurutkan dari tanggal paling awal."""
    tampilkan_judul("DAFTAR JADWAL")
    total = tampilkan_semua(jadwal)
    if total == 0:
        pesan_info("Belum ada jadwal tersimpan.")
    else:
        print(f"\n  Total: {total} kegiatan.")


def hapus_kegiatan(jadwal):
    """Menghapus satu kegiatan. Mengembalikan True jika data berubah."""
    tampilkan_judul("HAPUS KEGIATAN")
    if tampilkan_semua(jadwal) == 0:
        pesan_info("Belum ada jadwal yang bisa dihapus.")
        return False

    print()
    pesan_info("Tekan Enter tanpa mengetik apa pun untuk batal.")
    tanggal = minta_tanggal("  Tanggal yang dihapus (YYYY-MM-DD): ")
    if tanggal is None:
        pesan_info("Penghapusan dibatalkan.")
        return False
    if not jadwal.get(tanggal):
        pesan_gagal("Tidak ada kegiatan pada tanggal tersebut.")
        return False

    daftar = jadwal[tanggal]
    tampilkan_tanggal(tanggal, daftar)
    nomor = minta_angka("\n  Nomor kegiatan yang dihapus: ", 1, len(daftar))
    if nomor is None:
        pesan_info("Penghapusan dibatalkan.")
        return False

    nama = daftar[nomor - 1]["kegiatan"]
    if not tanya_ya_tidak(f"  Yakin hapus '{nama}'? (y/n): "):
        pesan_info("Penghapusan dibatalkan.")
        return False

    daftar.pop(nomor - 1)
    if len(daftar) == 0:
        del jadwal[tanggal]  # buang tanggal yang sudah tidak punya kegiatan

    pesan_sukses(f"'{nama}' berhasil dihapus.")
    return True
