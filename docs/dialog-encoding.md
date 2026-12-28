# Encoding Dialog & Teks — Harvest Moon GBC (USA)

Tahap 2 jalur A. Semua dari ROM pribadi pengguna (MD5
`498c0a50a5e5cde16127617a97ad6162`) sendiri: mesin dialog bank 0
`$36f4`–`$3fb9` sudah jadi assembly bernama terverifikasi
(`asm/src/bank0_readable.asm`), tabel substitusi bank `$17:$7739`,
dan decode string toko/dialog. ROM/save tidak disertakan di mana pun.

## Mesin dialog (terbukti dari kode)

- `DialogUpdate $36f4` jalan 1 karakter per frame. State di WRAM:
  `CB52` = id pesan (`$ff` = tidak ada), `CB53/CB54` = offset byte
  dalam pesan, `CB55` = posisi karakter di halaman (0–31),
  `CB4D` = id pesan terakhir, `CB56` = dialog aktif, `CB57` = state
  menu status, `CB58` = kursor pilihan.
- Tabel pesan di bank 0 `$3421`: entri 3 byte (alamat + bank),
  id 0–79 terpetakan (semua bank 7; pasangan CGB-nya bank 39).
  Contoh: id 5 = "Go to sleep? YES/NO", id 24 = Shipping Box,
  id 61–67 = penjelasan tur farm.
- Satu **halaman pesan = 43 byte**: header 10 byte + teks 32 byte
  (2 baris × 16) + 1 byte penutup. Header dibaca
  `DialogReadHeader $3913` ke `CB69`–`CB6F`:
  byte 0 = ada pilihan atau tidak, byte 1–2 = target halaman pilihan
  (offset = target × 43, lihat `DialogChoiceInput $396d`),
  byte 3–4 = posisi kursor pilihan di window, byte 5 = 0,
  byte 6–7 = alamat callback di bank pesan, byte 8–9 = 0.
- Teks digambar ke window tilemap `$9c22` (baris 1) dan `$9c62`
  (baris 2) lewat antrean tile `$c500`; tile huruf disalin dari
  bank `$11` oleh `FarQueueTileCopy8000 $3f6c`. Jadi byte teks
  adalah **indeks tile font**, bukan ASCII.

## Kode karakter

| Kode | Arti | Bukti |
|---|---|---|
| `$00`–`$19` | `A`–`Z` | decode dialog/toko terbaca |
| `$1a`–`$33` | `a`–`z` | idem |
| `$34`–`$3d` | `0`–`9` | harga `500G`, tabel digit jam/tanggal bank 0 |
| `$3e` / `$3f` | kurung buka/tutup (dugaan `[` `]`) | `[3e]Shipping Box[3f]`, `[3e]Stable[3f]` |
| `$40` | `,` | posisi koma di kalimat |
| `$41` | `?` | akhir kalimat tanya |
| `$43` / `$45` | pindah baris di teks bebas (`DrawTextFF $0a78`, `QueueTextFF $0a93`) | kode renderer bank 0 |
| `$44` | `-` lunak (sambung kata terpotong baris) | `Sprinkl-er`, `col-der`, `hurri-cane` |
| `$4b` | `'` | `Don't`, `didn't` |
| `$4c` | `.` | akhir kalimat; juga di `Water Can.`, `P.Medicine` |
| `$53` | `'s` (satu tile) | `That's`, `grandpa's` |
| `$54`–`$82` | tile ikon/simbol font (belum dipetakan satu-satu) | dipakai label status musim/hari; lihat bawah |
| `$83`–`$87` | tile ikon item dipegang (`DrawHeldItemIcon $3e1a`) | kode bank 0 |
| `$88`–`$9f` | tile gambar ikon item 2×2 + sudut window | `$3e1a` menulis `$88`–`$8f`, `$9f` |
| `$8e` | `!` | akhir seruan (di dalam rentang ikon, konteks teks) |
| `$a0`–`$fd` | **substitusi variabel** (lihat tabel bawah) | `DialogUpdate`: `cp $a0`, far-call bank `$17:$7739` |
| `$af` | spasi/padding tabel lebar-tetap | tabel nama item bank 0 `$1b3f`, record 14 byte |
| `$e9` | akhir baris halaman dialog (mengisi sel terakhir baris) | `cp $e9` di `$3768`; selalu di posisi 15/31 halaman |
| `$ef` | spasi dialog (tidak digambar, posisi maju) | `cp $ef` di `$3764`, lompat gambar |
| `$fe` | akhir halaman, tunggu tombol A / pilihan | `DialogWaitPage $3804` |
| `$ff` | akhir pesan | `cp $ff` di `$375b`, reset state + callback |

Catatan jujur: `$54`–`$9f` belum semua teridentifikasi glifnya.
Yang terbukti dari tabel status bank 0: tile musim 6 byte per musim
di `$08e1` (`Spring` = `$6d`–`$72`, `Summer` = `$73`–`$78`,
`Fall` = `$ef $79`–`$7c $ef`, `Winter` = `$7d`–`$82`) dan tile hari
4 byte di `$085f` (Senin–Minggu, urutan dari tanggal 1 Spring =
Senin di emulator). Artinya nama musim/hari adalah tile font utuh,
bukan huruf per huruf — mod teks Indonesia harus mengganti tile-nya
atau menulis ulang renderer status.

