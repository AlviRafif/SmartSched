"""
app.py  -  Alvi


Semua logika (validasi, anti-bentrok, pencarian) memakai ulang fungsi dari
modul versi CLI, dan datanya sama-sama disimpan di jadwal.json.
Hanya memakai library bawaan Python.
"""

import json
import os
import sys
import threading
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from storage import (FOLDER_PROGRAM, load_jadwal, save_jadwal,
                     validasi_tanggal, validasi_jam)
from fitur_jadwal import cek_bentrok, urutan_jam
from fitur_pencarian import temukan_hari_kosong, temukan_jam_kosong, MAKS_HARI

FOLDER_WEB = os.path.join(FOLDER_PROGRAM, "web")
HALAMAN = {
    "/": ("index.html", "text/html"),
    "/style.css": ("style.css", "text/css"),
    "/app.js": ("app.js", "text/javascript"),
}
PANJANG_NAMA = 80
KUNCI_DATA = threading.Lock()  # agar dua perubahan tidak saling menimpa


class KesalahanInput(Exception):
    """Permintaan ditolak. Pesannya ditampilkan ke pengguna."""

    def __init__(self, pesan, kode=400):
        super().__init__(pesan)
        self.kode = kode


# =====================================================================
# LOGIKA: memeriksa input lalu mengubah dictionary jadwal
# =====================================================================

def periksa_kegiatan(data):
    """Memvalidasi isi form. Mengembalikan (tanggal, kegiatan)."""
    nama = str(data.get("kegiatan") or "").strip()
    tanggal = str(data.get("tanggal") or "")
    harian = data.get("harian")

    if nama == "":
        raise KesalahanInput("Nama kegiatan belum diisi.")
    if len(nama) > PANJANG_NAMA:
        raise KesalahanInput(f"Nama kegiatan maksimal {PANJANG_NAMA} huruf.")
    if not validasi_tanggal(tanggal):
        raise KesalahanInput("Tanggal belum diisi atau tidak valid.")
    if not isinstance(harian, bool):
        raise KesalahanInput("Jenis jadwal tidak dikenal.")

    mulai = None
    selesai = None
    if not harian:
        mulai = str(data.get("mulai") or "")
        selesai = str(data.get("selesai") or "")
        if not (validasi_jam(mulai) and validasi_jam(selesai)):
            raise KesalahanInput("Jam mulai dan jam selesai harus diisi.")

    kegiatan = {"kegiatan": nama, "harian": harian,
                "mulai": mulai, "selesai": selesai}
    return tanggal, kegiatan


def sisipkan(jadwal, tanggal, kegiatan):
    """Memasukkan kegiatan jika lolos cek_bentrok()."""
    bentrok, alasan = cek_bentrok(jadwal, tanggal, kegiatan["harian"],
                                  kegiatan["mulai"], kegiatan["selesai"])
    if bentrok:
        raise KesalahanInput(alasan, 409)
    jadwal.setdefault(tanggal, []).append(kegiatan)
    jadwal[tanggal].sort(key=urutan_jam)


def cabut(jadwal, tanggal, asli):
    """Mengeluarkan kegiatan yang isinya sama persis dengan `asli`."""
    daftar = jadwal.get(str(tanggal), [])
    if asli not in daftar:
        raise KesalahanInput(
            "Kegiatan itu sudah berubah atau terhapus. Muat ulang halaman.", 409)
    daftar.remove(asli)
    if len(daftar) == 0:
        del jadwal[tanggal]


def tambah(jadwal, data):
    tanggal, kegiatan = periksa_kegiatan(data)
    sisipkan(jadwal, tanggal, kegiatan)


def ubah(jadwal, data):
    # Versi lama dicabut dulu supaya tidak dianggap bentrok dengan dirinya.
    # Kalau versi baru ditolak, file tidak disimpan sehingga data lama aman.
    cabut(jadwal, data.get("tanggal_lama"), data.get("asli"))
    tambah(jadwal, data)


def hapus(jadwal, data):
    cabut(jadwal, data.get("tanggal"), data.get("asli"))


def angka(parameter, nama, minimal, maksimal):
    try:
        nilai = int(parameter.get(nama, ""))
    except ValueError:
        raise KesalahanInput(f"Isian '{nama}' harus berupa angka.")
    if not minimal <= nilai <= maksimal:
        raise KesalahanInput(
            f"Isian '{nama}' harus antara {minimal} dan {maksimal}.")
    return nilai


def cari_hari(jadwal, parameter):
    rentang = angka(parameter, "rentang", 1, MAKS_HARI)
    target = angka(parameter, "target", 1, rentang)
    return temukan_hari_kosong(jadwal, rentang, target, datetime.today())


