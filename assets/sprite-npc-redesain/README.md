# Sprite NPC Uji HM GBC — untuk redesain

Redesain (gadis desa berbandana merah) dari sprite NPC pink placeholder dari mod Fondasi NPC Uji
Harvest Moon GBC, format mengikuti kode mod-nya
(`asm/src/mod_fondasi_npc.asm`, label `TabelTileNpc`).

## Isi paket

| File | Isi |
|---|---|
| `pratinjau.png` | Preview besar + grid tile + palet |
| `sprite-npc-16x24.png` | **File untuk diedit** — ukuran asli, latar transparan |
| `sprite-npc-16x24-latar-hijau.png` | Sama, latar hijau (kalau editor tidak menampilkan transparan) |
| `sprite-npc-diperbesar-16x.png` | Diperbesar 16x (256x384), nearest-neighbor |
| `sprite-npc.asm` | Kode assembly: data tile + palet |
| `sprite-npc.2bpp` | Data tile mentah 96 byte (format 2bpp Game Boy) |
| `palet.txt` | Daftar warna |

## Spesifikasi sprite

- Ukuran: **16 x 24 piksel** (lebar x tinggi)
- Susunan: 6 tile 8x8 — atas kiri/kanan, tengah kiri/kanan,
  bawah kiri/kanan (garis merah di preview)
- Frame: **1 frame saja**, diam menghadap depan.
  Belum ada frame jalan atau arah samping/belakang.
- Warna: **maksimal 3 warna + transparan**
  1. `#422110` outline cokelat
  2. `#EF3929` merah bandana/gaun
  3. `#FFD6A5` kulit wajah/celemek
- Ketiga warna bebas diganti saat redesain.

## Cara kirim balik hasil redesain

1. Edit `sprite-npc-16x24.png`, atau gambar baru ukuran sama.
2. Kirim balik **PNG 16x24 piksel, latar transparan**,
   maksimal 3 warna + transparan.
3. Jangan di-resize, jangan blur/anti-alias, jangan JPG —
   piksel harus kotak tegas (pixel art).
4. Kalau mau sekalian usul frame jalan/arah lain, kirim
   sebagai PNG terpisah ukuran 16x24 per frame dan beri
   nama, misalnya `jalan-1.png`, `samping.png`, `belakang.png`.

Hasilnya nanti kutanam balik ke mod dan masuk launcher.
