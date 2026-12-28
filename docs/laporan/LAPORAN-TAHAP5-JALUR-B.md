# Laporan Decompile Harvest Moon GBC — Tahap 5 Jalur B

Kota lanjutan: interior bangunan pertama, NPC kota pertama, dan
district barat. Prioritas ekspansi fitur terbukti in-game di
atas persen readable; fondasi byte-identical tidak disentuh.
ROM/save pengguna tidak disertakan; yang dibagikan hanya IPS,
launcher web tanpa ROM, laporan, screenshot, dan video tes
berskrip. APK tidak dibangun di jalur ini.

## Fitur terbukti in-game

- **Interior kedai pertama bisa dimasuki/dikeluar.** Pintu di
  muka selatan bangunan barat laut pusat kota (sel id `$25`)
  masuk interior mode 12 spawn (120,208): rak dinding utara,
  meja, karpet, dinding keliling. Pintu keluar selatan
  (id `$21`) balik pusat dan mendarat persis di depan kedai
  (72,72) menghadap selatan — spawn asal interior `$CC7A=4`
  ditambah handler spawn/scroll CGB+DMG karena tabel asli
  mode 8 hanya punya asal 0..3 (indeks 4 membaca sampah).
  Collision terbukti: lari ke utara menabrak meja berhenti
  (74,92), menabrak rak berhenti (120,45), tidak menembus.
- **NPC kota pertama: Sari.** Diam di interior (168,104),
  6 sprite 16x24 bentuk sprite redesain pemilik dengan palet
  OBJ 5 teal (bentuk sama NPC farm, warna beda — sprite unik
  menyusul). Tombol A di sekelilingnya membuka dialog
  Indonesia natural sopan 2 varian bergilir lewat mesin
  dialog asli, id pesan 84 (entri placeholder kosong di tabel
  pesan, tidak bentrok id 11 NPC farm): "SARI / Halo halo!
  Aku Sari yang jaga kedai ini." dan "Mampir lagi ya? Duduk
  santai aja tidak usah buru." Belum hati/jadwal/toko jual.
- **District barat mode 11 dibuka.** Hambatan tahap 4
  terpecahkan: setup mode 11/12 memanggil fungsi soil ladang
  Peri (grid + cap tilemap, CGB bank 14 dan DMG bank 46);
  panggilan itu di-NOP, lalu tilemap/grid barat jadi
  district 2 bangunan + 2 kios + plaza + pohon, pintu timur
  balik pusat spawn (32,176). Collision bangunan terbukti
  berhenti (74,44). Sprite Peri asli tetap berdiri dekat
  pintu timur dan menghalangi sebagian lane (lane y=208
  lewat); itu perilaku asli, bukan bug patch.
- **Regresi utuh:** pusat, district utara mode 10, taman
  kolam timur mode 9, dan warp balik gudang mode 5 semua
  dilewati lagi di rute tes yang sama.

## Cara tes

1. Terapkan `Mod-HMGBC-KotaUji.ips` ke ROM sendiri (MD5
   `498c0a50a5e5cde16127617a97ad6162`), atau nyalakan toggle
   Kota Uji di launcher web. IPS manual gabungan: kota
   diterapkan **terakhir** (dispatcher kota superset
   HUD+NPC+kota; launcher sudah begitu).
2. Dari farm masuk gudang alat, jalan utara ke pusat kota.
3. Ke bangunan barat laut, berdiri di depan pintunya, jalan
   utara masuk kedai. Sapa Sari dengan tombol A dua kali
   (dialog berganti varian), jalan selatan keluar — mendarat
   di depan kedai.
4. Dari pusat jalan barat masuk district barat, keliling
   plaza, balik lewat pintu timur (lewat lane bawah sprite
   Peri).

## Bukti tes emulator

`tools/tes_tahap5_kota.py` (PyBoy, input berskrip):
**SEMUA TES KOTA TAHAP 5 LULUS**.

- Kota saja CGB: rute penuh pusat -> kedai -> dialog Sari
  varian 0 lalu 1 -> tabrak meja/rak -> keluar (72,72) ->
  barat -> plaza -> tabrak bangunan -> balik pusat (32,176)
  -> utara -> kolam timur -> balik gudang. Sprite Sari 6 +
  pemain 6 utuh di OAM.
- Kota saja DMG: pusat -> interior -> sprite Sari 6 ->
  dialog -> keluar (72,72) -> barat plaza.
