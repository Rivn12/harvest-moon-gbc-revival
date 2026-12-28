# Harvest Moon GBC (USA) — Stamina dari Emulator

Jalur B: tes emulator PyBoy mode CGB, ROM pribadi user
(MD5 `498c0a50a5e5cde16127617a97ad6162`). ROM/save tidak disertakan di
paket ini; hanya screenshot dan skrip. Isi repo disassembly komunitas
tidak dipakai — semua alamat di bawah hasil diff RAM sendiri.

Skrip reproduksi: `tools/tes_emulator.py` (venv di `.venv/`, PyBoy + Pillow).
Jalankan: `.venv/bin/python tools/tes_emulator.py` — boot, new game,
ambil cangkul, ayun 20x, cetak diff. Sudah diverifikasi jalan end-to-end.

## Ringkasan hasil utama

**Stamina = byte SRAM `B8ED`, nilai 0..100, turun tepat 2 per ayunan alat.**
Byte tetangganya `B8EE` selalu 100 selama tes (dugaan: stamina maks).
Tidak ada mirror WRAM yang ikut turun — game tampaknya bekerja langsung
di area save SRAM `B880..` saat gameplay.

## Cara masuk gameplay (terbukti)

1. Boot CGB, tunggu ±1800 frame: intro Natsume → scroll farm → title
   "HARVEST MOON GB / START" (`screenshot-title.png`).
2. START langsung ke layar `Name?` (tanpa save tidak ada menu
   New/Continue). Isi nama 4 huruf (A×4 = "AAAA"), START untuk lompat
   kursor ke END, A konfirmasi.
3. Pilih Male (A), Dog (A), nama hewan 4 huruf, START, A.
4. Dialog peri + tur farm: ±80× A sampai bebas bergerak di rumah
   (`screenshot-farm-rumah.png`).
5. Keluar rumah: kiri sebentar lalu bawah lewat pintu
   (`screenshot-farm-luar.png`).

Kontrol yang terbukti dari tes tombol:

| Tombol | Fungsi |
|---|---|
| A | pakai alat / interaksi / ambil-tukar alat di rak |
| B (tahan) | lari searah hadap (B+arah juga lari) |
| START | ganti slot alat yang dibawa (ikon muncul di atas kepala) |
| SELECT | bar status bawah: tanggal, musim, hari, jam, uang |

Alat awal tidak dibawa; ambil di **gudang alat** (bangunan kecil
tenggara farm, pintu selatan). Rak bawah kanan berisi Sickle, Hoe,
Hammer, Ax (`screenshot-gudang-alat.png`, `screenshot-ambil-hoe.png`).
Bisa bawa 2 alat, START berganti slot (termasuk slot kosong).
Watering can belum ketemu/teruji di tes ini.

## Stamina — bukti angka

Snapshot WRAM bank 0 (`C000`), WRAM bank aktif (`D000`), HRAM, dan SRAM
(`A000`) diambil sebelum/sesudah tiap aksi, lalu di-diff. Satu-satunya
byte yang turun konsisten saat kerja adalah `B8ED`.

### Ayunan alat: −2 per ayunan (semua alat sama)

Cangkul (run bersih skrip final), 20 ayunan di depan gudang:

```
100 -> 98 -> 96 -> ... -> 62 -> 60   (delta -2, -2, ..., -2; 20x)
```

Alat lain, 10 ayunan masing-masing dari 100:

| Alat | Hasil 10 ayunan | Delta/ayunan |
|---|---|---|
| Hoe (cangkul) | 100 → 80 | −2 |
| Hammer | 100 → 80 | −2 |
| Ax (kapak) | 100 → 80 | −2 |
| Sickle (sabit) | 100 → 80 | −2 |

Catatan: ayunan pertama setelah keluar gudang kadang tidak mengurangi
(animasi/equip), sesudah itu stabil −2. Ayunan di tanah/jalan/gudang
tetap mengurangi — tidak harus kena target.

### Yang tidak mengurangi stamina (terbukti)

- Diam 1800 frame: 100 → 100.
- Jalan 300 frame dan lari (B) 300 frame: 100 → 100.

