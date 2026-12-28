# Harvest Moon GBC (USA) — Header, Bank, dan Teks

Analisis statis mandiri (jalur A) dari ROM pribadi pengguna. ROM tidak disertakan di output mana pun. Semua angka di bawah dihasilkan oleh `tools/analisis_rom.py` dari byte ROM tersebut; tidak ada isi repo disassembly komunitas yang dipakai.

- File yang dianalisis: `Harvest_Moon_GBC__USA___SGB_Enhanced___GB_Compatible.gbc`
- Ukuran: 1,048,576 byte (1024 KiB), 64 bank x 16 KiB
- MD5: `498c0a50a5e5cde16127617a97ad6162`
- Konvensi alamat: `bank:alamat CPU`, bank 0 dipetakan di `$0000-$3FFF`, bank switchable di `$4000-$7FFF`. Offset file = bank x 0x4000 + (alamat - 0x4000) untuk bank > 0.

## 1. Header (0x0100-0x014F)

| Field | Offset | Nilai | Arti |
|---|---|---|---|
| Entry point | 0x0100 | `00 C3 50 01` | NOP; JP $0150 |
| Logo Nintendo | 0x0104-0x0133 | 48 byte | valid, sama persis dengan logo wajib |
| Title | 0x0134-0x0142 | `HARVEST-MOON GB` | 15 karakter ASCII; field mentah `48 41 52 56 45 53 54 2D 4D 4F 4F 4E 20 47 42 80` |
| CGB flag | 0x0143 | 0x80 | 0x80 = mendukung CGB, tetap jalan di DMG/SGB (GB Compatible) |
| Manufacturer code | 0x013F-0x0142 | (tertutup title) | Title gaya lama memakai seluruh field, jadi tidak ada kode manufacturer terpisah yang bisa dibaca |
| New licensee code | 0x0144-0x0145 | `E9` | Kode ASCII dua karakter; nama perusahaan tidak ditebak dari ROM saja |
| SGB flag | 0x0146 | 0x03 | 0x03 = fungsi SGB didukung |
| Cartridge type | 0x0147 | 0x10 | MBC3+TIMER+RAM+BATT (MBC3 + RTC/timer + RAM + baterai) |
| ROM size | 0x0148 | 0x05 | 1024 KiB = 64 bank x 16 KiB, cocok dengan ukuran file |
| RAM size | 0x0149 | 0x02 | 8 KiB (64 Kbit, 1 bank) |
| Destination | 0x014A | 0x01 | 0x01 = luar Jepang (non-Japanese) |
| Old licensee code | 0x014B | 0x33 | 0x33 = pakai new licensee code di 0x0144-0x0145 |
| Version | 0x014C | 0x00 | Rev00 |
| Header checksum | 0x014D | tersimpan 0x6F, hitung ulang 0x6F | valid |
| Global checksum | 0x014E-0x014F | tersimpan 0x834C, hitung ulang 0x834C | valid |

## 2. Layout bank dan ruang kosong

Entropi Shannon per bank (bit/byte, maksimum 8). `Run FF/00 maks` = rentang berurutan terpanjang satu nilai byte. `Padding akhir` = run 0xFF yang menempel di ujung bank. `CALL/JP` = pola opcode CALL/JP dengan operand alamat < 0x8000 (acuan acak murni ±64/bank). `EF` = jumlah byte spasi dialog (lihat bagian 3), indikator teks. `Tile rep` = dari 1024 tile 2bpp selaras bank, berapa yang punya ≤4 pasangan baris unik (indikator grafik/font).

