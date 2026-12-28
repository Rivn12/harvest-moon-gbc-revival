# Laporan Decompile Harvest Moon GBC — Tahap 3 Jalur B

Trampoline gabungan HUD stamina + NPC uji terbukti, dialog NPC
fondasi bergilir jalan, dan keduanya masuk launcher sebagai
toggle. **Bukan karakter nikah penuh** — user bilang karakter
nikah menyusul nanti; NPC ini placeholder uji tanpa hati, nama
asli, jadwal, hadiah, atau lamaran. ROM/save tidak disertakan.

## Gabungan HUD + NPC (+ teks Indonesia)

- Hook `$04DA` + trampoline `$00E4` + dispatcher bank 9 `$7600`
  (`asm/src/mod_bersama.inc`) identik di patch HUD dan NPC; flag
  per mod `$00F1/$00F2` menentukan rutin yang dipanggil
  (HUD bank 32, NPC bank 41). Overlap IPS hanya byte identik +
  global checksum, gabungan sama persis urutan apa pun,
  termasuk bertiga dengan teks Indonesia.
- Palet OBJ dipisah (HUD 7, NPC 6), penanda OAM `$FF99`
  dimajukan tiap rutin, refresh tile VRAM diselang-seling
  frame genap/ganjil (16 byte sekaligus terbukti merusak sprite
  pemain + teks dialog; 8 byte/frame bersih).
- IPS terpisah: `Mod-HMGBC-FondasiNPCUji.ips` 935 byte MD5
  `b8b703747839acbfee73dc8f828f6e28`; IPS HUD diperbarui 704
  byte MD5 `cb99ad62c1318fc4c89487a42b6339c1` (patch HUD lama
  tahap 2 jangan digabung mentah dengan NPC; pakai yang baru).
  Hasil hanya NPC MD5 `05d0e79ba6f161d15522418627effe08`,
  gabungan bertiga `bae655ef0e15e09eabd43240d563451c`.

## Dialog fondasi

4 varian x 2 halaman dialog baru Bahasa Indonesia placeholder
"NPC UJI" di bank 41, entri tabel pesan id 11 dialihkan (isi
asli id 11 sampah, bukan pesan nyata). Varian =
(penghitung interaksi sesi WRAM + tanggal) mod 4: berganti tiap
diajak bicara, bergeser tiap hari. Tanpa hati/lamaran/nikah.

## Launcher

Toggle ketiga **Fondasi NPC Uji** di web + APK (Fitur Nikah
tetap SEGERA). Tes logika Node: semua 7 kombinasi = IPS
berurutan + checksum ulang, satu toggle = IPS langsung persis.
APK terverifikasi tanda tangan/zipalign, tanpa ROM/save, tanpa
izin INTERNET. Hasil launcher sama IPS.

## Bukti

Tes PyBoy CGB `tools/tes_tahap3_gabungan.py` SEMUA TES LULUS:
bar hijau + NPC pink + pemain utuh bersamaan, collision NPC,
dialog varian 0 "NPC UJI Halo!" lalu varian 1, pagar/celah,
tidur, hari 2 dialog varian 3. HUD sendirian CGB+DMG lulus
ulang. Screenshot `Screenshot-HMGBC-Tahap3-*.png` dilihat
sendiri; video berskrip berlabel
`Video-Tes-HMGBC-Tahap3-HUD-NPC.mp4` 54,6 detik.

## Batas jujur

NPC diam satu arah di farm, hanya CGB, pagar/collision hanya
save baru (save lama NPC tampil + dialog jalan tapi bisa
ditembus), penghitung dialog hanya sesi, id 11 dialihkan,
belum tes hardware/HP asli. Berikutnya: audit SRAM bebas untuk
hati, NPC multi-area/jadwal, kota jalan bebas, lamaran/upacara
— saat user memilih nambah karakter.