def cari_jam(jadwal, parameter):
    rentang = angka(parameter, "rentang", 1, MAKS_HARI)
    mulai = parameter.get("mulai", "")
    selesai = parameter.get("selesai", "")
    if not (validasi_jam(mulai) and validasi_jam(selesai)):
        raise KesalahanInput("Jam mulai dan jam selesai harus diisi.")
    if mulai >= selesai:
        raise KesalahanInput("Jam mulai harus lebih awal daripada jam selesai.")
    return temukan_jam_kosong(jadwal, rentang, mulai, selesai, datetime.today())


# =====================================================================
# SERVER: menerima permintaan dari browser
# =====================================================================

class Penangan(BaseHTTPRequestHandler):

    def kirim(self, kode, isi, tipe):
        self.send_response(kode)
        self.send_header("Content-Type", tipe + "; charset=utf-8")
        self.send_header("Content-Length", str(len(isi)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(isi)

    def kirim_json(self, data, kode=200):
        isi = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.kirim(kode, isi, "application/json")

    def host_sah(self):
        """Hanya melayani permintaan yang ditujukan ke komputer ini."""
        port = self.server.server_address[1]
        return self.headers.get("Host") in (f"127.0.0.1:{port}",
                                            f"localhost:{port}")

    def jalankan(self, aksi):
        """Menjalankan aksi dan mengubah kesalahan menjadi pesan JSON."""
        try:
            if not self.host_sah():
                raise KesalahanInput("Alamat tidak diizinkan.", 403)
            aksi()
        except KesalahanInput as error:
            self.kirim_json({"pesan": str(error)}, error.kode)
        except Exception as error:  # jangan sampai server ikut mati
            print("Kesalahan:", repr(error))
            self.kirim_json({"pesan": "Terjadi kesalahan di server."}, 500)

    # ---------- membaca data (GET) ----------
    def do_GET(self):
        self.jalankan(self.layani_get)

    def layani_get(self):
        url = urlparse(self.path)
        parameter = {k: v[0] for k, v in parse_qs(url.query).items()}

        if url.path == "/api/jadwal":
            self.kirim_json({
                "jadwal": load_jadwal(),
                "hari_ini": datetime.today().strftime("%Y-%m-%d"),
            })
        elif url.path == "/api/cari-hari":
            self.kirim_json({"hasil": cari_hari(load_jadwal(), parameter)})
        elif url.path == "/api/cari-jam":
            self.kirim_json({"hasil": cari_jam(load_jadwal(), parameter)})
        elif url.path in HALAMAN:
            nama_file, tipe = HALAMAN[url.path]
            with open(os.path.join(FOLDER_WEB, nama_file), "rb") as file:
                self.kirim(200, file.read(), tipe)
        else:
            raise KesalahanInput("Halaman tidak ditemukan.", 404)

    # ---------- mengubah data (POST, PUT, DELETE) ----------
    def do_POST(self):
        self.jalankan(lambda: self.ubah_data(tambah, 201))

    def do_PUT(self):
        self.jalankan(lambda: self.ubah_data(ubah, 200))

    def do_DELETE(self):
        self.jalankan(lambda: self.ubah_data(hapus, 200))

    def baca_json(self):
        if self.headers.get("Content-Type") != "application/json":
            raise KesalahanInput("Format kiriman harus JSON.", 415)
        try:
            panjang = int(self.headers.get("Content-Length", 0))
            if not 0 < panjang <= 10000:
                raise ValueError
            data = json.loads(self.rfile.read(panjang))
        except ValueError:
            raise KesalahanInput("Data kiriman tidak bisa dibaca.")
        if not isinstance(data, dict):
            raise KesalahanInput("Data kiriman tidak bisa dibaca.")
        return data

    def ubah_data(self, fungsi, kode_sukses):
        if urlparse(self.path).path != "/api/kegiatan":
            raise KesalahanInput("Alamat tidak ditemukan.", 404)
        data = self.baca_json()
        with KUNCI_DATA:
            jadwal = load_jadwal()
            fungsi(jadwal, data)
            save_jadwal(jadwal)
        self.kirim_json({"jadwal": jadwal}, kode_sukses)

    def log_message(self, *args):
        pass  # terminal tidak dipenuhi catatan setiap permintaan


class Server(ThreadingHTTPServer):
    # Di Windows, opsi ini membuat dua server bisa memakai port yang sama.
    allow_reuse_address = os.name != "nt"


def buat_server(port_awal=8000):
    """Mencari port kosong mulai dari port_awal."""
    for port in range(port_awal, port_awal + 20):
        try:
            return Server(("127.0.0.1", port), Penangan)
        except OSError:
            continue
    raise SystemExit("Tidak ada port kosong. Tutup program lain lalu coba lagi.")


def main():
    server = buat_server()
    alamat = f"http://localhost:{server.server_address[1]}"
    print("\n  SmartSched Web sudah jalan di " + alamat)
    print("  Biarkan terminal ini terbuka. Tekan Ctrl+C untuk berhenti.\n")
    if "--tanpa-browser" not in sys.argv:
        threading.Timer(0.8, webbrowser.open, [alamat]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Server dihentikan. Sampai jumpa!")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
