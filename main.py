"""
main.py  -  [Anggota 1] Menu utama & penghubung seluruh fitur

Jalankan dengan perintah:  python main.py
"""

from datetime import datetime

from storage import (LEBAR, load_jadwal, save_jadwal, format_tanggal, warnai,
                     pesan_sukses, pesan_gagal, pesan_info)
from fitur_jadwal import tambah_kegiatan, lihat_jadwal, hapus_kegiatan
from fitur_pencarian import cari_hari_kosong, cari_jam_kosong


def tampilkan_menu():
    """Mencetak kotak menu utama."""
    hari_ini = format_tanggal(datetime.today().strftime("%Y-%m-%d"))
    daftar_menu = [
        "[1]  Tambah Kegiatan",
        "[2]  Lihat Jadwal",
        "[3]  Hapus Kegiatan",
        "[4]  Cari Hari Kosong",
        "[5]  Cari Jam Kosong",
        "[6]  Keluar",
    ]
    isi = LEBAR - 2  # lebar bagian dalam kotak

    print()
    print(warnai("╔" + "═" * isi + "╗", "36"))
    print(warnai("║" + "S M A R T S C H E D   C L I".center(isi) + "║", "1;36"))
    print(warnai("║" + "Atur jadwal, temukan waktu luang".center(isi) + "║", "36"))
    print(warnai("║" + ("Hari ini: " + hari_ini).center(isi) + "║", "36"))
    print(warnai("╠" + "═" * isi + "╣", "36"))
    for baris in daftar_menu:
        print(warnai("║", "36") + ("    " + baris).ljust(isi) + warnai("║", "36"))
    print(warnai("╚" + "═" * isi + "╝", "36"))


def simpan_perubahan(jadwal):
    """Menyimpan data dan memberi tahu pengguna hasilnya."""
    try:
        save_jadwal(jadwal)
        pesan_sukses("Perubahan tersimpan ke jadwal.json")
    except OSError as error:
        pesan_gagal(f"Gagal menyimpan data: {error}")


def main():
    """Perulangan utama program."""
    jadwal = load_jadwal()

    try:
        while True:
            tampilkan_menu()
            pilihan = input("  Pilih menu (1-6): ").strip()

            if pilihan == "1":
                if tambah_kegiatan(jadwal):   # True = data berubah
                    simpan_perubahan(jadwal)
            elif pilihan == "2":
                lihat_jadwal(jadwal)
            elif pilihan == "3":
                if hapus_kegiatan(jadwal):    # True = data berubah
                    simpan_perubahan(jadwal)
            elif pilihan == "4":
                cari_hari_kosong(jadwal)
            elif pilihan == "5":
                cari_jam_kosong(jadwal)
            elif pilihan == "6":
                break
            else:
                pesan_gagal("Pilihan tidak ada. Ketik angka 1 sampai 6.")

            input("\n  Tekan Enter untuk kembali ke menu...")
    except (KeyboardInterrupt, EOFError):
        print()
        pesan_info("Program dihentikan.")

    print("\n  Terima kasih sudah memakai SmartSched CLI. Sampai jumpa!\n")


if __name__ == "__main__":
    main()
