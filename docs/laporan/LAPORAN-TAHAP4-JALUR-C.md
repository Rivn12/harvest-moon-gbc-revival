# Laporan Tahap 4 Jalur C — Fondasi Hati NPC + NPC DMG

28 Desember 2026. Hati NPC uji hidup di SRAM, dialog berubah
menurut level hati, hadiah benih sederhana jalan, dan NPC
sekarang tampil di DMG juga. Belum lamaran/nikah/nama asli:
placeholder tetap "NPC UJI", NPC diam di farm. ROM/save tidak
disertakan; deliverable hanya IPS + screenshot + video tes.
Launcher/PROGRESS tidak disentuh (integrasi menyusul).

## Yang dibangun

- **Hati SRAM** blok kandidat audit tahap 3: poin 0..100 di
  `$BA60`, level 0..4 di `$BA61` (ambang 10/30/60/90), cap hari
  `$BA62-$BA64` (tanggal-1/musim/tahun), flag harian `$BA65`,
  hitungan ngobrol/hadiah `$BA66/$BA67`, magic `$BA68=$A7`.
  Save lama: blok dinolkan sekali karena magic belum ada.
- **Naik hati**: ngobrol pertama hari itu (A di dekat NPC) +5;
  hadiah benih pertama hari itu (B tanpa arah, benih slot
  terpilih dikonsumsi) +10. Sekali sehari masing-masing,
  maksimum +15/hari. Alat tidak diterima sebagai hadiah.
- **Dialog per level**: 5 level x 2 varian x 2 halaman + 3
  dialog hadiah. Label `NPC UJI  Hati N` jadi indikator level,
  sprite hati di atas kepala NPC makin penuh menurut level.
  Bahasa Indonesia natural sopan ringkas ala Gen Z tanpa slang
  berlebihan; dialog lama yang kaku diganti semua. Font game
  tidak punya koma, jadi teks tanpa koma. Teks di
  `tools/gen_dialog_npc.py`, hasil `asm/src/dialog_npc.inc`.
- **NPC DMG**: tile celah VRAM bank 0 `$CA-$CD/$DA-$DC`,
  atribut OBP0; dialog/hati/hadiah jalan sama. CGB tetap
  `$D0-$D6` bank 1 palet OBJ 6.
- **Glitch tidak regresi**: hook tahap 3 dipertahankan persis
  (append sesudah `ModeVBlankDispatch`, refresh/dialog di hook
  `SoundUpdate`, refresh 8 byte/frame ganjil), collision tak
  terlihat tetap tidak ada, pemain bisa menembus NPC.

## File + MD5

| File | MD5 / ukuran |
|---|---|
| `Mod-HMGBC-FondasiNPCUji.ips` (dibangun ulang) | `17a6d695907ed05955830d1772953d40`, 2.367 byte |
| `Mod-HMGBC-HUDStamina.ips` (tidak berubah) | `07323b16f43a3d752025181d4a1deb80` |
| ROM mod NPC lokal (tidak dibagikan) | `160ffaa1b4b1b0aa532536ecefd60501` |
| ROM gabungan HUD+teks+NPC lokal | `9baa109dd99ca0f6523f6624ce156d57` |

Sumber: `asm/src/mod_fondasi_npc.asm` (hati/dialog/DMG),
`asm/src/dialog_npc.inc` (dihasilkan generator),
`tools/gen_dialog_npc.py`, `tools/build_mod_fondasi_npc.py`,
`tools/tes_tahap4_hati.py`. Detail di `docs/fondasi-npc-nikah.md`
bagian Tahap 4 jalur C.

## Bukti tes emulator

`tools/tes_tahap4_hati.py` PyBoy input berskrip,
`SEMUA TES TAHAP 4 LULUS`. Urutan tiga IPS gabungan sama persis
di luar checksum header (dihitung ulang seperti launcher).

- CGB gabungan HUD+teks+NPC: bar 6 + NPC 6 + hati 1 + pemain
  utuh; ngobrol 0->5 poin, kedua tetap 5; hadiah tanpa benih
  ditolak; hadiah benih 5->15 level 0->1 benih dikonsumsi,
  hadiah kedua ditolak; dialog label Hati 0 -> Hati 1 berubah;
  tembus NPC ke timur; tidur hari 2 hati utuh, ngobrol 15->20;
  simpan + reboot + CONTINUE hati utuh persis
  (poin 20, level 1, flag 1, ngobrol 2, hadiah 1), NPC+hati
  tampil lagi sesudah reboot.
- Level 4 (poin disemai 95): ngobrol jenuh 100, dialog Hati 4,
  sprite hati penuh; ROM hanya NPC tanpa HUD jalan.
- DMG gabungan: bar 6 + NPC 6 tile `$CA-$CD/$DA-$DB` + hati
  `$DC` + pemain 6; dialog Hati 0, ngobrol +5, hadiah +10
  level 1, SELECT status bersih.
- Benih tes disemai ke inventaris lewat memori emulator;
  mekanisme konsumsi/poin/dialog yang diuji, bukan rute beli.
- Screenshot `Screenshot-HMGBC-Tahap4-*.png` (ringkasan:
  `Screenshot-HMGBC-Tahap4-Ringkasan.png`), video
  `Video-Tes-HMGBC-Tahap4-HatiNPC.mp4` 68,1 detik berskrip.

## Batas jujur

- Fondasi saja: NPC diam di farm, tanpa nama asli/jadwal/
  lamaran/nikah/anak. Hadiah baru benih, belum kesukaan/benci
  atau hadiah hasil panen.
- Hati belum dites festival/link/hardware asli; backup save
  sebelum memasang mod hati pertama kali.
- Celah tile DMG belum dites tanaman dewasa/hewan di farm.
- Bank 41 berakhir `$7F85`, hampir penuh; konten NPC berikutnya
  butuh bank padding lain.
- Launcher belum diintegrasikan ulang dengan IPS baru ini
  (sesuai tugas, integrasi menyusul).