### Ambang lelah dan nilai 0

Saat menguras dari 100 dengan ayunan berurutan, di nilai **50, 32, dan
16** ada satu ayunan yang "hilang" (stamina tidak turun) — konsisten
dengan animasi lelah/istirahat sesaat di ambang itu (dugaan penyebab;
yang terbukti hanya pola angkanya, contoh: `... 52, 50, 50, 48 ...`,
`... 34, 32, 32, 30 ...`, `... 18, 16, 16, 14 ...`).

Di **0**: stamina berhenti di 0 (tidak negatif), pemain pose jongkok
lelah (`screenshot-lelah-akhir.png`), ayunan berikutnya tidak
mengurangi lagi. **Pingsan tidak teramati** dalam tes ini: 5 ayunan
tambahan di 0 + tunggu 1800 frame, pemain tetap di tempat yang sama.
Jadi hubungan pingsan belum terbukti — jangan klaim ada/tidak ada
pingsan hanya dari tes ini.

### Pulih

- **Tidur**: stamina 80 → tidur di kasur ("Go to sleep? YES",
  `screenshot-tidur-sisi.png`) → bangun jam 6, stamina **100**
  (terbukti; sesudah bangun ayunan kembali −2 seperti biasa).
- **Makan siang otomatis jam 12**: stamina naik **+20** (cap 100).
  Bukti: diam di luar dari 80 (jam 7) → jam 12 stamina 100;
  dan saat kerja melewati jam 12, 28 → 46 (net +18 = −2 ayunan +20).
  Makan manual (item makanan) belum teruji.
- Nilai maks: awal game 100, pulih tidur ke 100, cap makan siang 100,
  dan `B8EE` konstan 100 di sebelah `B8ED`. **Dugaan kuat** `B8EE` =
  stamina maks, tapi belum dibuktikan dengan mengubahnya (mis. power
  berry) — perlakukan sebagai dugaan.

## Alamat lain yang ketemu dari diff

Format: region:alamat. SRAM dibaca saat bank save game aktif; nomor
bank SRAM persisnya belum dipastikan dari PyBoy (register bank MBC3
write-only), jadi tulis `SRAM:B8ED`, bukan `bank X:B8ED`.

| Alamat | Arti | Bukti |
|---|---|---|
| SRAM:`B8ED` | stamina sekarang 0..100 | −2/ayunan, pulih tidur/siang |
| SRAM:`B8EE` | dugaan stamina maks (=100) | konstan 100, tetangga stamina |
| SRAM:`B8EF-B8F0` | uang, little-endian | 500 → 1500 setelah ambil 1000G di laci |
| WRAM0:`CCCA-CCCB` | mirror uang, little-endian | ikut 500 → 1500 |
| SRAM:`B882` | jam (display SELECT) | 6 saat bangun, 1 saat 01AM hari 2 |
| SRAM:`B881` | menit, satuan 0..14 per jam | naik saat di luar, reset tiap jam |
| SRAM:`B880` | dugaan detik/sub-menit | berubah cepat saat di luar |
| SRAM:`B88B` | tanggal dalam musim | 1 → 2 setelah tidur |
| SRAM:`B883` | hari berlalu (0-based) | 0 → 1 setelah tidur |
| WRAM0:`C606-C607` | posisi pemain X pixel (LE) | jalan kiri/kanan mengubahnya |
| WRAM0:`C608-C609` | posisi pemain Y pixel (LE) | jalan atas/bawah mengubahnya |
| WRAM0:`C60A/C60B` | dugaan posisi layar pemain | mirror X/Y versi layar |
| WRAM0:`C904/C905` + SRAM:`B888/B889` | counter menit/jam lain (dugaan playtime) | naik 1/menit frame bahkan di dalam rumah; **bukan** jam display |

Musim: byte musim persis belum terisolasi (baru Spring hari 1–2;
byte-byte di sekitar `B88C..` masih 0, dugaan salah satunya musim).
Hari dalam minggu (Mon/Tue) tampil di SELECT dan berganti setelah
tidur, tapi byte-nya belum dipisahkan dari tanggal/hari berlalu.

