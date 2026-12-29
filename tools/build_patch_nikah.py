#!/usr/bin/env python3
"""Bangun patch nikah + anak Harvest Moon GBC (USA) tahap 7 jalur B.

Menghasilkan dialog .inc dari teks di file ini, merakit
asm/src/mod_nikah.asm dengan RGBDS lokal, meng-overlay hasilnya
ke ROM asli pemilik (rgblink -O), memperbaiki global checksum,
lalu menulis ROM mod lokal build/ + IPS
~/workspace/your_files/Mod-HMGBC-Nikah.ips. ROM mod hanya untuk
pemilik ROM asli dan tidak didistribusikan; yang dibagikan
cukup IPS-nya.

Urutan pasang: HUD + teks Indonesia + NPC farm + kota tahap 6,
IPS nikah TERAKHIR (dispatcher superset v3 + flag $00F5).
Lamaran butuh NPC farm tampil; pasangan/anak di rumah jalan
dari lapisan ini sendiri.

Dialog: satuan 2 halaman x 43 byte = 86 byte, kecuali upacara
4 halaman menempati satuan 3+4 grup A.
  Grup A id 94 bank 6 $7D0B: 0 lamaran YA/TIDAK, 1 batal,
    2 ditolak hati kurang, 3 upacara, 5/6/7 pasangan
    pagi/siang/malam.
  Grup B id 95 bank 27 $7D73: 0 pasangan varian, 1 hadiah
    favorit, 2 hadiah diterima, 3 hadiah ditolak/sudah cukup,
    4 umumkan hamil, 5 umumkan lahir, 6 anak.
Bahasa Indonesia natural sopan ringkas, tanpa koma (font game
tidak punya koma; $40 tanda seru). Nama NPC masih placeholder
fondasi, label pasangan tidak mengarang nama.

Pakai: python3 tools/build_patch_nikah.py
"""
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "asm/src"
ROM_DEFAULT = (Path.home() / "workspace/user/files"
               / "Harvest_Moon_GBC__USA___SGB_Enhanced___GB_Compatible.gbc")
MD5_ASLI = "498c0a50a5e5cde16127617a97ad6162"


def offset(bank, alamat):
    return bank * 0x4000 + (alamat - 0x4000)


# (label, baris2 hal1, baris1 hal2, baris2 hal2) per satuan.
GRUP_A = [
    ("MELAMAR", "Kamu mau melamar", "dia pasanganmu?", None),  # pilihan
    ("NPC UJI", "Oke santai aja.", "Tidak buru kok.", "Pikir dulu ya."),
    ("NPC UJI", "Maaf ya hatiku", "belum siap nih.", "Hati penuh dulu."),
    None,  # upacara 4 halaman di bawah
    None,  # lanjutan upacara
    ("PASANGAN", "Pagi! Tidurmu", "nyenyak kan?", "Semangat ya."),
    ("PASANGAN", "Siang! Sudah", "makan belum?", "Istirahat ya."),
    ("PASANGAN", "Malam! Capek ya", "hari ini?", "Tidur yuk."),
]
UPACARA = [
    ("PASANGAN", "Hari bahagia!"),
    ("Kita resmi jadi", "pasangan ya."),
    ("Janji saling", "jaga dan dukung."),
    ("Mulai sekarang", "aku di rumahmu."),
]
GRUP_B = [
    ("PASANGAN", "Ketemu kamu tuh", "hariku ringan.", "Makasih ya."),
    ("PASANGAN", "Wah favoritku!", "Makasih banyak", "senang banget."),
    ("PASANGAN", "Wah makasih ya!", "Ini kepakai", "banget kok."),
    ("PASANGAN", "Makasih ya tapi", "hari ini cukup.", "Simpan aja ya."),
    ("PASANGAN", "Ada kabar baik.", "Aku lagi hamil.", "Doakan sehat ya."),
    ("PASANGAN", "Anak kita lahir!", "Sehat dan lucu.", "Makasih ya."),
    ("ANAK KITA", "Dia senyum terus", "lihat kamu.", "Sayang banget."),
]


def encode(teks):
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


