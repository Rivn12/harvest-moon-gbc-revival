# Laporan Tes HM GBC Tahap 6 — Kota Berfungsi (Integrasi Final)

Tanggal: 28 Desember 2026. Fokus tahap ini kota: sistem kota
asli terpetakan, kota jalan bebas berfungsi, NPC kota
berhati/jadwal/jualan. Sesuai permintaan, laporan ini tanpa
APK launcher; yang dilampirkan laporan, kontak screenshot,
video tes, IPS, dan zip proyek tanpa ROM/save/APK. ROM
pribadi tidak didistribusikan; yang dibagikan hanya IPS
untuk diterapkan ke ROM sendiri (MD5 acuan
`498c0a50a5e5cde16127617a97ad6162`, Harvest Moon GBC USA).
Cadangkan save dulu sebelum pertama pasang (hati Sari/Raka
memakai blok SRAM baru dengan magic pengaman).

## Ringkasan hasil

| Jalur | Hasil | Status |
|---|---|---|
| A kota asli | 8 node mode 19, jam toko, katalog/harga/syarat, transaksi, possessions | 44 cek emulator lulus, 22 screenshot |
| B kota jalan bebas | 4 interior, layanan toko asli, transaksi Bimo, Tia berkeliaran | Lulus CGB+DMG+gabungan |
| C NPC kota | Sari hati/jadwal/jualan + Raka hati/jadwal/hadiah | Lulus build percobaan, lalu diintegrasikan |
| Integrasi final | Satu IPS kota tahap 6, gerbang kedai, Tia jalur selatan, shipping diperbaiki | Semua tes final lulus, 32/32 toggle |

IPS final: `Mod-HMGBC-KotaTahap6.ips` 11.322 byte, MD5
`331a5fcd0377738d4a026ddd85b1b165` (alias
`Mod-HMGBC-KotaUji.ips` isi sama persis supaya toggle kota
lama tetap menunjuk patch final). Urutan manual: HUD +
teks + NPC farm dulu, IPS kota tahap 6 **terakhir**
(dispatcher superset). Tidak ada lagi IPS kota dan IPS NPC
kota terpisah yang urutannya bisa salah.

## Fitur dan cara tes

### 1. Kota jalan bebas + 4 interior + layanan asli

Cara tes: terapkan IPS final terakhir → dari farm masuk
gudang alat → jalan utara ke pusat kota → masuk empat
bangunan pusat dari pintunya → sapa penghuninya → keluar,
mendarat persis di depan bangunan asal.

Hasil: kedai Sari barat laut, toko bunga Rani timur laut,
toko alat Dimas barat daya, restoran Bimo tenggara (semua
memakai ulang interior mode 12, sub-area dipilih posisi
pemain; layout ruang sama, penghuni/dialog/layanan beda —
dinyatakan apa adanya). Ngobrol Rani membuka toko bunga
asli mode 20, Dimas toko alat asli mode 23 (jam buka toko
asli berlaku; keluar toko balik kota node mode 19, perilaku
asli). Beli benih lobak terbukti uang 500 → 380, stok +1.
Bimo makan 100G: uang 500 → 400, stamina 50 → 80; uang
kurang/kenyang tidak dipotong. Tia berkeliaran di jalur
selatan plaza (x 88..152, y 152, berhenti saat dialog).
District barat/utara/kolam timur/gudang regresi utuh,
collision meja/rak/bangunan tidak menembus.

### 2. Sari + Raka: hati, jadwal, hadiah, jualan

Cara tes: pagi ke kedai barat laut, sapa Sari (A), sapa
lagi buat tawaran benih wortel 200G (kiri/kanan + A buat
YA/TIDAK), beri hadiah B tanpa arah. Siang Sari di plaza
pusat dan Raka di district barat; Minggu Sari di barat dan
Raka di plaza; pagi Raka di district utara; malam keduanya
pulang.

