#!/usr/bin/env python3
"""Generator halaman dialog NPC kota -> asm/src/dialog_kota.inc.

NPC kota pertama tahap 5 jalur B: Sari, penjaga kedai di interior
bangunan barat laut pusat kota. Dua varian dialog bergilir,
Bahasa Indonesia natural sopan ringkas, tanpa koma (font game
tidak punya koma). Encoding sama dialog asli: A-Z $00-$19,
a-z $1A-$33, spasi $EF, titik $4C, seru $40, tanya $41.
Satu dialog = 2 halaman x 43 byte = 86 byte.

Jalankan: python3 tools/gen_dialog_kota.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "asm/src/dialog_kota.inc"

# (baris2 hal1, baris1 hal2, baris2 hal2), label "SARI".
DIALOG = [
    ("Halo halo!", "Aku Sari yang", "jaga kedai ini."),
    ("Mampir lagi ya?", "Duduk santai aja", "tidak usah buru."),
]


def encode(teks: str) -> list[int]:
    assert len(teks) <= 16, f"baris >16 karakter: {teks!r}"
    kode = []
    for ch in teks.ljust(16):
        if "A" <= ch <= "Z":
            kode.append(ord(ch) - ord("A"))
        elif "a" <= ch <= "z":
            kode.append(0x1A + ord(ch) - ord("a"))
        elif ch == " ":
            kode.append(0xEF)
        elif ch == "?":
            kode.append(0x41)
        elif ch == ".":
            kode.append(0x4C)
        elif ch == "!":
            kode.append(0x40)
        else:
            raise ValueError(f"karakter tidak ada di font: {ch!r}")
    return kode


def halaman(baris1: str, baris2: str, penutup: int) -> list[str]:
    def db(data):
        return "    db " + ",".join(f"${b:02X}" for b in data)
    return [
        "    db $00,$00,$00,$00,$00,$00",
        "    dw CallbackDialogKota",
        "    db $00,$00",
        db(encode(baris1)),
        db(encode(baris2)),
        f"    db ${penutup:02X}",
    ]


def main() -> None:
    baris = [
        "; Halaman dialog NPC kota (Sari) — DIHASILKAN",
        "; tools/gen_dialog_kota.py, jangan edit manual.",
        "; 2 varian x 2 halaman = 172 byte, satuan dialog 86 byte.",
    ]
    for i, (l2, p2a, p2b) in enumerate(DIALOG):
        baris.append(f"    ; varian {i}")
        baris += halaman("SARI", l2, 0xFE)
        baris += halaman(p2a, p2b, 0xFF)
    OUT.write_text("\n".join(baris) + "\n")
    print(f"{OUT} ditulis ({len(DIALOG) * 86} byte dialog)")


if __name__ == "__main__":
    main()
