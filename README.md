# SmartSched

Sistem pencatat jadwal harian atau jam tertentu yang menolak jadwal bentrok
dan mencari waktu luang secara otomatis. Ditulis dengan Python, dan bisa
dipakai lewat terminal atau lewat browser.

Proyek Dasar-Dasar Pemrograman 1, Fakultas Ilmu Komputer.

## Tautan

- Video demo (YouTube): _isi tautan di sini_
- Repositori GitHub: _isi tautan di sini_

## Tim Pengembang

| Anggota | Nama - NPM | Peran | File |
| --- | --- | --- | --- |
| Anggota 1 | _isi di sini_ | Data, menu, dan tampilan | `storage.py`, `main.py`, `web/style.css`, `README.md`, `.gitignore` |
| Anggota 2 | _isi di sini_ | Jadwal dan server | `fitur_jadwal.py`, `app.py`, `web/index.html` |
| Anggota 3 | _isi di sini_ | Pencarian dan interaksi web | `fitur_pencarian.py`, `web/app.js` |

## Latar Belakang

Mencari waktu yang benar-benar kosong untuk rapat, belajar kelompok, atau
kegiatan organisasi sering dilakukan manual dan rawan bentrok. SmartSched
mencatat agenda, menolak jadwal yang bertabrakan, dan mencari waktu luang
secara otomatis.

## Fitur

1. Tambah kegiatan (harian penuh atau jam spesifik) dengan validasi anti-bentrok
2. Lihat jadwal terurut tanggal
3. Hapus kegiatan, dengan konfirmasi
4. Ubah kegiatan (versi web)
5. Cari 1 atau N hari kosong berturut-turut
6. Cari tanggal yang luang pada jam tertentu
7. Data tersimpan permanen di `jadwal.json`

## Cara Menjalankan

Butuh Python 3.8 atau lebih baru. Tidak perlu memasang library tambahan.
Buka terminal di folder `SmartSched-CLI`.

**Versi terminal**

```bash
py main.py
```

**Versi web**

```bash
py app.py
```

Browser terbuka di `http://localhost:8000`. Biarkan terminal terbuka selama
dipakai, tekan Ctrl+C untuk berhenti.

Di macOS atau Linux, ganti `py` dengan `python3`.

## Struktur File

```
SmartSched-CLI/
├── main.py              # Menu versi terminal
├── storage.py           # Baca/simpan jadwal.json, validasi, tampilan terminal
├── fitur_jadwal.py      # Tambah, lihat, hapus kegiatan & cek bentrok
├── fitur_pencarian.py   # Cari hari kosong beruntun & jam kosong
├── app.py               # Server versi web
├── web/
│   ├── index.html       # Kerangka halaman
│   ├── style.css        # Tampilan (tema gelap dan terang)
│   └── app.js           # Penghubung halaman dan server
├── .gitignore           # File yang tidak ikut di-upload
└── jadwal.json          # Data, dibuat otomatis saat data pertama disimpan
```

## Cara Kerja Versi Web

Browser tidak bisa menjalankan Python. Halaman web (`app.js`) mengirim
permintaan ke `app.py`, lalu `app.py` menjalankan fungsi Python yang sama
dengan versi terminal dan membalas dengan data JSON.

| Metode | Alamat | Fungsi |
| --- | --- | --- |
| GET | `/api/jadwal` | Mengambil semua jadwal |
| POST | `/api/kegiatan` | Menambah kegiatan |
| PUT | `/api/kegiatan` | Mengubah kegiatan |
| DELETE | `/api/kegiatan` | Menghapus kegiatan |
| GET | `/api/cari-hari` | Mencari hari kosong beruntun |
| GET | `/api/cari-jam` | Mencari jam kosong |

Versi terminal dan versi web memakai `jadwal.json` yang sama. Jangan mengubah
data dari keduanya pada saat yang sama, karena bisa saling menimpa.

## Format Data

```json
{
    "2026-12-11": [
        {"kegiatan": "Kuliah DDP", "harian": false, "mulai": "08:00", "selesai": "10:00"}
    ]
}
```

## Aturan Anti-Bentrok

1. Tanggal yang sudah berisi kegiatan harian penuh menolak kegiatan apa pun.
2. Kegiatan harian penuh ditolak jika tanggal sudah berisi kegiatan jam.
3. Dua kegiatan jam bentrok jika
   `mulai_baru < selesai_lama and selesai_baru > mulai_lama`.
4. Jam mulai harus lebih awal daripada jam selesai.

Kegiatan yang bersambungan (08:00-10:00 lalu 10:00-12:00) tidak dianggap bentrok.

## Skenario Pengujian

| Skenario | Hasil yang diharapkan |
| --- | --- |
| Tanggal `2026-02-30` | Ditolak, diminta ulang |
| Jam `25:99` atau `8:00` | Ditolak, diminta ulang |
| 09:00-11:00 saat sudah ada 08:00-10:00 | Ditolak (bentrok) |
| 10:00-12:00 saat sudah ada 08:00-10:00 | Diterima |
| Harian penuh pada tanggal berisi kegiatan jam | Ditolak |
| Cari 1 hari kosong, rentang 60 hari, kalender kosong | 60 hasil |
| `jadwal.json` belum ada | Program berjalan dengan data kosong |
| `jadwal.json` rusak | File diamankan, program tetap berjalan |

## Batasan

- Kegiatan tidak bisa melewati tengah malam; jam paling akhir adalah 23:59.
- 1 bulan dihitung 30 hari.
- Rentang pencarian maksimal sekitar 10 tahun.
- Versi terminal belum punya fitur ubah kegiatan (sudah ada di versi web).
- Versi web hanya berjalan di komputer sendiri, belum online.

## Pengembangan Selanjutnya

- Fitur ubah kegiatan di versi terminal
- Menayangkan versi web secara online dengan akun pengguna
- Menggabungkan jadwal beberapa anggota untuk mencari waktu rapat bersama
- Pengingat agenda terdekat saat program dibuka
