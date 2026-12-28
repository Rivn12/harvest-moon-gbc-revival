#!/usr/bin/env python3
"""Bangun mod teks Bahasa Indonesia + Rupiah Harvest Moon GBC (USA).

Mod ini hanya mengganti teks/tile dalam slot yang sudah ada di ROM
pemiliknya: tidak ada kode baru, tidak ada teks yang diperpanjang.
Dua sisi bank DMG/CGB (bank i dan i+32) selalu diubah bersama.
Hasil: ROM mod lokal di build/ (pemakaian pribadi, tidak dibagikan)
dan patch IPS terpisah di ~/workspace/your_files/Mod-HMGBC-TeksIndonesia.ips.

Pakai:
    python3 tools/build_mod_teks.py [--rom PATH] [--out PATH] [--ips PATH]

Verifikasi bawaan: MD5 ROM asli harus cocok, setiap pola teks asli
harus ditemukan persis sebanyak yang diharapkan di bank yang disebut,
panjang teks baru harus sama dengan slot aslinya, diff hanya boleh di
bank wilayah teks/font/checksum, dan IPS yang diterapkan ke ROM asli
harus menghasilkan ROM mod persis.
"""
import argparse
import hashlib
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROM_DEFAULT = (Path.home() / "workspace/user/files"
               / "Harvest_Moon_GBC__USA___SGB_Enhanced___GB_Compatible.gbc")
MD5_ASLI = "498c0a50a5e5cde16127617a97ad6162"
UKURAN_ASLI = 1_048_576
UKURAN_BANK = 0x4000

# Bank yang boleh berubah: tabel item bank 0, pasangan bank teks,
# font bank 17/49, dan global checksum di bank 0.
BANK_IZIN = {0, 2, 34, 6, 38, 7, 39, 9, 41, 10, 42, 12, 44, 16, 48,
             17, 49, 27, 59, 28, 60, 29, 61, 31, 63}

# Encoding teks game (lihat docs/dialog-encoding.md):
#   0x00-0x19 A-Z, 0x1A-0x33 a-z, 0x34-0x3D 0-9, 0xEF spasi dialog,
#   0xAF spasi/padding tabel, 0xE9 ganti baris, 0xFF akhir pesan,
#   0xFE awal blok dialog, 0x40 '!', 0x8E '!' varian dialog toko,
#   0x41 '?', 0x4C '.', 0x4B "'", 0x53 "'s", 0x44 '-',
#   0x43 placeholder jumlah, 0x50 '(', 0x51 ')',
#   0x52 aslinya glyph kali; di mod ini digambar ulang jadi ligatur Rp.
SIMBOL = {
    " ": 0xEF, "_": 0xAF, "/": 0xE9, "¶": 0xFF, "§": 0xFE,
    "!": 0x40, "¡": 0x8E, "?": 0x41, ".": 0x4C, "'": 0x4B,
    "’": 0x53, "-": 0x44, "×": 0x43, "(": 0x50, ")": 0x51,
    "¤": 0x52,  # ligatur Rp satu sel
    "[": 0x3E, "]": 0x3F,
}


def enc(teks: str) -> bytes:
    hasil = bytearray()
    for c in teks:
        if "A" <= c <= "Z":
            hasil.append(ord(c) - 65)
        elif "a" <= c <= "z":
            hasil.append(ord(c) - 97 + 0x1A)
        elif "0" <= c <= "9":
            hasil.append(ord(c) - 48 + 0x34)
        elif c in SIMBOL:
            hasil.append(SIMBOL[c])
        else:
            raise ValueError(f"karakter tidak ada di font game: {c!r} dalam {teks!r}")
    return bytes(hasil)