| Bank | Entropi | %0x00 | %0xFF | Run FF maks | Run 00 maks | Padding akhir FF | CALL/JP | EF | Tile rep | Dugaan isi |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 7.07 | 6.2 | 1.5 | 28 | 62 | 26 | 415 | 30 | 68 | Kode tetap (home) + tabel nama item |
| 1 | 6.61 | 3.3 | 1.1 | 63 | 61 | 63 | 917 | 3 | 64 | Kode dominan |
| 2 | 6.86 | 8.9 | 3.3 | 132 | 128 | 132 | 404 | 34 | 72 | Kode dominan |
| 3 | 6.89 | 2.8 | 2.8 | 156 | 17 | 156 | 515 | 44 | 38 | Kode dominan |
| 4 | 6.89 | 3.9 | 5.2 | 552 | 2 | 552 | 353 | 52 | 85 | Kode dominan |
| 5 | 6.83 | 6.3 | 6.7 | 721 | 17 | 721 | 209 | 66 | 130 | Campuran kode + data |
| 6 | 6.11 | 2.4 | 9.1 | 1274 | 17 | 1274 | 266 | 527 | 112 | Campuran kode + teks |
| 7 | 5.60 | 15.0 | 2.5 | 276 | 15 | 276 | 185 | 2943 | 104 | Teks/dialog dominan + kode |
| 8 | 6.61 | 9.7 | 3.7 | 30 | 193 | 30 | 365 | 7 | 82 | Kode dominan |
| 9 | 6.42 | 3.0 | 17.7 | 2665 | 15 | 2665 | 459 | 129 | 269 | Kode dominan + data/tabel |
| 10 | 6.85 | 9.0 | 8.3 | 387 | 6 | 387 | 21 | 1229 | 66 | Teks/dialog dominan |
| 11 | 6.94 | 6.0 | 14.6 | 1001 | 3 | 1001 | 25 | 180 | 79 | Grafik/data |
| 12 | 6.37 | 9.2 | 2.2 | 258 | 6 | 258 | 11 | 1244 | 53 | Tabel pointer + teks |
| 13 | 6.73 | 11.5 | 1.6 | 61 | 240 | 15 | 49 | 60 | 45 | Tabel pointer/data |
| 14 | 6.49 | 4.4 | 0.4 | 2 | 4 | 2 | 725 | 4 | 6 | Kode dominan |
| 15 | 6.34 | 3.7 | 12.2 | 1874 | 15 | 1874 | 348 | 40 | 142 | Kode dominan + data/grafik |
| 16 | 6.91 | 9.7 | 6.3 | 248 | 18 | 248 | 136 | 703 | 79 | Campuran kode + teks |
| 17 | 4.04 | 50.7 | 2.4 | 178 | 1281 | 178 | 5 | 10 | 547 | Grafik/font 2bpp dominan |
| 18 | 6.84 | 6.1 | 1.2 | 68 | 3 | 68 | 73 | 134 | 18 | Tabel pointer/data |
| 19 | 6.68 | 6.1 | 3.7 | 336 | 2 | 336 | 2 | 100 | 63 | Tabel pointer/data |
| 20 | 6.62 | 11.5 | 4.3 | 344 | 2 | 344 | 11 | 33 | 65 | Grafik/data |
| 21 | 5.92 | 24.1 | 1.2 | 15 | 540 | 15 | 3 | 17 | 105 | Grafik/data |
| 22 | 6.12 | 20.8 | 1.9 | 15 | 320 | 15 | 1 | 27 | 77 | Grafik/data |
| 23 | 4.88 | 42.6 | 4.9 | 558 | 3129 | 558 | 7 | 17 | 405 | Grafik/font 2bpp dominan |
| 24 | 5.86 | 23.1 | 4.0 | 15 | 285 | 15 | 5 | 29 | 74 | Grafik/data |
| 25 | 5.71 | 24.4 | 4.5 | 15 | 433 | 15 | 3 | 22 | 98 | Grafik/data |
| 26 | 4.45 | 49.8 | 1.3 | 15 | 2582 | 15 | 4 | 12 | 375 | Grafik/font 2bpp dominan |
| 27 | 5.92 | 0.5 | 4.1 | 653 | 2 | 653 | 182 | 3037 | 98 | Teks/dialog dominan + kode |
| 28 | 6.56 | 9.9 | 14.1 | 1331 | 3 | 1331 | 12 | 78 | 132 | Tabel pointer/data |
| 29 | 7.16 | 7.0 | 3.6 | 157 | 15 | 157 | 436 | 87 | 47 | Kode dominan |
| 30 | 6.64 | 4.7 | 4.4 | 120 | 16 | 120 | 13 | 61 | 64 | Tabel pointer/data |
| 31 | 6.78 | 3.8 | 11.0 | 1742 | 3 | 1742 | 435 | 520 | 138 | Campuran kode + teks |
| 32 | 5.59 | 11.5 | 24.3 | 3628 | 160 | 3628 | 204 | 63 | 366 | Data/grafik (tile berulang tinggi) |
| 33 | 6.59 | 4.4 | 0.7 | 12 | 160 | 12 | 838 | 1 | 77 | Kode dominan |
| 34 | 6.90 | 8.6 | 3.6 | 59 | 128 | 59 | 393 | 37 | 79 | Kode dominan |
| 35 | 6.92 | 2.6 | 2.6 | 129 | 17 | 129 | 510 | 44 | 36 | Kode dominan |
| 36 | 6.92 | 3.8 | 5.0 | 469 | 2 | 469 | 341 | 46 | 79 | Kode dominan |
| 37 | 6.87 | 8.6 | 5.3 | 421 | 17 | 421 | 202 | 67 | 95 | Campuran kode + data |
| 38 | 6.03 | 3.1 | 10.0 | 1437 | 17 | 1437 | 257 | 531 | 122 | Campuran kode + teks |
| 39 | 5.58 | 15.0 | 3.3 | 407 | 15 | 407 | 170 | 2913 | 125 | Teks/dialog dominan + kode |
| 40 | 6.61 | 9.8 | 3.7 | 34 | 193 | 34 | 347 | 10 | 68 | Kode dominan |
| 41 | 6.38 | 4.6 | 17.8 | 2713 | 15 | 2713 | 446 | 135 | 269 | Kode dominan + data/tabel |
| 42 | 6.82 | 10.7 | 7.6 | 333 | 6 | 333 | 24 | 1205 | 67 | Teks/dialog dominan |
| 43 | 7.18 | 6.3 | 11.0 | 393 | 3 | 393 | 39 | 203 | 42 | Data campuran |
| 44 | 5.98 | 20.5 | 2.7 | 344 | 6 | 344 | 11 | 1173 | 53 | Tabel pointer + teks |
| 45 | 6.60 | 17.5 | 1.0 | 36 | 240 | 15 | 22 | 51 | 43 | Tabel pointer/data |
| 46 | 6.49 | 4.4 | 0.9 | 103 | 4 | 103 | 719 | 7 | 12 | Kode dominan |
| 47 | 6.20 | 14.3 | 1.7 | 152 | 286 | 152 | 314 | 36 | 189 | Kode dominan + data/grafik |
| 48 | 6.94 | 9.6 | 6.3 | 199 | 18 | 199 | 136 | 733 | 79 | Campuran kode + teks |
| 49 | 4.11 | 50.5 | 1.9 | 89 | 1281 | 89 | 6 | 18 | 541 | Grafik/font 2bpp dominan |
| 50 | 6.45 | 17.4 | 1.1 | 50 | 3 | 50 | 74 | 68 | 18 | Tabel pointer/data |
| 51 | 6.35 | 17.9 | 3.2 | 236 | 2 | 236 | 5 | 108 | 56 | Tabel pointer/data |
| 52 | 6.27 | 21.1 | 4.2 | 318 | 3 | 318 | 12 | 36 | 64 | Grafik/data |
| 53 | 6.30 | 20.8 | 0.6 | 15 | 542 | 15 | 5 | 20 | 106 | Grafik/data |
| 54 | 6.49 | 18.3 | 0.8 | 15 | 320 | 15 | 2 | 26 | 77 | Grafik/data |
| 55 | 4.81 | 44.3 | 4.4 | 435 | 3131 | 435 | 10 | 27 | 398 | Grafik/font 2bpp dominan |
| 56 | 6.69 | 17.5 | 0.9 | 15 | 285 | 15 | 6 | 58 | 65 | Grafik/data |
| 57 | 6.58 | 19.3 | 0.9 | 15 | 433 | 15 | 4 | 49 | 95 | Grafik/data |
| 58 | 4.59 | 49.3 | 0.6 | 15 | 2582 | 15 | 2 | 17 | 371 | Grafik/font 2bpp dominan |
| 59 | 5.92 | 0.5 | 4.1 | 653 | 2 | 653 | 182 | 3037 | 98 | Teks/dialog dominan + kode |
| 60 | 7.08 | 8.0 | 7.6 | 205 | 3 | 205 | 17 | 88 | 43 | Tabel pointer/data |
| 61 | 7.09 | 7.5 | 5.7 | 541 | 15 | 541 | 430 | 76 | 76 | Kode dominan |
| 62 | 6.57 | 4.6 | 6.1 | 438 | 4 | 438 | 16 | 54 | 82 | Tabel pointer/data |
| 63 | 7.07 | 5.0 | 5.7 | 651 | 2 | 651 | 419 | 551 | 60 | Campuran kode + teks |

