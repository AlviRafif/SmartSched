/* app.js  -  [Anggota 3] Penghubung halaman dan server.
   Menampilkan data dan mengirim permintaan ke app.py. */

const HARI = ["Minggu", "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"];
const BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
  "Agustus", "September", "Oktober", "November", "Desember"];

const data = { jadwal: {}, hariIni: "" };
const ui = {
  bulan: null,           // bulan yang tampil di kalender
  dipilih: null,         // tanggal yang dipilih di kalender
  saring: "mendatang",
  kata: "",
  cari: { mode: "hari", rentang: "30", lain: 90, target: 3, mulai: "13:00", selesai: "16:00", hasil: null, galat: "", semua: false },
  edit: null,            // kegiatan yang sedang diubah
};

/* ---------- alat bantu ---------- */
const $ = (id) => document.getElementById(id);
const dua = (n) => String(n).padStart(2, "0");
const kunci = (d) => `${d.getFullYear()}-${dua(d.getMonth() + 1)}-${dua(d.getDate())}`;
const keTanggal = (k) => { const [y, m, d] = k.split("-").map(Number); return new Date(y, m - 1, d, 12); };
const geser = (k, n) => { const d = keTanggal(k); d.setDate(d.getDate() + n); return kunci(d); };
const panjang = (k) => { const d = keTanggal(k); return `${HARI[d.getDay()]}, ${d.getDate()} ${BULAN[d.getMonth()]} ${d.getFullYear()}`; };
const pendek = (k) => { const d = keTanggal(k); return `${d.getDate()} ${BULAN[d.getMonth()].slice(0, 3)}`; };
const menit = (jam) => Number(jam.slice(0, 2)) * 60 + Number(jam.slice(3));
const isi = (k) => data.jadwal[k] || [];
const waktu = (x) => (x.harian ? "Seharian penuh" : `${x.mulai} - ${x.selesai}`);
const jarak = (k) => {
  const n = Math.round((keTanggal(k) - keTanggal(data.hariIni)) / 86400000);
  if (n === 0) return "hari ini";
  if (n === 1) return "besok";
  return n > 0 ? `${n} hari lagi` : `${-n} hari lalu`;
};

/* Membuat elemen HTML. Teks selalu dimasukkan sebagai teks biasa (aman). */
function el(tag, atribut = {}, ...anak) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(atribut)) {
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (v !== false && v != null) e.setAttribute(k, v === true ? "" : v);
  }
  e.append(...anak.flat().filter((a) => a != null && a !== false));
  return e;
}
const tombol = (teks, klik, kelas = "") => el("button", { type: "button", class: `tombol ${kelas}`, onclick: klik }, teks);

/* ---------- komunikasi dengan backend ---------- */
async function api(alamat, metode = "GET", kiriman) {
  const opsi = { method: metode };
  if (kiriman) { opsi.headers = { "Content-Type": "application/json" }; opsi.body = JSON.stringify(kiriman); }
  let balasan;
  try { balasan = await fetch(alamat, opsi); }
  catch { throw new Error("Server tidak merespons. Pastikan app.py masih jalan di terminal."); }
  const hasil = await balasan.json();
  if (!balasan.ok) throw new Error(hasil.pesan);
  return hasil;
}

async function muat() {
  const hasil = await api("/api/jadwal");
  data.jadwal = hasil.jadwal;
  data.hariIni = hasil.hari_ini;
  if (!ui.dipilih) ui.dipilih = data.hariIni;
  if (!ui.bulan) ui.bulan = data.hariIni.slice(0, 7);
}

let jamToast;
function toast(teks) {
  const t = $("toast");
  t.textContent = teks;
  t.classList.add("tampil");
  clearTimeout(jamToast);
  jamToast = setTimeout(() => t.classList.remove("tampil"), 3200);
}

/* ---------- potongan tampilan ---------- */
function barisKegiatan(tanggal, x, denganTanggal) {
  return el("div", { class: `kegiatan ${x.harian ? "harian" : ""}` },
    el("i"),
    el("div", {}, el("b", {}, x.kegiatan), el("span", {}, denganTanggal ? `${panjang(tanggal)}, ${waktu(x)}` : waktu(x))),
    el("div", { class: "aksi-baris" },
      tombol("Ubah", () => bukaForm(tanggal, x), "kecil"),
      tombol("Hapus", () => mintaHapus(tanggal, x), "kecil")));
}

