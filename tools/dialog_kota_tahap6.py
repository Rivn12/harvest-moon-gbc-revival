#!/usr/bin/env python3
"""Generator halaman dialog NPC kota tahap 6 jalur C.

Sari (kedai) + Raka (kios pakan, NPC kota berikutnya): dialog
level hati 5x2 varian, jadwal 3, hadiah, dan jualan Sari dengan
pilihan YA/TIDAK mesin dialog asli. Bahasa Indonesia natural
sopan ringkas, tanpa koma (font game tidak punya koma; $40 =
tanda seru terbukti screenshot dialog Sari tahap 5).

Satu satuan dialog = 2 halaman x 43 byte = 86 byte. Dialog
dipecah dua id pesan per NPC supaya muat padding bank yang
bebas (lihat asm/src/mod_npc_kota_tahap6.asm):
  Sari A id 84 bank 31: indeks 0..9 level, 10..12 jadwal
  Sari B id 92 bank 28: indeks 0..5 hadiah, 6 tawaran beli
      (halaman 2 berpilihan YA/TIDAK, callback beli),
      7 sukses, 8 uang kurang, 9 tas/stok penuh, 10 batal
  Raka A id 91 bank 38: indeks 0..9 level, 10..12 jadwal
  Raka B id 93 bank 6:  indeks 0..5 hadiah
Indeks hadiah: 0 favorit, 1 biasa, 2 tolak obat, 3 tolak alat,
4 pilih item dulu, 5 sudah hadiah hari ini.

Jalankan: python3 tools/dialog_kota_tahap6.py
Hasil: asm/src/dialog_kota_tahap6_*.inc (jangan edit manual).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "asm/src"

# (baris2 hal1, baris1 hal2, baris2 hal2) per level hati, 2 varian.
SARI_LEVEL = [
    [("Halo halo!", "Aku Sari yang", "jaga kedai ini."),
     ("Mampir aja ya.", "Di sini santai", "kok tidak buru.")],
    [("Ketemu lagi!", "Kedai lagi ramai", "tapi aman kok."),
     ("Kamu rajin ya.", "Jangan lupa", "makan siang ya.")],
    [("Sudah makan?", "Kalau belum", "mampir sini ya."),
     ("Cerita dong", "hari ini ngapain", "aja di ladang?")],
    [("Kalau capek", "duduk sini aja.", "Aku temani kok."),
     ("Kamu tuh enak", "diajak ngobrol.", "Makasih ya.")],
    [("Ketemu kamu tuh", "hariku ringan.", "Serius deh."),
     ("Mampir lagi ya.", "Aku tunggu kamu", "di kedai kok.")],
]
# Indeks 10..12: pagi kedai, siang plaza pusat, Minggu barat.
SARI_JADWAL = [
    ("Pagi! Kedai", "sudah buka nih.", "Mau beli apa?"),
    ("Siang! Aku lagi", "jalan sebentar.", "Kedai istirahat."),
    ("Hari ini libur.", "Aku santai aja", "di sini ya."),
]
SARI_HADIAH = [
    ("Wah favoritku!", "Makasih banyak", "senang banget."),
    ("Wah makasih ya!", "Ini kepakai", "banget kok."),
    ("Eh jangan ya.", "Obat itu bukan", "buat hadiah."),
    ("Alatmu simpan", "aja ya. Itu", "buat kerja kok."),
    ("Kalau mau kasih", "hadiah pilih", "itemnya dulu ya."),
    ("Hadiah hari ini", "sudah cukup.", "Makasih ya."),
]
# Indeks 7..10 hasil jualan sesudah pilihan YA/TIDAK.
SARI_JUALAN = [
    ("Makasih ya!", "Benihnya sudah", "di tas kamu."),
    ("Uangmu kurang", "nih. Nanti aja", "ya tidak apa."),
    ("Tas atau stokmu", "penuh nih.", "Kosongkan dulu."),
    ("Oke santai aja.", "Lihat dulu aja", "juga boleh kok."),
]

RAKA_LEVEL = [
    [("Halo! Aku Raka.", "Aku jaga kios", "pakan di kota."),
     ("Baru lihat kamu", "di kota nih.", "Salam kenal ya.")],
    [("Ketemu lagi!", "Hewanmu sehat", "semua kan?"),
     ("Pagi di kota", "enak ya udaranya", "sejuk banget.")],
    [("Sudah kasih", "makan hewanmu?", "Jangan telat ya."),
     ("Butuh pakan?", "Tanya aku aja.", "Siap bantu kok.")],
    [("Ngobrol denganmu", "selalu nyambung.", "Makasih ya."),
     ("Kamu perhatian", "banget sama", "hewanmu ya.")],
    [("Kota ini makin", "seru sejak kamu", "sering mampir."),
     ("Jalan bareng yuk", "keliling kota.", "Janji lho.")],
]
# Indeks 10..12: pagi utara, siang barat, Minggu plaza pusat.
RAKA_JADWAL = [
    ("Pagi! Aku lagi", "cek kios utara.", "Semangat ya."),
    ("Siang! Aku lagi", "di barat kota.", "Santai dulu ya."),
    ("Hari ini libur.", "Aku main di", "plaza aja ya."),
]
RAKA_HADIAH = [
    ("Nah ini dia!", "Pakan favoritku", "buat hewan kota."),
    ("Wah makasih ya!", "Ini kepakai", "banget kok."),
    ("Eh jangan ya.", "Obat itu bukan", "buat hadiah."),
    ("Alatmu simpan", "aja ya. Itu", "buat kerja kok."),
    ("Kalau mau kasih", "hadiah pilih", "itemnya dulu ya."),
    ("Hadiah hari ini", "sudah cukup.", "Makasih ya."),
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
        else:
            raise ValueError(f"karakter tidak ada di font: {ch!r}")
    return kode


def halaman(baris1, baris2, penutup, callback, pilihan=False):
    """Satu halaman 43 byte. pilihan=True: header pilihan YA/TIDAK
    pola pesan tidur asli (byte0=1, target 0/0 = callback yang
    mengalihkan halaman, kursor $40 kiri dan $4A kanan di baris
    kedua sebelum teks YA/TIDAK)."""
    def db(data):
        return "    db " + ",".join(f"${b:02X}" for b in data)
    if pilihan:
        kepala = ["    db $01,$00,$00,$40,$4A,$00",
                  f"    dw {callback}",
                  "    db $00,$00"]
    else:
        kepala = ["    db $00,$00,$00,$00,$00,$00",
                  f"    dw {callback}",
                  "    db $00,$00"]
    return kepala + [db(encode(baris1)), db(encode(baris2)),
                     f"    db ${penutup:02X}"]


def dua_halaman(label, isi, callback):
    l2, p2a, p2b = isi
    return (halaman(label, l2, 0xFE, callback)
            + halaman(p2a, p2b, 0xFF, callback))


def berkas_a(nama, label, level, jadwal, callback):
    baris = [f"; Dialog {nama} A (level + jadwal) — DIHASILKAN",
             "; tools/dialog_kota_tahap6.py, jangan edit manual.",
             "; Indeks satuan 86 byte: 0..9 level hati, 10..12 jadwal."]
    for lv, varian in enumerate(level):
        for v, isi in enumerate(varian):
            baris.append(f"    ; hati level {lv} varian {v}")
            baris += dua_halaman(f"{label}  Hati {lv}", isi, callback)
    for i, isi in enumerate(jadwal):
        baris.append(f"    ; jadwal {i}")
        baris += dua_halaman(label, isi, callback)
    return baris


def berkas_b(nama, label, hadiah, callback, jualan=None,
             callback_beli=None):
    baris = [f"; Dialog {nama} B (hadiah"
             + (" + jualan" if jualan else "")
             + ") — DIHASILKAN",
             "; tools/dialog_kota_tahap6.py, jangan edit manual.",
             "; Indeks satuan 86 byte: 0..5 hadiah"
             + (", 6 tawaran beli, 7..10 hasil jualan." if jualan
                else ".")]
    for i, isi in enumerate(hadiah):
        baris.append(f"    ; hadiah {i}")
        baris += dua_halaman(label, isi, callback)
    if jualan:
        baris.append("    ; tawaran beli benih wortel 200G")
        baris += halaman(label, "Benih wortelnya", 0xFE, callback)
        baris += halaman("200G. Beli ya?", " YA        TIDAK",
                         0xFE, callback_beli, pilihan=True)
        for i, isi in enumerate(jualan):
            baris.append(f"    ; hasil jualan {i}")
            baris += dua_halaman(label, isi, callback)
    return baris


def tulis(nama_file, baris, satuan):
    (SRC / nama_file).write_text("\n".join(baris) + "\n")
    print(f"{nama_file} ditulis ({satuan} satuan, {satuan * 86} byte)")


def main():
    tulis("dialog_kota_tahap6_sari_a.inc",
          berkas_a("Sari", "SARI", SARI_LEVEL, SARI_JADWAL,
                   "CallbackSariA"), 13)
    tulis("dialog_kota_tahap6_sari_b.inc",
          berkas_b("Sari", "SARI", SARI_HADIAH, "CallbackSariB",
                   SARI_JUALAN, "CallbackSariBeli"), 11)
    tulis("dialog_kota_tahap6_raka_a.inc",
          berkas_a("Raka", "RAKA", RAKA_LEVEL, RAKA_JADWAL,
                   "CallbackRakaA"), 13)
    tulis("dialog_kota_tahap6_raka_b.inc",
          berkas_b("Raka", "RAKA", RAKA_HADIAH, "CallbackRakaB"), 6)


if __name__ == "__main__":
    main()