### Ruang kosong yang jujur

- Total byte 0x00 di ROM: 140,457 (13.4%) dan 0xFF: 52,579 (5.0%). Angka ini **bukan** ruang kosong: sebagian besar 0x00 adalah tile kosong/plane grafik dan data tabel.
- Run 0xFF ≥64 byte: 44 run, total 29,325 byte — dan **semuanya menempel di akhir bank** (run FF ≥64 di tengah bank: 0). Ini pola padding akhir bank klasik, kandidat ruang fitur baru yang paling masuk akal.
- Padding akhir 0xFF semua bank (termasuk yang <64 byte): 29,781 byte (2.84% ROM); yang ≥64 byte per bank: 29,325 byte.
- Run 0x00 ≥64 byte: total 30,269 byte, tetapi terkonsentrasi di bank grafik/font (mis. bank 17/23/26/49/55/58) sebagai tile kosong dan plane nol. Tidak dihitung kosong tanpa bukti pointer yang menunjuk ke sana.
- Bank tanpa padding akhir ≥64 byte praktis penuh untuk fitur baru tanpa menggeser data: 0, 1, 8, 13, 14, 21, 22, 24, 25, 26, 33, 34, 40, 45, 50, 53, 54, 56, 57, 58.

Bank dengan padding akhir terbesar (kandidat pertama ruang baru; tetap harus dicek tidak ada pointer/tabel yang menganggap wilayah itu data):

