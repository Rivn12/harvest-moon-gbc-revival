# Audit SRAM Bebas — Kandidat Byte Hati NPC

Tahap 3 jalur A. Tujuan: menemukan byte SRAM yang aman dipakai
sistem hati NPC nanti tanpa merusak save asli. ROM/save pengguna
tidak disertakan; tes emulator memakai salinan ROM di `/tmp`.

## Layout SRAM 8 KiB (`A000`–`BFFF`)

| Rentang | Isi | Status |
|---|---|---|
| `A000`–`B87F` | grid farm 49 baris × stride `$80`, 64 sel × 2 byte | terpakai |
| `B880`–`B8FF` | waktu/musim/cuaca/event, stok benih, pet, kuda, stamina, uang, nama, inventaris | terpakai |
| `B900`–`B947` | status tidur/menu, grid aktif, tile status, digit tampil, material/fodder, shipping, stok pakan | terpakai |
| `B948`–`B9A2` | bitmask + 4 record sapi stride 22 + hitungan sapi | terpakai |
| `B9A3`–`B9D6` | status ayam + 4 record ayam stride 12 | terpakai |
| `B9D7`–`BA5C` | status area/event/festival, buffer kerja sapi `BA12`, ayam `BA28`, shipping `BA35`, tile status/dialog sampai `BA5C` | terpakai/buffer |
| `BA5D`–`BFEF` | **1.427 byte kandidat bebas** | lihat bukti di bawah |
| `BFF0`–`BFFF` | magic `BackUp_Check!#$%` | jangan disentuh |

Celah kecil di bawah `BA5D` (field record, nama, digit, buffer)
**tidak** dianggap bebas.

## Bukti statis

- Parsing semua listing `asm/disassembly/bank_*.asm`: alamat SRAM
  immediate tertinggi yang dirujuk adalah `BA5C`, lalu langsung
  `BFF0` (magic). Tidak ada referensi immediate ke `BA5D`–`BFEF`.
- 335 alamat SRAM berbeda dirujuk immediate di `A000`–`BFFF`;
  celah besar satu-satunya di state adalah `BA5D`–`BFEF`.
- Validasi save `1d:440c` hanya memeriksa magic `BFF0` dan pola
  pagar grid 16 byte di `A002`. Tidak ditemukan checksum isi
  save, jadi byte kandidat tidak ikut divalidasi.
- New game `1d:521e` menolkan `A000`–`BFFE`, jadi kandidat mulai
  bersih 0 pada save baru; magic dipasang terpisah.
- Save lama yang sudah ada: kandidat hampir pasti 0 karena game
  asli tidak menulisnya (bukti sentinel di bawah), sehingga hati
  mulai dari 0 tanpa migrasi. Tetap sarankan backup save sebelum
  mod hati pertama dipasang.

## Bukti emulator

`tools/tes_sistem_tahap3.py` (PyBoy CGB, salinan ROM `/tmp`):

1. New game: `BA60`–`BFEF` seluruhnya 0, magic utuh, mode 2
   rumah, uang 500, stamina 100/100.
2. Sentinel ditulis ke `BA60`–`BA7F` (pola `40`–`5f`) plus titik
   sebar `BA80`, `BB00`, `BC00`, `BD00`, `BE00`, `BF00`, `BFE0`.
3. Tidur semalam (tanaman + cuaca hujan + harian hewan jalan):
   sentinel tidak berubah.
4. Warp resmi `CB50/CB4F` ke mode 19 kota, 20 toko bunga, 1 farm,
   5 gudang, 3 kandang sapi, 4 kandang ayam, 8 area luar, 2 rumah:
   sentinel tidak berubah di semua mode itu.
5. Simpan RAM, reboot, CONTINUE: save dikenali, mode 2, tanggal
   maju, sentinel tetap persis.

Hasil: `TES TAHAP 3 LULUS`.

## Rekomendasi alokasi hati

- Pakai blok kecil **`BA60`–`BA7F`** (32 byte) lebih dulu.
- Sisakan `BA5D`–`BA5F` sebagai guard sesudah buffer status, dan
  jangan mendekati magic `BFF0`.
- Rencana per NPC: 1 byte hati (0–255 atau 0–10 hati × 25) +
  1 byte flag harian/status. 32 byte cukup untuk 16 NPC.
- Sisa `BA80`–`BFEF` jangan dialokasikan sebelum ada kebutuhan
  nyata dan tes sentinel tambahan.

## Risiko & batas jujur

- Risiko checksum: **rendah** — tidak ada checksum isi yang
  ditemukan, dan reboot/CONTINUE dengan sentinel terbukti lulus.
- Belum dites: festival, link serial, semua 42 mode, lompat hari
  RTC panjang, dan DMG (tes CGB). Pointer hitungan yang masuk
  rentang kandidat tanpa immediate tidak bisa disingkirkan 100%
  hanya dari audit statis; bukti sentinel menutup jalur tidur,
  warp bangunan/kota/toko, dan reboot.
- Karena itu statusnya: **kandidat kuat terbukti di jalur utama**,
  bukan jaminan mutlak. Sebelum rilis mod hati: ulangi sentinel
  di mode festival/link bila bisa, dan selalu backup save user.