## Kode substitusi `$a0`–`$fd`

Byte `>= $a0` tidak digambar langsung. `DialogUpdate` memanggil
bank `$17:$7739`, yang mengambil alamat RAM dari tabel pointer
`$17:$774c` (indeks = kode − `$a0`), lalu byte di alamat RAM itu
yang jadi tile yang digambar. Isi tabel (terbukti dibaca dari ROM):

| Kode | Sumber RAM | Isi |
|---|---|---|
| `$a0`–`$a3` | `B8F4`–`B8F7` | nama pemain, 4 tile |
| `$a4`–`$a9` | `B912`, `B913`, `BA4F`–`BA52` | tile musim (6) |
| `$aa` | `B915` | flag AM/PM jam |
| `$ab` | `B918` | digit jam satuan |
| `$ac`–`$b0` | `BA44`–`BA48` | tile status lain (flag `B90A`) |
| `$b1` | `B914` | digit tanggal puluhan |
| `$b2`–`$b6` | `B928`–`B92C` | digit uang (5) |
| `$b7`–`$bb` | `B933`–`B937` | digit nilai `B93D` (5) |
| `$bc`–`$be` | `B92D`–`B92F` | digit material (3) |
| `$bf`–`$c1` | `B930`–`B932` | digit fodder (3) |
| `$c2`–`$c7` | `CC13`, `CC14`, `CC00`–`CC03` | buffer kerja WRAM (dugaan nama hewan/item) |
| `$c8`–`$c9` | `B919`, `B91A` | tile hari (2 dari 4) |
| `$ca`–`$cb` | `CBEC`, `CBED` | buffer digit tahun |
| `$cc`–`$cf` | `B924`–`B927` | nama pendek 4 tile (mis. `Hoe`, cuaca) |
| `$d0`–`$d8` | `B91B`–`B923` | tile status (belum dipetakan) |
| `$d9`–`$e4` | `CC9D`–`CCA3`, `CCAD`–`CCB1` | buffer kerja WRAM |
| `$e5`–`$ed` | `CBF7`–`CBFD`, `BA53`, `B917` | buffer; `$ec` = digit tanggal satuan, `$ed` = digit jam puluhan |
| `$ee`–`$f0` | `BA54`, dummy, `BA55` | tile hari lanjutan |
| `$f1`–`$fa` | `BA56`–`BA5F` | tile status (belum dipetakan) |
| `$fb` | `CBFB` | sama dengan `$e9` (akhir baris) |
| `$fc`–`$fd` | dummy `$00fd` | tidak dipakai |

`$ef`, `$fe`, `$ff` ditangani sebelum substitusi, jadi entri
tabelnya dummy. Digit di buffer sudah dalam kode tile `$34`–`$3d`
(dihasilkan `ClampFormatMoney $1056` dkk. lewat `DivMod` bank 0),
dan spasi pengisi digit adalah `$af`.

## Format teks lain (terbukti)

- **Tabel nama item** bank 0 `$1b3f`: 31 record × 14 byte, padding
  `$af`. Urutan: Sickle, Hoe, Hammer, Ax, Super Sickle/Hoe/Hammer/Ax,
  Cow Medicine, Milker, Brush, Water Can., Sprinkler ×2, P.Medicine,
  M.Potion, Cow Bell, Grass/Turnip/Potato/Tomato/Corn/Eggplant/
  Peanut/Carrot/Broccoli Seeds, Pick Ax, Umbrella, Fishing Rod,
  Cow Feed, Chicken Feed. Tabel id item di `$1b20` (31 byte)
  memetakan record ke id inventaris (lihat `docs/sistem-game.md`).
- **Teks toko** bank 27 (pasangan bank 59): string lebar-tetap
  16/32 karakter per baris dengan `$ef` spasi dan `$e9` ganti baris,
  tanpa header halaman. Contoh harga benih di `27:$7773`.
- **Menu/event** bank 9: string berprefix panjang 1 byte
  (`Opening`, `Enter A Name`, musim, `Staff Credits`).
- Bank dobel: dialog bank 7↔39, toko 27↔59 (nyaris identik,
  beda 8 byte), teks lain 6↔38, 10↔42, 16↔48, 31↔63.
  Mod teks harus mengubah dua sisi.

## Belum terbukti

- Glif persis tile `$54`–`$9f` selain musim/hari/ikon di atas.
- Isi buffer substitusi `$c2`–`$c7`, `$d0`–`$d8`, `$d9`–`$e4`,
  `$f1`–`$fa` saat dialog tertentu tampil (dugaan nama hewan,
  nama item, angka lomba/festival).
- Callback header halaman per pesan (alamat di bank pesan) belum
  dinamai satu-satu.
