# Laporan Decompile Harvest Moon GBC — Tahap 6 Jalur C

Sari berhati + jadwal + jualan, dan NPC kota berikutnya Raka.
Dikerjakan di file baru saja supaya tidak menimpa jalur B yang
sedang mengubah `tools/build_patch_kota_uji.py` dan
`asm/src/mod_kota_uji.asm` (selama tahap ini IPS kota berubah
beberapa kali; audit terakhir memakai IPS kota MD5
`c4fd1535e3d7a85917c9333e568e916a`). ROM/save pengguna tidak
disertakan; bukti dari build percobaan di `/tmp` (IPS yang ada
+ overlay tahap 6 terakhir) dan screenshot PyBoy. APK tidak
dibangun, tidak ada nama pribadi, teks Gen Z natural sopan.

## Fitur terbukti in-game (build percobaan)

- **Sari hati**: blok SRAM `$BA6B-$BA73` (poin 0-100, level
  0-4 ambang 10/30/60/90, cap hari, flag harian, total
  ngobrol/hadiah, magic `$A8`). Ngobrol pertama hari itu +5
  dengan dialog jadwal, berikutnya dialog level hati 5 level
  x 2 varian berlabel `SARI  Hati N`, sprite hati di atas
  kepala makin penuh per level.
- **Sari jadwal**: pagi 06.00-11.59 kedai mode 12 (168,104)
  dan jualan buka; siang 12.00-17.59 plaza pusat mode 8
  (120,120); Minggu 06.00-17.59 district barat mode 11
  (120,120); malam 18.00-05.59 pulang, tidak tampil dan
  tidak bisa diajak ngobrol di kedai. Pindah seketika saat
  jam/hari berubah (belum jalan kaki), bisa ditembus.
- **Sari jualan**: ngobrol lagi di kedai pagi membuka tawaran
  benih wortel 200G dengan pilihan YA/TIDAK mesin dialog asli
  (header pilihan pola pesan tidur, callback sebank dialog).
  YA sukses: uang SRAM 24-bit `$B8EF` berkurang 200 lalu
  `ClampFormatMoney $1056` asli, stok wortel `$B8D8` +1, flag
  punya `$B8BB`=1, item `$50` masuk slot kosong pertama bila
  belum terbawa (bila sudah terbawa stok saja naik, tidak
  dobel item). Batal, uang kurang, dan tas penuh tanpa wortel
  terbawa: uang/stok/item tidak berubah. Stok 99 juga ditolak
  sebelum uang dipotong.
- **Raka, NPC kota berikutnya**: penjaga kios pakan, hati
  SRAM `$BA74-$BA7C` magic `$A9`, dialog level/jadwal/hadiah
  sama strukturnya. Jadwal pagi district utara mode 10,
  siang district barat mode 11, Minggu plaza pusat mode 8,
  malam pulang. Sari dan Raka tidak pernah satu mode pada
  slot yang sama.
- **Hadiah** (B tanpa arah, item slot terpilih, sekali
  sehari): favorit Sari benih tomat/jagung dan favorit Raka
  pakan sapi/ayam +15, benih sayur lain +10, pakan +5,
  rumput +3, semua dikonsumsi dan stok benih/pakan ikut
  berkurang (flag punya mati saat stok habis, stok 0 tidak
  underflow); obat/ramuan ditolak -3 sekali sehari tanpa
  dikonsumsi, alat ditolak tanpa perubahan. Penolakan tidak
  mengunci hadiah hari itu.
- Sprite bentuk redesain pemilik yang sama, palet beda: Sari
  OBJ 3 teal, Raka OBJ 2 oranye, hati OBJ 6 merah tile CGB
  `$D7` / DMG `$DD`. Palet 4 (entitas game district) dan 5
  (NPC kota jalur B) sengaja dihindari. Refresh tile hati
  hanya potongan frame ganjil 14/15 yang idle di HUD/NPC
  farm/kota, jadi total tulis VRAM tetap 8 byte/frame di
  semua kombinasi toggle.