def halaman(baris1, baris2, penutup, callback, pilihan=False):
    """Satu halaman 43 byte; pilihan YA/TIDAK pola pesan tidur
    asli (kursor $40 kiri, $4A kanan, callback mengalihkan)."""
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


def buat_dialog_a():
    baris = ["; Dialog nikah grup A id 94 — DIHASILKAN",
             "; tools/build_patch_nikah.py, jangan edit manual.",
             "; Satuan 86 byte: 0 lamaran, 1 batal, 2 ditolak,",
             "; 3 upacara 4 halaman, 5/6/7 pasangan waktu."]
    for i, isi in enumerate(GRUP_A):
        if i == 0:
            label, l2, p2a, _ = isi
            baris.append("    ; satuan 0 lamaran YA/TIDAK")
            baris += halaman(label, l2, 0xFE, "CallbackNikahA")
            baris += halaman(p2a, " YA        TIDAK", 0xFE,
                             "CallbackLamaranStub", pilihan=True)
        elif i == 3:
            baris.append("    ; satuan 3-4 upacara 4 halaman")
            for j, (b1, b2) in enumerate(UPACARA):
                penutup = 0xFF if j == len(UPACARA) - 1 else 0xFE
                baris += halaman(b1, b2, penutup, "CallbackNikahA")
        elif i == 4:
            continue
        else:
            label, l2, p2a, p2b = isi
            baris.append(f"    ; satuan {i}")
            baris += halaman(label, l2, 0xFE, "CallbackNikahA")
            baris += halaman(p2a, p2b, 0xFF, "CallbackNikahA")
    return baris


def buat_dialog_b():
    baris = ["; Dialog nikah grup B id 95 — DIHASILKAN",
             "; tools/build_patch_nikah.py, jangan edit manual.",
             "; Satuan 86 byte: 0 varian, 1 favorit, 2 diterima,",
             "; 3 ditolak, 4 hamil, 5 lahir, 6 anak."]
    for i, (label, l2, p2a, p2b) in enumerate(GRUP_B):
        baris.append(f"    ; satuan {i}")
        baris += halaman(label, l2, 0xFE, "CallbackNikahB")
        baris += halaman(p2a, p2b, 0xFF, "CallbackNikahB")
    return baris


def md5(data):
    return hashlib.md5(data).hexdigest()


def buat_ips(asli, mod):
    """IPS diff; celah sama <=8 byte digabung kecuali melintasi
    flag mod $00F1-$00F5 (record gabungan menulis ulang flag
    mod lain dengan $FF dan mematikannya)."""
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


def terapkan_ips(asli, ips):
    assert ips[:5] == b"PATCH" and ips[-3:] == b"EOF"
    out = bytearray(asli)
    i = 5
    while i < len(ips) - 3:
        awal = int.from_bytes(ips[i:i + 3], "big")
        ukuran = int.from_bytes(ips[i + 3:i + 5], "big")
        i += 5
        if ukuran == 0:
            ukuran = int.from_bytes(ips[i:i + 2], "big")
            out[awal:awal + ukuran] = bytes([ips[i + 2]]) * ukuran
            i += 3
        else:
            out[awal:awal + ukuran] = ips[i:i + ukuran]
            i += ukuran
    return bytes(out)


# Wilayah file yang boleh berubah.
IZIN = [
    (0x00E4, 0x00F1, "trampoline append bank 0"),
    (0x00F5, 0x00F6, "flag nikah"),
    (0x0529, 0x052C, "hook append"),
    (0x04F6, 0x04F9, "hook VBlank"),
    (0x3FE6, 0x3FF3, "trampoline VBlank"),
    (0x3421 + 104 * 3, 0x3421 + 106 * 3, "tabel pesan id 104-105"),
    (offset(9, 0x7EBB), 10 * 0x4000, "dispatcher v4 bank 9"),
    (offset(41, 0x7C99), 42 * 0x4000, "kode gambar bank 41"),
    (offset(63, 0x7D75), 64 * 0x4000, "kode interaksi bank 63"),
    (offset(6, 0x7D0B), 7 * 0x4000, "dialog grup A bank 6"),
    (offset(59, 0x7D73), 60 * 0x4000, "dialog grup B bank 59"),
    (offset(7, 0x7EEC), 8 * 0x4000, "gerak pasangan bank 7"),
    (offset(52, 0x7EC2), 53 * 0x4000, "gerak anak bank 52"),
    (offset(16, 0x7F08), 17 * 0x4000, "helper rumah bank 16"),
    (offset(60, 0x7F33), 61 * 0x4000, "dorong rumah bank 60"),
    (offset(61, 0x7DE3), 62 * 0x4000, "sprite jalan pasangan bank 61"),
    (offset(37, 0x7E5B), 38 * 0x4000, "sprite jalan anak bank 37"),
    (offset(31, 0x7D91), 32 * 0x4000, "interaksi rumah bank 31"),
    (offset(51, 0x7F14), 52 * 0x4000, "waypoint rumah bank 51"),
    (0x014E, 0x0150, "global checksum"),
]