| Bank | Padding akhir FF (byte) | Mulai di | Dugaan isi bank |
|---:|---:|---|---|
| 32 | 3,628 | 32:$71D4 (file 0x0831D4) | Data/grafik (tile berulang tinggi) |
| 41 | 2,713 | 41:$7567 (file 0x0A7567) | Kode dominan + data/tabel |
| 9 | 2,665 | 09:$7597 (file 0x027597) | Kode dominan + data/tabel |
| 15 | 1,874 | 15:$78AE (file 0x03F8AE) | Kode dominan + data/grafik |
| 31 | 1,742 | 31:$7932 (file 0x07F932) | Campuran kode + teks |
| 38 | 1,437 | 38:$7A63 (file 0x09BA63) | Campuran kode + teks |
| 28 | 1,331 | 28:$7ACD (file 0x073ACD) | Tabel pointer/data |
| 6 | 1,274 | 06:$7B06 (file 0x01BB06) | Campuran kode + teks |
| 11 | 1,001 | 11:$7C17 (file 0x02FC17) | Grafik/data |
| 5 | 721 | 05:$7D2F (file 0x017D2F) | Campuran kode + data |

Catatan struktur: byte pertama bank 1-63 selalu sama dengan nomor banknya (63 bank; bank 0 diawali kode, bukan penanda), jadi byte di `$4000` tiap bank switchable adalah penanda/ID bank, bukan data bebas.

Bank i dan i+32 adalah pasangan paralel (layout sama, isi bergeser/bervariasi — dugaan: varian DMG/SGB vs CGB dari konten yang sama). Pasangan paling mirip (byte berbeda dari 16384): bank 27↔59: 8, bank 17↔49: 1808, bank 26↔58: 1926, bank 19↔51: 5489, bank 20↔52: 5587, bank 12↔44: 5800. Artinya teks/grafik yang sama umumnya muncul dua kali; mengubah satu sisi saja berisiko tidak konsisten antar mode.

