# Disassembly & Rebuild Byte-Identical — Harvest Moon GBC (USA)

Jalur C. RE mandiri dari ROM pribadi user; ROM tidak disertakan di deliverable.
Isi repo disassembly komunitas (versi JP, MD5 beda) tidak dipakai.

- ROM: `Harvest_Moon_GBC__USA___SGB_Enhanced___GB_Compatible.gbc`,
  1.048.576 byte (64 bank × 16 KiB), MD5 `498c0a50a5e5cde16127617a97ad6162`.
- Proyek: `~/workspace/hm-gbc-decomp/asm/` (tanpa ROM; `build/` dihapus
  setelah verifikasi, masuk `.gitignore`).

## 1. Toolchain

| Alat | Versi | Cara dapat |
|---|---|---|
| RGBDS (`rgbasm`/`rgblink`/`rgbfix`/`rgbgfx`) | v1.0.5 | binary rilis resmi `rgbds-linux-x86_64.tar.xz` dari GitHub gbdev/rgbds, di `hm-gbc-decomp/tools/rgbds/` |
| Python | 3.12.3 | sistem |
| Disassembler SM83 | tulisan sendiri, `asm/tools/gbdis.py` | tabel opcode dibangun dari pola reguler SM83 (r/rp/cc/ALU/CB) |

mgbdis dicoba di-clone dari GitHub tetapi gagal
(`curl 56 GnuTLS recv error`, persetujuan clone timeout) dan tidak diulangi;
penggantinya disassembler mandiri di atas, sesuai opsi tugas. Kelebihan
pendekatan ini: traversal sadar pola khas game ini (tabel inline `rst`,
far-call), yang tidak dimiliki linear-sweep generik.

## 2. Header & peta awal

- Entry `$0100`: `nop; jp $0150`. Judul `HARVEST-MOON GB`, CGB `$80`
  (GBC-enhanced, jalan di DMG), SGB flag `$03`, lisensi baru `E9` (Natsume),
  cartridge `$10` = **MBC3 + TIMER + RAM + BATTERY**, ROM size `$05` = 1 MiB,
  RAM size `$02` = 8 KiB, versi 0, header checksum `$6f`, global `$834c`.
- Byte pertama tiap bank switchable = nomor bank itu sendiri
  (bank 1 diawali `$01`, …, bank 63 diawali `$3f`). Ini kunci bank-switch
  game ini: bank aktif dibaca dari `ld a, [$4000]`.

### Vektor rst & interrupt (bank 0)

| Alamat | Isi | Makna terbukti |
|---|---|---|
| `$0000` rst $00 | `jp $2160` | dispatcher tabel lompat, entri 2 byte inline sesudah `rst`, indeks A |
| `$0008` rst $08 | `jp $216c` | dispatcher far-call, entri 3 byte (alamat+bank) inline, indeks A |
| `$0010`–`$0030` | `ret` | tidak dipakai sebagai handler (padding `$ff`) |
| `$0038` rst $38 | `add a,l; ld l,a; ld a,0; adc a,h; ld h,a; ret` | helper `hl += a`; padding `$ff` = `rst $38` ke sini |
| `$0040` VBlank | `call $04c7; reti` | handler utama per frame |
| `$0048` STAT | `jp $3311` | far-call handler STAT per mode (tabel `$3345`, 42 entri) |
| `$0050` Timer | `jp $33f9` | TAC=`$02`, TMA=`$eb`, mulai serial SC=`$81` |
| `$0058` Serial | `jp $3408` | far-call `$67a7` bank `$1f` |
| `$0060` Joypad | `reti` | lalu `$0061` = dispatch musik per mode (tabel `$0066`, 42 entri) |

Penting: sesudah `rst $00`/`rst $08` **bukan kode** melainkan tabel inline;
dispatcher mem-pop alamat tabel dari stack dan `ret` target kembali ke
pemanggil `rst`. Traversal yang menelan tabel sebagai kode akan salah total.

### Arsitektur mode

`[$c0a7]` = indeks mode/state game (default `$20`, 42 mode), `[$c0bc]` =
offset DMG/CGB (`$00` di CGB, `$2a`=42 di DMG). Tiga tabel far-call
diindeks mode:

- `$0066` (42 entri, semua bank 0): stub perintah musik `$3fba`–`$3fe5`.
- `$0297` (84 entri = 42 mode × DMG/CGB): handler setup mode,
  dipanggil dari `ModeVramBankSetup $0278`.
- `$0576` (84 entri): handler VBlank per mode, dari `ModeVBlankDispatch $056c`.
- `$3345` (42 entri): handler STAT per mode.

