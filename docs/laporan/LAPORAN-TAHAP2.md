# Laporan Decompile Harvest Moon GBC — Tahap 2

Semua jalur dikerjakan, berhenti di titik rapi. Belum decompile
selesai, kode C 0% (game assembly), tapi sistem terpetakan, mod
teks Indonesia + Rupiah terbukti masuk launcher, dan fondasi
keliling map + NPC uji terbukti in-game. ROM tidak disertakan.

## Sistem + fungsi bernama
- Bank 0 readable: 179 label bernama, 7.576 byte, 65,2% kode bank 0
  terjangkau, 0,72% ROM; traversal tetap 21,98%. Rebuild incbin
  byte-identical, 22 rentang readable IDENTIK.
- Terpetakan: grid farm SRAM A000-B87F, tanam Turnip terbukti,
  record sapi/ayam, musim/tanggal/tahun/cuaca, uang 24-bit maks
  99.999, 31 item/alat, save SRAM + magic, sprite entitas, mesin
  dialog + substitusi variabel $a0-$fd. Detail docs/sistem-game.md
  dan docs/dialog-encoding.md. Yang belum terbukti ditandai dugaan.

## Mod teks Indonesia + Rupiah
- 371 entri teks, 847 kemunculan fisik DMG+CGB, 12 unit font
  (musim, hari, Rp), IPS 20.131 byte.
- Contoh: Nama?, Pilihlah hewanmu?, item Sabit/Cangkul/Benih Lobak,
  harga Rp120/Rp5000, status "01 Semi (Sen)06AM" uang "500Rp",
  prompt "Tidur sekarang? YA/TDK".
- Launcher web+APK dua toggle (HUD Stamina, Teks Indonesia+Rp),
  gabungan terbukti, tanpa ROM, tanpa izin internet. Tes PyBoy
  CGB/DMG/gabungan lulus, video 64 detik input berskrip.
- Batas: belum seluruh skrip, Male/Female dan Dog/Cat dipertahankan
  slot sempit, toko belum screenshot in-game, APK belum tes HP asli.

## Keliling map + NPC uji
- Format peta: tilemap LZ + grid metatile collision/warp + 42 mode.
  Kota mode 19 = peta 8 node, toko mode 20-27 portrait+dialog.
- Area uji pagar+celah dan NPC uji pink diam di farm terbukti:
  terlihat, collision, dialog mesin asli. Patch uji terpisah,
  belum digabung launcher (hook sama HUD), hanya CGB/farm/save baru.
- NPC uji bukan NPC nikah: tanpa hati/nama/jadwal. Hambatan hati:
  SRAM bebas belum diaudit; encoder LZ tilemap baru belum ada.

## Berikutnya
Gabung trampoline HUD+NPC, audit SRAM bebas untuk hati, dialog NPC
baru, kota jalan bebas, lalu lamaran/upacara/pasangan/anak.