def md5(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def buat_ips(asli: bytes, mod: bytes) -> bytes:
    """Patch IPS standar dari diff asli->mod (tanpa RLE)."""
    out = bytearray(b"PATCH")
    i, n = 0, len(asli)
    while i < n:
        if asli[i] == mod[i]:
            i += 1
            continue
        awal = i
        while i < n and asli[i] != mod[i]:
            i += 1
        # Gabung celah sama <= 8 byte supaya record tidak pecah-pecah.
        while True:
            j = i
            while j < n and asli[j] == mod[j] and j - i <= 8:
                j += 1
            if j < n and asli[j] != mod[j] and j - i <= 8:
                i = j
                while i < n and asli[i] != mod[i]:
                    i += 1
            else:
                break
        data = mod[awal:i]
        for k in range(0, len(data), 0xFFFF):
            potong = data[k:k + 0xFFFF]
            out += (awal + k).to_bytes(3, "big")
            out += len(potong).to_bytes(2, "big")
            out += potong
    out += b"EOF"
    return bytes(out)


def terapkan_ips(asli: bytes, ips: bytes) -> bytes:
    assert ips[:5] == b"PATCH" and ips[-3:] == b"EOF"
    out = bytearray(asli)
    i = 5
    while i < len(ips) - 3:
        offset = int.from_bytes(ips[i:i + 3], "big")
        ukuran = int.from_bytes(ips[i + 3:i + 5], "big")
        i += 5
        if ukuran == 0:  # record RLE
            ukuran = int.from_bytes(ips[i:i + 2], "big")
            out[offset:offset + ukuran] = bytes([ips[i + 2]]) * ukuran
            i += 3
        else:
            out[offset:offset + ukuran] = ips[i:i + ukuran]
            i += ukuran
    return bytes(out)


class Pengganti:
    """Pengganti pola teks dalam slot tetap, dengan hitungan ketat."""

    def __init__(self, rom: bytearray):
        self.rom = rom
        self.unit = 0                 # entri teks unik yang diterjemahkan
        self.kemunculan = 0           # kemunculan fisik di ROM (dua sisi)
        self.per_kategori = Counter()
        self.kemunculan_kategori = Counter()

    def ganti(self, kategori, banks, lama, baru, harap=None):
        """Ganti semua kemunculan `lama` di bank-bank itu menjadi `baru`.

        Panjang harus sama persis (slot tetap). `harap` adalah jumlah
        kemunculan fisik total yang diharapkan; kalau tidak disebut,
        pola harus muncul minimal sekali di tiap bank yang disebut.
        """
        if len(lama) != len(baru):
            raise AssertionError(
                f"panjang beda ({len(lama)} != {len(baru)}): {lama!r} -> {baru!r}")
        pola_lama, pola_baru = enc(lama), enc(baru)
        total = 0
        for bank in banks:
            awal = bank * UKURAN_BANK
            akhir = awal + UKURAN_BANK
            jumlah_bank = 0
            pos = awal
            while True:
                i = bytes(self.rom[pos:akhir]).find(pola_lama)
                if i < 0:
                    break
                i += pos
                self.rom[i:i + len(pola_baru)] = pola_baru
                jumlah_bank += 1
                pos = i + len(pola_baru)
            if harap is None and jumlah_bank == 0:
                raise AssertionError(
                    f"pola tidak ditemukan di bank {bank}: {lama!r}")
            total += jumlah_bank
        if harap is not None and total != harap:
            raise AssertionError(
                f"kemunculan {lama!r}: dapat {total}, diharapkan {harap}")
        self.unit += 1
        self.kemunculan += total
        self.per_kategori[kategori] += 1
        self.kemunculan_kategori[kategori] += total
        return total

    def ganti_byte(self, kategori, banks, lama: bytes, baru: bytes, harap=None):
        """Seperti ganti(), tapi untuk pola stream dengan byte kontrol."""
        if len(lama) != len(baru):
            raise AssertionError(f"panjang byte beda: {lama.hex()} -> {baru.hex()}")
        total = 0
        for bank in banks:
            awal = bank * UKURAN_BANK
            akhir = awal + UKURAN_BANK
            jumlah_bank = 0
            pos = awal
            while True:
                i = bytes(self.rom[pos:akhir]).find(lama)
                if i < 0:
                    break
                i += pos
                self.rom[i:i + len(baru)] = baru
                jumlah_bank += 1
                pos = i + len(baru)
            if harap is None and jumlah_bank == 0:
                raise AssertionError(
                    f"pola byte tidak ditemukan di bank {bank}: {lama.hex()}")
            total += jumlah_bank
        if harap is not None and total != harap:
            raise AssertionError(
                f"kemunculan {lama.hex()}: dapat {total}, diharapkan {harap}")
        self.unit += 1
        self.kemunculan += total
        self.per_kategori[kategori] += 1
        self.kemunculan_kategori[kategori] += total
        return total

    def ganti32(self, kategori, banks, lama, baru, harap=None):
        """Ganti satu halaman/blok 32 karakter (2 baris x 16).

        `lama` string persis 32 karakter; byte substitusi ditulis
        token <xx> (dihitung 1 karakter). `baru` format
        "baris1|baris2", tiap baris maks 16 karakter dan di-pad
        spasi; bila baris lama berakhir '/' (E9) baris baru juga
        diakhiri '/'. Token substitusi harus sama urutannya.
        """
        import re as _re
        def parse(teks):
            hasil = bytearray(); i = 0
            while i < len(teks):
                if teks[i] == "<":
                    hasil.append(int(teks[i + 1:i + 3], 16)); i += 4
                else:
                    hasil += enc(teks[i]); i += 1
            return bytes(hasil)
        def panjang(teks):
            return len(_re.sub(r"<[0-9a-f]{2}>", "X", teks))
        assert panjang(lama) == 32, f"lama bukan 32: {lama!r} ({panjang(lama)})"
        baris_lama = [lama[:16] if "<" not in lama else None]
        # Pisah lama per 16 karakter terhitung token.
        potong, sisa = [], lama
        while sisa:
            n, i = 0, 0
            while i < len(sisa) and n < 16:
                i += 4 if sisa[i] == "<" else 1; n += 1
            potong.append(sisa[:i]); sisa = sisa[i:]
        baris_baru = baru.split("|")
        assert len(baris_baru) == 2, f"baru harus 2 baris: {baru!r}"
        hasil_baru = ""
        for bl, bb in zip(potong, baris_baru):
            assert panjang(bb) <= 16, f"baris baru >16: {bb!r}"
            if bl.endswith("/") and not bb.endswith("/") and panjang(bb) < 16:
                bb = bb + " " * (15 - panjang(bb)) + "/"
            else:
                bb = bb + " " * (16 - panjang(bb))
            hasil_baru += bb
        token_lama = _re.findall(r"<[0-9a-f]{2}>", lama)
        token_baru = _re.findall(r"<[0-9a-f]{2}>", hasil_baru)
        assert token_lama == token_baru, f"token beda: {lama!r} -> {baru!r}"
        return self.ganti_byte(kategori, banks, parse(lama),
                               parse(hasil_baru), harap=harap)


# ---------------------------------------------------------------- font tile
# Tile kata musim/hari adalah gambar pre-render di bank font 17/49,
# bukan string. Kita gambar ulang dengan font sempit 5x7 yang sama
# gayanya dengan tile aslinya. Tile bersama antarhari (54 Sun/Sat,
# 57 Sun/Mon, 5B Tue/Thu) hanya berisi '(' atau ')' supaya tidak konflik:
# huruf pertama hari selalu mulai di tile kedua.
FONT_SEMPIT = {
    "(": ["..#", ".#.", "#..", "#..", "#..", ".#.", "..#"],
    ")": ["#..", ".#.", "..#", "..#", "..#", ".#.", "#.."],
    "S": [".###.", "#...#", "#....", ".###.", "....#", "#...#", ".###."],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "i": ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."],
    "a": [".....", ".....", ".###.", "....#", ".####", "#...#", ".###."],
    "b": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "l": [".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
    "J": ["....#", "....#", "....#", "....#", "....#", "#...#", ".###."],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."],
    "g": [".....", ".###.", "#...#", "#...#", ".####", "....#", ".###."],
    "r": [".....", ".....", "#....", "#.##.", "##...", "#....", "#...."],
    "j": ["....#", ".....", "...##", "....#", "....#", "#...#", ".###."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
}


def gambar_kata(kata: str, lebar_tile: int, x_awal: int) -> list:
    """Gambar kata ke bitmap selebar lebar_tile tile, kembalikan tile 2bpp.

    Font game memakai plane rendah saja (plane tinggi nol), baris
    pertama kosong. Jarak antarhuruf 6 px (glyph 5 px + 1 px spasi),
    kurung 3 px.
    """
    lebar = lebar_tile * 8
    piksel = [[0] * lebar for _ in range(8)]
    x = x_awal
    for c in kata:
        glyph = FONT_SEMPIT[c]
        for gy, baris in enumerate(glyph):
            for gx, p in enumerate(baris):
                if p == "#" and 0 <= x + gx < lebar:
                    piksel[gy + 1][x + gx] = 1
        x += 4 if c in "()" else 6
    tiles = []
    for t in range(lebar_tile):
        tile = bytearray()
        for y in range(8):
            byte = 0
            for px in range(8):
                if piksel[y][t * 8 + px]:
                    byte |= 1 << (7 - px)
            tile += bytes([byte, 0])
        tiles.append(bytes(tile))
    return tiles


def tulis_tile(rom: bytearray, bank: int, kode: int, tile: bytes):
    """Tile font kode `kode` ada di bank font, mulai offset +1."""
    awal = bank * UKURAN_BANK + 1 + kode * 16
    rom[awal:awal + 16] = tile


def gambar_font(rom: bytearray) -> dict:
    """Gambar ulang tile hari, musim, dan ligatur Rp di bank 17 dan 49."""
    # Hari: 4 tile per hari, '(' di tile pertama, huruf mulai tile kedua.
    hari = [
        ("Min", [0x54, 0x55, 0x56, 0x57]),   # Sun
        ("Sen", [0x58, 0x59, 0x5A, 0x57]),   # Mon (tile 57 bersama Sun)
        ("Sel", [0x5B, 0x5C, 0x5D, 0x5E]),   # Tue
        ("Rab", [0x5F, 0x60, 0x61, 0x62]),   # Wed
        ("Kam", [0x5B, 0x63, 0x64, 0x65]),   # Thu (tile 5B bersama Tue)
        ("Jum", [0x66, 0x67, 0x68, 0x69]),   # Fri
        ("Sab", [0x54, 0x6A, 0x6B, 0x6C]),   # Sat (tile 54 bersama Sun)
    ]
    isi_tile = {}
    for nama, kodes in hari:
        tiles = gambar_kata(f"({nama})", 4, 4)
        for kode, tile in zip(kodes, tiles):
            if kode in isi_tile and isi_tile[kode] != tile:
                raise AssertionError(f"tile hari bersama {kode:02X} konflik")
            isi_tile[kode] = tile
    # Musim: 6 tile (Fall hanya 4 tile kata di tengah, sisanya kosong).
    musim = [
        ("Semi", [0x6D, 0x6E, 0x6F, 0x70, 0x71, 0x72]),
        ("Panas", [0x73, 0x74, 0x75, 0x76, 0x77, 0x78]),
        ("Gugur", [0x79, 0x7A, 0x7B, 0x7C]),
        ("Salju", [0x7D, 0x7E, 0x7F, 0x80, 0x81, 0x82]),
    ]
    for nama, kodes in musim:
        lebar = len(kodes) * 8
        lebar_kata = len(nama) * 6 - 1
        tiles = gambar_kata(nama, len(kodes), (lebar - lebar_kata) // 2)
        for kode, tile in zip(kodes, tiles):
            isi_tile[kode] = tile
    # Ligatur Rp di kode 0x52 (aslinya glyph kali, tidak dipakai teks).
    rp = [
        "........",
        "####.##.",
        "#...#..#",
        "#...#.##",
        "####.#..",
        "#.#..#..",
        "#..#.#..",
        "#...#...",
    ]
    tile = bytearray()
    for baris in rp:
        byte = 0
        for px, p in enumerate(baris):
            if p == "#":
                byte |= 1 << (7 - px)
        tile += bytes([byte, 0])
    isi_tile[0x52] = bytes(tile)

    for bank in (17, 49):
        for kode, tile in isi_tile.items():
            tulis_tile(rom, bank, kode, tile)
    return {"unit_grafis": 7 + 4 + 1, "tile_per_bank": len(isi_tile),
            "tile_fisik": len(isi_tile) * 2}


# ------------------------------------------------------------------- teks
def terjemahkan(p: Pengganti):
    g = p.ganti
    gb = p.ganti_byte
    # Tahap 3 dulu: halaman/blok utuh, supaya entri lama yang
    # berupa potongan (menu, pilihan YA/TDK, Beli/Tidak) tetap
    # bekerja di atas hasil tahap 3.
    from teks_tahap3 import terjemahkan_tahap3
    terjemahkan_tahap3(p)
    from teks_tahap4 import terjemahkan_tahap4
    terjemahkan_tahap4(p)
    from teks_tahap5 import terjemahkan_tahap5
    terjemahkan_tahap5(p)

    # --- Layar nama / gender / hewan / caution (bank 29/61, stream RLE).
    # Hanya byte huruf yang diganti; byte kontrol dipertahankan persis.
    g("layar awal", (29, 61), "Name?", "Nama?")
    # Pertanyaan gender: slot huruf "You are a  Male?" (16) dengan byte
    # kontrol FF dan 2F di tengah. Opsi Male/Female menyalin kata dari
    # pertanyaan (Female = "Fem" + 3 huruf terakhir Male), jadi label
    # Male/Female dipertahankan dan kalimatnya yang diindonesiakan.
    lama = bytes([0x18, 0x28, 0x2E, 0xEF, 0x1A, 0xFF, 0x2B, 0x1E,
                  0xEF, 0x1A, 0xEF, 0xEF, 0x0C, 0x1A, 0x2F, 0x25, 0x1E, 0x41])
    slot = enc("Kamu itu   Male?")
    baru = bytearray()
    si = 0
    for b in lama:
        if b in (0xFF, 0x2F):
            baru.append(b)
        else:
            baru.append(slot[si])
            si += 1
    gb("layar awal", (29, 61), lama, bytes(baru))
    # Pertanyaan hewan: "Which do" / "you like?" dengan byte kontrol.
    lama = bytes([0x16, 0x21, 0x22, 0xBF, 0x1C, 0x21, 0xEF, 0x1D, 0x28])
    slot = enc("Pilihlah")
    baru = bytearray()
    si = 0
    for b in lama:
        if b == 0xBF:
            baru.append(b)
        else:
            baru.append(slot[si])
            si += 1
    gb("layar awal", (29, 61), lama, bytes(baru))
    lama = bytes([0x32, 0x28, 0x2E, 0xEF, 0x25, 0x22, 0xC7, 0x24, 0x1E, 0x41])
    slot = enc("hewanmu? ")
    baru = bytearray()
    si = 0
    for b in lama:
        if b == 0xC7:
            baru.append(b)
        else:
            baru.append(slot[si])
            si += 1
    gb("layar awal", (29, 61), lama, bytes(baru))
    # Dog/Cat hanya punya slot 3-4 huruf di stream RLE; "Anjing"/"Kucing"
    # (6 huruf) tidak muat tanpa merusak layout, jadi dipertahankan.
    # Caution (hapus save): kata per kata dalam slot stream-nya.
    lama = bytes([0x02, 0xFF, 0x00, 0x14, 0x13, 0x08, 0x0E, 0x0D, 0x40])
    slot = enc("AWAS!!!!")
    baru = bytearray()
    si = 0
    for b in lama:
        if b == 0xFF:
            baru.append(b)
        else:
            baru.append(slot[si])
            si += 1
    gb("layar awal", (29, 61), lama, bytes(baru))
    lama = bytes([0x13, 0x21, 0x22, 0x3F, 0x2C, 0xEF, 0x30, 0x22, 0x25, 0x25])
    slot = enc("Data akan ")
    baru = bytearray()
    si = 0
    for b in lama:
        if b == 0x3F:
            baru.append(b)
        else:
            baru.append(slot[si])
            si += 1
    gb("layar awal", (29, 61), lama, bytes(baru))
    lama = bytes([0x1E, 0x2B, 0x1A, 0x2C, 0x1E, 0xEF, 0x1A, 0xF3, 0x25, 0x25])
    slot = enc("terhapus  ")
    baru = bytearray()
    si = 0
    for b in lama:
        if b == 0xF3:
            baru.append(b)
        else:
            baru.append(slot[si])
            si += 1
    gb("layar awal", (29, 61), lama, bytes(baru))
    lama = bytes([0x12, 0x1A, 0xFF, 0x2F, 0x1E, 0x1D, 0xEF, 0x1D, 0x1A, 0x2D, 0x1A, 0xF3])
    slot = enc("simpanan  ")
    baru = bytearray()
    si = 0
    for b in lama:
        if b in (0xFF, 0x2F, 0xF3):
            baru.append(b)
        else:
            baru.append(slot[si])
            si += 1
    gb("layar awal", (29, 61), lama, bytes(baru))
    lama = bytes([0x08, 0x2C, 0xEF, 0x22, 0x3F, 0x2D, 0xEF, 0x0E, 0x0A, 0x41, 0x41])
    slot = enc("Lanjut??  ")
    baru = bytearray()
    si = 0
    for b in lama:
        if b == 0x3F:
            baru.append(b)
        else:
            baru.append(slot[si])
            si += 1
    gb("layar awal", (29, 61), lama, bytes(baru))
    g("layar awal", (29, 61), "YES", "YA ")

    # --- Tabel item bank 0 (31 record x 14 byte, padding AF).
    item = [
        ("Sickle________", "Sabit_________"),
        ("Hoe___________", "Cangkul_______"),
        ("Hammer________", "Palu__________"),
        ("Ax____________", "Kapak_________"),
        ("Super_Sickle__", "Sabit_Super___"),
        ("Super_Hoe_____", "Cangkul_Super_"),
        ("Super_Hammer__", "Palu_Super____"),
        ("Super_Ax______", "Kapak_Super___"),
        ("Cow_Medicine__", "Obat_Sapi_____"),
        ("Milker________", "Alat_Perah____"),
        ("Brush_________", "Sikat_________"),
        ("Water_Can.____", "Penyiram______"),
        ("Sprinkler_____", "Penyemprot____"),   # dua record identik
        ("P.Medicine____", "Obat_Cegah____"),
        ("M.Potion______", "Ramuan_Kawin__"),
        ("Cow_Bell______", "Lonceng_Sapi__"),
        ("Grass_Seeds___", "Benih_Rumput__"),
        ("Turnip_Seeds__", "Benih_Lobak___"),
        ("Potato_Seeds__", "Benih_Kentang_"),
        ("Tomato_Seeds__", "Benih_Tomat___"),
        ("Corn_Seeds____", "Benih_Jagung__"),
        ("Eggplant_Seeds", "Benih_Terong__"),
        ("Peanut_Seeds__", "Benih_Kacang__"),
        ("Carrot_Seeds__", "Benih_Wortel__"),
        ("Broccoli_Seeds", "Benih_Brokoli_"),
        ("Pick_Ax_______", "Beliung_______"),
        ("Umbrella______", "Payung________"),
        ("Fishing_Rod___", "Joran_Pancing_"),
        ("Cow_Feed______", "Pakan_Sapi____"),
        ("Chicken_Feed__", "Pakan_Ayam____"),
    ]
    for lama, baru in item:
        g("item", (0,), lama, baru, harap=2 if lama.startswith("Sprinkler") else 1)

    # --- Panduan alat Kakek (bank 6/38).
    g("panduan", (6, 38), "Granpa’ Tool Guide", "Panduan Alat Kakek", harap=4)
    kategori = [
        ("   Seeds             ", "   Benih             "),
        (" Development Tools ", " Alat Pengembangan "),
        (" Crop Tools        ", " Alat Tanaman      "),
        (" Animal Goods      ", " Barang Hewan      "),
        (" Food and Drink    ", " Makanan Minuman   "),
        (" Other Tools       ", " Alat Lainnya      "),
    ]
    for lama, baru in kategori:
        g("panduan", (6, 38), lama, baru)
    tanaman = [("Turnip", "Lobak"), ("Potato", "Kentang"), ("Tomato", "Tomat"),
               ("Corn", "Jagung"), ("Eggplant", "Terong"), ("Peanut", "Kacang"),
               ("Carrot", "Wortel"), ("Broccoli", "Brokoli"), ("Grass", "Rumput")]
    for lama_nama, baru_nama in tanaman:
        if lama_nama == "Grass":
            # Entri terakhir langsung disambung judul berikutnya, tanpa
            # spasi pemisah, jadi akhirannya satu karakter lebih pendek.
            lama = lama_nama + " " * (21 - len(lama_nama)) + "Seeds××   bags"
            baru = baru_nama + " " * (21 - len(baru_nama)) + "Benih××kantong"
        else:
            lama = lama_nama + " " * (21 - len(lama_nama)) + "Seeds××   bags "
            baru = baru_nama + " " * (21 - len(baru_nama)) + "Benih×× kantong"
        g("panduan", (6, 38), lama, baru)

    # --- Status hewan (bank 9/41).
    g("status", (9, 41), "Calf      ", "Anak Sapi ")
    g("status", (9, 41), "Med Cow   ", "Sapi Muda ")
    g("status", (9, 41), "Mated Cow ", "Sapi Hamil")
    g("status", (9, 41), "Sick Cow  ", "Sapi Sakit")
    g("status", (9, 41), "Cow       ", "Sapi      ")
    g("status", (9, 41), "Healthy ", "Sehat   ", harap=4)
    g("status", (9, 41), "Unhappy ", "Sedih   ", harap=4)
    g("status", (9, 41),
      "ChickenEgg         Chick       Chicken     Gold Chicken",
      "Ayam   Telur       Anak Ayam   Ayam        Ayam Emas   ")
    for lama, baru in [("1st ", "ke-1"), ("2nd ", "ke-2"),
                       ("3rd ", "ke-3"), ("4th ", "ke-4")]:
        g("status", (9, 41), lama, baru)

    # --- Possessions + makanan (bank 9/41, tilemap padding AF).
    g("status", (9, 41), "Possessions", "Kepemilikan")
    g("status", (9, 41), "Latest_Funds_____G", "Dana_Terbaru_____¤")
    g("status", (9, 41), "Pet__", "Hewan")
    g("status", (9, 41), "Horse", "Kuda_")
    g("status", (9, 41), "Rice_Ball_", "Nasi_Kepal")
    g("status", (9, 41), "Meat_Dumpling_", "Pangsit_Daging")
    g("status", (9, 41), "__Milk_Size×", "Ukuran_Susu×")
    g("status", (9, 41), "Current_Fodder", "Pakan_Saat_Ini")
    g("status", (9, 41), "Until_Delivery", "Sampai_Dikirim")
    g("status", (9, 41), "Day(s)", "Hari__")
    g("status", (9, 41), "Wild_Grape_Juice", "Jus_Anggur_Liar_")
    g("status", (9, 41), "Green_Tea", "Teh_Hijau")
    g("status", (9, 41), "Milk", "Susu")
    g("status", (9, 41), "Cow_________Food", "Pakan_Sapi______")
    g("status", (9, 41), "Chicken_____Drink", "Minum_Ayam_______")
    g("status", (9, 41), "Pieces", "Buah__")
    g("status", (9, 41), "Cups_", "Gelas")

    # --- Pengiriman (bank 2/34).
    g("status", (2, 34), "Total_Shipment", "Total_Kiriman_")
    g("status", (2, 34), "Pieces", "Buah__")
    g("status", (2, 34), "Watering", "Penyiram")
    g("status", (2, 34), "Days", "Hari", harap=4)
    g("status", (2, 34), "Feed_", "Pakan", harap=2)

    # --- Status dialog (bank 12/44).
    g("status", (12, 44), "Total Shipment", "Total Kiriman ")
    g("status", (12, 44), "Pieces", "Buah  ")
    g("status", (12, 44), "The Size of the house", "Ukuran rumahnya      ")
    g("status", (12, 44), "Wood House", "Rumah Kayu", harap=6)
    g("status", (12, 44), "Ultra-Deluxe", "Sangat Mewah", harap=1)
    g("status", (12, 44), "Ultra Deluxe", "Sangat Mewah", harap=1)
    g("status", (12, 44), "Deluxe", "Mewah ", harap=2)
    g("status", (12, 44), "Maximum Cow", "Sapi Maks. ")
    g("status", (12, 44), "Affection Rate", "Tingkat Sayang")
    # Latest Funds + G->Rp kini di halaman utuh tahap 3.
    # Bar status SELECT (bank 7/39): placeholder digit uang B2-B6
    # diikuti G (0x06) lalu akhir pesan; G diganti ligatur Rp (0x52).
    gb("status", (7, 39), bytes([0xB2, 0xB3, 0xB4, 0xB5, 0xB6, 0x06, 0xFF]),
       bytes([0xB2, 0xB3, 0xB4, 0xB5, 0xB6, 0x52, 0xFF]), harap=2)
    # Happiness Index kini di halaman utuh tahap 3.
    g("status", (12, 44), "Number of Power Berries Eaten",
      "Jumlah Berry Sakti Dimakan   ")

    # --- Daftar acara/musik (bank 9/41, prefix panjang dipertahankan).
    acara = [
        ("Stop Playing", "Berhenti    "),
        ("Opening", "Pembuka"),
        ("Enter A Name", "Masukin Nama"),
        ("Spring", "Semi  "),
        ("Summer", "Panas "),
        # "Fall" hanya 4 slot, "Gugur" tidak muat: dipertahankan.
        ("Winter", "Salju "),
        ("Happy Event", "Acara Senang"[:11].ljust(11)),
        ("Sad Event", "Sedih    "),
        ("Staff Credits", "Kredit Staf  "),
        ("Exchange", "Bertukar"),
        ("HarvestSprites", "Peri Panen    "),
        ("GrandpaAppears", "Kakek Muncul  "),
        ("Town", "Kota"),
    ]
    for lama, baru in acara:
        g("daftar acara", (9, 41), lama, baru.ljust(len(lama))[:len(lama)])

    # --- Menu toko (bank 27/59, entry 16 karakter).
    menu_toko = [
        ("Material        ", "Bahan           "),
        ("Home Expansion  ", "Perluasan Rumah "),
        ("Sprinkler       ", "Penyemprot      "),
        ("Brush           ", "Sikat           "),
        ("Saddlebag       ", "Tas Pelana      "),
        ("Milker          ", "Alat Perah      "),
        ("Cheese Maker    ", "Pembuat Keju    "),
        ("Butter Maker    ", "Pembuat Mentega "),
        ("Buy a cow       ", "Beli sapi       "),
        ("Buy a chicken   ", "Beli ayam       "),
        ("Cow Feed        ", "Pakan Sapi      "),
        ("Chicken Feed    ", "Pakan Ayam      "),
        ("Cow Medicine    ", "Obat Sapi       "),
        ("M.Potion        ", "Ramuan Kawin    "),
        ("P.Medicine      ", "Obat Cegah      "),
        ("Sell a cow      ", "Jual sapi       "),
        ("Sell a chicken  ", "Jual ayam       "),
        ("Cake            ", "Kue             "),
        ("Lunch Box       ", "Kotak Makan     "),
        ("Rice Ball       ", "Nasi Kepal      "),
        ("Meat Dumpling   ", "Pangsit Daging  "),
        ("Orange Juice    ", "Jus Jeruk       "),
        ("Apple Juice     ", "Jus Apel        "),
        ("Wild Grape Juice", "Jus Anggur Liar "),
        ("Green Tea       ", "Teh Hijau       "),
        ("Milk            ", "Susu            "),
    ]
    for lama, baru in menu_toko:
        g("menu toko", (27, 59), lama, baru)

    # --- Daftar harga benih (bank 27/59, entry 32 karakter) + Rupiah.
    harga_benih = [
        ("Turnip Seeds    1 bag is 120G.  ", "Benih Lobak     1 kantong Rp120 "),
        ("Potato Seeds    1 bag is 150G.  ", "Benih Kentang   1 kantong Rp150 "),
        ("Tomato Seeds    1 bag is 200G.  ", "Benih Tomat     1 kantong Rp200 "),
        ("Corn Seeds      1 bag is 300G.  ", "Benih Jagung    1 kantong Rp300 "),
        ("Eggplant Seeds  1 bag is 150G.  ", "Benih Terong    1 kantong Rp150 "),
        ("Peanut Seeds    1 bag is 200G.  ", "Benih Kacang    1 kantong Rp200 "),
        ("Carrot Seeds    1 bag is 300G.  ", "Benih Wortel    1 kantong Rp300 "),
        ("Broccoli Seeds  1 bag is 500G.  ", "Benih Brokoli   1 kantong Rp500 "),
        ("Grass Seeds     1 bag is 500G.  ", "Benih Rumput    1 kantong Rp500 "),
    ]
    for lama, baru in harga_benih:
        g("harga toko", (27, 59), lama, baru)

    # --- Daftar benih tukar (bank 31/63, entry 14 karakter).
    daftar_benih = [
        ("Turnip Seeds  ", "Benih Lobak   "),
        ("Potato Seeds  ", "Benih Kentang "),
        ("Tomato Seeds  ", "Benih Tomat   "),
        ("Corn Seeds    ", "Benih Jagung  "),
        ("Eggplant Seeds", "Benih Terong  "),
        ("Peanut Seeds  ", "Benih Kacang  "),
        ("Carrot Seeds  ", "Benih Wortel  "),
        ("Broccoli Seeds", "Benih Brokoli "),
        ("Grass Seeds   ", "Benih Rumput  "),
    ]
    for lama, baru in daftar_benih:
        g("daftar benih", (31, 63), lama, baru)

    # --- Prompt utama (bank 7/39).
    g("prompt", (7, 39), " Pet       Timer Horse     Memo ",
      " Hewan     Waktu Kuda      Memo ")
    g("prompt", (7, 39), "Show the items  that relate to /",
      "Tampilkan item  yang terkait   /")
    g("prompt", (7, 39), "the A button?   ", "tombol A?       ")
    g("prompt", (7, 39), "Go to sleep?    ", "Tidur sekarang? ")
    g("prompt", (7, 39), "Exchange?       ", "Bertukar?       ")
    g("prompt", (7, 39), "Confirm the     origin of fire!/",
      "Periksa asal    apinya!/       /")
    g("prompt", (7, 39), "Everything is   alright!!       ",
      "Aman kok.       semuanya baik!! ")
    g("prompt", (7, 39), "Everything is   alright!        ",
      "Aman kok.       semuanya baik!  ")
    g("prompt", (7, 39), "What! There is  money in the   /",
      "Wah! Ada uang   di laci!       /")
    g("prompt", (7, 39), "drawer. Was thisgrandpa’ rainy /",
      "Simpanan Kakek  nih kayaknya.  /", harap=1)
    g("prompt", (7, 39), "drawer. Was thisGrandpa’ rainy /",
      "Simpanan Kakek  nih kayaknya.  /", harap=1)
    g("prompt", (7, 39), "day money? It’  mine now!!     /",
      "Sekarang buat   aku ya!!       /")
    g("prompt", (7, 39), "Received 1000G!!                ",
      "Dapat Rp1000!!                  ")
    g("prompt", (7, 39), "Let me see...             ",
      "Coba kulihat...           ")
    g("prompt", (7, 39), "Shipping Box", "Kotak Kirim ")
    g("prompt", (7, 39), " Pick up is at  /", " Diambil jam    /")
    # 5PM/From Trader kini halaman utuh tahap 3.

    # --- Cuaca TV (bank 7/39).
    cuaca = [
        ("It has been warmeveryday.      /", "Hari ini hangat banget ya.     /"),
        ("Tomorrow will bea fine day.     ", "Besok cerah.    enak buat kerja "),
        ("It will be a    rainy day      /", "Besok bakal     hujan          /"),
        ("tomorrow¡       causing the    /", "dan membuat     bunga-bunga    /"),
        ("flowers to fall.                ", "berguguran.                     "),
        ("It has been hot everyday.      /", "Hari ini panas  banget ya.     /"),
        ("Tomorrow will bea sunny day.    ", "Besok cerah.    enak buat kerja "),
        ("It will rain    heavily all day/", "Besok hujan     deras seharian /"),
        ("The mountains   are beautifully/", "Pegunungannya   berwarna indah /"),
        ("colored.        The sky will be/", "Langit besok    akan cerah.    /"),
        ("It’ getting col-der day by day./", "Makin hari      makin dingin.  /"),
        ("It will rain allday tomorrow.   ", "Besok hujan     seharian.       "),
        ("It will be sunnytomorrow.       ", "Besok cerah.    enak buat kerja "),
        ("It’ cold every- day. It will   /", "Dingin banget   tiap hari.     /"),
        ("snow tomorrow.                  ", "Besok bakal     turun salju.    "),
        ("Hurricane Bob   has just       /", "Badai Bob baru  mencapai       /"),
        ("reached the     coast. It will /", "pantai. Besok   akan badai     /"),
        ("be stormy all   day tomorrow.   ", "seharian.                       "),
        ("Whoa! What      strong winds.  /", "Wah! Anginnya   kencang sekali./"),
        ("Better stay     inside today.   ", "Mending di      dalam hari ini. "),
        ("I better go homeand have       /", "Mending pulang  dan makan      /"),
        ("something to    eat.            ", "sesuatu.                        "),
        ("Oh My! It’      already 6AM.   /", "Wah  udah jam   6 pagi!        /"),
        ("I better get    going home!     ", "Mending segera  pulang!         "),
    ]
    for lama, baru in cuaca:
        g("cuaca", (7, 39), lama, baru)
    # Sisi CGB menulis "clear tomorrow" tanpa titik; halamannya dikosongkan
    # karena kalimatnya sudah selesai di halaman sebelumnya.
    g("cuaca", (7, 39), "clear tomorrow.                 ", " " * 32, harap=1)
    g("cuaca", (7, 39), "clear tomorrow                  ", " " * 32, harap=1)
    # Ejaan "Oops" di sisi DMG, "Opps" di sisi CGB.
    g("cuaca", (7, 39), "Oops! It’       already 6AM.   /",
      "Ups  udah jam   6 pagi!        /", harap=1)
    g("cuaca", (7, 39), "Opps! It’       already 6AM.   /",
      "Ups  udah jam   6 pagi!        /", harap=1)

    # --- Dialog pembuka peri (bank 10/42).
    pembuka = [
        ("...Wake up¡ ", "...Bangun ya"),
        (". I have a /", ". Ada yang /"),
        ("favor to ask of you. My ranch  /", "minta tolong.   Peternakanku   /"),
        ("I want you to   take my place  /", "Jadi kamu yang  gantiin aku ya /"),
        ("surpass me as   Ranch Master!! /", "dan jadi Master Ranch hebat!   /"),
        ("Unfortunately¡ Ican not help   /", "Sayangnya aku   nggak bisa     /"),
        ("you because I ama spirit.      /", "bantu soalnya   aku cuma roh.  /"),
        ("At the end of   winter¡ I can  /", "Nanti akhir     musim salju    /"),
        ("come and check  up on you.     /", "aku mampir buat lihat hasilmu. /"),
        ("I must be going now. Good Luck /", "Aku pergi dulu  ya. Semangat!  /"),
        ("future Ranch    Master!        /", "calon Master    Ranch!         /"),
        ("Oh¡ I forgot to tell you that  /", "Oh iya  satu   lagi ya!        /"),
        ("the crops will  die when the   /", "tanamanmu bakal mati pas       /"),
        ("seasons change! Be sure to     /", "musim berganti! Jangan lupa    /"),
        ("check the date  on the         /", "cek kalender    ya itu         /"),
        ("calendar!! It isessential for  /", "penting banget  buat           /"),
        ("growing crops!                  ", "nanam!                          "),
        ("Thank you.                      ", "Terima kasih.                   "),
        ("Thank you very  much!!!        /", "Terima kasih    banyak!!!      /"),
        ("We will also tryto help you.    ", "Kami juga bakal bantu kamu.     "),
    ]
    for lama, baru in pembuka:
        g("dialog pembuka", (10, 42), lama, baru)
    # Tiga halaman ini redaksinya beda antara sisi DMG dan CGB.
    g("dialog pembuka", (10, 42), "has been ne-    glected because/",
      "terbengkalai    karena         /", harap=1)
    g("dialog pembuka", (10, 42), "has been neglec-ted because I  /",
      "terbengkalai    karena aku     /", harap=1)
    g("dialog pembuka", (10, 42), "I did not have asuccessor! So¡ /",
      "nggak ada       penerusnya.    /", harap=1)
    g("dialog pembuka", (10, 42), "did not have a  successor! So¡ /",
      "nggak ada       penerusnya.    /", harap=1)
    g("dialog pembuka", (10, 42), "to restore my   ranch   and    /",
      "pulihkan        peternakan ini /", harap=1)
    g("dialog pembuka", (10, 42), "and restore my  ranch.  And    /",
      "pulihkan        peternakan ini /", harap=1)

    # --- Dialog toko alat (bank 27/59).
    toko_alat = [
        ("Hi     !What canI do for you?  /", "Hai    !Ada yangbisa kubantu?  /"),
        ("Hi! The Sprinkl-er is ready!   /", "Hai! Penyemprot-nya sudah jadi!/"),
        ("_That’ a Brush   used on cows.  /", "_Itu Sikat untuk  sapi.         /"),
        ("It is specially made. The cost /", "Buatan khusus.  Harganya       /"),
        ("is 800G.        ", "Rp800.          "),
        ("Thank you!                     /", "Terima kasih!                  /"),
        ("Be sure not to  mistreat it.    ", "Jaga baik-baik  ya.             "),
        ("What! Are you   sure?          /", "Apa! Kamu       yakin?         /"),
        ("I worked very   hard on it...   ", "Aku membuatnya  susah payah...  "),
        ("That’ a Milker. It is used to  /", "Itu Alat Perah. Untuk memerah  /"),
        ("milk a cow.     The cost       /", "sapi. Harganya                 /"),
        ("is 1800G.       ", "Rp1800.         "),
        ("That’ a         Sprinkler.     /", "Itu Penyemprot.                /"),
        ("It is 2000G     along with     /", "Harganya Rp2000 termasuk       /"),
        ("A Water Can     ", "Penyiram.       "),
        ("It is 2000G.     Buy", "Harganya Rp2000. Buy"),
        ("That’ a Butter  Maker.         /", "Itu Pembuat     Mentega.       /"),
        ("It should turn  milk into      /", "Untuk mengubah  susu jadi      /"),
        ("butter.The cost is 30000G¡but  /", "mentega. Harga- nya Rp30000!   /"),
        ("well worth it!  ", "Tapi sepadan!   "),
        ("That’ a Cheese  Maker.         /", "Itu Pembuat     Keju.          /"),
        ("cheese.The cost is 30000G¡but  /", "keju. Harganya  Rp30000! Tapi  /"),
        ("You can ship    your crops from/", "Hasil panen     bisa dikirim   /"),
        ("the Saddlebag.  The cost is    /", "dari Tas Pelana.Harganya       /"),
        ("2500G.          ", "Rp2500.         "),
        ("See you later.                 ", "Sampai jumpa    lagi ya.       "),
    ]
    for lama, baru in toko_alat:
        g("dialog toko", (27, 59), lama, baru)

    # --- Dialog toko hewan (bank 27/59).
    toko_hewan = [
        ("How are you     doing today?   /", "Apa kabarmu     hari ini?      /"),
        ("A cow costs 5000G. Would you   /", "Harga sapi      Rp5000. Mau    /"),
        ("like to buy one?", "beli satu?      "),
        ("Is that so?                     ", "Oh  gitu ya?                    "),
        ("A chicken costs 500G. Would you/", "Harga ayam      Rp500. Mau     /"),
        ("If you buy too  many animals at/", "Kalau beli      hewan terlalu  /"),
        ("once¡ they will get upset.     /", "banyak mereka   akan kesal.    /"),
        ("You should stop buying.         ", "Udah ya stop    beli dulu.      "),
        ("That’ Cow Medic-ine.Be sure to /", "Itu Obat Sapi.  Hadapkan ke    /"),
        ("face the cow    when using it. /", "sapi saat       memakainya.    /"),
        ("It is 1000G.    Would you like /", "Harganya Rp1000.Mau beli?      /"),
        ("Thank You!                      ", "Terima Kasih!                   "),
        ("That is a       M. Potion      /", "Itu Ramuan      Kawin untuk    /"),
        ("for breeding    cows.          /", "mengawinkan     sapi.          /"),
        ("It is 4000G.    Would you like /", "Harganya Rp4000.Mau beli?      /"),
        ("That’ Cow       Feed¡ but it is/", "Itu Pakan Sapi¡ Tapi lebih     /"),
        ("It is 700G.     Would you like /", "Harganya Rp700. Mau beli?      /"),
        ("That’ Chicken   Feed¡ but it is/", "Itu Pakan Ayam¡ Tapi lebih     /"),
        ("best to feed    them fodder    /", "baik diberi     pakan ternak   /"),
        ("as much as      possible       /", "sebanyak        mungkin.       /"),
        ("It is 500G.     Would you like /", "Harganya Rp500. Mau beli?      /"),
        ("That will preve-nt a cow from  /", "Itu mencegah    sapi sakit     /"),
        ("getting sick for30days.        /", "selama 30 hari.                /"),
        ("It is 2000G.    Would you like /", "Harganya Rp2000.Mau beli?      /"),
        ("to buy it?       Buy   Don't Buy", "                  Beli  Tidak   "),
        ("Hold on¡ I can'tsell you a cow./", "Tunggu dulu!    Aku belum bisa /"),
        ("You don't have  enough grass   /", "jual sapi.      Rumputmu masih /"),
        ("planted. Please come back when /", "kurang  tanam   lebih banyak   /"),
        ("you plant more  grass.          ", "dulu ya  baru  balik lagi.      "),
        ("Hold on¡ I can'tsell you a     /", "Tunggu dulu!    Aku belum bisa /"),
        ("chicken.        You do not have/", "jual ayam.      Rumputmu masih /"),
        ("enough grass    planted.       /", "kurang.                        /"),
        ("Please come backwhen you plant /", "Tanam lebih     banyak dulu ya /"),
        ("more grass.                     ", "baru balik lagi.                "),
        ("Please name the cow.           /", "Kasih nama      sapinya ya.    /"),
        ("    ¡ is a good name.          /", "    ! Nama yang bagus!         /"),
        ("Here¡ take this cow bell as a  /", "Nih  lonceng   sapi buat kamu. /"),
        ("gift.                          /", "Hadiah dariku!                 /"),
        ("Now I will take      to your   /", "Sekarang kubawa      ke        /"),
        ("barn.                           ", "kandangmu.                      "),
        ("Would you       like to        /", "Kamu mau        jual           /"),
        ("sell a cow?      Yes          No", "sapi?            Ya           No"),
        ("Which cow?      Choose a name  /", "Sapi yang mana? Pilih nama     /"),
        ("and press the   A button.      /", "lalu tekan      tombol A.      /"),
        ("I will take the cow from the   /", "Kubawa sapinya  dari kandang.  /"),
        ("barn. But don't let me buy     /", "Tapi jangan     beli lagi      /"),
        ("anymore.                        ", "dariku.                         "),
        ("I will take the chicken to your/", "Kubawa ayamnya  ke kandang     /"),
        ("chicken coop.                   ", "ayammu.                         "),
        ("Would you like  to sell a      /", "Kamu mau        jual           /"),
        ("chicken?         Yes          No", "ayam?            Ya           No"),
        ("Which chicken?  Please select a/", "Ayam yang mana? Pilih nomor    /"),
        ("number and pressthe A button.  /", "lalu tekan      tombol A.      /"),
        ("I will take the chicken from   /", "Kubawa ayamnya  dari kandang   /"),
        ("the chicken coopBut don't let  /", "ayam. Tapi      jangan beli    /"),
        ("me buy anymore.                 ", "lagi dariku.                    "),
        ("Selling Price              G.   ", "Harga Jual              ¤.      "),
        ("I can't buy it.                 ", "Aku tak bisa    membelinya.     "),
        ("I will give you      G for     /", "Kuberi kamu          ¤ untuk   /"),
        (" Sell  No", " Jual Tdk"),
    ]
    for lama, baru in toko_hewan:
        g("dialog toko", (27, 59), lama, baru)

    # --- Dialog toko benih (bank 27/59).
    toko_benih = [
        ("Welcome¡ come in    .          /", "Selamat datang¡ Yuk masuk.     /"),
        ("Those are TurnipSeeds.         /", "Itu Benih       Lobak.         /"),
        ("They grow fast¡ but are not    /", "Tumbuhnya cepat¡tapi harganya  /"),
        ("worth much.                     ", "tidak seberapa.                 "),
        ("Thank you very  much.          /", "Terima kasih    banyak.        /"),
        ("Please make sureyou water them /", "Jangan lupa     siram tiap     /"),
        ("everyday.                       ", "hari ya.                        "),
        ("Huh...          You don't want /", "Lho  nggak jadi beli           /"),
        ("to buy anything?                ", "apa-apa?                        "),
        ("Those are PotatoSeeds.         /", "Itu Benih       Kentang.       /"),
        ("They grow a     little slower  /", "Tumbuhnya       sedikit lebih  /"),
        ("than turnips.                  /", "lambat dari     lobak.         /"),
        ("Those are TomatoSeeds. If you  /", "Itu Benih       Tomat. Kalau   /"),
        ("water them      during Summer¡ /", "disiram saat    musim panas¡   /"),
        ("they will keep  growing.       /", "akan terus      tumbuh.        /"),
        ("Those are Corn  Seeds.         /", "Itu Benih       Jagung.        /"),
        ("They require    a lot of       /", "Butuh banyak    perhatian¡     /"),
        ("attention¡ but  are delicious. /", "tapi rasanya    enak.          /"),
        ("Those are       Eggplant Seeds./", "Itu Benih       Terong.        /"),
        ("Those are PeanutSeeds.         /", "Itu Benih       Kacang.        /"),
        ("They grow       a little slower/", "Tumbuhnya       sedikit lebih  /"),
        ("than eggplants.                /", "lambat dari     terong.        /"),
        ("Those are CarrotSeeds.         /", "Itu Benih       Wortel.        /"),
        ("Those are Brocc-oli Seeds.     /", "Itu Benih       Brokoli.       /"),
        ("attention¡ but  you can harvest/", "perhatian¡ tapi bisa dipanen   /"),
        ("them many times.               /", "berkali-kali.                  /"),
        ("Those are Grass Seeds.         /", "Itu Benih       Rumput.        /"),
        ("Use grass to    feed your      /", "Rumput untuk    memberi makan  /"),
        ("animals.                       /", "hewanmu.                       /"),
        ("Thank you very  much.           ", "Terima kasih    banyak.         "),
        ("you don't have  enough money.   ", "uangmu nggak    cukup.          "),
        ("Since this is   your first     /", "Karena ini      pembelian      /"),
        ("purchase¡ I willgive you this  /", "pertamamu¡ Ini  Penyiram       /"),
        ("Water Can.                      ", "buat kamu.                      "),
        ("Keep up the goodwork! Bye-Bye.  ", "Semangat terus! Sampai jumpa.   "),
        ("How many do you want?          /", "Mau beli        berapa?        /"),
        ("It is        G. ", "Harganya     ¤. "),
    ]
    for lama, baru in toko_benih:
        g("dialog toko", (27, 59), lama, baru)

    # --- Tukar / Ranch Center (bank 31/63).
    tukar = [
        ("The line is busyTry again later/", "Lagi sibuk nih. Coba lagi nanti/"),
        ("You are connect-ed with     ", "Kamu terhubung  dengan      "),
        ("Select the menu", "Pilih menunya  "),
        ("Please press   /the B button to", "Tekan tombol B /untuk selesai  "),
        ("Exchanging      Please wait     ", "Sedang bertukar Tunggu ya       "),
        ("Exchange is     finished", "Pertukaran      selesai "),
        ("Would you like  to finish the  /", "Kamu mau        menyelesaikan  /"),
        ("exchange?       ", "pertukaran?     "),
        ("Thank you for   using          /", "Makasih ya      sudah pakai    /"),
        ("  Ranch Network", "Jaringan Ternak"),
        ("I will look for a friend for   /", "Kucarikan teman buat kamu      /"),
        ("Please press   /the A button", "Tekan tombol A /            "),
    ]
    for lama, baru in tukar:
        if lama != baru:
            g("tukar", (31, 63), lama, baru)

    # --- Pilihan YA/TDK dan Beli/Tidak di semua konteks teks.
    # Tile tepat sebelum opsi kedua selalu dikosongkan game untuk
    # kursor pilihan, jadi opsi kedua harus mulai di posisi NO aslinya.
    # "TIDAK" penuh tidak muat dari posisi itu, dipakai singkatan TDK;
    # di layar tukar NO ada di dua kolom terakhir sehingga dipertahankan.
    g("pilihan", (7, 39, 10, 42, 12, 44), " YES         NO ",
      " YA          TDK")
    g("pilihan", (7, 39), " YES        NO  ", " YA         TDK ")
    g("pilihan", (31, 63), " YES          NO", " YA           NO")
    g("pilihan", (27, 59), "Buy   Don't Buy", "Beli  Tidak    ")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rom", type=Path, default=ROM_DEFAULT)
    ap.add_argument("--out", type=Path,
                    default=ROOT / "build/HarvestMoonGBC-TeksIndonesia-mod.gbc")
    ap.add_argument("--ips", type=Path,
                    default=Path.home() / "workspace/your_files/Mod-HMGBC-TeksIndonesia.ips")
    args = ap.parse_args()

    asli = args.rom.read_bytes()
    if len(asli) != UKURAN_ASLI or md5(asli) != MD5_ASLI:
        print(f"ROM tidak cocok: ukuran {len(asli)}  MD5 {md5(asli)}")
        print(f"Mod ini hanya untuk ROM MD5 {MD5_ASLI}.")
        return 1

    mod = bytearray(asli)
    pengganti = Pengganti(mod)
    terjemahkan(pengganti)
    font = gambar_font(mod)
    from teks_tahap4 import gambar_papan
    papan = gambar_papan(mod)

    # Global checksum: jumlah semua byte kecuali dua byte checksum itu.
    total = (sum(mod) - mod[0x014E] - mod[0x014F]) & 0xFFFF
    mod[0x014E] = total >> 8
    mod[0x014F] = total & 0xFF
    mod = bytes(mod)

    # Diff hanya boleh di bank wilayah teks/font (checksum di bank 0).
    beda = [i for i in range(UKURAN_ASLI) if asli[i] != mod[i]]
    for i in beda:
        if i // UKURAN_BANK not in BANK_IZIN:
            print(f"diff di luar wilayah izin: offset {i:#x} bank {i // UKURAN_BANK}")
            return 1
    rentang = []
    for i in beda:
        if rentang and i == rentang[-1][1]:
            rentang[-1][1] = i + 1
        else:
            rentang.append([i, i + 1])

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(mod)
    ips = buat_ips(asli, mod)
    args.ips.parent.mkdir(parents=True, exist_ok=True)
    args.ips.write_bytes(ips)
    assert terapkan_ips(asli, ips) == mod, "IPS tidak menghasilkan ROM mod"

    print(f"ROM mod : {args.out}")
    print(f"MD5 mod : {md5(mod)}")
    print(f"Unit teks unik diterjemahkan: {pengganti.unit}")
    print(f"Kemunculan fisik di ROM (dua sisi DMG/CGB): {pengganti.kemunculan}")
    for kategori in sorted(pengganti.per_kategori):
        print(f"  {kategori}: {pengganti.per_kategori[kategori]} unit  "
              f"{pengganti.kemunculan_kategori[kategori]} kemunculan")
    print(f"Papan nama kota: {papan['papan']} papan  stream LZ "
          f"{papan['stream']}")
    print(f"Unit grafis font: {font['unit_grafis']} "
          f"({font['tile_per_bank']} tile per bank  {font['tile_fisik']} tile fisik)")
    print(f"Byte berubah: {len(beda)} dalam {len(rentang)} rentang")
    print(f"IPS     : {args.ips} ({len(ips)} byte  terverifikasi = ROM mod)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