## Audit bug (permintaan "pokoknya liatin jika ada bug")

Ditemukan dan diperbaiki selama tahap ini:

1. **Dialog tumpang tindih**: dialog kota lama masih bisa
   membuka id 84 saat Sari tidak terjadwal di kedai
   (siang/Minggu/malam) dari posisi diamnya. Dispatcher
   VBlank tahap 6 jalan sebelum kota (dialog baru membuat
   cek kota skip), plus shim konsumsi tombol A di zona Sari
   kedai saat Sari absen. Tes malam: A di kedai tidak membuka
   dialog apa pun, state dialog bersih sesudah setiap tutup.
2. **Trampoline salah alamat**: trampoline kota menunjuk
   dispatcher VBlank kota di `$762C`; tanpa trampoline sendiri
   VBlank tahap 6 tidak pernah jalan (sesi kosong ketahuan
   tes). File tahap 6 kini membawa hook/trampoline sendiri.
3. **Palet tertukar**: indeks palet OBJ `$88` ternyata palet
   1, bukan 2; screenshot menunjukkan Sari merah dan Raka
   teal. Diperbaiki ke `$90` (offset palet 2), screenshot
   diulang sesudahnya.
4. **Id dialog bentrok jalur B**: id 85-90 sekarang dipakai
   dialog Rani/Dimas/Bimo/Tia jalur B. Dialog tahap 6 pindah
   ke 84 (Sari A, dialihkan dari Sari lama), 91 (Raka A),
   92 (Sari B), 93 (Raka B).
5. **Uang/item jualan salah**: cek stok penuh, tas penuh, dan
   uang kurang semua sebelum pemotongan; beli kedua saat
   wortel terbawa tidak mendobel item; hadiah benih/pakan
   mengurangi stok (mod farm lama tidak), stok 0 tidak
   underflow ke 255.
6. **NPC terpotong**: clipping per baris sprite pola farm;
   tes tepi barat plaza sprite tetap utuh/keluar bersih,
   hati hilang duluan saat di luar layar, pemain tidak rusak.
7. **Hati/save**: tidur asli (tanggal maju, hati Sari 37
   level 2 dan Raka 30 level 2 utuh) lalu simpan + reboot
   CONTINUE hati/uang/stok utuh persis. Save lama aman lewat
   magic per blok; tetap backup save sebelum pertama pasang.
8. **Jadwal warp**: sesi WRAM `$CF10` divalidasi magic +
   mode + posisi di append, dibersihkan di luar mode kota;
   warp pusat/kedai/barat/utara dan ganti jam/hari di tempat
   semua menunjukkan NPC yang benar, tidak ada NPC basi.
9. **Kombinasi toggle**: audit overlap byte tahap 6 terhadap
   IPS HUD/teks/NPC farm/kota hanya di titik integrasi yang
   disengaja (hook/trampoline, dispatcher bank 9, entri pesan
   84/91-93, gerbang append kota, checksum). Gabungan
   HUD+teks+NPC farm+kota+tahap 6 jalan: bar + NPC farm di
   farm, Sari + hati + bar di kedai, Raka di barat. DMG juga
   jalan (dialog, beli, sprite + hati `$DD`).

Sisa risiko jujur:

- **Integrasi final belum aman tanpa merge jalur B.**
  Gerbang `ret` di append kota bank 15 `$7900` di build
  percobaan mematikan gambar NPC kota jalur B (Tia plaza,
  Rani/Dimas/Bimo interior) supaya Sari tidak dobel; dialog
  mereka masih bisa jalan dari zona posisinya. Integrator
  harus menggerbang gambar/dialog sub-area kedai dan Tia di
  `mod_kota_uji.asm` menurut jadwal/flag tahap 6, bukan
  memakai gerbang ret ini apa adanya. Urutan IPS wajib kota
  lalu tahap 6 terakhir; urutan terbalik membuat dispatcher
  kota menimpa tahap 6 (fitur mati) dan entri id 84 kembali
  ke dialog Sari lama dengan offset tahap 6 (dialog sampah).