def main():
    asli = ROM_DEFAULT.read_bytes()
    assert len(asli) == 1_048_576 and md5(asli) == MD5_ASLI
    # Dugaan byte asli situs patch harus benar.
    assert asli[0x0529:0x052C] == bytes([0xCD, 0x6C, 0x05])
    assert asli[0x04F6:0x04F9] == bytes([0xCD, 0x3A, 0x26])
    assert asli[0x00E4:0x0100] == b"\xff" * 28
    for id_pesan in (104, 105):
        awal = 0x3421 + id_pesan * 3
        assert asli[awal:awal + 3] == bytes([0xD1, 0x75, 0x07]), \
            f"id pesan {id_pesan} bukan placeholder"
    for bank, alamat in [(9, 0x7EBB), (41, 0x7C99), (63, 0x7D75),
                         (6, 0x7D0B), (59, 0x7D73),
                         (31, 0x7D91)]:
        awal = offset(bank, alamat)
        assert set(asli[awal:(bank + 1) * 0x4000]) == {0xFF}, \
            f"padding bank {bank} {alamat:#x} tidak kosong"
    # Hasilkan dialog .inc lalu rakit + overlay.
    (SRC / "dialog_nikah_a.inc").write_text(
        "\n".join(buat_dialog_a()) + "\n")
    (SRC / "dialog_nikah_b.inc").write_text(
        "\n".join(buat_dialog_b()) + "\n")
    print("dialog_nikah_a.inc + dialog_nikah_b.inc ditulis")
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    obj = build / "mod_nikah.o"
    overlay = build / "HarvestMoonGBC-Nikah-overlay.gbc"
    rgbds = ROOT / "tools/rgbds"
    subprocess.run([str(rgbds / "rgbasm"), "-i", str(SRC),
                    "-o", str(obj), str(SRC / "mod_nikah.asm")],
                   check=True)
    subprocess.run([str(rgbds / "rgblink"), "-O", str(ROM_DEFAULT),
                    "-o", str(overlay), str(obj)], check=True)
    mod = bytearray(overlay.read_bytes())
    assert len(mod) == len(asli)
    total = (sum(mod) - mod[0x014E] - mod[0x014F]) & 0xFFFF
    mod[0x014E], mod[0x014F] = total >> 8, total & 0xFF
    mod = bytes(mod)
    beda = [i for i in range(len(asli)) if asli[i] != mod[i]]
    for i in beda:
        assert any(a <= i < b for a, b, _ in IZIN), \
            f"diff di luar izin {i:#x}"
    # Ukuran tiap bagian dari diff (buat laporan integrasi).
    for awal, akhir, nama in IZIN:
        n = sum(1 for i in beda if awal <= i < akhir)
        if n:
            print(f"  {nama}: {n} byte berubah")
    out = build / "HarvestMoonGBC-Nikah-mod.gbc"
    out.write_bytes(mod)
    ips = buat_ips(asli, mod)
    assert terapkan_ips(asli, ips) == mod
    ips_path = Path.home() / "workspace/your_files/Mod-HMGBC-Nikah.ips"
    ips_path.write_bytes(ips)
    print(f"ROM mod lokal: {out} MD5 {md5(mod)}")
    print(f"byte berubah: {len(beda)}")
    print(f"IPS: {ips_path} ({len(ips)} byte) MD5 {md5(ips)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
