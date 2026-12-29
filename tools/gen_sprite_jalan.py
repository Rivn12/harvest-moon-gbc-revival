#!/usr/bin/env python3
"""Sprite jalan 4 arah NPC kota tahap 7 — generator data tile.

Permintaan pemilik: NPC jalan seperti karakter pemain —
menghadap bawah (depan), atas (belakang), kanan, kiri, dengan
frame langkah bergantian, bukan geser diam. Bentuk depan dari
tools/gen_sprite_kota.py (redesain pemilik + varian khas tiap
NPC). Belakang: wajah tertutup rambut/topi/kerudung, celemek
depan jadi pakaian belakang. Samping kanan: profil sempit
dengan ciri khas tiap NPC (topi koki, kerudung, jenggot,
kuncir, rambut panjang, cap, bandana); kiri = flip OAM
samping kanan, persis pola sprite pemain.

Tiap NPC 3 set arah (depan, belakang, samping) x 8 tile:
bawah kiri/kanan, tengah kiri/kanan, atas kiri/kanan, kaki
langkah kiri/kanan. Fase jalan mesin kota: 0 berdiri,
1 langkah, 2 berdiri, 3 langkah cermin (depan/belakang) atau
kaki rapat (samping). Palet OBJ per NPC: outline cokelat
$0888, warna khas, kulit $535F.

Hasil:
- asm/src/sprite_jalan.inc  10 NPC urutan idx mesin kota
  (Rani Dimas Bimo Tia Lala Beni Darto Nadia Sari Raka),
  384 byte per NPC, ditaruh bank 46 area soil mati.
- ~/workspace/your_files/Pratinjau-Sprite-Jalan-NPC-Tahap7.png
  tiap NPC 4 arah x berdiri/langkah, besar 4x + ukuran game.

Jalankan: .venv/bin/python tools/gen_sprite_jalan.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from gen_sprite_kota import DASAR, KAKI_ALT, PALET, baris_npc, rgb555

SRC = ROOT / "asm/src"
YOUR_FILES = Path.home() / "workspace/your_files"
NPC = ["Rani", "Dimas", "Bimo", "Tia", "Lala",
       "Beni", "Darto", "Nadia", "Sari", "Raka"]


def belakang(nama):
    """Canvas belakang dari depan: wajah jadi rambut/topi."""
    baris = baris_npc(nama)
    hasil = []
    for i, isi in enumerate(baris):
        if 7 <= i <= 12:
            # Wajah tertutup rambut/kerudung/topi dari belakang;
            # titik mata outline ikut hilang.
            isi = isi.replace("S", "C")
            if i in (9, 10):
                isi = isi[:3] + isi[3:13].replace("#", "C") + isi[13:]
        if i in (14, 15):
            # Celemek/dada depan jadi pakaian belakang; lengan
            # kulit di sisi luar dipertahankan.
            isi = isi[:4] + isi[4:12].replace("S", "C") + isi[12:]
        if 16 <= i <= 20:
            isi = isi[:4] + isi[4:12].replace("S", "C") + isi[12:]
        hasil.append(isi)
    if nama == "Darto":
        # Botak dari belakang: ubun-ubun kulit, rambut samping.
        for i in range(2, 9):
            hasil[i] = baris[i]
        hasil[11] = "###SSSSSSSSSS###"
        hasil[12] = ".###SSSSSSSS###."
    if nama == "Dimas":
        # Rambut pendek belakang + leher kulit.
        hasil[12] = ".###CCSSSSCC###."
    if nama == "Bimo":
        # Topi koki putih tetap, rambut belakang warna khas.
        for i in range(0, 5):
            hasil[i] = baris[i]
    return hasil


def kaki_belakang(nama):
    baris = belakang(nama)
    alt = list(baris)
    for i in range(16, 22):
        alt[i] = KAKI_ALT[i - 16]
        alt[i] = alt[i][:4] + alt[i][4:12].replace("S", "C") \
            + alt[i][12:]
    alt[22] = KAKI_ALT[6]
    alt[23] = KAKI_ALT[7]
    return alt


# Profil kanan dasar: badan sempit, wajah ke kanan, lengan
# kulit di depan badan. Varian kepala per NPC di bawah.
SAMPING = [
    "................",
    "....######......",
    "...#CCCCCC#.....",
    "...#CCCCCCC#....",
    "...#CCCCSS#.....",
    "...#CCCSSSS#....",
    "...#CC#SS#S#....",
    "...#CCSSSS#.....",
    "....#SSSS#......",
    ".....####.......",
    "....######......",
    "...#CCCCCC#.....",
    "...#CCCCCC#S#...",
    "...#CCCCCC#S#...",
    "....#CCCC#......",
    "....#CCCC#......",
    "....#CCCC#......",
    "....#CCCC#......",
    "....#CCCC#......",
    "....#CCCC#......",
    "....######......",
    ".....#SS#.......",
    ".....#SS#.......",
    "....#####.......",
]
# Langkah samping: kaki melangkah lebar, lengan ayun belakang.
SAMPING_LANGKAH = SAMPING[:12] + [
    "..#S#CCCCCC#....",
    "..#S#CCCCCC#....",
] + SAMPING[14:20] + [
    "....######......",
    "...#SS..SS#.....",
    "..#SS....SS#....",
    ".####....####...",
]

# Ciri khas profil per NPC (baris yang diganti).
SAMPING_VARIAN = {
    # Bandana + simpul ekor di belakang kepala.
    "Sari": {
        5: "..##CCCSSSS#....",
        6: "..#CCC#SS#S#....",
        7: "..#CCCSSSS#.....",
        8: "..#C.#SSSS#.....",
        9: "..#C..####......",
        14: "....#CCCC#......",
        15: "...#CCCCCC#.....",
        16: "...#CCCCCC#.....",
        17: "...#CCCCCC#.....",
        18: "...#CCCCCC#.....",
        19: "....######......",
    },
    # Cap: lidah topi menjulur ke kanan.
    "Raka": {
        3: "...#CCCCCCC#....",
        4: "...#CCCCSSCCC#..",
        5: "...##########...",
        6: "...#CC#SS#S#....",
        11: "...#CCSSSS#.....",
        12: "...#CCSSSS#S#...",
        13: "...#CCSSSS#S#...",
    },
    # Rambut panjang turun di belakang sampai bahu.
    "Rani": {
        6: "..#CCC#SS#S#....",
        7: "..#CCCCSSS#.....",
        8: "..#CCC#SS#......",
        9: "..#CCC####......",
        10: "..#CCC#####.....",
        11: "..#CC#CCCC#.....",
        12: "..#CC#CCCC#S#...",
        13: "..#CC#CCCC#S#...",
        14: "..#CC#CCC#......",
    },
    # Rambut pendek, wajah terbuka lebar.
    "Dimas": {
        2: "...#CCCCCC#.....",
        3: "...#CCCCCC#.....",
        4: "...#CCSSSS#.....",
        5: "...#CSSSSS#.....",
        6: "...##SS#SS#.....",
        7: "....#SSSSS#.....",
        11: "...#SSSSSS#.....",
        12: "...#SSSSSS#S#...",
        13: "...#SSSSSS#S#...",
        14: "....#CCCC#......",
    },
    # Topi koki putih tinggi + celemek kulit.
    "Bimo": {
        0: "...########.....",
        1: "..#SSSSSSSS#....",
        2: "..#SSSSSSSS#....",
        3: "..#SSSSSSSS#....",
        4: "...########.....",
        5: "...#CCCCSS#.....",
        11: "...#SSSSSS#.....",
        12: "...#SSSSSS#S#...",
        13: "...#SSSSSS#S#...",
        14: "....#SSSS#......",
        15: "....#SSSS#......",
        16: "....#CCCC#......",
    },
    # Kuncir belakang + pita kulit.
    "Tia": {
        4: "..S#CCCCSS#.....",
        5: "..C#CCCSSSS#....",
        6: "..C#CC#SS#S#....",
        7: "..C#CCSSSS#.....",
        8: "..C.#SSSS#......",
        9: "..C..####.......",
        10: "..C.######......",
        11: "..CC#CCCCCC#....",
    },
    # Rambut pirang panjang bergelombang di belakang.
    "Lala": {
        6: "..#CCC#SS#S#....",
        7: "..#CCCCSSS#.....",
        8: "..#CCC#SS#......",
        9: "..#CCCC###......",
        10: "..#CCC#####.....",
        11: "..#CC#CCCC#.....",
        12: ".#CCC#CCCC#S#...",
        13: "..#CC#CCCC#S#...",
        14: ".#CCC#CCC#......",
        15: "..#CC#CCC#......",
    },
    # Topi tukang + jenggot penuh di depan wajah/dada.
    "Beni": {
        4: "...#CCCCSS#.....",
        5: "...#########....",
        8: "....#SSSSSCC#...",
        9: ".....####CCC#...",
        10: "....######CC#...",
        11: "...#CCCCCCCC#...",
        12: "...#CCCCCCCC#S#.",
        13: "...#CCCCCCCC#S#.",
    },
    # Botak + kumis tebal menjulur ke depan.
    "Darto": {
        1: "....######......",
        2: "...#SSSSSS#.....",
        3: "...#SSSSSSS#....",
        4: "...#CSSSSS#.....",
        5: "...#CSSSSS#.....",
        6: "...#C#SS#S#.....",
        8: "....#SSSSCCC#...",
        9: ".....####.......",
        11: "...#CCCCSS#.....",
        12: "...#CCCCSS#S#...",
        13: "...#CCCCSS#S#...",
    },
    # Kerudung menutup kepala + bahu, wajah oval di depan.
    "Nadia": {
        1: "....######......",
        2: "...#CCCCCC#.....",
        3: "..#CCCCCCCC#....",
        4: "..#CCCCCCSS#....",
        5: "..#CCCCCSSS#....",
        6: "..#CCCC#SS#S#...",
        7: "..#CCCCSSSS#....",
        8: "..#CCCC#SS#.....",
        9: "..#CCCC####.....",
        10: "..#CCCCCCC#.....",
        11: "..#CCCCCCCC#....",
        12: "..#CCCCCCCC#S#..",
        13: "..#CCCCCCCC#S#..",
        14: "...#CCCCCC#.....",
        15: "...#CCCCCC#.....",
    },
}

# NPC laki-laki samping memakai celana, bukan gaun panjang.
CELANA_SAMPING = {
    15: "....#CCCC#......",
    16: "....######......",
    17: ".....#SS#.......",
    18: ".....#SS#.......",
    19: ".....#SS#.......",
    20: ".....#SS#.......",
}

def samping(nama, langkah=False):
    baris = list(SAMPING_LANGKAH if langkah else SAMPING)
    if nama in ("Raka", "Dimas", "Beni", "Darto"):
        for i, isi in CELANA_SAMPING.items():
            if langkah and i == 20:
                continue
            baris[i] = isi
    for i, isi in SAMPING_VARIAN[nama].items():
        assert len(isi) == 16, (nama, i, isi)
        # Baris lengan langkah tetap ayun belakang.
        if langkah and i in (12, 13):
            continue
        baris[i] = isi
    return baris


def canvas(nama, arah, langkah=False):
    """arah 0 depan, 1 belakang, 2 samping kanan."""
    if arah == 0:
        baris = baris_npc(nama)
        if langkah:
            baris = baris[:16] + KAKI_ALT
        return baris
    if arah == 1:
        return kaki_belakang(nama) if langkah else belakang(nama)
    return samping(nama, langkah)


def tile_bytes(baris, tx, ty):
    nilai = {".": 0, "#": 1, "C": 2, "S": 3}
    out = []
    for y in range(8):
        lo = hi = 0
        for x in range(8):
            v = nilai[baris[ty * 8 + y][tx * 8 + x]]
            lo |= (v & 1) << (7 - x)
            hi |= (v >> 1) << (7 - x)
        out += [lo, hi]
    return bytes(out)


def set_bytes(nama, arah):
    """8 tile: bawah, tengah, atas, kaki langkah (kiri/kanan)."""
    diam = canvas(nama, arah, False)
    langkah = canvas(nama, arah, True)
    return (tile_bytes(diam, 0, 2) + tile_bytes(diam, 1, 2)
            + tile_bytes(diam, 0, 1) + tile_bytes(diam, 1, 1)
            + tile_bytes(diam, 0, 0) + tile_bytes(diam, 1, 0)
            + tile_bytes(langkah, 0, 2)
            + tile_bytes(langkah, 1, 2))


def tulis_inc():
    baris = ["; Sprite jalan 4 arah NPC kota tahap 7 — DIHASILKAN",
             "; tools/gen_sprite_jalan.py, jangan edit manual.",
             "; Per NPC 384 byte: set depan, belakang, samping",
             "; kanan (kiri flip OAM); per set 8 tile bawah,",
             "; tengah, atas, kaki langkah (kiri/kanan).",
             "TabelSpriteJalan:"]
    for nama in NPC:
        baris.append(f"    ; {nama} palet ${PALET[nama]:04X}")
        for arah, label in enumerate(
                ("depan", "belakang", "samping")):
            data = set_bytes(nama, arah)
            assert len(data) == 128
            baris.append(f"    ; {nama} {label}")
            for i in range(0, 128, 8):
                baris.append("    db " + ",".join(
                    f"${b:02X}" for b in data[i:i + 8]))
    (SRC / "sprite_jalan.inc").write_text("\n".join(baris) + "\n")
    print(f"sprite_jalan.inc: {len(NPC)} NPC x 384 byte")


def cermin(baris):
    return [isi[::-1] for isi in baris]


def pratinjau():
    from PIL import Image, ImageDraw
    # Kolom: depan, belakang, kanan, kiri; tiap arah diam+langkah.
    skala = 4
    sel_w, sel_h = 16 * skala + 8, 24 * skala + 22
    kolom = 8
    img = Image.new("RGB", (90 + kolom * sel_w,
                            34 + len(NPC) * sel_h + 30),
                    (245, 242, 230))
    d = ImageDraw.Draw(img)
    d.text((10, 8), "Sprite jalan NPC kota tahap 7 — depan / "
           "belakang / kanan / kiri, diam + langkah (4x), "
           "ukuran game di kanan bawah tiap sel",
           fill=(40, 30, 20))
    warna = {"#": rgb555(0x0888), "S": rgb555(0x535F)}
    for idx, nama in enumerate(NPC):
        cy = 34 + idx * sel_h
        d.text((10, cy + 40), nama, fill=(40, 30, 20))
        varian = []
        for arah in (0, 1, 2):
            varian.append(canvas(nama, arah, False))
            varian.append(canvas(nama, arah, True))
        varian.append(cermin(canvas(nama, 2, False)))
        varian.append(cermin(canvas(nama, 2, True)))
        for j, baris in enumerate(varian):
            cx = 90 + j * sel_w
            for y, isi in enumerate(baris):
                for x, ch in enumerate(isi):
                    if ch == ".":
                        continue
                    c = rgb555(PALET[nama]) if ch == "C" \
                        else warna[ch]
                    d.rectangle(
                        [cx + x * skala, cy + y * skala,
                         cx + x * skala + skala - 1,
                         cy + y * skala + skala - 1], fill=c)
                    d.point((cx + 16 * skala - 18 + x,
                             cy + 24 * skala - 26 + y), fill=c)
    tujuan = YOUR_FILES / "Pratinjau-Sprite-Jalan-NPC-Tahap7.png"
    img.save(tujuan)
    print("pratinjau", tujuan)


def main():
    for nama in NPC:
        for arah in range(3):
            for langkah in (False, True):
                baris = canvas(nama, arah, langkah)
                assert len(baris) == 24 and all(
                    len(b) == 16 for b in baris), (nama, arah)
    tulis_inc()
    pratinjau()


if __name__ == "__main__":
    main()