- Gabungan 4 toggle urutan launcher (HUD + teks + NPC/hati +
  kota terakhir, ROM gabungan lokal MD5
  `a3688be0a69256654e5d8ed47f3d4b09`): farm bar 6 + NPC 6 +
  hati 1 + pemain 6, dialog NPC farm id 11, pusat, interior
  bar HUD tetap 6 + Sari 6 + pemain 6, dialog Sari id 84,
  keluar depan kedai, barat, balik pusat — bersih glitch,
  hook sesudah VBlank dipertahankan (append sesudah
  ModeVBlankDispatch, kerja VRAM di hook SoundUpdate;
  refresh tile kota dilewati di CGB bila NPC farm terpasang
  supaya total tulis VRAM tetap 8 byte/frame).
- Screenshot `Screenshot-HMGBC-Tahap5-*.png` + kontak
  `Kontak-Tahap5-Kota.png` dilihat sendiri: pintu kedai,
  Sari teal, dialog dua halaman, plaza barat, gabungan HUD,
  DMG dialog — semua bersih, karakter pemain utuh.
- Video `Video-Tes-HMGBC-Tahap5-Kota.mp4` 50,1 detik
  berlabel input berskrip (gabungan: masuk kedai, dialog
  Sari, keluar, district barat, balik pusat).
- Launcher web diperbarui (teks toggle kota + IPS terbaru,
  tanpa APK): `Launcher-Mod-HMGBC.html` 107.891 byte MD5
  `5afab1cc17bff1dd8db4c409b68af950`. Tes logika Node
  `launcher/tes_logika.js`: **15/15 kombinasi toggle lulus**,
  hasil launcher = IPS berurutan + checksum ulang, gabungan
  berempat MD5 sama ROM tes emulator di atas. Catatan:
  IPS jalur lain berubah paralel selama tahap ini; koordinator
  perlu embed ulang launcher saat integrasi final.

## File deliverable

| File | Ukuran | MD5 |
|---|---:|---|
| `Mod-HMGBC-KotaUji.ips` | 4.321 byte | `f5313613bfc01cccd0c217de59de3a10` |
| `Launcher-Mod-HMGBC.html` | 107.891 byte | `5afab1cc17bff1dd8db4c409b68af950` |
| `Video-Tes-HMGBC-Tahap5-Kota.mp4` | 50,1 detik | — |
| `Screenshot-HMGBC-Tahap5-*.png` | 16 kota CGB + 6 DMG + 7 gabungan | — |
| `Kontak-Tahap5-Kota.png` | ringkasan 8 screenshot | — |

Sumber: `asm/src/mod_kota_uji.asm`,
`asm/src/dialog_kota.inc` (generator
`tools/gen_dialog_kota.py`), builder
`tools/build_patch_kota_uji.py`, tes
`tools/tes_tahap5_kota.py`, docs `docs/keliling-map.md`
bagian tahap 5. ROM mod lokal MD5
`da12ef7cd7cc557eb290dd2427d16a9a`, 3.554 byte berubah,
diff hanya wilayah izin builder, IPS terverifikasi =
ROM mod persis. Stream LZ: barat tilemap 220/228 dan
atribut 130/136; interior tilemap 158/179 dan atribut
125/129. Overlap IPS kota terhadap teks hanya checksum;
terhadap HUD/NPC checksum + dispatcher superset (32 byte
beda nilai, kota harus terakhir).

## Bug ditemukan dan batas jujur

- Bukan bug patch: sprite Peri asli menghalangi sebagian
  lane dekat pintu timur district barat dan kolom tengah
  district utara; lewat jalur samping bisa.
- Interior masih memakai tile area luar (lantai/karpet/
  rak/meja dari tileset kota), jadi tampilannya belum
  interior kayu ala rumah; atribut interior semua palet 0
  karena slot atribut mode 12 hanya 129 byte. Tile interior
  asli rumah belum dipinjam (palet/waktu hari berisiko).
- Sari belum karakter penuh: diam di satu tempat, sprite
  bentuk sama NPC farm beda palet, tanpa hati/jadwal/
  jualan/hati kota. Bangunan lain di pusat/utara/barat
  masih dummy tanpa interior; baru satu interior.
- Mode 12 aslinya ladang Peri kedua dan mode 11 ladang
  Peri pertama: keduanya sekarang kota/interior, jadi
  fungsi ladang Peri asli di area itu hilang bila toggle
  kota menyala (soil di-NOP). Save lama tidak disentuh
  patch ini, tetapi progres ladang Peri tidak bisa
  dilanjutkan selama kota aktif.
- Bukti dari PyBoy + tes logika Node; hardware asli dan
  APK di HP asli belum dites di jalur ini.