Hasil: hati SRAM Sari `$BA6B-$BA73`, Raka `$BA74-$BA7C`
(poin 0–100, level 0–4, sprite hati di atas kepala makin
penuh). Ngobrol pertama hari itu +5 + dialog jadwal,
berikutnya dialog level hati. Hadiah sekali sehari:
favorit +15 (Sari benih tomat/jagung, Raka pakan sapi/
ayam), benih sayur +10, pakan +5, rumput +3, dikonsumsi +
stok ikut berkurang; obat ditolak −3 tanpa dikonsumsi,
alat ditolak. Jualan Sari: YA sukses uang −200, stok
wortel +1, item masuk tas bila belum terbawa; batal/uang
kurang/tas penuh/stok 99 tidak memotong apa pun. NPC
pindah seketika saat jam/hari berubah (belum jalan kaki),
badan belum solid (bisa ditembus).

### 3. Sistem kota asli terpetakan

Kota mode 19 bukan jalan bebas: 8 node siklus ±1, node
awal Exit, toko/gereja 08.00–17.59, Juice Bar
18.00–23.59, tepat jam tutup ditolak hanya suara. Katalog,
harga, dan syarat lengkap di `docs/sistem-kota.md`
(benih musiman, Sprinkler, Cheese/Butter Maker, beli/jual
sapi-ayam, Church pray/fortune/organ, possessions mode
27). Transaksi terbukti emulator: benih, Sprinkler, jus,
ayam, sapi, material, cake.

## Bug ditemukan dan diperbaiki

Audit menyeluruh sesuai permintaan "pokoknya liatin jika
ada bug": collision tak terlihat, dialog tumpang tindih,
glitch sprite/VBlank, warp landing semua pintu, NPC
terpotong tepi, save/tidur/reboot, 32 kombinasi toggle
CGB+DMG, transaksi uang/item.

Diperbaiki di integrasi final:

1. **Shipping hilang Exit kota jam 16.00 (bug ROM asli).**
   Handler Exit mengoleksi shipping, lalu event farm jam 17
   mengoleksi ulang akumulator kosong dan menimpa hasilnya
   0. Perbaikan: koleksi di Exit di-NOP (CGB bank 9
   `$42C2`, DMG bank 41 `$42B5`), event farm jam 17
   mengoleksi sekali + dialog, tidur membayarnya. Terbukti
   CGB+DMG (seed 123: terkoleksi 123, uang 500 → 623
   sesudah tidur) dengan pembanding ROM asli yang masih
   kehilangan shipping. Exit jam 16 lewat menit 0: event
   terlewat tapi akumulator tetap dibayar saat tidur.
2. **Sari dobel / dialog hantu kedai.** Gambar/dialog/palet
   sub-area kedai digerbang di lapisan kota; Sari terjadwal
   yang tampil. Gerbang percobaan jalur C yang mematikan
   semua NPC kota dicabut — Rani/Dimas/Bimo/Tia tetap hidup.
3. **Sari ikut tampil di interior lain pagi hari.** Jadwal
   kedai pagi sekarang cek sub-area 0 (mode 12 dipakai
   bersama 4 interior). Ketemu dari tes dialog Dimas yang
   membuka dialog Sari.
4. **Dialog kota menimpa dialog NPC farm.** Dialog kota
   lama di bank 9 `$7700` menimpa dialog level/hadiah NPC
   farm di gabungan toggle (dialog jadwal selamat karena
   offsetnya di luar jangkauan). Dipindah ke padding bank
   11 `$7C17`; dialog level farm gabungan terbukti utuh.
5. **Palet hati salah mendarat.** Blok hati tahap 6 ditulis
   berurutan dari palet OBJ 2 sehingga mendarat di palet 4
   entitas district dan hati palet 6 tidak pernah ditulis.
   Indeks sekarang dilompatkan ke palet 6.
6. **Raka/Tia bentrok plaza.** Tia digeser ke jalur selatan
   plaza y 152; Sari siang/Raka Minggu di (120,120) dan
   Tia hidup bersamaan, dialog zona tumpang tindih
   dimenangkan tahap 6, tidak ada dialog dobel.
7. Bug jalur B/C sebelumnya tetap diperbaiki: deteksi
   sub-area utara selalu bunga, dialog tumpang, trampoline,
   palet tertukar, id dialog bentrok, uang/item jualan,
   NPC terpotong, hati/save, jadwal warp (detail di laporan
   jalur B/C).