function labelStatus(k) {
  const d = isi(k);
  if (!d.length) return el("span", { class: "status" }, "Kosong");
  if (d.some((x) => x.harian)) return el("span", { class: "status penuh" }, "Penuh");
  return el("span", { class: "status sibuk" }, `${d.length} agenda`);
}

/* ---------- halaman: beranda ---------- */
function relWaktu() {
  const hari = Array.from({ length: 7 }, (_, i) => geser(data.hariIni, i));
  let awal = 6, akhir = 22;
  hari.flatMap(isi).filter((x) => !x.harian).forEach((x) => {
    awal = Math.min(awal, Math.floor(menit(x.mulai) / 60));
    akhir = Math.max(akhir, Math.ceil(menit(x.selesai) / 60));
  });
  const letak = (m) => ((m - awal * 60) / ((akhir - awal) * 60)) * 100;
  const sekarang = new Date();
  const menitKini = sekarang.getHours() * 60 + sekarang.getMinutes();

  const baris = hari.map((k) => {
    const jalur = el("div", { class: "jalur" }, isi(k).map((x) => {
      const kiri = x.harian ? 0 : letak(menit(x.mulai));
      const lebar = x.harian ? 100 : letak(menit(x.selesai)) - kiri;
      return el("button", {
        type: "button", class: `blok ${x.harian ? "harian" : ""}`, style: `left:${kiri}%;width:${lebar}%`,
        title: `${x.kegiatan}, ${waktu(x)}`, "aria-label": `${x.kegiatan}, ${waktu(x)}`, onclick: () => bukaForm(k, x),
      }, x.kegiatan);
    }));
    if (k === data.hariIni && letak(menitKini) > 0 && letak(menitKini) < 100) {
      jalur.append(el("span", { class: "kini", style: `left:${letak(menitKini)}%`, title: "Jam sekarang" }));
    }
    return el("div", { class: "rel" },
      el("a", { href: "#kalender", onclick: () => { ui.dipilih = k; ui.bulan = k.slice(0, 7); } },
        k === data.hariIni ? "Hari ini" : HARI[keTanggal(k).getDay()], el("small", {}, pendek(k))),
      jalur, labelStatus(k));
  });

  const tanda = [];
  for (let j = awal; j <= akhir; j += 4) tanda.push(el("span", { style: `left:${letak(j * 60)}%` }, `${dua(j)}.00`));

  return el("section", { class: "panel" },
    el("div", { class: "kepala" }, el("h2", {}, "7 hari ke depan"), el("span", { class: "redup" }, "Hijau berarti luang")),
    baris,
    el("div", { class: "rel" }, el("span"), el("div", { class: "skala" }, tanda), el("span")));
}

function halamanBeranda() {
  $("judul").textContent = panjang(data.hariIni);
  const n = isi(data.hariIni).length;
  $("subjudul").textContent = n ? `Ada ${n} agenda hari ini.` : "Tidak ada agenda hari ini.";

  const berikut = Object.keys(data.jadwal).sort().filter((k) => k >= data.hariIni)
    .flatMap((k) => isi(k).map((x) => [k, x])).slice(0, 5);
  const luang = el("p", { class: "redup" }, "Menghitung hari kosong...");
  api("/api/cari-hari?rentang=30&target=1")
    .then((h) => { luang.textContent = `${h.hasil.length} dari 30 hari ke depan masih kosong penuh.`; })
    .catch((e) => { luang.textContent = e.message; });

  return [relWaktu(),
    el("section", { class: "panel" },
      el("div", { class: "kepala" }, el("h2", {}, "Agenda berikutnya"), luang),
      berikut.length
        ? el("div", { class: "daftar" }, berikut.map(([k, x]) => barisKegiatan(k, x, true)))
        : el("div", { class: "kosong" }, "Belum ada agenda. Tekan Tambah kegiatan untuk mencatat yang pertama."))];
}

