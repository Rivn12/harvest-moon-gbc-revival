# Decompile Harvest Moon GBC (USA)

Reverse engineering mandiri *Harvest Moon GB* versi USA (SGB Enhanced,
GB Compatible) untuk pemakaian pribadi pemilik ROM. Target akhirnya:
mod bebas ala *Friends of Mineral Town*, termasuk fitur nikah yang
dibangun bertahap di atas mesin game aslinya.

ROM tidak disertakan di proyek ini. Semua build mengambil ROM milik
pengguna sebagai input lokal.

## Keadaan tahap 7 — integrasi final ala FoMT

Sembilan IPS bebas urutan sesudah teks Indonesia (kambing
sesudah teks supaya labelnya menang): Teks Indonesia, HUD
Stamina, Fondasi NPC, Kota Tahap 7, Nikah, Kambing, Tas
Numpuk, Festival Bunga, Snapshot Peternak. Dispatcher v4
identik di semua IPS; overlap hanya byte identik itu,
checksum, dan label kambing terhadap teks.

- NPC farm, pasangan, anak, dan NPC kota berjalan kaki
  4 arah dengan fase kaki bergantian, menoleh saat diam,
  berhenti saat dialog/pemain menghalangi, badan solid.
  Jadwal antar lokasi benar-benar disusuri, bukan teleport.
- Kota 8 interior khas, toko/jasa asli mode 20-26, jam
  buka/libur, district utara/barat, shipping Exit jam 16
  diperbaiki.
- Hati bertahap, hadiah favorit/suka/netral/benci, ngobrol
  harian, event hati, bonus ulang tahun NPC 14 Semi.
- Lamaran hati >= 90, upacara dialog, pasangan di rumah,
  hamil, anak lahir dan besar, anak berkeliaran.
- Kambing (reskin mesin sapi, dinyatakan jujur), tas
  numpuk 99, Festival Bunga 15 Semi, snapshot peternak
  START+arah (bukan save-state emulator).
- Readable assembly 12,61% ROM, kode C 0% (game asli
  assembly SM83). HP/hardware asli belum dites.
- Adaptasi mekanisme Friends of Mineral Town dan batasnya:
  `docs/mekanisme-fomt.md`. Detail tes: laporan tahap 7.

## Keadaan tahap 6 — kota berfungsi

- Satu IPS kota final `Mod-HMGBC-KotaTahap6.ips` (alias
  `Mod-HMGBC-KotaUji.ips`, isi sama): kota jalan bebas 4
  interior (kedai Sari, toko bunga Rani -> toko asli mode 20,
  toko alat Dimas -> toko asli mode 23, restoran Bimo makan
  100G), Tia berkeliaran jalur selatan plaza, Sari + Raka
  berhati/jadwal/hadiah, Sari jualan benih wortel 200G.
  Terapkan terakhir sesudah HUD/teks/NPC farm.
- Sistem kota asli terpetakan: 8 node mode 19, jam toko,
  katalog/harga/syarat, transaksi (`docs/sistem-kota.md`).
- Bug shipping asli Exit kota jam 16.00 diperbaiki (CGB+DMG).
- Audit final: 32/32 kombinasi toggle CGB+DMG, warp landing
  semua pintu, dialog tidak tumpang, tidur/save/reboot utuh.
  Detail: `LAPORAN-TAHAP6.md`.

## Keadaan tahap 5 (jalur A)

- Assembly readable 446 label, 65.678 instruksi, 131.589 byte
  terverifikasi byte-identik per rentang (12,55% ROM, 57,1%
  kode traversal; 99 rentang IDENTIK, rebuild incbin
  byte-identical). Kode C tetap 0%.
- Mesin interaksi sel area luar terpetakan + terbukti
  emulator: ambil jamur forage, tambang Pick Ax dispatch
  baris/kolom bank 15, NPC area luar + afeksi/dialog ambang.
  Detail: `LAPORAN-TAHAP5-JALUR-A.md`, `docs/sistem-game.md`.

## Keadaan tahap 4

- Assembly readable 412 label, 57.776 instruksi, 115.641 byte
  terverifikasi byte-identik per rentang (11,03% ROM, 50,2% kode
  traversal; 93 rentang IDENTIK, rebuild incbin byte-identical).
  Kode C tetap 0% (assembly SM83 asli). Sistem sapi/ayam, cuaca,
  ekonomi, dan handler 42 mode terpetakan: `docs/sistem-game.md`.
