#!/usr/bin/env python3
"""Sprite jalan 4 arah NPC farm, pasangan, dan anak tahap 7.

NPC farm/pasangan adalah gadis bandana merah hasil redesain
pemilik: set depan persis sprite redesain (terverifikasi
byte-per-byte terhadap TabelTileNpc fondasi), belakang dan
samping kanan konsisten dari generator sprite jalan kota
(set Sari, bentuk dasar yang sama), kiri flip OAM. Anak:
depan persis sprite anak nikah yang sudah ada, belakang
wajah tertutup rambut/topi merah, samping profil kecil,
kaki langkah di tile bawah.

Hasil:
- asm/src/sprite_jalan_farm.inc     384 byte, bank 62
- asm/src/sprite_jalan_pasangan.inc 384 byte, bank 61
- asm/src/sprite_jalan_anak.inc     288 byte, bank 37
- Pratinjau-Sprite-Jalan-Keluarga-Tahap7.png

Per set arah (depan, belakang, samping kanan): tile bawah,
tengah, atas, kaki langkah (anak: bawah, atas, kaki).
Jalankan: .venv/bin/python tools/gen_sprite_jalan_keluarga.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from gen_sprite_jalan import canvas, set_bytes, tile_bytes
from gen_sprite_kota import rgb555

SRC = ROOT / "asm/src"
YOUR_FILES = Path.home() / "workspace/your_files"
SIMBOL = {0: ".", 1: "#", 2: "C", 3: "S"}


def tile_asm(nama, label_awal, label_akhir, jumlah):
    """Baca byte tile dari asm (komentar dibuang)."""
    teks = (SRC / nama).read_text()
    seg = teks.split(label_awal)[1].split(label_akhir)[0]
    nilai = []
    for baris in seg.splitlines():
        baris = baris.split(";")[0]
        nilai += [int(x, 16)
                  for x in re.findall(r"\$([0-9A-Fa-f]{2})", baris)]
    assert len(nilai) >= jumlah, (nama, len(nilai))
    return bytes(nilai[:jumlah])


def canvas_dari_tile(data, baris_tile):
    """Decode tile 2bpp urutan bawah..atas jadi canvas baris."""
    tinggi = baris_tile * 8
    canvas_baris = [["."] * 16 for _ in range(tinggi)]
    for t in range(baris_tile * 2):
        ty = baris_tile - 1 - t // 2
        tx = t % 2
        for y in range(8):
            lo = data[t * 16 + y * 2]
            hi = data[t * 16 + y * 2 + 1]
            for x in range(8):
                v = ((lo >> (7 - x)) & 1) | (((hi >> (7 - x)) & 1) << 1)
                canvas_baris[ty * 8 + y][tx * 8 + x] = SIMBOL[v]
    return ["".join(b) for b in canvas_baris]


def anak_canvas(arah, langkah=False):
    """Anak 16x16: depan asli, belakang/samping turunan."""
    data = tile_asm("mod_nikah.asm", "TabelTileKeluarga:",
                    "SECTION \"nikah_interaksi\"", 176)
    depan = canvas_dari_tile(data[112:176], 2)
    if arah == 0:
        baris = depan
    elif arah == 1:
        baris = []
        for i, isi in enumerate(depan):
            if 3 <= i <= 7:
                isi = isi.replace("S", "C")
            if i >= 9:
                isi = isi[:3] + isi[3:13].replace("S", "C") + isi[13:]
            baris.append(isi)
    else:
        baris = [
            "................",
            "....######......",
            "...#CCCCCC#.....",
            "...#CCCCCCC#....",
            "...#CCCCSS#.....",
            "...#CCCSSSS#....",
            "...#CC#SS#S#....",
            "....#SSSS#......",
            ".....####.......",
            "....######......",
            "...#CCCCCC#S#...",
            "...#CCCCCC#S#...",
            "....#CCCC#......",
            "....#CCCC#......",
            "....######......",
            ".....#SS#.......",
        ]
    if langkah:
        baris = list(baris)
        if arah == 2:
            baris[14] = "...######......."
            baris[15] = "..#SS##SS#......"
        else:
            baris[14] = baris[14][:2] + baris[14][3:] + "."
            baris[15] = "..#SS##SS#......" if arah == 0 \
                else "..#CC##CC#......"
    return baris


def anak_set(arah):
    diam = anak_canvas(arah)
    langkah = anak_canvas(arah, True)
    return (tile_bytes(diam, 0, 1) + tile_bytes(diam, 1, 1)
            + tile_bytes(diam, 0, 0) + tile_bytes(diam, 1, 0)
            + tile_bytes(langkah, 0, 1)
            + tile_bytes(langkah, 1, 1))


def tulis_inc(nama_file, label, sets, komentar):
    baris = [f"; {komentar} — DIHASILKAN",
             "; tools/gen_sprite_jalan_keluarga.py, jangan edit manual.",
             f"{label}:"]
    for arah, nama_arah in enumerate(("depan", "belakang", "samping")):
        data = sets[arah]
        baris.append(f"    ; {nama_arah} ({len(data)} byte)")
        for i in range(0, len(data), 8):
            baris.append("    db " + ",".join(
                f"${b:02X}" for b in data[i:i + 8]))
    (SRC / nama_file).write_text("\n".join(baris) + "\n")
    print(nama_file, sum(len(s) for s in sets), "byte")


def pratinjau():
    from PIL import Image, ImageDraw
    skala = 4
    sel_w, sel_h = 16 * skala + 8, 24 * skala + 22
    img = Image.new("RGB", (110 + 8 * sel_w, 34 + 3 * sel_h + 16),
                    (245, 242, 230))
    d = ImageDraw.Draw(img)
    d.text((10, 8), "Sprite jalan NPC farm/pasangan + anak — "
           "depan/belakang/kanan/kiri, diam + langkah (4x)",
           fill=(40, 30, 20))
    warna = {"#": rgb555(0x0888), "C": rgb555(0x14FD),
             "S": rgb555(0x535F)}
    baris_npc = [
        ("NPC farm", [canvas("Sari", a, l) for a in (0, 1, 2)
                      for l in (False, True)]
         + [[b[::-1] for b in canvas("Sari", 2, l)]
            for l in (False, True)]),
        ("Pasangan", [canvas("Sari", a, l) for a in (0, 1, 2)
                      for l in (False, True)]
         + [[b[::-1] for b in canvas("Sari", 2, l)]
            for l in (False, True)]),
        ("Anak", [anak_canvas(a, l) + ["................"] * 8
                  for a in (0, 1, 2) for l in (False, True)]
         + [[b[::-1] for b in anak_canvas(2, l)]
            + ["................"] * 8 for l in (False, True)]),
    ]
    for idx, (nama, varian) in enumerate(baris_npc):
        cy = 34 + idx * sel_h
        d.text((10, cy + 40), nama, fill=(40, 30, 20))
        for j, baris in enumerate(varian):
            cx = 110 + j * sel_w
            for y, isi in enumerate(baris):
                for x, ch in enumerate(isi):
                    if ch == ".":
                        continue
                    d.rectangle(
                        [cx + x * skala, cy + y * skala,
                         cx + x * skala + skala - 1,
                         cy + y * skala + skala - 1],
                        fill=warna[ch])
    tujuan = YOUR_FILES / "Pratinjau-Sprite-Jalan-Keluarga-Tahap7.png"
    img.save(tujuan)
    print("pratinjau", tujuan)


def main():
    # Depan harus persis redesain pemilik + sprite anak lama.
    farm = tile_asm("mod_fondasi_npc.asm", "TabelTileNpc:",
                    "; Halaman dialog", 96)
    assert set_bytes("Sari", 0)[:96] == farm, "depan farm berubah"
    keluarga = tile_asm("mod_nikah.asm", "TabelTileKeluarga:",
                        "SECTION \"nikah_interaksi\"", 176)
    assert set_bytes("Sari", 0)[:96] == keluarga[:96]
    assert anak_set(0)[:64] == keluarga[112:176], "depan anak berubah"
    sets = [set_bytes("Sari", a) for a in range(3)]
    tulis_inc("sprite_jalan_farm.inc", "TabelSpriteJalanFarm",
              sets, "Sprite jalan NPC farm bandana merah")
    tulis_inc("sprite_jalan_pasangan.inc", "TabelSpriteJalanPasangan",
              sets, "Sprite jalan pasangan bandana merah")
    tulis_inc("sprite_jalan_anak.inc", "TabelSpriteJalanAnak",
              [anak_set(a) for a in range(3)],
              "Sprite jalan anak 16x16")
    pratinjau()


if __name__ == "__main__":
    main()
