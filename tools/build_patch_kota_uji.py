#!/usr/bin/env python3
"""Bangun patch kota tahap 7 KOTA TUNTAS Harvest Moon GBC (USA).

Satu IPS gabungan kota jalan bebas + Sari/Raka berhati +
interior khas 8 bangunan + NPC solid + mesin jalan 4 arah
(animasi kaki/arah seperti pemain, rute persegi, penjaga
mondar-mandir, transisi jadwal jalan kaki) + sprite khas
tiap NPC + district utara/barat berfungsi + semua toko/jasa
asli mode 20-26 (restoran Bimo kini transaksi asli, bukan
makan custom tahap 6) +
perbaikan bug shipping Exit kota jam 16. Terapkan IPS ini
TERAKHIR sesudah HUD/teks/NPC farm (dispatcher superset).

Empat area luar yang tileset-nya sama jadi kota uji jalan
bebas, ditambah kolam timur asli sebagai taman kota:

- mode 8  pusat kota (dari gudang alat): 4 bangunan, 2 kios,
  plaza, pohon, jalan, pagar. Pintu utara mode 10, barat
  mode 11, timur mode 9 kolam asli, selatan balik gudang,
  plus 4 pintu bangunan -> interior mode 12 (tahap 6: kedai
  Sari, toko bunga Rani, toko alat Dimas, restoran Bimo;
  sub-area dipilih posisi pemain, NPC plaza Tia rute
  persegi, layanan toko asli mode 20/23/24).
- mode 10 district utara: bar jus Lala + tukang kayu Beni
  bisa dimasuki, kios, plaza, pohon, pintu selatan balik
  pusat. Soil ladang Peri mode 10 juga di-NOP tahap 7.
- mode 11 district barat: toko hewan Darto + gereja Nadia
  bisa dimasuki, kios, plaza, pohon, pintu timur balik pusat.
- mode 12 interior multiplex sub-area 0-7 dengan layout/prop
  khas tiap bangunan (data rect tools/gen_interior_kota.py
  diekspansi saat setup), penjaga jadwal/jam buka, layanan
  toko/jasa asli mode 20-26, keluar mendarat di depan
  bangunan asal district-nya.
- mode 9 timur: kolam asli dipertahankan sebagai taman kota.

Tilemap + atribut CGB dikompres encoder LZ optimal
(tools/lz_tilemap.py) dan harus muat slot stream asli tiap
mode; grid collision/warp diganti di bank 47. Kode kota
(asm/src/mod_kota_uji.asm) lalu lapisan NPC tahap 6
(asm/src/mod_npc_kota_tahap6.asm, dispatcher superset v2)
dirakit RGBDS dan di-overlay berurutan di builder ini.
ROM mod lokal build/, yang dibagikan hanya IPS
~/workspace/your_files/Mod-HMGBC-KotaTahap7.ips (alias
Mod-HMGBC-KotaUji.ips isi sama persis, supaya toggle kota
lama tetap menunjuk patch final; IPS tahap 6 tidak ditimpa).

Pakai: python3 tools/build_patch_kota_uji.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from lz_tilemap import kompres_optimal, dekompres
from build_mod_teks import terapkan_ips, md5

ROM_DEFAULT = (Path.home() / "workspace/user/files"
               / "Harvest_Moon_GBC__USA___SGB_Enhanced___GB_Compatible.gbc")
MD5_ASLI = "498c0a50a5e5cde16127617a97ad6162"

# Layout sel 16x16, 15 kolom. '#' pagar solid, '.' tanah bebas,
# 'P' jalan/plaza, 'B' bangunan dummy 3x2, 'K' kios 1 sel,
# 'T' pohon solid, pintu warp: U utara, W barat, E timur,
# S selatan balik gudang, D selatan balik district sebelumnya.
# Posisi pintu + spawn asli dipertahankan persis (terbukti
# emulator tahap 3/4): spawn pusat (120,208), dari timur
# (208,176), dari barat (32,176), dari utara (120,48);
# mode 10 (120,192), mode 11 (208,208).
PUSAT = [
    "###############",
    "#######U#######",   # pintu utara -> mode 10
    "#..BBB...BBB..#",
    "#..BIB...BIB..#",   # I = pintu kedai Sari / toko bunga Rani
    "#PPPPPPPPPPPPP#",
    "#.T..PPPPP..T.#",
    "#....PPPPP....#",
    "#..K.PPPPP.K..#",
    "#....PPPPP....#",
    "#.T.........T.#",
    "#PPPPPPPPPPPPP#",
    "WPPPPPPPPPPPPPE",   # barat -> 11, timur -> 9 kolam asli
    "#..BIB...BIB..#",   # I = pintu toko alat Dimas / restoran Bimo
    "#..BBB...BBB..#",
    "#######S#######",   # selatan balik gudang mode 5
]
UTARA = [               # mode 10, grid asli hanya 14 baris
    "###############",
    "#..BBB...BBB..#",
    "#..BIB...BIB..#",   # I = pintu bar jus / tukang kayu
    "#PPPPPPPPPPPPP#",
    "#.T..PPPPP..T.#",
    "#....PPPPP....#",
    "#..K.PPPPP.K..#",
    "#....PPPPP....#",
    "#.T.........T.#",
    "#PPPPPPPPPPPPP#",
    "#.............#",
    "#..T.......T..#",
    "#.............#",
    "#######D#######",   # selatan balik pusat mode 8
]
BARAT = [               # mode 11, spawn (208,208) pintu timur
    "###############",
    "#..BBB...BBB..#",
    "#..BIB...BIB..#",   # I = pintu toko hewan / gereja
    "#PPPPPPPPPPPPP#",
    "#.T..PPPPP..T.#",
    "#....PPPPP....#",
    "#..K.PPPPP.K..#",
    "#....PPPPP....#",
    "#.T.........T.#",
    "#PPPPPPPPPPPPP#",
    "#.............#",
    "#..T.......T..#",
    "#PPPPPPPPPPPPP#",
    "#PPPPPPPPPPPPPE",   # timur balik pusat mode 8
    "###############",
]
INTERIOR = [            # mode 12 kedai Sari, spawn (120,208)
    "###############",
    "#RRRRRRRRRRRRR#",   # rak dinding utara
    "#RRRRRRRRRRRRR#",
    "#PPPPPPPPPPPPP#",
    "#PPMMMPPPPPPPP#",   # meja
    "#PPMMMPPPPPPPP#",
    "#PPPPPPPPPPPPP#",   # Sari diam di kolom 10 baris ini
    "#PPP.....PPPPP#",   # karpet
    "#PPP.....PPPPP#",
    "#PPP.....PPPPP#",
    "#PPPPPPPPPPPPP#",
    "#PPPPPPPPPPPPP#",
    "#PPPPPPPPPPPPP#",
    "#PPPPPPPPPPPPP#",
    "#######D#######",   # selatan balik pusat, depan kedai
]
# id pintu per district (handler bank 14 $44AA): $20 gudang,
# $21 mode 8, $22 mode 9, $23 mode 10, $24 mode 11, $25 mode 12.
DISTRICT = [
    # nama, layout, pintu, tilemap (bank, alamat, slot) CGB+DMG,
    # atribut (alamat, slot) bank 32, grid (alamat, ukuran) bank 47,
    # bangunan sederhana (slot sempit)
    ("pusat mode 8", PUSAT,
     {"U": 0x23, "W": 0x24, "E": 0x22, "S": 0x20, "I": 0x25},
     [(10, 0x54E5, 452), (42, 0x54E5, 452)], (0x4566, 178),
     (0x704C, 510), False),
    ("utara mode 10", UTARA, {"D": 0x21, "I": 0x25},
     [(10, 0x57ED, 251), (42, 0x57ED, 251)], (0x46B0, 145),
     (0x737C, 476), False),
    ("barat mode 11", BARAT, {"E": 0x21, "I": 0x25},
     [(23, 0x79EA, 228), (55, 0x7A02, 228)], (0x4741, 136),
     (0x7558, 510), True),
    ("interior mode 12", INTERIOR, {"D": 0x21},
     [(31, 0x72E7, 179), (34, 0x7F12, 179)], (0x47C9, 129),
     (0x7756, 510), "interior"),
]
BANK_ATTR = 32
BANK_GRID = 47


def buat_grid(layout, pintu) -> bytes:
    grid = bytearray()
    for baris in layout:
        assert len(baris) == 15
        for sel in baris:
            if sel in ".P":
                grid += bytes([0x00, 0x00])
            elif sel in pintu:
                grid += bytes([pintu[sel], 0x81])
            else:               # #, B, K, T solid
                grid += bytes([0x00, 0x81])
        grid += bytes([0x00, 0x00, 0x00, 0x00])  # kolom 15-16 asli
    return bytes(grid)


def buat_tilemap(layout, sederhana=False, attr_sederhana=False):
    """Tilemap 32x32 + atribut CGB dari tile mode 8 asli.

    Tanah 20, jalan/plaza 38, pagar 02/03 dan 14/15, atap
    bangunan tile tebing 62-65/72-75, dinding/pintu tile
    gerbang e8-eb/f8-fb, pohon e6/e7/f6/f7/bb/bc, tangga
    pintu selatan 48-4b/58-5b. Atribut: atap palet 2,
    pagar/pohon palet 1 (district sederhana: atap saja,
    supaya stream atribut muat slot 129 byte).
    """
    tm = bytearray([0x20] * 1024)
    attr = bytearray(1024)

    def set_tile(tx, ty, t):
        if 0 <= tx < 32 and 0 <= ty < 32:
            tm[ty * 32 + tx] = t
            if 0x62 <= t <= 0x77:
                attr[ty * 32 + tx] = 2
            elif not (sederhana or attr_sederhana) and t in (0x02, 0x03, 0x14, 0x15,
                                         0xE6, 0xE7, 0xF6, 0xF7,
                                         0xBB, 0xBC):
                attr[ty * 32 + tx] = 1
            else:
                attr[ty * 32 + tx] = 0

    def blok(tx, ty, pola):
        for dy, baris in enumerate(pola):
            for dx, t in enumerate(baris):
                set_tile(tx + dx, ty + dy, t)

    if sederhana:
        bangunan = [[0x62, 0x63, 0x63, 0x63, 0x63, 0x65],
                    [0x72, 0x73, 0x73, 0x73, 0x73, 0x75],
                    [0xE8, 0xE9, 0xE9, 0xE9, 0xE9, 0xE9],
                    [0xF8, 0xF9, 0xF9, 0xF9, 0xF9, 0xF9]]
    else:
        bangunan = [[0x62, 0x63, 0x64, 0x63, 0x64, 0x65],
                    [0x72, 0x73, 0x74, 0x73, 0x74, 0x75],
                    [0xE8, 0xE9, 0xEA, 0xEB, 0xE8, 0xE9],
                    [0xF8, 0xF9, 0xFA, 0xFB, 0xF8, 0xF9]]
    kios = [[0x62, 0x65], [0xF8, 0xFB]]
    pohon = [[0xE6, 0xE7], [0xF6, 0xF7], [0xBB, 0xBC]]
    baris_total = len(layout)

    for gy, baris in enumerate(layout):
        for gx, sel in enumerate(baris):
            if sel == "P":
                for dy in range(2):
                    for dx in range(2):
                        set_tile(gx * 2 + dx, gy * 2 + dy, 0x38)
            elif sel == "#":
                for dy in range(2):
                    for dx in range(2):
                        tx = gx * 2 + dx
                        set_tile(tx, gy * 2 + dy,
                                 0x02 if sederhana or tx % 2 == 0 else 0x03)
    # Jalan vertikal kolom grid 6-8 menembus tanah/plaza.
    for gy in range(baris_total):
        for gx in (6, 7, 8):
            if layout[gy][gx] in ".P":
                for dy in range(2):
                    for dx in range(2):
                        set_tile(gx * 2 + dx, gy * 2 + dy, 0x38)
    selesai = set()
    for gy, baris in enumerate(layout):
        for gx, sel in enumerate(baris):
            if sel == "B" and (gx, gy) not in selesai:
                blok(gx * 2, gy * 2, bangunan)
                for dy in range(2):
                    for dx in range(3):
                        selesai.add((gx + dx, gy + dy))
            elif sel == "K":
                blok(gx * 2, gy * 2, kios)
            elif sel == "T":
                blok(gx * 2, gy * 2 - 1, pohon)
            elif sel in "UWEDI":
                for dy in range(2):
                    for dx in range(2):
                        set_tile(gx * 2 + dx, gy * 2 + dy, 0x38)
    # Pagar visual sisi kiri/kanan.
    for ty in range(baris_total * 2):
        set_tile(0, ty, 0x14)
        set_tile(1, ty, 0x14 if sederhana else 0x15)
        set_tile(28, ty, 0x14)
        set_tile(29, ty, 0x14 if sederhana else 0x15)
    for gy, baris in enumerate(layout):
        for gx, sel in enumerate(baris):
            if sel in "WE":
                for dy in range(2):
                    for dx in range(2):
                        set_tile(gx * 2 + dx, gy * 2 + dy, 0x38)
            if sel in "SD" and not sederhana:
                blok(13, gy * 2 - 1, [[0x48, 0x49, 0x4A, 0x4B],
                                      [0x58, 0x59, 0x5A, 0x5B],
                                      [0x52, 0x53, 0x54, 0x55]])
    # Pintu interior: gerbang di muka bangunan (sel I).
    for gy, baris in enumerate(layout):
        for gx, sel in enumerate(baris):
            if sel == "I":
                blok(gx * 2, gy * 2, [[0xEA, 0xEB], [0xFA, 0xFB]])
    if sederhana:
        # Area tilemap tak terpakai diisi tile pagar berulang
        # supaya stream muat slot 179 byte.
        for ty in range(32):
            for tx in range(32):
                if tx >= 30 or ty >= baris_total * 2:
                    set_tile(tx, ty, 0x02)
    return bytes(tm), bytes(attr)


def buat_tilemap_interior(layout):
    """Tilemap interior kedai dari tile area luar yang sama.

    Dinding tile gerbang e9/f9, rak dinding e8-eb/f8-fb,
    meja atap 62/65/72/75, lantai tanah 20, karpet jalan 38,
    pintu tangga selatan.
    Atribut semua palet 0 (slot 129 byte tidak muat blok palet). Pola seragam
    supaya stream LZ muat slot asli mode 12 yang sempit
    (tilemap 179 byte, atribut 129 byte).
    """
    tm = bytearray([0x20] * 1024)
    attr = bytearray(1024)
    pola = {
        "#": ([[0xE9, 0xE9], [0xF9, 0xF9]], 0),
        "R": ([[0xE8, 0xE9], [0xF8, 0xF9]], 0),
        "M": ([[0x62, 0x65], [0x72, 0x75]], 0),
        "P": ([[0x20, 0x20], [0x20, 0x20]], 0),
        ".": ([[0x38, 0x38], [0x38, 0x38]], 0),
        "D": ([[0x48, 0x49], [0x58, 0x59]], 0),
    }
    for gy, baris in enumerate(layout):
        for gx, sel in enumerate(baris):
            blok, palet = pola[sel]
            for dy in range(2):
                for dx in range(2):
                    tx, ty = gx * 2 + dx, gy * 2 + dy
                    tm[ty * 32 + tx] = blok[dy][dx]
                    attr[ty * 32 + tx] = palet
    # Sisa tilemap di luar ruangan: dinding seragam (kompresibel).
    for ty in range(32):
        for tx in range(32):
            if tx >= 30 or ty >= len(layout) * 2:
                tm[ty * 32 + tx] = 0xE9
                attr[ty * 32 + tx] = 0
    return bytes(tm), bytes(attr)


def offset(bank, alamat):
    return bank * 0x4000 + (alamat - 0x4000)


def buat_ips(asli: bytes, mod: bytes) -> bytes:
    """IPS dari diff; celah sama <=8 byte digabung kecuali
    melintasi flag mod $00F1-$00F4 (record gabungan akan
    menulis ulang flag mod lain dengan $FF dan mematikannya)."""
    out = bytearray(b"PATCH")
    i, n = 0, len(asli)
    while i < n:
        if asli[i] == mod[i]:
            i += 1
            continue
        awal = i
        while i < n and asli[i] != mod[i]:
            i += 1
        while True:
            j = i
            while j < n and asli[j] == mod[j] and j - i <= 8:
                j += 1
            if (j < n and asli[j] != mod[j] and j - i <= 8
                    and not any(i <= f < j
                                for f in range(0x00F1, 0x00FA))):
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


def main():
    asli = ROM_DEFAULT.read_bytes()
    assert len(asli) == 1_048_576 and md5(asli) == MD5_ASLI
    # Dugaan byte asli di situs patch kode harus benar.
    assert asli[0x0529:0x052C] == bytes([0xCD, 0x6C, 0x05])
    assert asli[0x04F6:0x04F9] == bytes([0xCD, 0x3A, 0x26])
    assert asli[0x00E4:0x00F4] == b"\xff" * 16
    for id_pesan in list(range(84, 91)) + list(range(94, 98)):
        awal = 0x3421 + id_pesan * 3
        assert asli[awal:awal + 3] == bytes([0xD1, 0x75, 0x07]), \
            f"id pesan {id_pesan} bukan placeholder"
    for bank, alamat in [(14, 0x5BAE), (14, 0x5BB6), (14, 0x6260),
                         (14, 0x6268), (14, 0x6766), (14, 0x676E),
                         (46, 0x5B63), (46, 0x5B6B), (46, 0x6208),
                         (46, 0x6210), (46, 0x6701), (46, 0x6709)]:
        awal = offset(bank, alamat)
        assert asli[awal:awal + 3] == bytes([0xCD, 0x7F, 0x21]), \
            f"call soil {bank}:{alamat:#x} berubah"
    assert set(asli[offset(11, 0x7C17):offset(11, 0x8000)]) == {0xFF}, \
        "padding bank 11 dialog kota tidak kosong"
    # Rakit kode kota (NPC kota, dispatcher, NOP soil, spawn).
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    obj = build / "mod_kota_uji.o"
    overlay = build / "HarvestMoonGBC-KotaUji-overlay.gbc"
    rgbds = ROOT / "tools/rgbds"
    subprocess.run([str(rgbds / "rgbasm"), "-i", str(ROOT / "asm/src"),
                    "-o", str(obj),
                    str(ROOT / "asm/src/mod_kota_uji.asm")], check=True)
    subprocess.run([str(rgbds / "rgblink"), "-O", str(ROM_DEFAULT),
                    "-o", str(overlay), str(obj)], check=True)
    mod = bytearray(overlay.read_bytes())
    assert len(mod) == len(asli)
    # Dugaan byte asli situs lapisan tahap 6 + shipping.
    assert asli[offset(9, 0x42C2):offset(9, 0x42C5)] == \
        bytes([0xCC, 0x1D, 0x43]), "call koleksi shipping berubah"
    assert asli[offset(41, 0x42B5):offset(41, 0x42B8)] == \
        bytes([0xCC, 0x10, 0x43]), "call koleksi shipping DMG berubah"
    for id_pesan in (91, 92, 93):
        awal = 0x3421 + id_pesan * 3
        assert asli[awal:awal + 3] == bytes([0xD1, 0x75, 0x07]), \
            f"id pesan {id_pesan} bukan placeholder"
    # Overlay lapisan NPC tahap 6 (Sari/Raka) di atas kota:
    # dispatcher superset v2 + dialog 84/91-93 menang di sini.
    dasar6 = build / "HarvestMoonGBC-KotaTahap6-dasar.gbc"
    dasar6.write_bytes(mod)
    obj6 = build / "mod_npc_kota_tahap6.o"
    overlay6 = build / "HarvestMoonGBC-KotaTahap6-overlay.gbc"
    subprocess.run([str(rgbds / "rgbasm"), "-i", str(ROOT / "asm/src"),
                    "-o", str(obj6),
                    str(ROOT / "asm/src/mod_npc_kota_tahap6.asm")],
                   check=True)
    subprocess.run([str(rgbds / "rgblink"), "-O", str(dasar6),
                    "-o", str(overlay6), str(obj6)], check=True)
    mod = bytearray(overlay6.read_bytes())
    assert len(mod) == len(asli)
    izin = [(0x014E, 0x0150), (0x00E4, 0x00F4), (0x0529, 0x052C),
            (0x04F6, 0x04F9), (0x3FE6, 0x3FF3),
            (0x3421 + 84 * 3, 0x3421 + 91 * 3),
            (0x3421 + 94 * 3, 0x3421 + 98 * 3),
            (offset(9, 0x7EBB), 10 * 0x4000),  # dispatcher v4
            (offset(11, 0x7C17), 12 * 0x4000),      # dialog kota
            (offset(28, 0x7E88), 29 * 0x4000),      # dialog papan/Tia
            (offset(36, 0x7E2B), 37 * 0x4000),      # dialog district A
            (offset(62, 0x7E4A), 63 * 0x4000),      # dialog district B
            (offset(10, 0x7E7D), 11 * 0x4000),      # stok/terdekat tahap 6
            (offset(15, 0x78AE), 16 * 0x4000),
            (offset(14, 0x44E6), offset(14, 0x44E9)),
            (offset(14, 0x5142), offset(14, 0x5145)),
            (offset(14, 0x517B), offset(14, 0x517E)),
            (offset(14, 0x5BAE), offset(14, 0x5BB1)),
            (offset(14, 0x5BB6), offset(14, 0x5BB9)),
            (offset(14, 0x6260), offset(14, 0x6263)),
            (offset(14, 0x6268), offset(14, 0x626B)),
            (offset(14, 0x6761), offset(14, 0x6769)),
            (offset(14, 0x676E), offset(14, 0x6771)),
            # Area soil mati: spawn/pintu/interior/entity kota.
            (offset(14, 0x67F8), offset(14, 0x7EB8)),
            (offset(46, 0x44C3), offset(46, 0x44C6)),
            (offset(46, 0x511F), offset(46, 0x5122)),
            (offset(46, 0x5158), offset(46, 0x515B)),
            (offset(46, 0x5B63), offset(46, 0x5B66)),
            (offset(46, 0x5B6B), offset(46, 0x5B6E)),
            (offset(46, 0x6208), offset(46, 0x620B)),
            (offset(46, 0x6210), offset(46, 0x6213)),
            (offset(46, 0x66FC), offset(46, 0x6704)),
            (offset(46, 0x6709), offset(46, 0x670C)),
            (offset(46, 0x6793), offset(46, 0x7E53)),
            # Lapisan tahap 6 + perbaikan shipping.
            (0x00F4, 0x00F5),
            (0x3421 + 91 * 3, 0x3421 + 94 * 3),
            (offset(9, 0x42C2), offset(9, 0x42C5)),
            (offset(41, 0x42B5), offset(41, 0x42B8)),
            (offset(31, 0x7932), offset(31, 0x7D91)),
            (offset(28, 0x7ACD), 29 * 0x4000),
            (offset(38, 0x7A63), 39 * 0x4000),
            (offset(6, 0x7B06), 7 * 0x4000),
            (offset(32, 0x7660), 33 * 0x4000)]
    for nama, layout, pintu, tilemaps, (alamat_attr, slot_attr), \
            (alamat_grid, ukuran_grid), sederhana in DISTRICT:
        if sederhana == "interior":
            tilemap, attr = buat_tilemap_interior(layout)
        else:
            tilemap, attr = buat_tilemap(layout, sederhana,
                                         attr_sederhana=False)
        stream = kompres_optimal(tilemap)
        stream_attr = kompres_optimal(attr)
        assert dekompres(stream)[0] == tilemap, f"round-trip {nama}"
        assert dekompres(stream_attr)[0] == attr, f"round-trip attr {nama}"
        slot_tm = tilemaps[0][2]
        print(f"{nama}: tilemap LZ {len(stream)}/{slot_tm} byte, "
              f"atribut LZ {len(stream_attr)}/{slot_attr} byte")
        assert len(stream) <= slot_tm, f"tilemap {nama} tidak muat slot"
        assert len(stream_attr) <= slot_attr, f"atribut {nama} tidak muat"
        for bank, alamat, slot in tilemaps:
            awal = offset(bank, alamat)
            mod[awal:awal + len(stream)] = stream
            izin.append((awal, awal + slot))
        awal_attr = offset(BANK_ATTR, alamat_attr)
        mod[awal_attr:awal_attr + len(stream_attr)] = stream_attr
        izin.append((awal_attr, awal_attr + slot_attr))
        grid = buat_grid(layout, pintu)
        assert len(grid) == ukuran_grid, (nama, len(grid), ukuran_grid)
        awal_grid = offset(BANK_GRID, alamat_grid)
        mod[awal_grid:awal_grid + ukuran_grid] = grid
        izin.append((awal_grid, awal_grid + ukuran_grid))
    total = (sum(mod) - mod[0x014E] - mod[0x014F]) & 0xFFFF
    mod[0x014E], mod[0x014F] = total >> 8, total & 0xFF
    mod = bytes(mod)
    beda = [i for i in range(len(asli)) if asli[i] != mod[i]]
    for i in beda:
        assert any(a <= i < b for a, b in izin), f"diff di luar izin {i:#x}"
    out = ROOT / "build/HarvestMoonGBC-KotaUji-mod.gbc"
    out.write_bytes(mod)
    ips = buat_ips(asli, mod)
    assert terapkan_ips(asli, ips) == mod
    print(f"ROM mod lokal: {out} MD5 {md5(mod)}")
    print(f"byte berubah: {len(beda)}")
    for nama in ("Mod-HMGBC-KotaTahap7.ips", "Mod-HMGBC-KotaUji.ips"):
        ips_path = Path.home() / "workspace/your_files" / nama
        ips_path.write_bytes(ips)
        print(f"IPS: {ips_path} ({len(ips)} byte) MD5 {md5(ips)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
