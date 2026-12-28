# Laporan Decompile Harvest Moon GBC — Tahap 4 Jalur B

Kota uji diperluas + teks sisa/papan nama + gaya bahasa natural.
Tidak menyentuh asm mod NPC/HUD/launcher (jalur C paralel),
PROGRESS, dan launcher. ROM/save tidak disertakan; yang
dibagikan hanya IPS.

## Kota diperluas: pusat + district utara + kolam timur

- IPS diperbarui `Mod-HMGBC-KotaUji.ips` 1.962 byte, MD5
  `74d46476858a058d2debe57d8f4323d4`; ROM mod lokal MD5
  `8a177a9952cb14a1a8ed7e1ddc681f43`, 1.560 byte berubah.
- Pusat mode 8 lebih padat: 4 bangunan dummy, 2 kios, plaza,
  4 pohon, jalan vertikal + 2 horizontal, pagar, 4 pintu warp
  asli (utara/barat/timur/selatan balik gudang).
- District utara mode 10 baru: 2 bangunan, 2 kios, plaza,
  pohon, jalan, pagar, warp balik pusat. Stream tilemap LZ
  244/251 byte slot, atribut 142/145 (encoder LZ optimal baru
  di `tools/lz_tilemap.py`).
- Timur mode 9 kolam asli dipertahankan sebagai taman kota.
- Barat mode 11/12 TIDAK diubah, hambatan persis: ladang Peri
  Panen — setup mengubah sel bebas grid jadi tanah solid
  `62/01` dan pemain terkunci di spawn pintu timur bahkan di
  ROM asli (terbukti emulator, rute sama ROM asli vs mod).
  District barat perlu ubah kode handler, di luar jalur ini.
- Bangunan tetap dummy solid: belum interior/NPC kota/jadwal/
  hati. Sprite Peri asli menghalangi kolom tengah district
  utara; lewat jalur samping bisa.

## Teks sisa + papan nama + gaya Gen Z sopan

- IPS teks diperbarui `Mod-HMGBC-TeksIndonesia.ips` 56.261
  byte, MD5 `fe17afd84c0d9a807c4c89417176cd18`; ROM mod lokal
  MD5 `ac9c3cf1b940f31e8c6af71c859d04ea`.
- Entri 989 -> 1.002, kemunculan fisik 2.023 -> 2.057.
  Baru tahap 4 (`tools/teks_tahap4.py`): Sapi Muda/Hamil/
  Sakit, Telur, Anak Ayam, Ayam Emas, BIJI, Susu, Penasihat
  USA, Kroisan, Waktu, Jaringan Ternak.
- Papan nama 8 node kota mode 19 digambar ulang Indonesia:
  Balik, Toko Bunga, Kedai Jus, Tukang Kayu, Gereja, Toko
  Alat, Restoran, Toko Hewan. Stream sprite CGB 948/1.009
  byte slot, DMG 966/1.028. Exit jadi Balik (slot 16 px,
  "Keluar" tidak muat).
- Gaya: 75 entri lama kaku direvisi jadi natural, ringkas,
  sopan, tanpa slang berlebihan. Contoh: "Pastikan kamu
  menyiramnya tiap hari" -> "Jangan lupa siram tiap hari ya";
  "Sebaiknya berhenti beli" -> "Udah ya stop beli dulu";
  "datang mengecek keadaanmu" -> "aku mampir buat lihat
  hasilmu"; "Silakan nikmati" -> "Silakan dicoba". Font game
  tidak punya koma/titik dua, kalimat revisi tanpa keduanya.
- Sisa Inggris jujur: nama staf, Size (slot 4), Male/Female,
  Dog/Cat, Fall, AM/PM, NO caution (slot 2).

## Overlap + bukti tes

Parse IPS langsung terhadap versi terkini saat verifikasi
(HUD `07323b16...`, Fondasi NPC `17a6d695...`): overlap kota
dan teks terhadap HUD/NPC/satu sama lain hanya global checksum
`0x014E-0x014F`, tidak ada overlap byte berbeda lain. Gabungan
4 IPS + hitung ulang checksum jalan di PyBoy sampai plaza kota
(MD5 ROM gabungan lokal `bf5baa6b304338cd7c95cfb623556629`).

Tes PyBoy input berskrip lulus semua:
- `tools/tes_patch_kota_uji.py` CGB+DMG: gudang -> pusat ->
  plaza -> utara -> balik -> kolam timur -> balik -> tabrak
  bangunan (x=136, tidak menembus) -> warp balik gudang.
  Screenshot `Screenshot-HMGBC-KotaUji4-*.png`, kontak
  `Kontak-Tahap4-KotaUji.png` dilihat sendiri.
- `tools/tes_papan_kota.py`: 8 node CGB + 2 node DMG, semua
  papan terbaca (`Kontak-Tahap4-PapanKota.png`).
- `tools/tes_mod_teks.py` lulus ulang sesudah revisi gaya.

## Batas jujur

Kota belum kota penuh ala FoMT: bangunan dummy tanpa interior,
belum NPC kota/jadwal/hati, district barat terhalang handler
ladang Peri, kolam timur masih asli. Teks belum 100% (sisa di
atas). Hardware/APK asli belum dites; bukti dari PyBoy.
Launcher belum memuat kota uji dan IPS teks terbaru — rebuild
launcher oleh koordinator/jalur launcher.
