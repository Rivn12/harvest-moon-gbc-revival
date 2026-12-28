# Mod HUD Stamina — Harvest Moon GBC (USA)

Bar stamina permanen ala Friends of Mineral Town: 6 segmen sprite di
pojok kiri atas layar, selalu terlihat selama gameplay lokasi, berubah
real-time mengikuti stamina, warna hijau/kuning/merah sesuai level.
Terbukti jalan di emulator PyBoy mode CGB dan DMG. Patch dibagikan
sebagai IPS; ROM mod hanya untuk pemilik ROM asli.

- ROM asli: MD5 `498c0a50a5e5cde16127617a97ad6162` (1 MiB, 64 bank, MBC3)
- Patch: `~/workspace/your_files/Mod-HMGBC-HUDStamina.ips` (654 byte)
- Sumber: `asm/src/mod_hud_stamina.asm` (komentar Bahasa Indonesia)
- Builder: `tools/build_mod_hud.py`, tes: `tools/tes_mod_hud.py`

## Cara pakai

```bash
python3 tools/build_mod_hud.py        # ROM mod lokal di build/ + IPS
.venv/bin/python tools/tes_mod_hud.py # tes emulator + screenshot
```

Builder menolak ROM yang MD5-nya tidak cocok, memeriksa byte hook dan
padding sebelum menimpa, memastikan diff hanya di wilayah yang
diizinkan, dan memverifikasi IPS yang diterapkan ke ROM asli
menghasilkan ROM mod persis (MD5 mod `77813b8a2b139a25d432da3663875e39`,
602 byte berubah). IPS juga bisa diterapkan ke ROM asli dengan patcher
IPS biasa.

## Pendekatan terpilih: bar sprite permanen

Opsi SELECT window adalah yang paling aman, tetapi bar sprite permanen
ternyata cukup aman sesudah tiga hal dibuktikan di emulator, jadi opsi
permanen yang dipakai:

1. **Slot OAM dinamis.** Saat hook jalan, HRAM `$FF99` berisi jumlah
   byte shadow OAM `$C000` yang sudah dipakai game frame itu (terbukti:
   24 di farm/gudang = 6 sprite pemain, 40 di rumah = pemain + anjing).
   Bar ditambahkan sesudah sprite game, tidak pernah menimpa sprite
   apa pun. Kalau slot bebas kurang dari 6 sprite (area sangat ramai),
   bar dilewati frame itu saja.
2. **Tile di VRAM bank 1 (CGB).** Di rumah/farm/gudang VRAM bank 1
   kosong total dan tidak ada sel BG/window yang memakai bank 1 —
   game ini menggambar gaya DMG dengan palet CGB saja. Tile bar
   `$E0..$ED` di bank 1 karena itu tidak menimpa grafik game.
3. **Hook di awal VBlank.** Hook mengganti `call $FF80` (DMA OAM) di
   `VBlankHandler` `$04DA`. Saat itu LY=144 (terbukti), shadow OAM
   sudah final, dan bar yang ditambahkan langsung ikut DMA frame itu.

Di DMG tidak ada VRAM bank 1, jadi tile penuh/kosong ditulis ke
`$F4/$F6` bank 0 — celah yang tidak dipakai tilemap rumah/farm/gudang
(window dialog memakai `$F9..$FF`, BG rumah mentok `$F2`). Bar DMG
monokrom segmen penuh/kosong lewat OBP1.

## Detail implementasi

| Hal | Nilai |
|---|---|
| Hook | `$04DA`: `call $FF80` → `call HudTrampoline` |
| Trampoline | `$00E4` (padding `$FF` bank 0, 13 byte): far-call rutin mod, lalu `jp $FF80` DMA asli |
| Rutin mod | bank 32 `$7200` (padding `$FF` akhir bank), ±290 byte kode + tabel |
| Far-call | rutin bawaan game `$217F` (bank lama dipulihkan) |
| Stamina | SRAM bank 0 `$B8ED`, dibaca sesudah RAM-enable + pilih bank 0 sendiri |
| Mode tampil | mode lokasi 1..12 (`$C0A7`); title 17, nama 18, dialog pembuka 14 tidak tampil |
| Posisi bar | sprite Y=18, X=10..50 → layar x2..49, y2..9 (48×8 px) |
| Isi bar | total `round(stamina × 36 / 100)` px, 6 segmen × 6 px interior |
| Warna isi | hijau `$1384` stamina >50, kuning `$0B1F` 26..50, merah `$0CBF` ≤25 |
| Palet | OBJ 7 ditulis ulang tiap frame (outline hitam, isi level, kosong abu `$2529`) |
| Atribut sprite | `$1F` = palet OBJ 7 + tile VRAM bank 1 + OBP1 untuk DMG |
| Refresh tile | 8 byte bergilir per frame (CGB siklus 32 frame, DMG 8 frame) |
| Checksum | global checksum header diperbaiki builder |

SRAM: hook menyalakan RAM-enable (`$0A` → `$0000`) dan memilih SRAM
bank 0 (`$4000`) sebelum membaca `$B8ED`. Bank 0 memang keadaan yang
diharapkan kode sesudahnya — `GameClockTick` membaca `$B880` langsung
dan `RtcRead` selalu mengakhiri dengan bank 0. SRAM tidak pernah
dimatikan game, jadi tidak ada keadaan yang perlu dipulihkan.