## 3. Teks: bukan ASCII, melainkan tabel karakter sendiri

String ASCII tercetak ≥4 karakter: 8,329 temuan, total 46,934 karakter — tetapi hampir semuanya positif palsu dari kode/grafik (pola berulang seperti `)d)d)d...`). Terpanjang 256 karakter di 55:$762A (file 0x0DF62A) juga pola grafik, bukan kalimat.

Pencarian kata kunci ASCII (case-insensitive):

| Kata | Hit ASCII | Lokasi |
|---|---:|---|
| SPRING | 0 | — |
| SUMMER | 0 | — |
| FALL | 0 | — |
| WINTER | 0 | — |
| COW | 0 | — |
| CHICKEN | 0 | — |
| GOLD | 0 | — |
| HARVEST | 1 | 00:$0134 (0x000134) |
| MOON | 1 | 00:$013C (0x00013C) |
| CONTINUE | 0 | — |
| SAVE | 0 | — |
| EGG | 0 | — |
| MILK | 0 | — |

Hanya `HARVEST`/`MOON` di title header yang ASCII asli. Teks game memakai tabel karakter sendiri, terbukti dari pencarian pola selisih huruf (kata yang sama dengan offset tetap dari ASCII) dan konteks terbaca:

| Kode | Arti | Bukti/kepercayaan |
|---|---|---|
| 0x00-0x19 | `A`-`Z` | Pasti: `Cow`, `Chicken`, `Spring` terbaca di banyak konteks |
| 0x1A-0x33 | `a`-`z` | Pasti: huruf kecil = kapital + 0x1A |
| 0x34-0x3D | `0`-`9` | Pasti: harga terbaca `500G`, `1800G`, `2000G` (G kapital = 0x06) |
| 0xEF | spasi (dialog) | Pasti: pemisah kata di semua dialog |
| 0xAF | spasi/padding tabel lebar-tetap | Pasti di tabel nama item bank 0 (record 14 byte) |
| 0xE9 | ganti baris dialog | Kuat: selalu di akhir baris dialog |
| 0xFF | akhir pesan dialog | Kuat: sesudah padding spasi akhir pesan |
| 0xFE | awal baris/blok dialog + parameter | Kuat: pola `FE` + beberapa byte parameter sebelum teks baris berikutnya; arti parameter belum dipetakan |
| 0x4C | `.` | Kuat: akhir kalimat |
| 0x41 | `?` | Kuat: akhir kalimat tanya |
| 0x8E | `!` | Kuat: akhir seruan |
| 0x4B | `'` | Kuat: `Don't`, `didn't` |
| 0x53 | `'s` | Kuat: `That's`, `It's`, `grandpa's` |
| 0x40 | dugaan `,` | Belum pasti: muncul di posisi koma |
| 0x44 | dugaan `-`/soft hyphen | Belum pasti: `ex[44]change`, `du[44]ring` |

Contoh dialog terdekode (bank 27, toko hewan):

> `A chicken costs 500G. Would you / If you buy too  many animals at / once! they will get upset.` — mulai 27:$5AEE (file 0x06DAEE); `_` = 0xAF, `[xx]` = kode belum terpetakan.

Format teks yang teramati: dialog berbaris tetap dengan padding spasi 0xEF, 0xE9 ganti baris, 0xFF akhir pesan; tabel nama item bank 0 lebar-tetap 14 byte per record dengan padding 0xAF (mis. `Sickle`, `Hoe`, `Hammer`, `Ax` mulai 00:$1B3F); daftar event bank 9 memakai string berprefix panjang 1 byte (mis. `Opening`, `Enter A Name`, `Spring`, `Summer`, `Fall`, `Winter`, `Staff Credits` mulai sekitar 09:$6934).

### Kata kunci terdekode per kelompok

Hit = kemunculan substring semua varian kapitalisasi (Capitalized/kecil/KAPITAL); kata pendek bisa ikut terhitung di dalam kata lain (mis. `Egg` di dalam `Eggplant`, `Seed` di dalam `Seeds`), jadi angka adalah batas atas, bukan jumlah string unik.

#### Musim & menu/event

