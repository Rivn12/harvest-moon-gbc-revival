# Laporan Tes HM GBC Tahap 5 — Ekspansi Fitur

Tanggal: 28 Desember 2026. Fokus tahap ini memperluas fitur terbukti
in-game, bukan persen readable semata. Sesuai permintaan, laporan ini
tanpa APK launcher; yang dilampirkan laporan, kontak screenshot, video
tes, IPS, dan zip proyek tanpa ROM/save.

## Ringkasan hasil

| Jalur | Hasil | Status |
|---|---|---|
| Fondasi readable | 446 label, 131.589 byte, 12,55% ROM, 57,1% kode traversal | 99 rentang identik, rebuild byte-identical |
| Kota | Interior kedai pertama, NPC kota Sari, district barat dibuka | Lulus emulator CGB+DMG |
| Hati NPC farm | Variasi hadiah, event hati level 1, jadwal pagi/siang/Minggu/malam | Lulus, utuh tidur/simpan/reboot |
| Teks Indonesia | 1.009 entri, 2.070 kemunculan, gaya Gen Z natural sopan | Lulus tes teks |
| Gabungan | HUD + teks + NPC/hati + kota, 15/15 kombinasi launcher | Bersih glitch |

Kode C tetap 0% karena game aslinya assembly SM83; readable assembly
naik dari 11,03% menjadi 12,55% ROM.

## Fitur baru dan cara tes

### 1. Interior kedai + NPC kota Sari + district barat

Cara tes: nyalakan toggle Kota Uji (IPS manual: kota terakhir) →
gudang alat → utara ke pusat kota → bangunan barat laut, jalan utara
masuk kedai → tekan A sapa Sari dua kali (dialog bergilir) → selatan
keluar, mendarat persis depan kedai → dari pusat jalan ke barat masuk
district barat → balik lewat pintu timur.

Hasil: interior mode 12 tampil (rak/meja/karpet), collision meja dan
rak berhenti benar, Sari diam di interior dialog Indonesia dua varian
("Halo halo! Aku Sari yang jaga kedai ini."), district barat terbuka
(2 bangunan + kios + plaza), regresi utara/kolam timur/gudang utuh,
DMG juga lulus. Hambatan Peri lama dipecahkan dengan menonaktifkan
panggilan soil setup mode 11/12 di kedua sisi bank.

### 2. Hati: hadiah, event, jadwal

Cara tes: toggle Fondasi NPC + Hati, cadangkan save dulu. Pagi tekan
A ngobrol, pilih item (START), tekan B beri hadiah. Capai 10 poin
untuk event. Cek NPC jam 12, hari Minggu, dan jam 18. Tidur/simpan,
hati harus utuh.

Hasil: benih wortel/brokoli favorit +15, benih sayur lain +10, pakan
+5, benih rumput +3; obat ditolak −3 tanpa dikonsumsi; alat/lonceng/
payung/joran ditolak 0. Penolakan tidak mengunci hadiah hari itu,
maks +20/hari. Event hati pertama: dialog 4 halaman sekali saja +
bonus +5, flag persisten, save lama yang sudah level ≥1 kena event
susulan sekali. Jadwal: 06–11 timur rumah dialog pagi, 12–17 lebih
timur dialog siang, Minggu selatan pagar dialog libur, 18–05 pulang
tidak tampil. Rute tes CGB penuh sampai tidur asli + reboot CONTINUE
hati 55 dan event utuh; DMG dan NPC-saja juga lulus.

### 3. Teks Indonesia sisa

Joran/Beliung/Payung, Isi Susu, Berry Sakti, dan satu halaman dialog
jus yang lolos kini Indonesia. Total 1.009 entri. Sisa Inggris hanya
slot sempit/gelar (Male/Female, Dog/Cat, Fall, Master Ranch).

### 4. Fondasi sistem pendukung fitur

Interaksi sel area luar, tambang bank 15, NPC area luar dengan afeksi
asli, entitas/skrip/link terpetakan. Tes sistem baru lulus: ambil
jamur di area utara terbukti di emulator. Rebuild fondasi
byte-identical, MD5 asli = rebuild, `cmp` bersih (diverifikasi ulang
saat integrasi).

## Bug ditemukan dan diperbaiki

- Bug slot inventaris saat tes hadiah kosong — diperbaiki, terkunci tes.
- District barat terhalang handler ladang Peri — dipecahkan, barat terbuka.
- Overlap IPS antar-mod hanya hook/dispatcher bersama + checksum;
  urutan aman: kota terakhir (dispatcher superset).

## Batas jujur

- Belum nikah: NPC farm masih placeholder nama, tanpa lamaran/anak/
  portrait; Sari tanpa hati/jadwal/jualan, sprite bentuk sama beda palet.
- Interior masih tile area luar, belum interior kayu rumah; bangunan
  kota lain masih dummy; sprite Peri asli menghalangi sebagian lane
  pintu timur barat; ladang Peri hilang selama toggle kota aktif.
- Jadwal NPC hanya farm, pindah seketika tanpa animasi jalan; hadiah
  belum hasil panen/produk; event baru level 1.
- Item/jam/tanggal pada sebagian tes disemai lewat memori (simulasi);
  tidur/reboot asli. Video input berskrip, bukan main manual.
- Hardware asli dan HP asli belum dites.

## Berkas

- Kontak screenshot gabungan + kota + ringkasan hati (PNG)
- Video tes kota 50,1 detik dan hati/jadwal 121,2 detik (MP4)
- IPS: HUD Stamina, Teks Indonesia, Fondasi NPC+Hati, Kota Uji
- Zip proyek tahap 5 tanpa ROM/save
