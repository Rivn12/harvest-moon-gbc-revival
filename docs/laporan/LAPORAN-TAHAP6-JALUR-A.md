# Laporan Tahap 6 Jalur A — Sistem Kota Asli

Fokus: peta kota 8 node mode 19, toko mode 20–26, possessions
mode 27. Detail teknis di `docs/sistem-kota.md`. Bukti emulator:
`tools/tes_tahap6_kota_asli.py`, ROM asli, PyBoy CGB, input
berskrip, **44 cek lulus, 22 screenshot** + kontak
`Screenshot-HMGBC-Tahap6-Kontak-Kota.png` di `~/workspace/your_files/`.
Seed tes (jam, uang, flag sprinkler + tanggal event, flag organ,
sel rumput, akumulator shipping) dinyatakan di docstring tes;
transaksi, warp, dan dialog dijalankan game sendiri lewat tombol.
ROM/save/savestate tidak disertakan; savestate tes hanya di RAM
proses.

## Temuan utama

- Kota mode 19 bukan jalan bebas: 8 node siklus ±1. Left/Down =
  node berikutnya, Right/Up = sebelumnya, wrap 0↔7. Node awal
  masuk dari farm **0 Exit** (`01:6AD5` memasang `CD2A=0`),
  mengoreksi catatan lama yang menyebut Church. Kembali dari
  toko mempertahankan node yang sama.
- Jam: toko/gereja 08.00–17.59, Juice Bar 18.00–23.59, tepat jam
  tutup ditolak hanya dengan suara, tanpa dialog. Flag
  `B890/B891/B899` memblokir semua node bukan Exit, `B89A=1`
  memblokir Church; arti persis flag belum bernama final.
- Exit kota memajukan jam 1 jam (jam 5 jadi 05.52), warp farm
  spawn `C910=5`, dan pukul 16.00 mengoleksi shipping.
- Dua interpreter script native-code paralel: logika bank 9
  (`CD28`, `09:46ED`) dan teks/transaksi bank 27 (`CD6C`,
  `27:4001`), disinkronkan flag `CD6B`. Menu 5 baris terlihat,
  record item stride 5 (detail, dialog, ikon), SELECT window
  uang "Latest Funds" tanpa overlap portrait/ikon/kursor.
- Portrait NPC statis dari stream LZ bank `1C`: Flower rambut
  pink, Juice pirang, Carpenter berjenggot, Tool rambut merah,
  Restaurant rambut cokelat, Animal tua berkumis, Church
  berkerudung biru. Nama penjaga tidak disebut teks.
- Katalog/harga/syarat lengkap di `docs/sistem-kota.md`,
  termasuk: benih Fall/Winter terbelah huruf pertama nama
  pemain; Apple Juice sesudah total hari 134; Sprinkler
  >= 7 hari sejak event; Cheese/Butter Maker `B942 >= 200`
  30000G; P.Medicine `B945 >= 8`; beli sapi butuh 54 sel
  rumput, ayam 36 sel; harga jual sapi 5000/8000/12000, ayam
  500/15000 (dari kode, jual belum dites emulator).
- Church gratis: Pray (mukjizat sapi sakit 1/16, proteksi sapi
  1/32, sekali per hari `BA3F`), Fortune Telling (stamina dan
  `B8F2` ±10 / normal), organ via SELECT bila `B8D1 != 0`
  (40 nada `CB68`, terbukti screenshot nada "SE24").
- Possessions mode 27 bukan toko: masuk dari rumah mode 2
  (`02:58A5`), B pulang ke mode 2, A ganti halaman
  pemain/pet/kuda/sapi/ayam.
- Transaksi terbukti emulator: 2 Turnip 240G + Water Can
  gratis, Sprinkler 2000G, Orange Juice 300G, ayam 500G,
  sapi net 5000G (refund sementara di entri nama, dipotong
  sesudah nama selesai), material +50/500G, Cake 300G.
  Uang kurang/batal tidak memotong dari kode PayFixed/PayQty;
  batas stok 99 dan uang pas belum dites khusus.

## Audit bug

Permintaan tambahan: "pokoknya liatin jika ada bug". Hasil audit
warp, jam, transaksi, dialog, dan save sesudah kota/toko:

### Ditemukan, terbukti emulator

1. **Shipping hilang bila Exit kota pukul 16.00.** Handler Exit
   `09:431D` memindahkan akumulator shipping `B93D` ke `B8FC`,
   jam maju ke 17.00, lalu event farm jam 17 `01:7951`
   mengoleksi ulang akumulator yang sudah kosong dan menimpa
   `B8FC=0`. Tes: shipping seed 123, Exit jam 16 -> farm jam 17,
   `B93D=0`, `B8FC=0`, uang tidak berubah, dialog farm
   "There is no shipment today?" Jadi hasil shipping hari itu
   hilang, bukan dibayar saat tidur (`02:67AE` membayar `B8FC`).
   Ini bug ROM asli; jalur A pemetaan, tidak dibuat patch.
2. **Input jumlah terbalik arah.** QtyInput `27:4218`: Left
   menambah, Right mengurangi (terbukti qty 0->2->1). Panah UI
   di screenshot menunjuk kiri di samping angka, jadi mungkin
   disengaja, tapi tetap keanehan UX yang gampang salah tekan.