- Empat mod bisa digabung bebas lewat launcher web/APK (tanpa ROM,
  tanpa izin internet): HUD Stamina, Teks Bahasa Indonesia +
  Rupiah (1.002 entri, papan nama kota Indonesia, gaya natural
  sopan), Fondasi NPC + Hati (hati SRAM 0–100, dialog per level,
  hadiah benih, tampil di CGB dan DMG), dan Kota Uji diperluas
  (pusat + district utara + taman kolam timur; bangunan dummy).
  Overlap IPS hanya global checksum; 15/15 kombinasi toggle
  terbukti sama IPS gabungan + checksum ulang.
- Detail dan batas jujur: `LAPORAN-TAHAP4.md` dan `PROGRESS.md`.

## Keadaan tahap 3 (jalur A)

- Sistem game terpetakan dengan bukti: `docs/sistem-game.md` dan
  `docs/dialog-encoding.md` (42 mode, peta/warp, tanaman lengkap,
  hewan, cuaca/musim, ekonomi, alat, save, sprite).
- Assembly bernama bank 0 + bank lain: 240 label, 23.444 byte kode
  terverifikasi byte-identik per rentang (2,24% ROM, 10,2% kode
  traversal; persen per bank di `docs/sistem-game.md`).
- Audit SRAM bebas: kandidat `BA5D`–`BFEF`, usulan hati
  `BA60`–`BA7F`, bukti sentinel emulator di `docs/audit-sram.md`.

## Keadaan tahap 2 (jalur B)

- Mod HUD Stamina tersedia sebagai IPS dan toggle launcher:
  `docs/mod-hud-stamina.md`.
- Mod Teks Bahasa Indonesia + Rupiah tersedia sebagai IPS terpisah dan
  toggle launcher: 371 entri/pola teks builder, 847 kemunculan fisik
  di sisi DMG/CGB, 12 unit grafis font musim/hari/Rp.
  Detail, contoh, pilihan kata, bukti tes, dan batasnya:
  `docs/mod-teks-indonesia.md`.
- Launcher web/APK bisa menerapkan HUD Stamina, Teks Indonesia, atau
  gabungan keduanya. Dua IPS hanya tumpang tindih di global checksum;
  launcher menghitung ulang checksum sesudah patch terpilih.
  Detail launcher: `launcher/README.md`.
- Bukti jalur B dari PyBoy CGB/DMG/gabungan dan tes logika Node;
  hardware asli dan APK di HP asli belum dites.

## Keadaan tahap 1

- ROM teridentifikasi: 1 MiB, 64 bank, MBC3+TIMER+RAM+BATT, SRAM 8 KiB,
  MD5 `498c0a50a5e5cde16127617a97ad6162`.
- Rebuild dari incbin per bank terbukti **byte-identical** dengan ROM asli.
- Teks bukan ASCII; tabel karakter terdeduksi dan terbukti dari konteks.
- Stamina terpetakan dari emulator: SRAM `B8ED`, 0–100, −2 per ayunan alat.
- Ruang kosong kandidat fitur baru: 29.781 byte padding akhir bank.

## Struktur

| Folder | Isi |
|---|---|
| `research/` | Laporan riset per jalur (header/bank/teks, emulator/stamina, disassembly) |
| `docs/` | Rencana mod bertahap, catatan sistem, dan dokumen mod |
| `asm/` | Proyek assembly RGBDS: rebuild byte-identical + assembly readable bank 0 & bank lain |
| `tools/` | Skrip analisis ROM, builder mod, embed launcher, dan tes emulator |
| `launcher/` | Template launcher web/APK dan tes logikanya |

## Cara build ulang

```sh
cd asm
make ROM=/path/ke/rom-kamu.gbc   # rebuild + verifikasi byte-identical
make readable                    # assembly readable bank 0 + bank lain + verifikasi
cd ..
python3 tools/build_mod_teks.py  # IPS teks Indonesia + Rupiah
python3 tools/build_patch_kota_uji.py  # IPS kota tahap 6 final
python3 tools/build_mod_fondasi_npc.py  # IPS fondasi NPC + hati
.venv/bin/python tools/tes_mod_teks.py
python3 tools/embed_launcher.py --build-apk
```

## Catatan kejujuran

Ini fondasi, bukan decompile selesai. Kode C masih 0%; assembly readable
baru 11,03% ROM. Persen dan batas tiap klaim ada di `PROGRESS.md`
dan laporan tahap 1. Disassembly komunitas yang ada adalah versi Jepang
dengan kebijakan anti-AI, jadi tidak dipakai — semua temuan dari ROM USA
ini sendiri.