Perilaku jam yang terbukti:

- Jam berjalan saat **di luar ruangan**, berhenti di dalam rumah.
- Lewat tengah malam tetap jalan (01AM hari 2,
  `screenshot-clock-out0.png`); jam 6 pagi ada pesan
  "Oops! It's already 6AM." (`screenshot-clock-out2.png`).
- **Peringatan tes**: load savestate PyBoy membuat counter
  `C904/C905` melompat (efek RTC MBC3). Untuk tes waktu, pakai sesi
  segar tanpa load state di tengah.

## Kelayakan HUD bar stamina ala FoMT

Data tampilan saat gameplay farm (terbukti dari register):

- `LCDC=0x83` gameplay: BG on, sprite 8×16 on, **window off**.
- SELECT membuka bar status: `LCDC=0xE3` (window on), tilemap window
  `9C00`, `WX=7, WY=104` — window menempati 40px terbawah
  (`screenshot-hud-select.png`). Dialog juga memakai window bawah ini.
- OAM terpakai cuma **6/40** di farm dan gudang, 10/40 di rumah
  (pemain + anjing). Banyak slot sprite bebas di area yang dites.
- VRAM bank 0 punya puluhan tile kosong saat gameplay (51–69 tile
  terdeteksi kosong tergantung ruangan), tapi tile mana yang aman
  permanen belum dipetakan — tile bisa ditimpa saat ganti area.

Pilihan hook, urutan risiko terendah:

1. **Bar di bar status SELECT (paling aman).** Tambahkan baris bar
   stamina di window `9C00` yang sudah ada (baris tengah window
   relatif kosong). Tidak mengganggu gameplay/dialog, tidak perlu
   sprite. Kekurangannya: tidak selalu terlihat — beda dari FoMT.
2. **Bar sprite permanen (OAM).** 34 slot bebas di farm cukup untuk
   bar 8–10 sprite 8×16 di pojok layar. Perlu: tile bar di VRAM yang
   tidak ditimpa ganti area, update OAM tiap frame/VBlank dari
   `B8ED`, dan pastikan NPC/hewan di area ramai tidak menabrak slot
   yang dipakai (baru dites farm/rumah/gudang, belum kota/pasture
   penuh hewan). Risiko sedang.
3. **Window permanen di bawah.** Menyalakan window terus-menerus
   akan memotong pandangan 40px dan bertabrakan dengan dialog/status
   yang memakai window yang sama. Tidak disarankan.

Rekomendasi: mulai dari opsi 1 untuk membuktikan bar terbaca benar
dari `B8ED` (skala 0..100 gampang dipetakan ke 10 segmen), lalu
naik ke opsi 2 kalau memang mau selalu terlihat. Yang belum diketahui
untuk implementasi: alamat rutin gambar window/OAM di ROM (perlu
jalur disassembly), ruang kosong ROM untuk kode hook, dan tile VRAM
yang aman permanen.

## Screenshot

- `screenshot-title.png` — title screen
- `screenshot-farm-rumah.png` — gameplay awal di rumah
- `screenshot-farm-luar.png` — depan rumah di farm
- `screenshot-gudang-alat.png` — rak alat (Sickle/Hoe/Hammer/Ax)
- `screenshot-ambil-hoe.png` — label "Hoe" saat ambil cangkul
- `screenshot-keluar-gudang.png`, `screenshot-setelah-kerja.png`
- `screenshot-ayunan-hammer.png` — tengah ayunan hammer
- `screenshot-lelah-akhir.png` — pose lelah di stamina 0
- `screenshot-tidur-sisi.png` — prompt "Go to sleep?"
- `screenshot-hud-select.png` — bar status SELECT
- `screenshot-status-hari2.png` — 02 Spring (Tue) 06AM setelah tidur
- `screenshot-clock-out0.png` / `screenshot-clock-out2.png` — 01AM
  hari 2 dan pesan jam 6 pagi
- `screenshot-sickle6.png`, `screenshot-alat-hoe.png`
