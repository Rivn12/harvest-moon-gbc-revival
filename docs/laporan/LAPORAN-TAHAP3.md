# Laporan Decompile Harvest Moon GBC — Tahap 3

Fondasi dulu, karakter nikah nanti — sesuai urutan pengguna.
Semua jalur dikerjakan, berhenti di titik rapi. Belum decompile
selesai, kode C 0% (game aslinya assembly SM83), tapi fondasinya
makin dalam: bank lain readable, SRAM hati ketemu kandidatnya,
HUD+NPC gabung terbukti, teks Indonesia meluas, kota uji jalan
bebas pertama terbukti. ROM/save tidak disertakan.

## 1. Bank lain readable + sistem dalam + audit SRAM
- Baru 61 label, 15.868 byte kode di bank 1–9, 14, 15, 29.
  Total readable 240 label, 23.444 byte = 2,24% ROM,
  10,2% kode traversal; 48 rentang IDENTIK, rebuild
  byte-identical (MD5 `498c0a50a5e5cde16127617a97ad6162`).
- Sistem dalam: 42 mode + warp, tanaman 9 jenis
  (musim/tumbuh/harga), sapi/ayam maks 4, cuaca per musim,
  ekonomi, alat. Koreksi: `B8EA` tahap kuda, bukan level alat.
- Audit SRAM: kandidat bebas `BA5D–BFEF` (1.427 byte),
  usulan hati `BA60–BA7F` (32 byte), sentinel utuh sesudah
  tidur, warp semua area, dan reboot CONTINUE. Belum dites
  festival/link/DMG. Detail `docs/audit-sram.md`.

## 2. Gabung hook HUD + NPC uji + dialog fondasi
- Trampoline bersama: HUD stamina + NPC uji + teks Indonesia
  jalan bersamaan, urutan patch apa pun sama persis.
  IPS HUD diperbarui — patch HUD lama tahap 2 jangan digabung
  mentah dengan NPC.
- Dialog fondasi 4 varian × 2 halaman Bahasa Indonesia,
  berganti tiap interaksi dan bergeser tiap hari. NPC masih
  placeholder "NPC UJI": tanpa hati/nama asli/jadwal/lamaran.
- Toggle ketiga Fondasi NPC Uji di launcher web+APK;
  Fitur Nikah tetap SEGERA. Tes PyBoy + video berskrip lulus.

## 3. Teks Indonesia lanjutan + kota jalan bebas
- Teks: 989 entri/pola (dari 371), 2.023 kemunculan DMG+CGB,
  IPS 53.911 byte. Baru: dialog tukang kayu/jus/gereja/
  restoran, dialog panjang, tukar lanjutan, kredit staf.
  Sisa jujur: papan nama node kota (sprite), label sempit
  tukar, Male/Female, Dog/Cat, dan istilah slot sempit lain.
- Encoder LZ tilemap baru round-trip lulus. Kota uji kecil
  jalan bebas terbukti: jalan, plaza, 4 bangunan solid, pagar,
  warp balik gudang; CGB+DMG. IPS kota terpisah, belum masuk
  launcher, belum interior/NPC kota/jadwal/hati — bukan kota
  penuh FoMT.

## Launcher final tahap 3
Launcher web+APK direbuild sesudah semua jalur: tiga toggle
(HUD Stamina, Teks Indonesia+Rp, Fondasi NPC Uji) dengan IPS
terbaru, tanpa ROM/save, tanpa izin INTERNET, tanda tangan dan
zipalign OK. Kota Uji masih IPS terpisah. APK/hardware asli
belum dites.

## Berikutnya (saat pengguna memilih nambah karakter)
NPC calon bernama + sprite, hati di SRAM `BA60–BA7F`, hadiah,
jadwal multi-area, kota jalan bebas diperluas + interior,
lamaran/upacara/pasangan/anak.