| Kata | Hit | Contoh lokasi (bank:alamat, file) |
|---|---:|---|
| Spring | 6 | 09:$6939 (0x026939), 10:$4810 (0x028810), 16:$58EA (0x0418EA) |
| Summer | 6 | 09:$6940 (0x026940), 12:$7C38 (0x033C38), 27:$7388 (0x06F388) |
| Fall | 4 | 07:$4893 (0x01C893), 09:$6947 (0x026947), 39:$4830 (0x09C830) |
| Winter | 4 | 09:$694C (0x02694C), 10:$52A7 (0x0292A7), 41:$68F3 (0x0A68F3) |
| Opening | 2 | 09:$6924 (0x026924), 41:$68CB (0x0A68CB) |
| Name | 20 | 07:$4EA4 (0x01CEA4), 07:$67B2 (0x01E7B2), 09:$6934 (0x026934) |
| Town | 4 | 09:$699E (0x02699E), 27:$52C1 (0x06D2C1), 41:$6945 (0x0A6945) |
| Festival | 2 | 07:$5350 (0x01D350), 39:$52ED (0x09D2ED) |
| Credits | 4 | 06:$51DA (0x0191DA), 09:$696F (0x02696F), 38:$5121 (0x099121) |
| Exchange | 24 | 07:$460D (0x01C60D), 09:$6977 (0x026977), 10:$4967 (0x028967) |

#### Hewan

| Kata | Hit | Contoh lokasi (bank:alamat, file) |
|---|---:|---|
| Cow | 99 | 00:$1BAF (0x001BAF), 00:$1C1F (0x001C1F), 00:$1CD5 (0x001CD5) |
| Chicken | 47 | 00:$1CE3 (0x001CE3), 07:$6CE0 (0x01ECE0), 07:$6E7E (0x01EE7E) |
| Horse | 8 | 07:$4547 (0x01C547), 07:$4E28 (0x01CE28), 07:$4E79 (0x01CE79) |
| Dog | 4 | 03:$68BB (0x00E8BB), 31:$5301 (0x07D301), 35:$6875 (0x08E875) |
| Cat | 6 | 07:$47BE (0x01C7BE), 29:$6D63 (0x076D63), 31:$52F9 (0x07D2F9) |
| Egg | 40 | 00:$1C73 (0x001C73), 06:$4647 (0x018647), 07:$603E (0x01E03E) |
| Milk | 27 | 00:$1BBD (0x001BBD), 07:$6E2F (0x01EE2F), 09:$60B1 (0x0260B1) |
| Animal | 6 | 06:$454A (0x01854A), 27:$5B21 (0x06DB21), 27:$75F1 (0x06F5F1) |
| Barn | 10 | 07:$6D13 (0x01ED13), 27:$5F6C (0x06DF6C), 27:$602C (0x06E02C) |
| Coop | 6 | 07:$6CE8 (0x01ECE8), 27:$6094 (0x06E094), 27:$6158 (0x06E158) |
| Stable | 2 | 07:$4D41 (0x01CD41), 39:$4CDE (0x09CCDE) |

#### Tanaman & hasil

| Kata | Hit | Contoh lokasi (bank:alamat, file) |
|---|---:|---|
| Turnip | 13 | 00:$1C3B (0x001C3B), 06:$45B7 (0x0185B7), 27:$71FB (0x06F1FB) |
| Potato | 11 | 00:$1C49 (0x001C49), 06:$45DB (0x0185DB), 27:$72FB (0x06F2FB) |
| Tomato | 11 | 00:$1C57 (0x001C57), 06:$45FF (0x0185FF), 27:$735B (0x06F35B) |
| Corn | 11 | 00:$1C65 (0x001C65), 06:$4623 (0x018623), 27:$73BB (0x06F3BB) |
| Eggplant | 15 | 00:$1C73 (0x001C73), 06:$4647 (0x018647), 27:$7421 (0x06F421) |
| Carrot | 11 | 00:$1C8F (0x001C8F), 06:$468F (0x01868F), 27:$74DB (0x06F4DB) |
| Broccoli | 9 | 00:$1C9D (0x001C9D), 06:$46B3 (0x0186B3), 27:$7853 (0x06F853) |
| Grass | 21 | 00:$1C2D (0x001C2D), 06:$46D7 (0x0186D7), 27:$5DE3 (0x06DDE3) |
| Seeds | 105 | 00:$1C33 (0x001C33), 00:$1C42 (0x001C42), 00:$1C50 (0x001C50) |
| Flower | 12 | 07:$4888 (0x01C888), 07:$703C (0x01F03C), 16:$58A7 (0x0418A7) |

