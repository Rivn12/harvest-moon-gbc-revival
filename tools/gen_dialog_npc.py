#!/usr/bin/env python3
"""Generator halaman dialog NPC uji -> asm/src/dialog_npc.inc.

Teks ditulis apa adanya di sini (Bahasa Indonesia natural, sopan,
ringkas, tanpa slang berlebihan) lalu di-encode ke kode tile font
game: A-Z $00-$19, a-z $1A-$33, 0-9 $34-$3D, spasi $EF, tanya $41,
titik $4C, seru $40. Font game tidak punya koma, jadi teks dialog
tanpa koma. Satu halaman = header 10 byte + 2 baris x 16 karakter +
penutup $FE (lanjut) / $FF (selesai).

Struktur (satuan dialog = 2 halaman = 86 byte, kecuali event):
  indeks 0..9   : 5 level hati x 2 varian
  indeks 10..17 : hadiah (benih biasa / pilih dulu / sudah hari ini /
                  favorit / benih rumput / pakan / tolak obat /
                  tolak alat)
  indeks 18..20 : jadwal ngobrol pertama hari itu (pagi / siang /
                  Minggu libur)
  indeks 21     : event hati pertama, 4 halaman berurutan
                  (menempati satuan 21 dan 22)
Baris pertama halaman 1 adalah label placeholder + level hati
untuk dialog level/jadwal/event, mis. "NPC UJI  Hati 0" — nama
asli belum ada, jangan diganti sebelum pengguna memilih nama
karakternya. Dialog hadiah labelnya "NPC UJI" saja.

Jalankan: python3 tools/gen_dialog_npc.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "asm/src/dialog_npc.inc"

# (baris2 hal1, baris1 hal2, baris2 hal2) per level hati, 2 varian.
DIALOG_LEVEL = [
    [("Halo apa kabar?", "Aku baru di sini", "santai aja ya."),
     ("Kerja di ladang?", "Jangan lupa", "istirahat ya.")],
    [("Ketemu lagi!", "Ladangmu makin", "rapi lho."),
     ("Hari ini cerah", "enak buat kerja", "di luar ya.")],
    [("Kamu rajin ya.", "Aku senang lihat", "semangatmu."),
     ("Sudah makan?", "Istirahat juga", "penting lho.")],
    [("Ngobrol denganmu", "selalu seru", "makasih ya."),
     ("Kalau capek", "cerita aja ya.", "Aku simak kok.")],
    [("Kamu favoritku", "di desa ini.", "Tetap dekat ya."),
     ("Ketemu kamu tuh", "hariku ringan.", "Makasih ya.")],
]

# Indeks 10..17. Nilai hati diatur di asm/src/mod_fondasi_npc.asm:
# benih biasa +10, favorit (wortel/brokoli) +15, benih rumput +3,
# pakan +5, obat/ramuan ditolak -3, alat ditolak tanpa perubahan.
DIALOG_HADIAH = [
    ("Wah makasih ya!", "Benihnya aku", "tanam baik-baik."),
    ("Kalau mau kasih", "hadiah pilih", "itemnya dulu ya."),
    ("Hadiah hari ini", "sudah cukup.", "Makasih ya."),
    ("Ini favoritku!", "Makasih banyak", "senang banget."),
    ("Makasih ya.", "Rumputnya buat", "hewan aja ya."),
    ("Makasih ya.", "Pakannya nanti", "buat hewan kok."),
    ("Eh jangan ya.", "Obat itu bukan", "buat hadiah."),
    ("Alatmu simpan", "aja ya. Itu", "buat kerja kok."),
]

# Indeks 18..20: sapaan ngobrol pertama hari itu menurut jadwal.
# Label hati diisi generator per level? Tidak: label tetap
# "NPC UJI" supaya satu dialog cukup untuk semua level; level
# tetap terlihat dari sprite hati dan dialog ngobrol berikutnya.
DIALOG_JADWAL = [
    ("Pagi! Udah siap", "kerja hari ini?", "Semangat ya."),
    ("Siang! Aku lagi", "jalan sebentar.", "Istirahat ya."),
    ("Hari ini libur.", "Aku santai aja", "di sini ya."),
]

# Indeks 21: event hati pertama (sekali, saat poin pertama
# mencapai level 1), 4 halaman.
DIALOG_EVENT = [
    ("NPC UJI", "Eh tunggu dulu."),
    ("Kita makin dekat", "belakangan ini."),
    ("Senang banget", "bisa kenal kamu."),
    ("Makasih ya sudah", "baik sama aku."),
]


def encode(teks: str) -> list[int]:
    assert len(teks) <= 16, f"baris >16 karakter: {teks!r}"
    kode = []
    for ch in teks.ljust(16):
        if "A" <= ch <= "Z":
            kode.append(ord(ch) - ord("A"))
        elif "a" <= ch <= "z":
            kode.append(0x1A + ord(ch) - ord("a"))
        elif "0" <= ch <= "9":
            kode.append(ord(ch) - ord("0") + 0x34)
        elif ch == " ":
            kode.append(0xEF)
        elif ch == "?":
            kode.append(0x41)
        elif ch == ".":
            kode.append(0x4C)
        elif ch == "!":
            kode.append(0x40)
        elif ch == "-":
            kode.append(0x44)
        else:
            raise ValueError(f"karakter tidak ada di font: {ch!r}")
    return kode


def halaman(baris1: str, baris2: str, penutup: int) -> list[str]:
    def db(data):
        return "    db " + ",".join(f"${b:02X}" for b in data)
    return [
        "    db $00,$00,$00,$00,$00,$00",
        "    dw CallbackDialogNpc",
        "    db $00,$00",
        db(encode(baris1)),
        db(encode(baris2)),
        f"    db ${penutup:02X}",
    ]


def dua_halaman(label: str, isi) -> list[str]:
    l2, p2a, p2b = isi
    return halaman(label, l2, 0xFE) + halaman(p2a, p2b, 0xFF)


def main() -> None:
    baris = [
        "; Halaman dialog NPC uji — DIHASILKAN tools/gen_dialog_npc.py,",
        "; jangan edit manual; ubah teksnya di generator lalu jalankan ulang.",
        "; Indeks satuan (86 byte): 0..9 level hati, 10..17 hadiah,",
        "; 18..20 jadwal, 21 event hati pertama (4 halaman).",
        "; Label \"NPC UJI  Hati N\" = placeholder + indikator level hati.",
    ]
    for level, varian in enumerate(DIALOG_LEVEL):
        for v, isi in enumerate(varian):
            baris.append(f"    ; hati level {level} varian {v}")
            baris += dua_halaman(f"NPC UJI  Hati {level}", isi)
    nama_hadiah = ["hadiah benih biasa +10", "pilih item dulu",
                   "sudah hadiah hari ini", "hadiah favorit +15",
                   "hadiah benih rumput +3", "hadiah pakan +5",
                   "tolak obat -3", "tolak alat"]
    for isi, n in zip(DIALOG_HADIAH, nama_hadiah):
        baris.append(f"    ; {n}")
        baris += dua_halaman("NPC UJI", isi)
    for isi, n in zip(DIALOG_JADWAL,
                      ["jadwal pagi", "jadwal siang", "jadwal Minggu"]):
        baris.append(f"    ; {n}")
        baris += dua_halaman("NPC UJI", isi)
    baris.append("    ; event hati pertama (4 halaman)")
    for i, (b1, b2) in enumerate(DIALOG_EVENT):
        penutup = 0xFF if i == len(DIALOG_EVENT) - 1 else 0xFE
        baris += halaman(b1, b2, penutup)
    OUT.write_text("\n".join(baris) + "\n")
    total = (5 * 2 + len(DIALOG_HADIAH) + len(DIALOG_JADWAL)) * 86 \
        + len(DIALOG_EVENT) * 43
    print(f"{OUT} ditulis ({total} byte dialog)")


if __name__ == "__main__":
    main()