Bank yang dirujuk tabel mode: 1–7, 9, 14–16, 29, 31, 33–39, 41, 46–48,
61, 63 — bank-bank kode utama. Bank lain (10–12, 17, 19–22, 24–26, 28, 30,
42–44, 49, 51–58, 60, 62) tidak terjangkau traversal kode sama sekali:
kandidat data murni (grafik/teks/peta). Catatan: bank 27 & 59 nyaris
identik (16.376/16.384 byte sama) — varian musiman/versi data yang sama.

## 3. Bank-switch MBC3, SRAM, RTC

Semua penulisan register MBC3 di kode terjangkau terpusat di bank 0
(pola mentah `ld [$2100],a` hanya muncul di bank 0, 79×):

| Register | Akses terbukti |
|---|---|
| ROM bank `$2000`–`$3fff` | ditulis ke `$2100` (72 situs di kode terjangkau) + sekali `$2000` saat reset (bank 1). Bank lama disimpan/dipulihkan lewat `ld a,[$4000]` (37 situs baca) |
| RAM enable `$0000`–`$1fff` | `$0a` → `[$0000]` saat reset, `$0a` → `[$1fff]` di `RtcRead $0d22`; tidak pernah dimatikan lagi di kode terjangkau |
| RAM bank/RTC select `$4000`–`$5fff` | ditulis ke `$4000` (39 situs): nilai 0/1 = SRAM bank (rekam/putar input joypad), `$08`–`$0c` = register RTC |
| RTC latch `$6000`–`$7fff` | `[$6000]`=1 saat reset; urutan latch benar 0→1 di `RtcRead` |

`FarCall $217f` adalah satu-satunya pintu pindah bank untuk kode:
simpan bank lama dari `[$4000]`, tulis bank tujuan ke `[$2100]`,
`call` lewat trampolin `jp hl` di `$2194`, pulihkan bank lama.
Varian sejenis: `CopyFromBank $2308`, `CopyRleFromBank $231d`,
`SoundUpdate $263a` (bank `$1e`), `SerialHandler $3408` (bank `$1f`),
`CopyTileIfFlagged $235e` (bank `[$cb60]+$18` CGB / `+$38` DMG —
offset 32 bank antara set grafik DMG dan CGB).

RTC (`RtcRead $0d22`, dipanggil tiap VBlank): latch, lalu baca reg
`$08` detik &`$3f`→`[$c905]`, `$09` menit→`[$c904]`, `$0a` jam &`$1f`→
`[$c903]`, `$0b` hari-low→`[$c902]`, pilih kembali SRAM bank 0.
Reg `$0c` (hari-high/kontrol) hanya ditulis: `$40` halt (`RtcHalt $0d72`),
`$00` resume (`RtcResume $0d81`). `RtcSaveTimestamp $0d90` menyalin
`$c902`–`$c905` ke SRAM `$b886`–`$b889`. Jam game sendiri hidup di SRAM
`$b880`–`$b885` (`GameClockTick $0673`: hitung 30→15→jam 24→hari 30→
musim 4→tahun maks 99), jadi RTC adalah jam dinding, bukan jam game.

SRAM 8 KiB di `$a000`–`$bfff`, bank 0: state game di `$b880`–`$ba55`
(terlihat dari `GameClockTick` dan kawan-kawan). Bank 1 dipakai
`JoypadRead` untuk rekam/putar input (`[$cbf0]`/`[$cbf1]`) — fitur
debug/demo bawaan.

## 4. Traversal & statistik jujur

`tools/analyze.py`: seed entry+vektor, ekspansi iteratif 6 putaran sampai
konvergen (1.875 seed) dari (a) tabel inline `rst $00`/`rst $08` di situs
kode nyata, (b) pola `ld h/l,imm + ld a,bank + call $217f` (256 situs),
(c) pola switch+call, (d) tabel STAT manual. Hasil di
`asm/disassembly/bank_00.asm`…`bank_63.asm` (label otomatis
`Func_BB_AAAA`, data sebagai `db`) + `stats.json`.

- Kode terjangkau traversal: **115.225 instruksi, 230.465 byte = 21,98%**
  ROM; sisanya 78,02% data/tabel/grafik/teks (atau kode tak terjangkau
  statis). Ini batas atas heuristik: semua entri tabel di-seed, jadi
  sebagian kecil bisa jadi data yang terdecode mirip kode (mis. bank
  23/27/59 hanya 19 byte terjangkau — stub di bank data).
- Bank 0: 11.624/16.384 byte kode terjangkau (70,9%).
- Target call/jp berbeda: 2.372 di semua bank; 232 di bank 0.
- Call dari bank 0 ke area switchable tanpa bank diketahui statis:
  1 situs nyata (`call $6e8b` di VBlank, bank = bank mode aktif);
  2 situs lain terjelaskan (`call $ff80` DMA HRAM, `call $67a7` bank `$1f`).

## 5. Rebuild byte-identical (terbukti)