3. **Teks Sprinkler varian tertukar dugaan.** Punya Water Can
   -> "2000G along with A Water Can", lalu flag Water Can
   dibersihkan sesudah bayar; tidak punya -> "2000G." polos
   tanpa dapat Water Can. Terbukti emulator bayar 2000G,
   `B8AF=1`, `B8AE=0`. Teks "along with" lebih masuk akal untuk
   yang belum punya, jadi cabang teks diduga tertukar.

### Ditemukan di kode, dampak terbatas/belum terbukti

4. **Handler `27:4418` menulis `$FF` ke ROM.** Sesudah beli
   Sprinkler, bila item Water Can `$0A` ada di slot inventaris
   `B8F8-B8FA`, handler menulis `$FF` ke `[HL]` yang menunjuk
   byte sesudah parameter di bank 27 (`$4974`), bukan ke flag.
   Flag `B8AE` tetap dibersihkan baris berikutnya. Di MBC3
   alamat `$4974` adalah register pilih bank RAM/RTC, nilai
   `$FF` tidak valid dan praktis diabaikan; tidak terlihat
   merusak save di tes. Tetap bug kode asli.
5. **Carpenter expansion menyalin 6 byte** ke record menu
   stride 5 (`09:4EB0`), byte keenam `$3E` menimpa byte sesudah
   record expansion. Kemungkinan menimpa slot menu kosong/ikon
   placeholder; dampak visual/logika belum terbukti.
6. **Penolakan kota tanpa penjelasan.** Jam tutup dan flag
   blokir hanya suara `$51`, tidak ada dialog. Pemain tidak
   diberi tahu alasan tidak bisa masuk.
7. **Dokumen lama salah node awal** (Church, seharusnya Exit).
   Diperbaiki di `docs/sistem-kota.md` dan laporan ini;
   `docs/keliling-map.md` tidak diubah jalur ini.

### Tidak ditemukan

- Warp mendarat salah: semua toko pulang ke node sama, Exit
  mendarat tepi barat farm mode 1, nama sapi pulang ke Animal
  Shop. Tidak ada warp nyasar di rute tes.
- Jam toko: batas buka/tutup Flower dan Juice sesuai record;
  tepat jam tutup ditolak sesuai kode `buka <= jam < tutup`.
- Transaksi uang/item: potongan dan stok/flag sesuai harga di
  semua transaksi tes; beli sapi net 5000G bukan gratis
  (refund sementara memang desain entri nama).
- Dialog tumpang tindih: screenshot kontak 22 layar bersih;
  SELECT uang, kursor, panah scroll, label detail, pilihan
  Buy/Don't Buy, dan input jumlah tidak saling menimpa.
  Catatan proses tes: menekan A berulang sesudah transaksi
  bisa membeli lagi karena menu langsung aktif — itu perilaku
  normal game, bukan bug; helper tes keluar toko memakai B
  berulang supaya tidak membeli item berikutnya.
- Save rusak sesudah kota/toko: magic `BackUp_Check!#$%` utuh,
  savestate di memori dimuat ulang dengan mode/uang/stok sama.
  Tidak ada bukti korupsi save dari rute kota/toko.

### Diperbaiki

- Hanya koreksi dokumen dan kode tes: node awal Exit, semantik
  cabang Sprinkler (`27:4949`, bukan Milker), helper keluar
  toko B berulang, dan assertion bug shipping. Tidak ada patch
  ROM dibuat di jalur A, jadi bug ROM asli di atas **belum
  diperbaiki di game**, hanya didokumentasikan dan dibuktikan.

### Sisa risiko

- DMG dan hardware asli belum dites; pasangan bank teks dugaan
  bank 59 belum diverifikasi ulang.
- Jual sapi/ayam, possessions, ekspansi rumah, Cheese/Butter
  Maker, mukjizat pray, menu kosong, stok 98/99, uang pas/
  kurang 1, dan flag blokir kota belum dites emulator; baru
  dipetakan dari kode.
- Exit kota jam 17.00–23.00 dan 00.00–04.00, rollover tanggal
  saat Exit, dan tulis grid `AE30/AE31` pukul 18.00 belum
  diaudit emulator; risiko shipping serupa di jam lain belum
  tertutup.
- Flag `B890/B891/B899/B89A`, skor `B942/B945/B8F2`, dan biaya
  ekspansi rumah belum bernama/terpetakan final.

## File

- `docs/sistem-kota.md` — peta sistem kota bersih ala programmer.
- `tools/tes_tahap6_kota_asli.py` — tes emulator 44 cek.
- `LAPORAN-TAHAP6-JALUR-A.md` — laporan ini.
- Screenshot di `~/workspace/your_files/`:
  `Screenshot-HMGBC-Tahap6-01..20*.png` (termasuk 16b/16c) dan
  `Screenshot-HMGBC-Tahap6-Kontak-Kota.png`.

Tidak mengubah `tools/build_patch_kota_uji.py` atau asm mod kota.
Tidak membuat APK. Tanpa nama pribadi pengguna di file.
