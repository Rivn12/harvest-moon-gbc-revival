#!/usr/bin/env python3
"""Generator halaman dialog NPC kota -> asm/src/dialog_kota.inc.

Tahap 6 jalur B: empat interior pusat kota memakai ulang mode 12
(kedai Sari, toko bunga Rani, toko alat Dimas, restoran Bimo)
+ NPC plaza berkeliaran Tia. Tiap NPC satu id pesan placeholder
kosong (84-90), dua varian bergilir kecuali hasil transaksi Bimo,
Bahasa Indonesia natural sopan ringkas, tanpa koma (font game
tidak punya koma). Encoding sama dialog asli: A-Z $00-$19,
a-z $1A-$33, spasi $EF, titik $4C, seru $40, tanya $41.
Satu dialog = 2 halaman x 43 byte = 86 byte.

Jalankan: python3 tools/gen_dialog_kota.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "asm/src/dialog_kota.inc"

# label asm, id pesan, nama, varian
# (baris2 hal1, baris1 hal2, baris2 hal2); baris1 hal1 = nama.
NPC = [
    ("DialogSari", 84, "SARI", [
        ("Halo halo!", "Aku Sari yang", "jaga kedai ini."),
        ("Mampir lagi ya?", "Duduk santai aja", "tidak usah buru."),
    ]),
    ("DialogRani", 85, "RANI", [
        ("Hai! Aku Rani ya", "jaga toko bunga.", "Benihnya segar."),
        ("Balik lagi nih!", "Bunga bikin farm", "makin hidup loh."),
    ]),
    ("DialogDimas", 86, "DIMAS", [
        ("Halo! Aku Dimas.", "Alat farm semua", "ada di sini."),
        ("Santai aja lihat", "dulu alatnya ya.", "Tidak usah buru."),
    ]),
    # Bimo: id dipilih kode transaksi sebelum dialog tampil.
    ("DialogBimoMakan", 87, "BIMO", [
        ("Siap! Makan dulu", "100G masuk ya.", "Selamat makan!"),
    ]),
    ("DialogBimoKurang", 88, "BIMO", [
        ("Waduh maaf ya.", "Uangmu belum", "cukup 100G nih."),
    ]),
    ("DialogBimoKenyang", 89, "BIMO", [
        ("Kamu kenyang ya", "kelihatan nih.", "Nanti aja ya."),
    ]),
    ("DialogTia", 90, "TIA", [
        ("Hai! Aku Tia.", "Plaza ini enak", "buat santai."),
        ("Bangunan pusat", "bisa dimasuki.", "Coba keliling!"),
    ]),
]


def encode(teks: str) -> list[int]:
    assert len(teks) <= 16, f"baris >16 karakter: {teks!r}"
    kode = []
    for ch in teks.ljust(16):
        if "A" <= ch <= "Z":
            kode.append(ord(ch) - ord("A"))
        elif "a" <= ch <= "z":
            kode.append(0x1A + ord(ch) - ord("a"))
        elif ch.isdigit():
            kode.append(0x34 + ord(ch) - ord("0"))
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
        "; Halaman dialog NPC kota — DIHASILKAN",
        "; tools/gen_dialog_kota.py, jangan edit manual.",
        "; Satuan dialog 86 byte (2 halaman x 43).",
    ]
    total = 0
    for label, id_pesan, nama, varian in NPC:
        baris.append(f"{label}:  ; id pesan {id_pesan}")
        for i, (l2, p2a, p2b) in enumerate(varian):
            baris.append(f"    ; varian {i}")
            baris += halaman(nama, l2, 0xFE)
            baris += halaman(p2a, p2b, 0xFF)
            total += 86
    OUT.write_text("\n".join(baris) + "\n")
    print(f"{OUT} ditulis ({total} byte dialog, {len(NPC)} id pesan)")


if __name__ == "__main__":
    main()