Ditemukan, didokumentasikan, **belum** diperbaiki (bug ROM
asli di luar fokus kota jalan bebas): input jumlah toko
terbalik arah (Left menambah), teks Sprinkler varian
diduga tertukar, handler Sprinkler menulis `$FF` ke alamat
ROM/register MBC3, Carpenter expansion menyalin 6 byte ke
record stride 5, penolakan kota jam tutup tanpa dialog
penjelasan. Detail + bukti di `LAPORAN-TAHAP6-JALUR-A.md`.

## Bukti tes emulator

Semua PyBoy input berskrip (bukan main seperti manusia);
jam/tanggal/uang/item sebagian disemai sebagai simulasi
waktu berlalu, tidur dan reboot asli. Screenshot dilihat
sendiri (kontak final 12 layar: plaza Sari+Tia, Raka+Tia,
kedai, dialog, shipping, Rani, Bimo, tawaran beli,
gabungan, DMG, node kota — bersih, karakter utuh, hati
merah di atas kepala).

- `tools/tes_tahap6_kota_asli.py` — kota asli, 44 cek lulus.
- `tools/tes_tahap6_kota.py` — kota final CGB/DMG/gabungan/
  audit, 32/32 toggle, dialog spam, tidur/save/reboot.
- `tools/tes_tahap6_npc_kota.py` — Sari/Raka audit overlap/
  CGB/DMG/gabungan, hati utuh tidur + reboot CONTINUE.
- `tools/tes_tahap6_final.py` — integrator: shipping
  CGB/DMG + pembanding asli, plaza bertiga, interior pagi,
  dialog level farm gabungan, video final 70,2 detik,
  kontak final.
- Video: `Video-Tes-HMGBC-Tahap6-Final.mp4` (gabungan,
  berlabel input berskrip) +
  `Video-Tes-HMGBC-Tahap6-Kota.mp4` (gabungan jalur B).

## Batas jujur / sisa risiko

- Badan NPC kota belum solid, NPC pindah seketika tanpa
  animasi jalan/arah, sprite bentuk sama beda palet,
  interior keempat bangunan layoutnya sama, bangunan
  district utara/barat masih dummy tanpa interior.
- Belum lamaran/pernikahan, event hati khusus Sari/Raka,
  hadiah hasil panen/produk. Transaksi beli yang dialognya
  terbuka saat jam melewati 12.00 tetap selesai (uang/item
  konsisten, kedai terasa tutup terlambat).
- Toko asli mengikuti jam buka aslinya; ngobrol Rani/Dimas
  malam hari membuka toko yang mungkin tutup (dialog asli).
- Audit toggle dari savestate farm + rute pusat bila kota
  on, bukan new game penuh per kombinasi; rute penuh
  dibuktikan di kota saja CGB/DMG dan gabungan 4 toggle.
- Jual sapi/ayam, possessions, ekspansi rumah, item mahal,
  mukjizat pray baru dipetakan dari kode, belum dites
  emulator. Flag blokir kota dan skor tertentu belum
  bernama final.
- Bukti dari PyBoy; hardware asli dan APK di HP asli belum
  dites tahap ini. Launcher belum di-embed ulang IPS tahap
  6 (tanpa APK sesuai permintaan); IPS manual kota terakhir.

## File

- `Mod-HMGBC-KotaTahap6.ips` (+ alias `Mod-HMGBC-KotaUji.ips`)
  — IPS final satu paket.
- `Laporan-Tes-HMGBC-Tahap6.md` / `.txt` — laporan ini.
- `Kontak-Tahap6-Final.png`, `Screenshot-HMGBC-Tahap6-*.png`
  — bukti screenshot.
- `Video-Tes-HMGBC-Tahap6-Final.mp4` — video tes berskrip.
- `Decompile-HMGBC-Tahap6.zip` — proyek tanpa ROM/save/APK.
- Sumber: `asm/src/mod_kota_uji.asm`,
  `asm/src/mod_npc_kota_tahap6.asm`, dialog `.inc`,
  `tools/build_patch_kota_uji.py`, tes tahap 6,
  `docs/sistem-kota.md`, `docs/keliling-map.md`,
  `LAPORAN-TAHAP6-JALUR-A/B/C.md`.