- Raka dan Tia sama-sama NPC plaza; integrator memilih
  keduanya hidup berdampingan (jadwal Tia perlu digeser dari
  plaza 120,120 saat Sari/Raka di sana) atau salah satu.
- NPC pindah seketika, belum animasi jalan/arah, belum
  collision badan, sprite bentuk sama beda palet.
- Transaksi beli yang dialognya terbuka saat jam melewati
  12.00 tetap selesai; uang/item konsisten, hanya kedai
  terasa tutup terlambat.
- Hadiah hasil panen/produk belum bisa diberikan (item
  seperti itu belum ada di inventaris); event hati khusus
  Sari/Raka belum ada; lamaran/pernikahan belum.
- Belum dites hardware asli, festival, dan link. Tile hati
  DMG `$DD` terbukti di rute tes ini, belum di semua mode.

## Cara tes sesudah integrasi

1. Nyalakan toggle Kota Uji lalu tahap 6 terakhir (launcher
   perlu toggle baru dari integrator), atau terapkan IPS kota
   lalu IPS tahap 6 ke ROM sendiri dan hitung ulang checksum.
2. Pagi ke kedai barat laut pusat: sapa Sari (A), sapa lagi
   untuk tawaran benih wortel, pilih YA/TIDAK dengan
   kiri/kanan + A. Beri hadiah dengan B tanpa arah.
3. Siang Sari di plaza pusat dan Raka di district barat;
   Minggu Sari di barat dan Raka di plaza; pagi Raka di
   district utara; malam keduanya pulang.

## Bukti tes

`tools/tes_tahap6_npc_kota.py` (PyBoy, input berskrip;
jam/tanggal/item/uang sebagian disemai sebagai simulasi waktu
berlalu, tidur dan reboot asli): **SEMUA TES TAHAP 6 NPC KOTA
LULUS** — audit overlap, CGB rute penuh kedai/jualan/hadiah/
jadwal tiga district/Minggu/utara/malam/tas penuh/tidur/
reboot, DMG, dan gabungan empat IPS + tahap 6. ROM
percobaan lokal kota+tahap6 MD5
`04160ea75a373a8c7506dae71715ce54`, gabungan MD5
`04c95d1fee743b6e48e4241ec0abef40` (di /tmp, tidak dibagikan).
Screenshot `Screenshot-HMGBC-Tahap6-1-Sari-Kedai.png` sampai
`-11-Kedai-Malam.png`, `Screenshot-HMGBC-Tahap6-DMG-*.png`,
`Screenshot-HMGBC-Tahap6-Gabungan-*.png` dilihat sendiri:
tawaran YA/TIDAK terbaca, Sari teal di kedai/plaza, Raka
oranye di barat, hati di atas kepala, bar HUD gabungan utuh,
tidak ada sprite/dialog rusak. (Screenshot Tahap6 lain di
folder yang sama adalah milik jalur B.)

## File

Baru jalur C: `tools/dialog_kota_tahap6.py` (generator),
`asm/src/dialog_kota_tahap6_sari_a.inc`,
`asm/src/dialog_kota_tahap6_sari_b.inc`,
`asm/src/dialog_kota_tahap6_raka_a.inc`,
`asm/src/dialog_kota_tahap6_raka_b.inc` (hasil generator),
`asm/src/mod_npc_kota_tahap6.asm`,
`tools/tes_tahap6_npc_kota.py`, laporan ini.
Alokasi: kode bank 32 `$7700` (append) + `$7900` (VBlank,
berakhir sebelum `$7F00`), dialog bank 31 `$7932` / bank 28
`$7ACD` / bank 38 `$7A63` / bank 6 `$7B06`, dispatcher bank 9
`$7600`, flag `$00F4`, hati SRAM `$BA6B-$BA7C`, sesi WRAM
`$CF10-$CF18`. File jalur B tidak diubah jalur ini.