#### Item & alat

| Kata | Hit | Contoh lokasi (bank:alamat, file) |
|---|---:|---|
| Sickle | 4 | 00:$1B3F (0x001B3F), 00:$1B7D (0x001B7D), 10:$4E6B (0x028E6B) |
| Hoe | 4 | 00:$1B4D (0x001B4D), 00:$1B8B (0x001B8B), 12:$6DC9 (0x032DC9) |
| Hammer | 4 | 00:$1B5B (0x001B5B), 00:$1B99 (0x001B99), 07:$681C (0x01E81C) |
| Potion | 5 | 00:$1C13 (0x001C13), 27:$5BFF (0x06DBFF), 27:$7A0F (0x06FA0F) |
| Milker | 5 | 00:$1BBD (0x001BBD), 27:$4BB4 (0x06CBB4), 27:$7933 (0x06F933) |
| Brush | 7 | 00:$1BCB (0x001BCB), 16:$60E2 (0x0420E2), 27:$4AD4 (0x06CAD4) |
| Sprinkler | 10 | 00:$1BE7 (0x001BE7), 00:$1BF5 (0x001BF5), 07:$5B93 (0x01DB93) |
| Medicine | 10 | 00:$1BB3 (0x001BB3), 00:$1C05 (0x001C05), 10:$45F2 (0x0285F2) |
| Bell | 3 | 00:$1C23 (0x001C23), 27:$5F20 (0x06DF20), 59:$5F20 (0x0EDF20) |
| Fishing | 5 | 00:$1CC7 (0x001CC7), 10:$4C24 (0x028C24), 16:$552E (0x04152E) |
| Rod | 11 | 00:$1CCF (0x001CCF), 06:$51FC (0x0191FC), 06:$522C (0x01922C) |
| Cheese | 6 | 27:$4D14 (0x06CD14), 27:$4D4C (0x06CD4C), 27:$7943 (0x06F943) |
| Butter | 6 | 27:$4C94 (0x06CC94), 27:$4CCC (0x06CCCC), 27:$7953 (0x06F953) |
| Cake | 10 | 12:$7062 (0x033062), 16:$5963 (0x041963), 27:$6AD1 (0x06EAD1) |
| Juice | 22 | 07:$52AC (0x01D2AC), 07:$58D3 (0x01D8D3), 07:$59B3 (0x01D9B3) |
| Feed | 25 | 00:$1CD9 (0x001CD9), 00:$1CEB (0x001CEB), 02:$49F1 (0x0089F1) |
| Fodder | 14 | 07:$4D6F (0x01CD6F), 07:$6CAE (0x01ECAE), 09:$60D8 (0x0260D8) |

#### Dialog & umum