/* ---------- halaman: kalender ---------- */
function halamanKalender() {
  $("judul").textContent = "Kalender";
  $("subjudul").textContent = "Pilih tanggal untuk melihat agendanya.";
  const [y, m] = ui.bulan.split("-").map(Number);
  const pertama = kunci(new Date(y, m - 1, 1, 12));
  const mulai = geser(pertama, -((keTanggal(pertama).getDay() + 6) % 7));
  const jumlahSel = Math.ceil(((keTanggal(pertama).getDay() + 6) % 7 + new Date(y, m, 0).getDate()) / 7) * 7;
  const pindah = (n) => { ui.bulan = kunci(new Date(y, m - 1 + n, 1, 12)).slice(0, 7); gambar(); };

  const sel = Array.from({ length: jumlahSel }, (_, i) => {
    const k = geser(mulai, i), d = isi(k);
    return el("button", {
      type: "button",
      class: `sel ${k.slice(0, 7) !== ui.bulan ? "luar" : ""} ${k === data.hariIni ? "ini" : ""}`,
      "aria-pressed": String(k === ui.dipilih), "aria-label": `${panjang(k)}, ${d.length} agenda`,
      onclick: () => { ui.dipilih = k; gambar(); },
    },
      el("span", { class: "tgl" }, String(keTanggal(k).getDate())),
      d.slice(0, 2).map((x) => el("span", { class: `cip ${x.harian ? "harian" : ""}` }, x.kegiatan)),
      d.length > 2 && el("span", { class: "redup" }, `+${d.length - 2}`));
  });

  const pilih = ui.dipilih;
  return el("div", { class: "dua-kolom" },
    el("section", { class: "panel" },
      el("div", { class: "kepala" },
        el("h2", {}, `${BULAN[m - 1]} ${y}`),
        el("div", { class: "aksi" },
          tombol("Sebelumnya", () => pindah(-1), "kecil"),
          tombol("Hari ini", () => { ui.bulan = data.hariIni.slice(0, 7); ui.dipilih = data.hariIni; gambar(); }, "kecil"),
          tombol("Berikutnya", () => pindah(1), "kecil"))),
      el("div", { class: "bulan" },
        ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"].map((h) => el("div", { class: "nama-hari" }, h)), sel)),
    el("section", { class: "panel" },
      el("div", {}, el("h2", {}, panjang(pilih)), el("p", { class: "redup" }, jarak(pilih))),
      labelStatus(pilih),
      isi(pilih).length
        ? el("div", { class: "daftar" }, isi(pilih).map((x) => barisKegiatan(pilih, x)))
        : el("div", { class: "kosong" }, "Tanggal ini masih kosong."),
      tombol("Tambah di tanggal ini", () => bukaForm(pilih), "utama")));
}

/* ---------- halaman: daftar jadwal ---------- */
function halamanJadwal() {
  $("judul").textContent = "Jadwal";
  $("subjudul").textContent = "Semua kegiatan, diurutkan berdasarkan tanggal.";
  const wadah = el("div", { class: "daftar" });

  function isiDaftar() {
    const cocok = Object.keys(data.jadwal).sort()
      .filter((k) => ui.saring === "semua" || (ui.saring === "mendatang" ? k >= data.hariIni : k < data.hariIni))
      .map((k) => [k, isi(k).filter((x) => x.kegiatan.toLowerCase().includes(ui.kata.toLowerCase()))])
      .filter(([, d]) => d.length);
    wadah.replaceChildren(...(cocok.length
      ? cocok.flatMap(([k, d]) => [el("h3", {}, `${panjang(k)} (${jarak(k)})`), ...d.map((x) => barisKegiatan(k, x))])
      : [el("div", { class: "kosong" }, "Tidak ada kegiatan yang cocok.")]));
  }
  isiDaftar();

  const saring = el("fieldset", { class: "pilihan" },
    [["mendatang", "Mendatang"], ["lewat", "Sudah lewat"], ["semua", "Semua"]].map(([nilai, teks]) =>
      el("label", {}, el("input", { type: "radio", name: "saring", checked: ui.saring === nilai, onchange: () => { ui.saring = nilai; isiDaftar(); } }), el("span", {}, teks))));

  return el("section", { class: "panel" },
    el("label", {}, "Cari nama kegiatan", el("input", { type: "search", value: ui.kata, oninput: (e) => { ui.kata = e.target.value; isiDaftar(); } })),
    saring, wadah);
}

/* ---------- halaman: cari waktu ---------- */
async function jalankanCari() {
  const c = ui.cari;
  const rentang = c.rentang === "lain" ? c.lain : c.rentang;
  const p = c.mode === "hari"
    ? new URLSearchParams({ rentang, target: c.target })
    : new URLSearchParams({ rentang, mulai: c.mulai, selesai: c.selesai });
  const mode = c.mode;
  try {
    const h = await api(`/api/cari-${mode}?${p}`);
    c.hasil = { mode, daftar: h.hasil, target: Number(c.target), mulai: c.mulai, selesai: c.selesai };
    c.galat = "";
  } catch (e) { c.hasil = null; c.galat = e.message; }
}

function halamanCari() {
  $("judul").textContent = "Cari waktu";
  $("subjudul").textContent = "Temukan hari atau jam yang belum terpakai.";
  const c = ui.cari;
  const radio = (nama, nilai, teks, kini, ganti) => el("label", {},
    el("input", { type: "radio", name: nama, checked: kini === nilai, onchange: () => ganti(nilai) }), el("span", {}, teks));
  const isian = (teks, kunciUi, atribut) => el("label", {}, teks,
    el("input", { ...atribut, value: c[kunciUi], oninput: (e) => { c[kunciUi] = e.target.value; } }));
  const ulang = (kunciUi) => (v) => { c[kunciUi] = v; c.hasil = null; c.galat = ""; c.semua = false; gambar(); };

  const form = el("form", { onsubmit: async (e) => { e.preventDefault(); c.semua = false; await jalankanCari(); gambar(); } },
    el("fieldset", { class: "pilihan" }, el("legend", {}, "Yang dicari"),
      radio("mode", "hari", "Hari kosong", c.mode, ulang("mode")),
      radio("mode", "jam", "Jam kosong", c.mode, ulang("mode"))),
    el("fieldset", { class: "pilihan" }, el("legend", {}, "Rentang ke depan"),
      radio("rentang", "30", "1 bulan", c.rentang, ulang("rentang")),
      radio("rentang", "60", "2 bulan", c.rentang, ulang("rentang")),
      radio("rentang", "lain", "Lainnya", c.rentang, ulang("rentang"))),
    c.rentang === "lain" && isian("Jumlah hari", "lain", { type: "number", min: 1, max: 3650 }),
    c.mode === "hari"
      ? isian("Butuh berapa hari kosong berturut-turut", "target", { type: "number", min: 1 })
      : el("div", { class: "dua" }, isian("Jam mulai", "mulai", { type: "time" }), isian("Jam selesai", "selesai", { type: "time" })),
    el("button", { class: "tombol utama" }, "Cari waktu luang"));

  let keluaran;
  if (c.galat) keluaran = [el("p", { class: "galat", role: "alert" }, c.galat)];
  else if (!c.hasil) keluaran = [el("div", { class: "kosong" }, "Atur pencarian, lalu tekan Cari waktu luang.")];
  else if (!c.hasil.daftar.length) keluaran = [el("div", { class: "kosong" }, "Tidak ditemukan. Perbesar rentang atau longgarkan syaratnya.")];
  else {
    const h = c.hasil;
    const tampil = c.semua ? h.daftar : h.daftar.slice(0, 24);
    keluaran = [
      el("h2", {}, `${h.daftar.length} pilihan ditemukan`),
      el("div", { class: "hasil" }, tampil.map(([a, b]) => el("div", { class: "kartu-hasil" },
        el("b", {}, panjang(a)),
        el("span", {}, h.mode === "jam" ? `${h.mulai} - ${h.selesai}, ${b}` : h.target === 1 ? "Kosong seharian" : `sampai ${panjang(b)}`),
        tombol("Jadwalkan", () => bukaForm(a, null, h.mode === "jam" ? h : null), "kecil")))),
      h.daftar.length > tampil.length && tombol(`Tampilkan semua (${h.daftar.length})`, () => { c.semua = true; gambar(); }),
    ];
  }
  return el("div", { class: "cari" }, el("section", { class: "panel" }, form), el("section", { class: "panel" }, keluaran));
}

/* ---------- form tambah / ubah / hapus ---------- */
function aturJenis() { $("f-jam").hidden = document.querySelector("[name=jenis]:checked").value === "harian"; }

function bukaForm(tanggal, x = null, saran = null) {
  ui.edit = x ? { tanggal, asli: x } : null;
  $("form-judul").textContent = x ? "Ubah kegiatan" : "Tambah kegiatan";
  $("f-nama").value = x ? x.kegiatan : "";
  $("f-tanggal").value = tanggal || data.hariIni;
  document.querySelector(`[name=jenis][value=${x && x.harian ? "harian" : "jam"}]`).checked = true;
  $("f-mulai").value = (x && x.mulai) || (saran && saran.mulai) || "09:00";
  $("f-selesai").value = (x && x.selesai) || (saran && saran.selesai) || "10:00";
  $("f-galat").hidden = true;
  aturJenis();
  $("dialog-form").showModal();
  $("f-nama").focus();
}

async function sesudahBerubah(pesan) {
  await muat();
  if (ui.cari.hasil) await jalankanCari();
  gambar();
  toast(pesan);
}

$("form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const kiriman = {
    kegiatan: $("f-nama").value,
    tanggal: $("f-tanggal").value,
    harian: document.querySelector("[name=jenis]:checked").value === "harian",
    mulai: $("f-mulai").value,
    selesai: $("f-selesai").value,
  };
  if (ui.edit) Object.assign(kiriman, { tanggal_lama: ui.edit.tanggal, asli: ui.edit.asli });
  $("f-simpan").disabled = true;
  try {
    await api("/api/kegiatan", ui.edit ? "PUT" : "POST", kiriman);
    ui.dipilih = kiriman.tanggal;
    ui.bulan = kiriman.tanggal.slice(0, 7);
    $("dialog-form").close();
    await sesudahBerubah(ui.edit ? "Perubahan disimpan" : "Kegiatan disimpan");
  } catch (galat) {
    $("f-galat").textContent = galat.message;
    $("f-galat").hidden = false;
  } finally { $("f-simpan").disabled = false; }
});

