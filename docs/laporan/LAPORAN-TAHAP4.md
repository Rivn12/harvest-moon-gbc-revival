# Laporan Decompile Harvest Moon GBC — Tahap 4

28 Desember 2026. Tahap 4 menggabungkan tiga jalur: bank readable
berikutnya + sistem dalam (A), kota diperluas + teks/papan/gaya
natural (B), dan fondasi hati NPC + NPC DMG (C), lalu diintegrasikan
ke launcher empat toggle dan dites gabungan. ROM dan save pengguna
tidak disertakan di paket mana pun; yang dibagikan hanya IPS,
launcher tanpa ROM, laporan, screenshot, dan video tes berskrip.

## Hasil per jalur

### A — Readable + sistem dalam

- Assembly readable: **412 label, 57.776 instruksi, 115.641 byte =
  11,03% ROM, 50,2% kode traversal** (naik dari 2,24% / 10,2% di
  tahap 3). 93 rentang terverifikasi IDENTIK, rebuild incbin
  byte-identical (MD5 `498c0a50a5e5cde16127617a97ad6162`).
  Kode C tetap 0% — game aslinya assembly SM83.
- Handler setup/VBlank/STAT 42 mode DMG terpetakan; record sapi
  (tahap, umur 14/21 hari, afeksi) dan ayam (umur 7 hari, telur,
  inkubasi) detail; koreksi `B8C5`–`B8CC` adalah stok makan rumah;
  cuaca TV/payung/hurricane, shipping clamp 50.000, dan mesin
  bank 0 (palet, suara, LZ, dialog) terpetakan.
  Detail: `LAPORAN-TAHAP4-JALUR-A.md`, `docs/sistem-game.md`.

### B — Kota diperluas + teks natural

- Kota uji: pusat mode 8 lebih padat, **district utara mode 10
  baru**, taman kolam timur mode 9 asli dipertahankan. Barat
  mode 11/12 tidak diubah — handler ladang Peri mengunci pemain
  bahkan di ROM asli (terbukti emulator).
- Teks Indonesia: **1.002 entri** builder, 2.057 kemunculan fisik,
  **75 entri lama direvisi** jadi bahasa natural ringkas sopan,
  papan nama 8 node kota digambar ulang Indonesia (Balik, Toko
  Bunga, Kedai Jus, Tukang Kayu, Gereja, Toko Alat, Restoran,
  Toko Hewan).
- IPS kota MD5 `74d46476858a058d2debe57d8f4323d4`, IPS teks MD5
  `fe17afd84c0d9a807c4c89417176cd18`.
  Detail: `LAPORAN-TAHAP4-JALUR-B.md`.

### C — Fondasi hati NPC + DMG

- Hati NPC uji hidup di SRAM: poin 0–100 di `$BA60`, level 0–4 di
  `$BA61`. Ngobrol pertama hari itu +5, hadiah benih pertama
  (tombol B) +10, masing-masing sekali sehari. Dialog berubah
  menurut level, label `NPC UJI  Hati N`, sprite hati di atas
  kepala makin penuh. NPC sekarang tampil juga di mode DMG.
- IPS Fondasi NPC + Hati MD5 `17a6d695907ed05955830d1772953d40`;
  IPS HUD Stamina tidak berubah MD5
  `07323b16f43a3d752025181d4a1deb80`.
  Detail: `LAPORAN-TAHAP4-JALUR-C.md`.

## Integrasi launcher empat toggle

Launcher web + APK dibangun ulang dengan empat toggle: **HUD
Stamina, Teks Indonesia, Fondasi NPC + Hati, Kota Uji (baru)**.
Tanpa ROM di dalamnya, APK tanpa izin INTERNET (terverifikasi
build: apksigner OK, zipalign OK, tidak ada `.gbc`/`.gb`/`.sav`).

| File | Ukuran | MD5 |
|---|---:|---|
| `Launcher-Mod-HMGBC.html` | 102.555 byte | `096d8a61ff070e878d830053d7ad2f7c` |
| `Launcher-Mod-HMGBC.apk` | 62.315 byte | `aa5f9c9bb69ce793ca790bc7a19dbbf8` |
| `Mod-HMGBC-HUDStamina.ips` | 799 byte | `07323b16f43a3d752025181d4a1deb80` |
| `Mod-HMGBC-TeksIndonesia.ips` | 56.261 byte | `fe17afd84c0d9a807c4c89417176cd18` |
| `Mod-HMGBC-FondasiNPCUji.ips` | 2.367 byte | `17a6d695907ed05955830d1772953d40` |
| `Mod-HMGBC-KotaUji.ips` | 1.962 byte | `74d46476858a058d2debe57d8f4323d4` |

Overlap empat IPS hanya global checksum `0x014E-0x014F` (hook
HUD/NPC identik). Tes logika Node (`launcher/tes_logika.js`):
**15/15 kombinasi toggle lulus** — hasil launcher sama persis IPS
terpilih diterapkan berurutan + checksum dihitung ulang, hasil
satu mod sama persis IPS langsungnya, gabungan berempat sama
urutan apa pun, MD5 gabungan berempat
`bf5baa6b304338cd7c95cfb623556629`.

## Bukti tes gabungan emulator

`tools/tes_tahap4_gabungan.py` (PyBoy, input berskrip, ROM gabungan
empat toggle disalin ke `/tmp`, save pengguna tidak disentuh):
**SEMUA TES GABUNGAN TAHAP 4 LULUS**.

- CGB: farm bar 6 + NPC 6 + hati 1 + pemain 6 utuh; ngobrol
  0→5 poin dialog Hati 0; hadiah benih 5→15 level 1 benih
  dikonsumsi; gudang → pusat kota → plaza → district utara.
- Papan kota mode 19: Balik, Toko Bunga, Gereja terbaca.
- DMG: farm bar 6 + NPC 6 + hati 1 + pemain 6; dialog + ngobrol
  +5; gudang → pusat kota → plaza bersih.
- Screenshot `Screenshot-HMGBC-Tahap4Gabungan-*.png`, ringkasan
  `Screenshot-HMGBC-Tahap4-Ringkasan-Gabungan.png` dilihat sendiri
  (bar, NPC+hati, dialog, plaza, utara, papan bersih tanpa glitch),
  video `Video-Tes-HMGBC-Tahap4-Gabungan.mp4` 33,4 detik
  (potongan rute berskrip farm→dialog→hadiah→plaza→utara).

Tes jalur masing-masing juga lulus sebelumnya: sistem tahap 4
(sapi/ayam/stok makan), kota CGB+DMG + papan 8 node, hati
CGB+DMG termasuk tidur hari 2 dan reboot CONTINUE.

## Batas jujur

- Ini fondasi, bukan decompile selesai: readable 11,03% ROM,
  kode C 0%, sisi CGB belum readable menyeluruh.
- Kota belum kota penuh ala FoMT: bangunan dummy tanpa interior,
  belum NPC kota/jadwal/hati kota, district barat terhalang
  handler ladang Peri, kolam timur masih asli.
- NPC uji belum karakter nikah: tanpa nama asli/jadwal/lamaran/
  nikah/anak, hadiah baru benih. Cadangkan save sebelum pertama
  kali memasang mod hati.
- Teks belum 100%: sisa Inggris di slot sempit (Size, Male/Female,
  Dog/Cat, Fall, AM/PM, nama staf).
- Bukti dari emulator PyBoy dan tes logika Node; hardware asli
  dan APK di HP asli belum dites.
