#!/usr/bin/env python3
"""Layout interior khas 8 bangunan kota tahap 7.

Tiap sub-area interior mode 12 punya layout/prop sendiri:
0 kedai Sari, 1 toko bunga Rani, 2 toko alat Dimas,
3 restoran Bimo, 4 bar jus Lala (utara), 5 tukang kayu Beni
(utara), 6 toko hewan Darto (barat), 7 gereja Nadia (barat).

Layout 15x15 sel: # dinding, R rak, M meja/counter, T meja
makan, G tanaman, K peti, S bangku, . karpet, P lantai,
D pintu keluar selatan. Penjaga berdiri di utara counter,
pemain ngobrol dari selatan counter. Generator memeriksa
jalan dari spawn (120,208) ke posisi ngobrol tiap interior
dan menulis data rect ringkas buat asm (interior_kota_*.inc):
per rect [indeks char, x|y<<4, lebar|tinggi<<4], $FF akhir.

Jalankan: python3 tools/gen_interior_kota.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "asm/src"

# Indeks char di tabel pola tile asm mod_kota_uji.asm.
CHAR_IDX = {"#": 0, "R": 1, "M": 2, "T": 3, "G": 4,
            "K": 5, "S": 6, ".": 7, "D": 8}
SOLID = set("#RMTGKS")

INTERIOR = [
    ("Kedai Sari", (120, 104), [
        "###############",
        "#RRRRRRRRRRRRR#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPPPPPPPPP#",
        "#PPPMPPPPPMPPP#",
        "#PPPMPPPPPMPPP#",
        "#PPPPPPPPPPPPP#",
        "#PTTP.....PTTP#",
        "#PTTP.....PTTP#",
        "#PPPP.....PPPP#",
        "#PPPP.....PPPP#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPPPPPPPPP#",
        "#######D#######",
    ]),
    ("Toko Bunga Rani", (72, 104), [
        "###############",
        "#RRRRRRRRRRRRR#",
        "#PPPPPPPPPPPRR#",
        "#PGPPPPPPPPPRR#",
        "#PPPPPPPPPPPRR#",
        "#PMMMMPPPPPPRR#",
        "#PPPPPPPPPPPRR#",
        "#PPPPGPPPPPPRR#",
        "#PPPPPPPPGPRRR#",
        "#PGPPPPPPPPPRR#",
        "#PPPPPPPPPPPRR#",
        "#PPPPGPPPPPPRR#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPPPPPPPPP#",
        "#######D#######",
    ]),
    ("Toko Alat Dimas", (168, 104), [
        "###############",
        "#RRRRRRRRRRRRR#",
        "#KKPPPPPPPPPPP#",
        "#KKPPPPPPPPPGP#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPPPMMMMMP#",
        "#PPPPPPPPPPPPP#",
        "#PKKPPPPPPPPPP#",
        "#PKKPPPPPPKKPP#",
        "#PPPPPPPPPPKKP#",
        "#PPPPPPPPPPPPP#",
        "#PGPPPPPPPPPPP#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPPPPPPPPP#",
        "#######D#######",
    ]),
    ("Restoran Bimo", (120, 104), [
        "###############",
        "#RRRRRRRRRRRRR#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPPPPPPPPP#",
        "#PPPMPPPPPMPPP#",
        "#PPPMPPPPPMPPP#",
        "#PPPPPPPPPPPPP#",
        "#PTTPPTTPPTTPP#",
        "#PTTPPTTPPTTPP#",
        "#PPPPPPPPPPPPP#",
        "#PTTPPTTPPTTPP#",
        "#PTTPPTTPPTTPP#",
        "#PPPPPPPPPPPPP#",
        "#######D#######",
    ]),
    ("Bar Jus Lala", (168, 104), [
        "###############",
        "#PPPPPPPPPRRRR#",
        "#PTTPPTTPPPPPP#",
        "#PTTPPTTPPPPPP#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPPPMMMMMP#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPPPPPPPPP#",
        "#PTTPPTTPPSPSP#",
        "#PTTPPTTPPPPPP#",
        "#PPPPPPPPPPPPP#",
        "#PGPPPPPPPPPGP#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPPPPPPPPP#",
        "#######D#######",
    ]),
    ("Tukang Kayu Beni", (72, 104), [
        "###############",
        "#RRRRRRPPPPKKK#",
        "#PPPPPPPPPPKKK#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPPPPPPKKP#",
        "#PMMMMPPPPPKKP#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPPMMMPPPP#",
        "#PPPPPPMMMPPPP#",
        "#PKKPPPPPPPPPP#",
        "#PKKPPPPPPKKPP#",
        "#PPPPPPPPPPKKP#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPPPPPPPPP#",
        "#######D#######",
    ]),
    ("Toko Hewan Darto", (120, 104), [
        "###############",
        "#PPPPPPPPPPPPP#",
        "#KKKPPPPPPGGGP#",
        "#KKKPPPPPPGGGP#",
        "#PPPPPPPPPPPPP#",
        "#PPPMPPPPPMPPP#",
        "#PPPMPPPPPMPPP#",
        "#PPPPPPPPPPPPP#",
        "#PPPP.....PPPP#",
        "#PKKP.....PKKP#",
        "#PKKP.....PKKP#",
        "#PPPP.....PPPP#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPPPPPPPPP#",
        "#######D#######",
    ]),
    ("Gereja Nadia", (120, 88), [
        "###############",
        "#PPPPPPPPPPPPP#",
        "#PGPPPPPPPPPGP#",
        "#PPPPPPPPPPPPP#",
        "#PPPPPMMMPPPPP#",
        "#PPPPPP.PPPPPP#",
        "#PPPPPP.PPPPPP#",
        "#PSSSPP.PPSSSP#",
        "#PPPPPP.PPPPPP#",
        "#PSSSPP.PPSSSP#",
        "#PPPPPP.PPPPPP#",
        "#PSSSPP.PPSSSP#",
        "#PPPPPP.PPPPPP#",
        "#PPPPPP.PPPPPP#",
        "#######D#######",
    ]),
]


def cek_jalan(nama, layout, ngobrol):
    assert len(layout) == 15 and all(len(b) == 15 for b in layout), nama
    bebas = {(x, y) for y, baris in enumerate(layout)
             for x, c in enumerate(baris) if c not in SOLID}
    # Spawn pemain (120,208) = sel (7,13); pintu (7,14).
    terlihat = {(7, 13)}
    antre = [(7, 13)]
    while antre:
        x, y = antre.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sel = (x + dx, y + dy)
            if sel in bebas and sel not in terlihat:
                terlihat.add(sel)
                antre.append(sel)
    sel_ngobrol = (ngobrol[0] // 16, ngobrol[1] // 16)
    assert sel_ngobrol in terlihat, \
        f"{nama}: posisi ngobrol {ngobrol} tidak terjangkau"
    assert (7, 14) in bebas, f"{nama}: pintu harus bebas"
    kantong = bebas - terlihat
    # Kantong bebas di belakang counter memang tempat penjaga.
    print(f"{nama}: jalan spawn->ngobrol OK, "
          f"sel bebas tak terjangkau {sorted(kantong)}")


def rects(layout):
    """Rect greedy per char bukan lantai P."""
    terpakai = [[False] * 15 for _ in range(15)]
    hasil = []
    for y in range(15):
        for x in range(15):
            c = layout[y][x]
            if c == "P" or terpakai[y][x]:
                continue
            lebar = 0
            while (x + lebar < 15 and layout[y][x + lebar] == c
                   and not terpakai[y][x + lebar]):
                lebar += 1
            tinggi = 1
            while (y + tinggi < 15 and all(
                    layout[y + tinggi][x + dx] == c
                    and not terpakai[y + tinggi][x + dx]
                    for dx in range(lebar))):
                tinggi += 1
            for dy in range(tinggi):
                for dx in range(lebar):
                    terpakai[y + dy][x + dx] = True
            hasil.append((CHAR_IDX[c], x, y, lebar, tinggi))
    return hasil


def tulis(nama_file, label):
    baris = ["; Data rect interior kota tahap 7 — DIHASILKAN",
             "; tools/gen_interior_kota.py, jangan edit manual.",
             "; Per rect: indeks char, x|y<<4, lebar|tinggi<<4; $FF.",
             f"{label}:"]
    total = 0
    for nama, ngobrol, layout in INTERIOR:
        cek_jalan(nama, layout, ngobrol)
        data = []
        for idx, x, y, lebar, tinggi in rects(layout):
            data += [idx, x | (y << 4), lebar | (tinggi << 4)]
        data.append(0xFF)
        total += len(data)
        baris.append(f"    ; {nama} ({len(data)} byte)")
        for i in range(0, len(data), 10):
            baris.append("    db " + ",".join(
                f"${b:02X}" for b in data[i:i + 10]))
    (SRC / nama_file).write_text("\n".join(baris) + "\n")
    print(f"{nama_file}: {total} byte rect 8 interior")


def main():
    tulis("interior_kota_cgb.inc", "DataInteriorKotaCgb")
    tulis("interior_kota_dmg.inc", "DataInteriorKotaDmg")


if __name__ == "__main__":
    main()
