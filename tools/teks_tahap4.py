#!/usr/bin/env python3
"""Terjemahan tahap 4 jalur B: teks sisa + papan nama kota.

Dipanggil build_mod_teks.terjemahkan() sesudah tahap 3.
Isi:
1. Label tukar/status yang tahap 3 masih Inggris karena slot
   sempit, sekarang memakai byte pemisah/padding <dc> di
   sekitarnya: Med Cow -> Sapi Muda, Mated Cow -> Sapi Hamil,
   Sick Cow -> Sapi Sakit, Cow -> Sapi, Egg -> Telur,
   Chick -> Anak Ayam, G.Chicken -> Ayam Emas, SEED -> BIJI,
   Milk -> Susu, USA Advisor -> Penasihat USA,
   Croissant -> Kroisan (ejaan Indonesia).
   Yang tetap dipertahankan dan alasannya di
   docs/mod-teks-indonesia.md: Male/Female, Dog/Cat, Fall,
   AM/PM, Size, NO pada caution.
2. Papan nama node kota mode 19 (sprite grafis, bukan teks):
   tile teks tiap papan digambar ulang Bahasa Indonesia
   dengan font sempit proporsional di atas latar hitam yang
   sama, lalu stream sprite CGB bank 28 dan DMG bank 60
   dikompres ulang encoder LZ optimal dan harus muat slot
   aslinya (1009 / 1028 byte). Exit -> Balik karena slot
   papan keluar hanya 16 px ("Keluar" tidak muat).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from lz_tilemap import kompres_optimal, dekompres
from build_mod_teks import enc

DC = 0xDC  # byte pemisah/padding label tukar


def _pola(teks):
    """String dengan '·' = byte DC, sisanya encoding teks game."""
    hasil = bytearray()
    for c in teks:
        hasil.append(DC if c == "·" else enc(c)[0])
    return bytes(hasil)


def terjemahkan_tahap4(p):
    gb = p.ganti_byte
    # --- Label sapi tukar (bank 31/63), slot 10 termasuk DC ---
    for lama, baru in [
        ("Med·Cow···", "Sapi·Muda·"),
        ("Mated·Cow·", "Sapi·Hamil"),
        ("Sick·Cow··", "Sapi·Sakit"),
        ("Cow·······", "Sapi······"),
    ]:
        gb("tukar lanjutan", (31, 63), _pola(lama), _pola(baru), harap=4)
    # --- Label ayam tukar ---
    gb("tukar lanjutan", (31, 63), _pola("··Egg"), _pola("Telur"), harap=2)
    gb("tukar lanjutan", (31, 63), _pola("··Chick··"),
       _pola("Anak·Ayam"), harap=2)
    # Di ROM tertulis "G.Chickeo" (Golden Chicken terpotong).
    gb("tukar lanjutan", (31, 63), _pola("G.Chickeo"),
       _pola("Ayam Emas"), harap=2)
    # --- Header tukar + susu ---
    p.ganti("tukar lanjutan", (31, 63), "SEED", "BIJI")
    p.ganti("tukar lanjutan", (31, 63), "Milk", "Susu")
    # --- Kredit staf + kroisan ---
    p.ganti("kredit staf", (6, 38), "USA Advisor     ", "Penasihat USA   ")
    p.ganti("menu toko", (27, 59), "Croissant       ", "Kroisan         ")
    p.ganti("status", (9, 41), "Croissant____", "Kroisan______")


# ---------------------------------------------------------- papan nama
# Font sempit proporsional 3x7, putih (warna 1) di latar hitam
# (warna 3) sama seperti papan aslinya. Huruf i/l lebar 1,
# j lebar 2, spasi lebar 2, jarak antarhuruf 1 px.
FONT_PAPAN = {
    "A": [".#.", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
    "B": ["##.", "#.#", "#.#", "##.", "#.#", "#.#", "##."],
    "E": ["###", "#..", "#..", "##.", "#..", "#..", "###"],
    "G": [".##", "#..", "#..", "#.#", "#.#", "#.#", ".#."],
    "H": ["#.#", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
    "J": ["..#", "..#", "..#", "..#", "..#", "#.#", ".#."],
    "K": ["#.#", "#.#", "##.", "#..", "##.", "#.#", "#.#"],
    "L": ["#..", "#..", "#..", "#..", "#..", "#..", "###"],
    "M": ["#.#", "###", "###", "#.#", "#.#", "#.#", "#.#"],
    "N": ["#.#", "###", "###", "###", "#.#", "#.#", "#.#"],
    "O": [".#.", "#.#", "#.#", "#.#", "#.#", "#.#", ".#."],
    "P": ["##.", "#.#", "#.#", "##.", "#..", "#..", "#.."],
    "R": ["##.", "#.#", "#.#", "##.", "##.", "#.#", "#.#"],
    "S": [".##", "#..", "#..", ".#.", "..#", "..#", "##."],
    "T": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", ".#."],
    "U": ["#.#", "#.#", "#.#", "#.#", "#.#", "#.#", ".#."],
    "a": ["...", "...", ".##", "..#", ".##", "#.#", ".##"],
    "d": ["..#", "..#", ".##", "#.#", "#.#", "#.#", ".##"],
    "e": ["...", "...", ".#.", "#.#", "###", "#..", ".##"],
    "g": ["...", ".##", "#.#", "#.#", ".##", "..#", "##."],
    "i": ["#", ".", "#", "#", "#", "#", "#"],
    "j": [".#", "..", ".#", ".#", ".#", "#.", "#."],
    "k": ["#..", "#..", "#.#", "##.", "#.#", "#.#", "#.#"],
    "l": ["#", "#", "#", "#", "#", "#", "#"],
    "n": ["...", "...", "##.", "#.#", "#.#", "#.#", "#.#"],
    "o": ["...", "...", ".#.", "#.#", "#.#", "#.#", ".#."],
    "r": ["...", "...", "##.", "#.#", "#..", "#..", "#.."],
    "s": ["...", "...", ".##", "#..", ".#.", "..#", "##."],
    "t": [".#.", ".#.", "###", ".#.", ".#.", ".#.", "..#"],
    "u": ["...", "...", "#.#", "#.#", "#.#", "#.#", ".##"],
    "w": ["...", "...", "#.#", "#.#", "###", "###", "#.#"],
    "y": ["...", "...", "#.#", "#.#", ".##", "..#", "##."],
    " ": ["..", "..", "..", "..", "..", "..", ".."],
}

# (tile teks papan, teks Indonesia) — tile ujung papan
# ($22/$2D, batang abu) dan bingkai tidak diubah.
PAPAN = [
    ([0x50, 0x51], "Balik"),                    # Exit
    (list(range(0x17, 0x1D)), "Toko Bunga"),    # Flower Shop
    (list(range(0x1D, 0x22)), "Kedai Jus"),     # Juice Bar
    ([0x2E] + list(range(0x40, 0x45)), "Tukang Kayu"),  # Carpenter
    (list(range(0x23, 0x27)), "Gereja"),        # Church
    (list(range(0x45, 0x4A)), "Toko Alat"),     # Tool Shop
    (list(range(0x27, 0x2D)), "Restoran"),      # Restaurant
    (list(range(0x4A, 0x50)), "Toko Hewan"),    # Animal Shop
]
# Stream sprite kota mode 19: (bank, alamat, slot byte).
STREAM_PAPAN = [(28, 0x4BF9, 1009), (60, 0x4CD7, 1028)]


def _gambar_papan(teks, lebar_px):
    """Bitmap papan lebar_px x 8, nilai warna 3 latar, 1 teks."""
    lebar_huruf = [len(FONT_PAPAN[c][0]) for c in teks]
    total = sum(lebar_huruf) + len(teks) - 1
    assert total <= lebar_px, f"papan {teks!r} {total}px > {lebar_px}px"
    piksel = [[3] * lebar_px for _ in range(8)]
    x = (lebar_px - total) // 2
    for c, lebar in zip(teks, lebar_huruf):
        for gy, baris in enumerate(FONT_PAPAN[c]):
            for gx, p in enumerate(baris):
                if p == "#":
                    piksel[gy][x + gx] = 1
        x += lebar + 1
    return piksel


def gambar_papan(rom: bytearray) -> dict:
    """Gambar ulang 8 papan nama kota di stream sprite CGB+DMG."""
    hasil = {}
    for bank, alamat, slot in STREAM_PAPAN:
        awal = bank * 0x4000 + (alamat - 0x4000)
        sprite, terpakai = dekompres(bytes(rom[awal:awal + slot + 64]))
        assert terpakai == slot, (bank, terpakai, slot)
        sprite = bytearray(sprite)
        for tiles, teks in PAPAN:
            piksel = _gambar_papan(teks, len(tiles) * 8)
            for i, tile in enumerate(tiles):
                data = bytearray()
                for y in range(8):
                    lo = hi = 0
                    for px in range(8):
                        nilai = piksel[y][i * 8 + px]
                        lo |= (nilai & 1) << (7 - px)
                        hi |= ((nilai >> 1) & 1) << (7 - px)
                    data += bytes([lo, hi])
                sprite[tile * 16:tile * 16 + 16] = data
        stream = kompres_optimal(bytes(sprite))
        assert dekompres(stream)[0] == bytes(sprite), "round-trip papan"
        assert len(stream) <= slot, \
            f"stream papan bank {bank} {len(stream)} > slot {slot}"
        rom[awal:awal + len(stream)] = stream
        hasil[bank] = len(stream)
    return {"papan": len(PAPAN), "stream": hasil}
