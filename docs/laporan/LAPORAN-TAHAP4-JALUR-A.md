# Laporan Tahap 4 Jalur A — Bank Readable + Sistem Dalam Lanjutan

28 Desember 2026. Jalur A saja: mod/launcher tidak disentuh.
ROM pengguna pribadi tidak didistribusikan dan tidak masuk paket
mana pun; zip tanpa ROM adalah pekerjaan jalur integrasi nanti.

## Angka persis

| Ukuran | Tahap 3 | Tahap 4 jalur A |
|---|---:|---:|
| Label bernama | 240 | **412** (+172) |
| Instruksi readable | 11.651 | **57.776** (+46.125) |
| Byte kode readable | 23.444 | **115.641** (+92.197) |
| % ROM (1.048.576 byte) | 2,24% | **11,03%** |
| % kode traversal (230.465 byte) | 10,2% | **50,2%** |
| Rentang terverifikasi | 48 | **93** (30 bank 0 + 63 bank lain) |
| Kode C | 0% | 0% (assembly SM83 asli) |

Rincian: bank 0 = 233 label (termasuk 3 label tabel), 6.246
instruksi, 11.219 byte, 96,5% kode traversal bank 0. Bank lain =
179 label, 51.530 instruksi, 104.422 byte. Per bank (% kode
traversal bank): 1: 99,98%, 2: 100%, 3: 100%, 4: 99,9%, 5: 65,2%,
6: 100%, 7: 79,0%, 8: 99,0%, 9: 100%, 14: 80,1%, 15: 21,9%,
16: 99,7%, 18: 82,7%, 29: 100%, 31: 85,8%.

Metode persen jujur: seed traversal diperluas dari label bernama
ke tabel dispatch terverifikasi — handler setup/VBlank/STAT
42 mode DMG, handler pose pemain (40 entri), handler spawn barang
dipegang (121), dispatch entitas pasture/sapi/ayam/area luar
bank 18 (18/24/7/5), dispatch update entitas (25) — lalu ekspansi
tabel `rst $00/$08` di kode terjangkau dengan entri hanya diterima
bila alamatnya di dalam blok bernama. Hanya byte instruksi di
dalam blok bernama yang dihitung; byte `db` data/tabel tidak
dihitung. Label otomatis `L_…`/`Dispatch_…` dibedakan dari label
semantik manusia, jadi persen adalah cakupan byte kode dalam
rentang bernama terjangkau dispatch, bukan klaim semua fungsi
sudah dinamai semantik. Sisi CGB (bank +32) belum readable
menyeluruh; cakupan tahap ini DMG + bank bersama 18/31.

## Verifikasi

- `make readable` (dari `asm/`): **93 rentang IDENTIK**
  (30 bank 0 + 63 bank lain), rakitan RGBDS dibandingkan per
  rentang SECTION terhadap ROM asli.
- `make verify`: rebuild incbin **byte-identical**, MD5 asli =
  rebuild = `498c0a50a5e5cde16127617a97ad6162`, `cmp` bersih.
- Tes emulator `tools/tes_sistem_tahap4.py` **lulus** (PyBoy CGB,
  ROM disalin ke `/tmp`, save pengguna tidak disentuh): injeksi
  record sapi/ayam + stok makan lalu tidur resmi membuktikan
  anak sapi umur 14 naik tahap 1, afeksi 50+3=53, sapi dewasa
  102+1−8=95, anak ayam umur 7 jadi dewasa, ayam berpakan
  bertelur (`B9A4=02`), inkubasi `B9A5=1` menetas, stok makan
  jenis 5 `B8CC` 5→4 dan `CB8D=5`.

## Sistem yang dipetakan

Detail lengkap di `docs/sistem-game.md` bagian tahap 4:

