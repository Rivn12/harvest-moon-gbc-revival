#!/usr/bin/env python3
"""Generator halaman dialog NPC kota -> asm/src/dialog_kota.inc.

Tahap 7 jalur C: NPC kota pusat (Rani, Dimas, Bimo, Tia) id
pesan 85-90 di dialog_kota.inc bank 11, plus NPC district
utara/barat (Lala, Beni, Darto, Nadia) id 94-97 di
dialog_kota_district.inc bank 36/62. Dialog Sari lama id 84 sudah
dihapus dari sini karena id 84 milik Sari berhati tahap 6.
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
    ("DialogRani", 85, "RANI", [
        ("Hai! Aku Rani ya", "jaga toko bunga.", "Benihnya segar."),
        ("Balik lagi nih!", "Buka jam 8 pagi", "sampai 6 sore."),
    ]),
    ("DialogDimas", 86, "DIMAS", [
        ("Halo! Aku Dimas.", "Alat farm semua", "ada di sini."),
        ("Santai aja lihat", "dulu alatnya ya.", "Tidak usah buru."),
    ]),
    ("DialogBimo", 87, "BIMO", [
        ("Halo! Aku Bimo.", "Laper ya? Menu", "hari ini enak."),
        ("Mampir lagi ya!", "Makan enak bikin", "kerja semangat."),
    ]),
    ("DialogTutup", 88, "TOKO", [
        ("Maaf lagi tutup.", "Buka jam 8 pagi", "sampai 6 sore."),
        ("Hari ini libur.", "Besok mampir ya", "jangan lupa loh."),
    ]),
]
NPC_PAPAN = [
    ("DialogPapanKota", 89, "PAPAN KOTA", [
        ("Toko buka jam 8", "sampai 6 sore.", "Minggu libur ya."),
        ("Bar jus buka", "jam 6 sore ya.", "Utara kota tuh."),
    ]),
    ("DialogTia", 90, "TIA", [
        ("Hai! Aku Tia.", "Plaza ini enak", "buat santai."),
        ("Utara barat kota", "sekarang ramai.", "Coba keliling!"),
    ]),
]

# NPC district utara/barat, id 94-97, callback bank 6.
NPC_DISTRICT = [
    ("DialogLala", 94, "LALA", [
        ("Hai! Aku Lala.", "Bar jus buka", "jam 6 sore ya."),
        ("Jus segar nih!", "Capek kerja", "minum dulu yuk."),
    ]),
    ("DialogBeni", 95, "BENI", [
        ("Halo aku Beni.", "Butuh kayu atau", "perluas rumah?"),
        ("Material siap.", "Buka jam 8 pagi", "sampai 6 sore."),
    ]),
    ("DialogDarto", 96, "DARTO", [
        ("Halo aku Darto.", "Sapi ayam dan", "pakan ada sini."),
        ("Hewan sehat ya.", "Buka jam 8 pagi", "sampai 6 sore."),
    ]),
    ("DialogNadia", 97, "NADIA", [
        ("Halo aku Nadia.", "Mau berdoa atau", "ramalan hari ini"),
        ("Tenang aja ya.", "Buka jam 8 pagi", "sampai 6 sore."),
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


def halaman(baris1: str, baris2: str, penutup: int,
            callback="CallbackDialogKota") -> list[str]:
    def db(data):
        return "    db " + ",".join(f"${b:02X}" for b in data)
    return [
        "    db $00,$00,$00,$00,$00,$00",
        f"    dw {callback}",
        "    db $00,$00",
        db(encode(baris1)),
        db(encode(baris2)),
        f"    db ${penutup:02X}",
    ]


def tulis(daftar, out, callback):
    baris = [
        "; Halaman dialog NPC kota — DIHASILKAN",
        "; tools/gen_dialog_kota.py, jangan edit manual.",
        "; Satuan dialog 86 byte (2 halaman x 43).",
    ]
    total = 0
    for label, id_pesan, nama, varian in daftar:
        baris.append(f"{label}:  ; id pesan {id_pesan}")
        for i, (l2, p2a, p2b) in enumerate(varian):
            baris.append(f"    ; varian {i}")
            baris += halaman(nama, l2, 0xFE, callback)
            baris += halaman(p2a, p2b, 0xFF, callback)
            total += 86
    out.write_text("\n".join(baris) + "\n")
    print(f"{out} ditulis ({total} byte dialog, {len(daftar)} id pesan)")


def main() -> None:
    tulis(NPC, OUT, "CallbackDialogKota")
    tulis(NPC_PAPAN, ROOT / "asm/src/dialog_kota_papan.inc",
          "CallbackDialogPapan")
    # District dipecah dua bank padding (integrasi tahap 7):
    # Lala/Beni bank 36, Darto/Nadia bank 62.
    tulis(NPC_DISTRICT[:2], ROOT / "asm/src/dialog_kota_district.inc",
          "CallbackDialogDistrict")
    tulis(NPC_DISTRICT[2:], ROOT / "asm/src/dialog_kota_district_b.inc",
          "CallbackDialogDistrictB")


if __name__ == "__main__":
    main()