let calonHapus;
function mintaHapus(tanggal, x) {
  calonHapus = { tanggal, asli: x };
  $("hapus-teks").textContent = `${x.kegiatan} pada ${panjang(tanggal)} akan dihapus permanen.`;
  $("dialog-hapus").showModal();
}
$("hapus-ya").addEventListener("click", async () => {
  $("dialog-hapus").close();
  try {
    await api("/api/kegiatan", "DELETE", calonHapus);
    await sesudahBerubah("Kegiatan dihapus");
  } catch (e) { toast(e.message); }
});

/* ---------- navigasi ---------- */
const HALAMAN = { beranda: halamanBeranda, kalender: halamanKalender, jadwal: halamanJadwal, cari: halamanCari };

function gambar() {
  const nama = HALAMAN[location.hash.slice(1)] ? location.hash.slice(1) : "beranda";
  document.querySelectorAll("#nav a").forEach((a) => {
    if (a.hash === `#${nama}`) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  });
  $("halaman").replaceChildren(...[HALAMAN[nama]()].flat());
}

function pasangTema(tema) { document.documentElement.dataset.theme = tema; }
let temaAwal = "dark";  // tampilan bawaan: gelap
try { temaAwal = localStorage.getItem("tema-smartsched") || temaAwal; } catch { /* abaikan */ }
pasangTema(temaAwal);
$("tema").addEventListener("click", () => {
  const baru = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  pasangTema(baru);
  try { localStorage.setItem("tema-smartsched", baru); } catch { /* abaikan */ }
});

$("tambah").addEventListener("click", () => bukaForm(location.hash === "#kalender" ? ui.dipilih : data.hariIni));
document.querySelectorAll("[name=jenis]").forEach((r) => r.addEventListener("change", aturJenis));
document.querySelectorAll("[data-tutup]").forEach((b) => b.addEventListener("click", () => b.closest("dialog").close()));
window.addEventListener("hashchange", () => { gambar(); window.scrollTo(0, 0); });

async function mulaiAplikasi() {
  try { await muat(); gambar(); }
  catch (e) { $("halaman").replaceChildren(el("p", { class: "galat" }, e.message)); }
}
// Saat kembali ke tab ini, ambil data terbaru (misalnya setelah diubah lewat CLI).
window.addEventListener("focus", async () => {
  if (document.querySelector("dialog[open]") || location.hash === "#jadwal") return;
  try { await muat(); gambar(); } catch { /* server sedang mati */ }
});
mulaiAplikasi();