- **Handler 42 mode DMG**: tabel setup `$0297`, VBlank `$0576`,
  STAT `$3345` lengkap per mode (farm, rumah, kandang, gudang,
  benih, pasture, area luar, goddess spring, pantai, diary,
  judul, hapus save, kota/toko, nama hewan, logo, mode 33, link,
  goddess, festival, tutorial, status diary). VBlank mode 36
  hanya `ret`. Bank 18 = library update entitas hewan/area.
- **Sapi**: record `B949` stride 22 — tahap 0/1/2/3/4
  (anak/muda/dewasa/hamil/sakit), nama `+1`–`+4`, counter `+5`
  ambang 14/21 hari, afeksi `+6` (+3/+1 flag harian, +5 hari
  cerah ada sapi di luar, −8/−10 decay, skor `B8F2` −10 saat
  melewati 100/sakit), flag `+9/+10`, perlindungan obat `+20`,
  bitmask pakan `B948`, init `03:762A`, spawn `03:7684`.
- **Ayam**: record `B9A7` stride 12 — tahap, umur ambang 7 hari,
  status `+2`, pakan `B9A6`, mask telur `B9A4`, inkubasi `B9A5`.
- **Makanan rumah**: koreksi `B8C5`–`B8CC` adalah stok
  makan/minum (bukan afeksi NPC), pemetaan 6 jenis, stamina
  +30/+20/+10.
- **Cuaca**: ramalan TV `02:5F31`, payung `01:633C` (hujan/salju,
  hurricane tidak ditimpa), jadwal hurricane `B8A1`/event `B8A2`.
- **Ekonomi/stamina**: `AddShipping $1CFF` (06:00–16:59, bukan
  mode tutorial, clamp 50.000, tabel harga `$1D4E` indeks
  `B93C`), counter 24-bit clamp 99.999, `SpendStaminaWarn $19F7`
  + timer peringatan lelah.
- **Mesin bank 0**: palet CGB, dispatch bank 18, far-call bank 5,
  ganti slot inventaris, tilemap, streaming sprite, atribut CGB,
  OAM, border SGB, perintah + sequencer suara (musik bank `$1E`),
  update 24 entitas, dekompresor LZ `$31A0`, format desimal,
  tabel pesan dialog.

## File diubah

- `asm/tools/make_readable.py` — 8 blok bank 0 baru, ekspansi
  seed `rst`, label tabel bukan seed, pencarian alamat bisect.
- `asm/tools/make_readable_banks.py` — 37 blok bank lain baru,
  label VBlank di blok lama, seed tabel dispatch mode/hewan/
  barang/entitas + ekspansi `rst`, label otomatis dispatch,
  pencarian alamat bisect.
- `asm/src/bank0_readable.asm`, `asm/src/banks_readable.asm` —
  hasil generator `make readable` (jangan edit manual).
- `tools/tes_sistem_tahap4.py` — tes emulator baru.
- `docs/sistem-game.md` — bagian tahap 4 + koreksi baris stok
  makan dan `B93C`.
- `PROGRESS.md` — hanya bagian tahap 4 jalur A ditambahkan.
- `LAPORAN-TAHAP4-JALUR-A.md` — laporan ini.

Tidak disentuh: mod, launcher, ROM/save pengguna, dokumen jalur
lain.

## Belum terbukti (jangan diklaim)

- Entry point cluster kode bank 13 `$5EFB`; sisi CGB readable
  menyeluruh; sebagian besar kode event bank 15 `$4001`–`$638C`
  belum terjangkau seed dispatch yang dikenal.
- Nama barang semua indeks harga shipping; logika beli tiap toko
  (tersebar di VBlank/dialog); cara memperoleh Super tool; harga
  ekspansi rumah persis.
- Arti persis `B893`, `BA4C`, `BA4D`, `B900`, `B902`, urutan
  `B904`; apakah nilai cuaca 4 benar-benar dipakai.
- Field sapi `+7/+8`, pasangan posisi `+14`–`+19`, urutan persis
  hamil/melahirkan, peluang sakit per record; nama persis status
  `+2` ayam.
- Sentinel SRAM di festival/link/semua mode/DMG (dari tahap 3).