Refresh tile kecil-kecil itu hasil temuan tes: menulis sepasang tile
(32 byte) sekaligus di hook menggeser penulisan tile sprite game
sampai sprite pemain rusak di mode DMG. Dengan 8 byte per frame
sprite pemain utuh di CGB maupun DMG (dibandingkan screenshot ROM
asli). Di CGB refresh jalan di semua mode supaya tile siap sebelum
masuk farm; di DMG refresh hanya di mode lokasi supaya tile title
`$F4/$F6` tidak ditimpa.

## Bukti tes (PyBoy, rute new game → gudang → ambil cangkul)

| Keadaan | Stamina | Bar (OAM) | Warna isi |
|---|---|---|---|
| Title | 0 | tidak ada segmen | — |
| Rumah | 100 | 6 segmen slot 10–15, tile `$EC` semua | hijau `$1384` |
| Farm penuh | 100 | 6 segmen slot 6–11, tile `$EC` semua | hijau `$1384` |
| Gudang | 100 | 6 segmen slot 6–11 | hijau |
| Ayun cangkul 26× | 50 | 3 segmen penuh `$EC`, 3 kosong `$E0` | kuning `$0B1F` |
| Ayun lagi 19× | 20 | 1 penuh, 1 isi 1 px `$E2`, 4 kosong | merah `$0CBF` |
| Ayun sampai habis | 0 | 6 segmen kosong `$E0`, pose lelah | merah |
| SELECT ditahan | 20 | bar atas + bar status bawah tampil bersama | merah |
| DMG farm | 100 | 6 segmen tile `$F4`, sprite pemain utuh | monokrom |

Screenshot: `~/workspace/your_files/Screenshot-Mod-HMGBC-Stamina-Penuh.png`,
`-Setengah.png`, `-Rendah.png`, `-Gameplay.png` (SELECT). Semua
dilihat dan bar terbaca jelas di tiap level. Tes otomatis
`tools/tes_mod_hud.py` memeriksa angka-angka di atas dengan assert.

## Kompromi dan batasan

- **Palet OBJ 7 ditimpa tiap frame.** Di rumah/farm/gudang tidak ada
  sprite game yang memakai palet 7 (pemain palet 0/1, anjing palet 4),
  tetapi di area lain yang belum dites bisa saja ada NPC/hewan berpalet
  7 — warnanya akan mengikuti warna bar, tanpa merusak gameplay.
- **Mode 3, 4, 6–12 belum dites langsung** (kandang, area lain, toko).
  Bar ditampilkan di mode 1..12 berdasarkan pengelompokan handler
  mode; yang terbukti baru mode 1 (farm), 2 (rumah), 5 (gudang).
  Di mode menu/toko bar mungkin menimpa pojok kiri atas UI secara
  kosmetik. Append OAM dinamis dan tile bank 1 membuat risiko
  kerusakan sprite/grafik kecil, tetapi belum terbukti di area itu.
- **Area ramai**: kalau game memakai >34 sprite, bar dilewati frame
  itu (bukan menimpa sprite). Batas 10 sprite per scanline juga bisa
  memotong segmen bar saat pemain/NPC berada di baris atas layar,
  karena segmen bar ditambahkan paling akhir.
- **Dialog NPC belum dites**; window SELECT terbukti tampil bersama
  bar, dan dialog memakai window bawah yang sama, jadi bar atas
  seharusnya tidak bertabrakan. Dialog pembuka mode 14 tidak
  menampilkan bar.
- **DMG**: terbukti di farm (bar penuh, sprite utuh). Tile `$F4/$F6`
  di area DMG lain belum dipetakan; kalau ada area yang memakai tile
  itu untuk BG, grafiknya tertimpa pola bar selama di area tersebut
  (refresh bergilir akan terus menulis ulang).
- **Hardware asli belum dites** — semua bukti dari PyBoy. Timing hook
  dijaga kecil (refresh 8 byte) karena VBlank handler game sendiri
  berjalan jauh ke frame terlihat (LY 53–92 saat `ClearOamShadowTail`).
- Stamina maksimum dianggap 100 (sesuai bukti tidur/makan siang);
  nilai di atas 100 dijepit ke 100 untuk tampilan bar.

## Perbaikan glitch karakter pemain (28 Des 2026)

Hook lama di `$04DA` (sebelum DMA) menunda DMA OAM: HUD saja ke
LY150-151, NPC saja LY148-149, gabungan LY153+ (VBlank habis).
Upload tile sprite game sesudah DMA lalu kena mode 3 PPU dan tile
pemain rusak sebagian (terbukti PyBoy, gabungan HUD+NPC paling
parah; di HP pengguna bisa tampak bersih tergantung kombinasi).
Arsitektur baru di `mod_bersama.inc`: append sprite sesudah
`ModeVBlankDispatch` (`$0529`, upload VRAM game sudah lewat),
palette/refresh tile/dialog di hook `SoundUpdate` (`$04F6`,
LY~147). DMA kembali LY144 dan hash tile pemain identik ROM asli
di semua kombinasi toggle CGB+DMG.