| Kata | Hit | Contoh lokasi (bank:alamat, file) |
|---|---:|---|
| Harvest | 36 | 06:$51C3 (0x0191C3), 07:$5348 (0x01D348), 07:$6A05 (0x01EA05) |
| Moon | 6 | 06:$51CB (0x0191CB), 07:$674F (0x01E74F), 16:$57A9 (0x0417A9) |
| Gold | 8 | 09:$5C94 (0x025C94), 12:$70C8 (0x0330C8), 12:$7159 (0x033159) |
| money | 10 | 07:$469E (0x01C69E), 07:$46E8 (0x01C6E8), 07:$4F19 (0x01CF19) |
| Buy | 108 | 06:$53D5 (0x0193D5), 07:$5C33 (0x01DC33), 07:$642A (0x01E42A) |
| Sell | 22 | 07:$6456 (0x01E456), 27:$537C (0x06D37C), 27:$5DBC (0x06DDBC) |
| House | 20 | 07:$5C85 (0x01DC85), 07:$5D0A (0x01DD0A), 07:$5F49 (0x01DF49) |
| Ranch | 42 | 07:$4E94 (0x01CE94), 07:$56FF (0x01D6FF), 07:$5F90 (0x01DF90) |
| store | 6 | 07:$5A35 (0x01DA35), 07:$6CA8 (0x01ECA8), 10:$51F0 (0x0291F0) |
| grandpa | 7 | 07:$46C9 (0x01C6C9), 07:$7001 (0x01F001), 09:$698F (0x02698F) |
| Goddess | 16 | 10:$4824 (0x028824), 10:$4ACC (0x028ACC), 10:$4BCE (0x028BCE) |
| Sprite | 14 | 07:$6A0D (0x01EA0D), 07:$6A8E (0x01EA8E), 07:$6B4D (0x01EB4D) |
| rain | 8 | 07:$46D2 (0x01C6D2), 07:$4842 (0x01C842), 07:$4911 (0x01C911) |
| sunny | 4 | 07:$48F0 (0x01C8F0), 07:$4A6C (0x01CA6C), 39:$488D (0x09C88D) |
| snow | 4 | 07:$4AB7 (0x01CAB7), 16:$58D2 (0x0418D2), 39:$4A54 (0x09CA54) |

Catatan: `GOLD` kapital tidak ada; mata uang ditulis angka + `G` (mis. `500G`), sedangkan `Gold` muncul sebagai `Gold Chicken`/`Golden Ax`. `Continue`/`Save`/`Load` tidak ditemukan dalam encoding ini — menu awal kemungkinan memakai grafik/teks dengan format lain (teks peringatan simpan data teramati tersisip di kode bank 29/61), belum dipetakan di jalur ini.

## 4. Dugaan wilayah kode vs grafik vs data

Klasifikasi per bank ada di kolom terakhir tabel bagian 2. Ringkasnya, dengan bukti:

- **Kode dominan** (CALL/JP plausibel ratusan, jauh di atas acuan acak ±64): bank 1, 2, 3, 4, 8, 9, 14, 15, 29, 33, 34, 35, 36, 40, 41, 46, 47, 61, plus bank 0 (home).
- **Teks/dialog dominan** (byte spasi dialog 0xEF >1000): bank 7, 10, 27, 39, 42, 59. Bank 7/39 dan 27/59 adalah pasangan dialog yang sama; 27/59 nyaris identik (lihat pasangan paralel di bagian 2).
- **Grafik/font 2bpp** (tile berulang tinggi, banyak tile kosong/plane nol, CALL/JP belasan): bank 11, 17, 20, 21, 22, 23, 24, 25, 26, 32, 49, 52, 53, 54, 55, 56, 57, 58. Bank 17/49 paling jelas: ±50% byte 0x00 dengan pola pasangan `xx 00` khas font 1bpp dalam wadah 2bpp.
- **Tabel pointer/data** (pola alamat 16-bit berurutan, CALL/JP rendah): bank 12, 13, 18, 19, 28, 30, 44, 45, 50, 51, 60, 62. Awal bank 12/18/30/50/60/62 terbaca sebagai tabel pointer ke wilayah $4xxx-$5xxx.
- **Campuran kode+teks/data**: bank 5, 6, 16, 31, 37, 38, 48, 63 dan bank berlabel campuran lain di tabel; batas persis kode vs data di bank ini butuh disassembly/penelusuran pointer, bukan heuristik.
- Entropi rendah (<5,0) hanya di bank grafik/font 17, 23, 26, 49, 55, 58; tidak ada bank yang tampak terkompresi/terenkripsi secara menyeluruh (entropi tertinggi tetap di kisaran kode/teks biasa, bukan mendekati 8).

Batas kejujuran: klasifikasi ini heuristik statistik per bank, bukan peta fungsi. Bank berlabel kode masih bisa menyimpan tabel/grafik di sela-selanya, dan sebaliknya. Langkah berikutnya yang masuk akal: disassembly bank 0 + penelusuran pointer teks bank 7/27, dan verifikasi padding akhir bank terbesar (32, 41, 9) sebelum dipakai ruang fitur baru.
