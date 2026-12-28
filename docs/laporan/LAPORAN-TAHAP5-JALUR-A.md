# Laporan Tahap 5 Jalur A — Mesin Interaksi Sel + Tambang + NPC Area Luar

28 Desember 2026. Jalur A saja: mod/launcher/APK tidak
disentuh. Prioritas penegasan user: ekspansi fitur terbukti
in-game di atas persen readable semata — readable tahap ini
dipilih yang mendukung fitur (entitas/dialog/warp/interaksi
sel), bukan mengejar persen kosong. ROM/save pengguna pribadi
tidak didistribusikan dan tidak masuk paket mana pun.

## Angka persis

| Ukuran | Tahap 4 | Tahap 5 jalur A |
|---|---:|---:|
| Label bernama | 412 | **446** (+34) |
| Instruksi readable | 57.776 | **65.678** (+7.902) |
| Byte kode readable | 115.641 | **131.589** (+15.948) |
| % ROM (1.048.576 byte) | 11,03% | **12,55%** |
| % kode traversal (230.465 byte) | 50,2% | **57,1%** |
| Rentang terverifikasi | 93 | **99** (30 bank 0 + 69 bank lain) |
| Kode C | 0% | 0% (assembly SM83 asli) |

Rincian: bank 0 tidak berubah (233 label, 6.246 instruksi,
11.219 byte, 96,5% traversal bank 0). Bank lain 213 label,
59.432 instruksi, 120.370 byte. Per bank (% kode traversal
bank): 1/2/3/5/6/8/9/13/14/18/23/27/29 100%, 4 99,9%,
16 99,7%, 31 95,3%, 15 86,8%, 7 79,0%.

Metode persen jujur sama seperti tahap 4, ditambah seed pola
far-call terverifikasi di generator (`ld hl,$addr` /
`ld a,bank` / `call FarCall $217f` dan switch+call, pola
yang sama dengan `analyze.py`), target hanya diterima bila
di dalam blok bernama. Byte `db` data/tabel tidak dihitung.
Sisa traversal sebagian besar dugaan false-positive
data/tabel terdecode sebagai kode (bank 31 `$50ab`, bank 16
`$6f21`, bank 15 `$79fa`+) dan sisi CGB — sengaja tidak
dikejar sebagai persen kosong.

## Verifikasi

- `make readable` (dari `asm/`): **99 rentang IDENTIK**
  (30 bank 0 + 69 bank lain), rakitan RGBDS dibandingkan per
  rentang SECTION terhadap ROM asli.
- `make verify`: rebuild incbin **byte-identical**, MD5 asli
  = rebuild = `498c0a50a5e5cde16127617a97ad6162`, `cmp`
  bersih.
- Tes emulator `tools/tes_sistem_tahap5.py` **lulus**
  (PyBoy CGB, ROM disalin ke `/tmp`, save pengguna tidak
  disentuh, input berskrip): new game → rumah → farm →
  gudang alat → utara mode 8 hub area luar asli (pos
  120,208, `CC79=0`) → depan jamur sel grid (5,9) probe
  `CB33=$26` → A tangan kosong → id harga `B93C=60`
  (100G), flag `BA4E=$01`, sel grid `$26/$81 -> $03/$81`.
  Screenshot `screenshot-tahap5-mode8.png` (NPC area luar +
  jamur terlihat) dan `screenshot-tahap5-forage.png`
  (pemain memegang jamur merah) dilihat sendiri.

## Sistem yang dipetakan (fondasi fitur)

Detail lengkap di `docs/sistem-game.md` bagian tahap 5:

- **Interaksi sel area luar**: probe sel depan `CB33`
  (collision bank 5 `CB2F`–`CB36`), dispatch aksi
  `14:4629`, tangan kosong + A `14:48c7`
  `OutdoorPickupOrNpc` — jamur `$26` jadi barang dipegang
  id harga 60 + flag `BA4E`, selain itu dialog NPC bila
  dekat. Ini pola titik interaksi per sel yang bisa dipakai
  ulang untuk objek/NPC kota.
- **Tambang bank 15** `$4001`–`$638c` (blok readable baru
  terbesar tahap ini): Pick Ax sel `$62/$63/$64` →
  `FacingTileCoord $4001` (koordinat sel depan
  `CC94/CC95`, 4 arah) → `MiningRowDispatch $410d`
  dispatch 14 baris × 14 kolom, handler per sel 54 byte
  (flag kehadiran/terambil record `B9DC`–`BA06`, area
  `CC79`), `MiningPickupFinish $601b`.
- **NPC area luar**: entitas `$c820`, cek dekat
  `EntityC820NearA/B $606e/$60c8` hasil `CC75`, afeksi
  `B9D7` clamp 99 + flag harian `B9D8`, harian
  `MountainNpcDaily $6202` (+1 ngobrol / +3 / −3), dialog
  ambang afeksi 10/30/50/60/90 `MountainNpcDialog
  14:4733`, hadiah alat +10 afeksi. Nama persis NPC masih
  dugaan.
- **Entitas/skrip/link**: spawn/animasi/gerak `$c800/$c880`
  bank 15, `SetEntityAnimIfChanged 18:73d2`, animasi tabel
  `CB62`, blok tile `14:7eb8`, langkah skrip bank 27
  `$4001` + bank 31 `$4b85`, state/antre/update link
  `31:463f/$4647/$465d`, cek serial `31:678e`, muat tile
  bank 13 `$5efb`.

## File diubah

- `asm/tools/make_readable_banks.py` — seed far-call
  terverifikasi, 6 blok baru (bank 15/13/23/27/31×2),
  label semantik interaksi/tambang/NPC/entitas/link,
  koreksi komentar pemanggil serial `$3408`.
- `asm/src/banks_readable.asm` — hasil generator
  `make readable` (jangan edit manual).
- `tools/tes_sistem_tahap5.py` — tes emulator baru.
- `screenshot-tahap5-mode8.png`,
  `screenshot-tahap5-forage.png` — bukti tes.
- `docs/sistem-game.md` — bagian tahap 5 jalur A.
- `PROGRESS.md` — hanya bagian tahap 5 jalur A.
- `README.md` — hanya bagian keadaan tahap 5 jalur A.
- `LAPORAN-TAHAP5-JALUR-A.md` — laporan ini.

Tidak disentuh: mod, launcher, APK, ROM/save pengguna,
dokumen jalur lain. Screenshot title/farm/gudang ikut
tertimpa ulang oleh harness tes yang sama seperti tahap
sebelumnya (isi setara).

## Belum terbukti (jangan diklaim)

- Nama persis NPC area luar + isi dialog ambang afeksi;
  hasil tambang per sel/area (`CC16` 3/4/5) belum dites
  emulator (perlu Pick Ax + gua mode 9); formula record
  kehadiran tambang per area belum dirumuskan persis.
- Kode mati dugaan `14:4931` sesudah `ret` `$4930` tidak
  dilabeli/dihitung.
- Sisi CGB readable menyeluruh; Super tool; logika beli
  tiap toko; sentinel SRAM festival/link/DMG (dari tahap 3).
