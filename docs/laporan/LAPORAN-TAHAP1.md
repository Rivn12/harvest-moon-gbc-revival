# Laporan Decompile Harvest Moon GBC — Tahap 1

Fondasi reverse engineering *Harvest Moon GB* USA (SGB Enhanced, GB
Compatible) selesai dan berhenti di titik rapi. Ini **belum** decompile
selesai dan kode C masih 0% — game aslinya assembly. Yang terbukti:
rebuild byte-identical, peta bank/teks, stamina terpetakan dari
emulator, dan rencana mod menuju fitur nikah ala Friends of Mineral Town.

ROM pemiliknya tidak disertakan di paket mana pun.

## ROM teridentifikasi

- 1.048.576 byte, 64 bank × 16 KiB, cartridge MBC3+TIMER+RAM+BATT,
  SRAM 8 KiB, judul `HARVEST-MOON GB`, Rev00, CGB-enhanced + SGB.
- MD5 `498c0a50a5e5cde16127617a97ad6162`, checksum header dan global valid.
- Disassembly komunitas yang ada adalah versi Jepang (MD5 beda) dengan
  kebijakan anti-AI, jadi tidak dipakai; semua temuan dari ROM ini sendiri.

## Rebuild dan disassembly

- Rebuild incbin per bank dengan RGBDS: **byte-identical**, MD5 sama
  persis, `cmp` bersih. Fondasi aman: rentang diganti assembly asli
  sedikit demi sedikit, MD5 wajib tetap sama.
- Traversal kode mandiri: 115.225 instruksi, 230.465 byte kode
  terjangkau = 21,98% ROM; bank 0 70,9% kode. Sisanya data/grafik/teks.
- Assembly bank 0 bernama: 80 label (Reset, MainLoop, VBlankHandler,
  JoypadRead, FarCall, RtcRead, GameClockTick, SoundUpdate, dll),
  2.281 byte, semua rentang terverifikasi byte-identik.
- Arsitektur: 42 mode game dengan tabel far-call per mode, bank dobel
  DMG/CGB offset 32 bank, byte pertama tiap bank = nomor banknya.

## Bank, teks, ruang kosong

- Ruang kosong kandidat fitur baru: 29.781 byte padding `0xFF` di akhir
  bank (terbesar bank 32: 3.628 byte). Run `0x00` tidak dihitung kosong
  karena itu tile/plane grafik.
- Teks bukan ASCII. Tabel karakter terbukti: `0x00–0x19` A–Z,
  `0x1A–0x33` a–z, `0x34–0x3D` 0–9 (harga terbaca `500G`, `1800G`),
  `0xEF` spasi dialog, `0xE9` ganti baris, `0xFF` akhir pesan.
  Tabel item lebar-tetap 14 byte/record di bank 0.
- Bank dialog, grafik/font, tabel data, dan kode terpetakan kasar per
  bank dengan heuristik transparan di skrip analisis.

## Stamina (prioritas pemilik ROM)

Terbukti di emulator PyBoy mode CGB, diff RAM per aksi:

- **Stamina = SRAM `B8ED`, nilai 0–100, turun tepat 2 per ayunan alat**
  (cangkul, hammer, kapak, sabit sama; 20 ayunan 100→60).
- Jalan, lari, dan diam tidak mengurangi. Di 0 pemain pose lelah;
  pingsan tidak teramati dalam tes ini, belum diklaim ada/tidak.
- Pulih: tidur → 100; makan siang otomatis jam 12 → +20 (cap 100).
  `B8EE` konstan 100, dugaan kuat stamina maks, belum dibuktikan.
- Ikut terpetakan: uang `B8EF`, jam `B882`, tanggal `B88B`,
  posisi pemain WRAM `C606/C608`. Jam berjalan di luar ruangan saja.
- HUD bar stamina layak: bar status SELECT memakai window bawah
  (paling aman untuk mod pertama), OAM farm hanya 6/40 slot terpakai
  untuk bar sprite permanen ala FoMT.

## Rencana mod

Urutan: HUD stamina → teks Indonesia + Rupiah → karakter → kambing
(reskin jujur dulu) → QoL → fitur nikah bertahap (NPC calon, dialog +
hati, lamaran, upacara + pasangan di rumah, anak). Hambatan jujur:
tidak ada sistem sosial sama sekali di game asli, kota hanya menu,
ruang kosong tersebar per bank, bank dobel DMG/CGB, SRAM bebas belum
dipetakan. Detail di `docs/rencana-mod.md` dalam zip.

## Isi paket

README, PROGRESS, laporan riset tiga jalur, rencana mod, proyek
assembly (Makefile, bank 0 readable, skrip), skrip analisis dan tes
emulator, screenshot title/farm/HUD. Tanpa ROM, tanpa save, tanpa
listing disassembly penuh (tetap di proyek lokal), tanpa binary toolchain.