```sh
cd ~/workspace/hm-gbc-decomp/asm
make ROM=/path/ke/rom-user.gbc
# asli   : 498c0a50a5e5cde16127617a97ad6162
# rebuild: 498c0a50a5e5cde16127617a97ad6162
# BYTE-IDENTICAL: cmp bersih
```

Mekanisme tahap ini: `tools/split_rom.py` memecah ROM user lokal jadi
`build/banks/bank_XX.bin`, `src/main.asm`+`src/banks.asm` (dihasilkan)
meng-`incbin` tiap bank sebagai `ROM0`/`ROMX[$4000], BANK[n]`,
`rgbasm`+`rgblink` merakit 1 MiB persis. `rgbfix` sengaja **tidak**
dijalankan (header asli sudah valid; rebuild harus identik, bukan
"diperbaiki"). Ini fondasi: rentang incbin diganti assembly asli
sedikit demi sedikit dan MD5 wajib tetap sama di tiap langkah.

## 6. Fungsi bank 0 yang sudah dibaca & dinamai

`src/bank0_readable.asm`: **80 label bernama** (45 di antaranya target
call/jp bank 0 dari 232 target = 19%; sisanya vektor/stub/entri tabel),
1.288 instruksi / 2.281 byte kode dalam 18 blok (2.790 byte termasuk
tabel), komentar Indonesia. `make readable` merakitnya dan membuktikan
**semua 18 rentang byte-identik** dengan ROM asli. Contoh inti:

- `Reset $0150` / `SoftReset $01b1` / `MainLoop $0217` — simpan A boot
  (`$11`=CGB) ke `[$dff7]`, SP=`$dfef`, bersihkan HRAM/VRAM/WRAM, pasang
  DMA, deteksi SGB (carry → far-call `$780b` bank 7), flag CGB
  `[$c0bb]`/`[$c0bc]`, mode awal `$20`, loop tunggu flag VBlank.
  Soft-reset dari combo tombol di VBlank (`[$ff8a]&$0f==$0f` → `jp $01b1`).
- `VBlankHandler $04c7` — DMA OAM (`call $ff80`), antrean tilemap `$c500`,
  scroll/palette shadow, `JoypadRead`, jam game, `SoundUpdate`,
  handler mode, cek combo soft-reset; reentry bersarang hanya sound.
- `JoypadRead $2195` — JOYP dua fase (`$20`/`$10`, baca berulang),
  `[$ff8a]` tombol ditahan, `[$ff8b]` baru ditekan (edge), opsi
  rekam/putar ke SRAM bank 1.
- `InstallOamDma $2242` + `OamDmaRoutine $2250` — salin 10 byte ke HRAM
  `$ff80` (`ld a,$c0; ldh [$ff46],a;` tunggu 40 putaran).
- `LcdOffWaitVBlank $225a`, `MemsetZero $2282`, `ClearTilemap9B/9F`,
  `FillTilemap9B`, `DecodeTilemapStream $22d9`, `CopyBytesB/BC`,
  `CopyFromBank`, `CopyRleFromBank` (escape `$ff`).
- `SgbDetect $2430` / `SgbSendPacket $23e9` — pulsa JOYP khas SGB,
  carry=0 bila SGB ada.
- `SoundInit $2527` / `SoundUpdate $263a` — NR52 on; update 6 kanal
  dari bank `$1e`, state kanal `$d300` disalin ke HRAM `$ffe6`.
- `RtcRead/RtcHalt/RtcResume/RtcSaveTimestamp`, `GameClockTick` (di atas).
- `ApplyScrollWindow $0a2d`, `ApplyPalettes $0a55`, `GetTablePtr2 $0a3e`,
  `GetFarTablePtr3 $0a47`, `QueuePtr/QueuePush4` (antrean `$c500`),
  `JoypadRepeat $33c3` (jeda awal `$12`, ulang 7 frame).

Persen jujur tahap ini: byte terdisassembly terjangkau 21,98% ROM
(70,9% bank 0); byte yang sudah jadi assembly bernama & terverifikasi
2.281 (19,6% kode bank 0, 0,22% ROM); fungsi bernama 80 label /
2.372 target call-jp semua bank (3,4%), 45/232 target bank 0 (19%).
Sisanya listing otomatis berlabel `Func_*`, belum dibaca manusia.

## 7. Langkah berikutnya yang masuk akal

1. Ganti incbin bank 0 rentang demi rentang dengan `bank0_readable.asm`
   + listing bank 0 yang dibersihkan, MD5 tetap sama sebagai gerbang.
2. Namai handler mode per tabel (`$0297`/`$0576`) — itu peta state game.
3. Bank data: pisahkan grafik (tile 2bpp), teks, dan peta dari pola
   bank tanpa kode; jangan decode sebagai kode.
