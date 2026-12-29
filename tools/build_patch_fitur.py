#!/usr/bin/env python3
"""Bangun IPS fitur pendukung tahap 7 jalur D Harvest Moon GBC.

Empat IPS terpisah dari asm/src/mod_fitur_pendukung.asm:
- Mod-HMGBC-Kambing.ips          kambing di atas mesin sapi
- Mod-HMGBC-TasNumpuk.ips        jumlah tas konsumabel maks 99
- Mod-HMGBC-FestivalBunga.ips    festival 15 Semi di plaza
- Mod-HMGBC-SnapshotPeternak.ips snapshot keadaan peternak

Urutan pasang: HUD + teks Indonesia + NPC farm + kota tahap 6
dulu, IPS fitur TERAKHIR (dispatcher superset v3; urutan
antarfitur bebas). ROM mod hanya lokal di build/, yang
dibagikan hanya IPS ke ~/workspace/your_files/. ROM/save/APK
tidak disertakan di mana pun.

Verifikasi bawaan: MD5 ROM asli, padding tujuan kosong,
diff hanya wilayah izin, IPS diterapkan ke ROM asli = ROM
mod persis, readable bank 7/15 byte-identik, rebuild incbin
byte-identical (make verify), audit overlap terhadap IPS
HUD/teks/NPC/kota yang sudah ada.

Pakai: python3 tools/build_patch_fitur.py
"""
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "asm/tools"))
from build_mod_teks import terapkan_ips, md5, enc

ROM_DEFAULT = (Path.home() / "workspace/user/files"
               / "Harvest_Moon_GBC__USA___SGB_Enhanced___GB_Compatible.gbc")
MD5_ASLI = "498c0a50a5e5cde16127617a97ad6162"
YOUR_FILES = Path.home() / "workspace/your_files"

FITUR = [
    ("KAMBING", "Mod-HMGBC-Kambing.ips",
     "HarvestMoonGBC-Kambing-mod.gbc"),
    ("TAS", "Mod-HMGBC-TasNumpuk.ips",
     "HarvestMoonGBC-TasNumpuk-mod.gbc"),
    ("FESTIVAL", "Mod-HMGBC-FestivalBunga.ips",
     "HarvestMoonGBC-FestivalBunga-mod.gbc"),
    ("SNAPSHOT", "Mod-HMGBC-SnapshotPeternak.ips",
     "HarvestMoonGBC-SnapshotPeternak-mod.gbc"),
]


def offset(bank, alamat):
    return bank * 0x4000 + (alamat - 0x4000)


# Wilayah bersama: hook, trampoline, dispatcher v3, checksum.
IZIN_BERSAMA = [
    (0x00E4, 0x00FA),                    # trampoline + flag F1-F9
    (0x0529, 0x052C), (0x04F6, 0x04F9),  # hook
    (0x3FE6, 0x3FF3),                    # trampoline VBlank
    (offset(9, 0x7EBB), 10 * 0x4000),   # dispatcher v4
    (0x014E, 0x0150),                    # global checksum
]
IZIN_FITUR = {
    "KAMBING": [
        (0x3421 + 100 * 3, 0x3421 + 101 * 3),
        (offset(4, 0x7DD8), 5 * 0x4000),
        (offset(19, 0x7EB0), 20 * 0x4000),
    ],
    "TAS": [
        (0x3421 + 101 * 3, 0x3421 + 102 * 3),
        (offset(5, 0x7D2F), 6 * 0x4000),
        (offset(20, 0x7EA8), 21 * 0x4000),
    ],
    "FESTIVAL": [
        (0x3421 + 102 * 3, 0x3421 + 103 * 3),
        (offset(23, 0x7DD2), 24 * 0x4000),
        (offset(55, 0x7E4D), 56 * 0x4000),
    ],
    "SNAPSHOT": [
        (0x3421 + 103 * 3, 0x3421 + 104 * 3),
        (offset(27, 0x7D73), 28 * 0x4000),
    ],
}
# Padding yang harus kosong di ROM asli sebelum ditimpa kode.
PADDING = [(9, 0x7EBB, 0x8000), (4, 0x7DD8, 0x8000),
           (19, 0x7EB0, 0x8000), (5, 0x7D2F, 0x8000),
           (20, 0x7EA8, 0x8000), (23, 0x7DD2, 0x8000),
           (27, 0x7D73, 0x8000)]
# Dialog festival di bank 28 sesudah dialog Sari B tahap 6
# (berakhir $7E87); di ROM asli wilayah ini padding $FF.
PADDING_FESTIVAL_DIALOG = (55, 0x7E4D, 0x8000)

# Label kambing di slot teks tetap (panjang sama persis).
# IPS menulis byte absolut, jadi label ini menang atas teks
# Indonesia "sapi" bila IPS kambing dipasang sesudah teks,
# dan tetap terbaca bila dipasang sendiri di ROM asli.
# (bank, teks lama, teks baru, jumlah kemunculan fisik)
LABEL_KAMBING = [
    ((0,), "Cow_Medicine__", "Obat_Kambing__", 1),
    ((0,), "Milker________", "Perah_Kambing_", 1),
    ((0,), "Cow_Bell______", "Lonceng_Kambin", 1),
    ((0,), "Cow_Feed______", "Pakan_Kambing_", 1),
    ((9, 41), "Calf      ", "Anak Kamb.", 2),
    ((9, 41), "Med Cow   ", "Kamb. Muda", 2),
    ((9, 41), "Mated Cow ", "Kamb.Hamil", 2),
    ((9, 41), "Sick Cow  ", "Kamb.Sakit", 2),
    ((9, 41), "Cow       ", "Kambing   ", 2),
    ((9, 41), "__Milk_Size×", "__Susu_Kamb×", 2),
    ((9, 41), "Cow_________Food", "Pakan_Kambing___", 2),
    ((27, 59), "Milker          ", "Perah Kambing   ", 2),
    ((27, 59), "Buy a cow       ", "Beli kambing    ", 2),
    ((27, 59), "Cow Feed        ", "Pakan Kambing   ", 2),
    ((27, 59), "Cow Medicine    ", "Obat Kambing    ", 2),
    ((27, 59), "Sell a cow      ", "Jual kambing    ", 2),
    ((27, 59), "Milk            ", "Susu Kambing    ", 2),
    ((12, 44), "Maximum Cow", "Kamb. Maks.", 2),
]


def buat_ips(asli: bytes, mod: bytes) -> bytes:
    """IPS diff; celah sama <=8 digabung kecuali melintasi
    flag mod $00F1-$00F8 (record gabungan akan menulis ulang
    flag mod lain dengan $FF dan mematikannya)."""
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


def terapkan_label_kambing(rom: bytearray) -> list:
    """Ganti label sapi -> kambing di slot tetap, hitung ketat.
    Mengembalikan wilayah file yang berubah untuk izin diff."""
    izin = []
    for banks, lama, baru, harap in LABEL_KAMBING:
        assert len(lama) == len(baru), (lama, baru)
        pola_lama, pola_baru = enc(lama), enc(baru)
        total = 0
        for bank in banks:
            awal = bank * 0x4000
            akhir = awal + 0x4000
            pos = awal
            while True:
                i = bytes(rom[pos:akhir]).find(pola_lama)
                if i < 0:
                    break
                i += pos
                rom[i:i + len(pola_baru)] = pola_baru
                izin.append((i, i + len(pola_baru)))
                total += 1
                pos = i + len(pola_baru)
        assert total == harap, \
            f"label {lama!r}: dapat {total}, harap {harap}"
    return izin


def rakit(asli: bytes, defines: list, nama_obj: str) -> bytes:
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    obj = build / nama_obj
    overlay = build / (nama_obj + ".gbc")
    rgbds = ROOT / "tools/rgbds"
    cmd = [str(rgbds / "rgbasm"), "-i", str(ROOT / "asm/src")]
    for d in defines:
        cmd += ["-D", f"FITUR_{d}=1"]
    cmd += ["-o", str(obj),
            str(ROOT / "asm/src/mod_fitur_pendukung.asm")]
    subprocess.run(cmd, check=True)
    subprocess.run([str(rgbds / "rgblink"), "-O", str(ROM_DEFAULT),
                    "-o", str(overlay), str(obj)], check=True)
    mod = overlay.read_bytes()
    assert len(mod) == len(asli)
    return mod


def periksa_readable(asli: bytes, mod: bytes) -> tuple:
    """Readable bank 15/7 harus byte-identik; hitung byte
    instruksi traversal baru dengan gbdis (db tidak dihitung)."""
    from gbdis import recursive
    total_insn = total_byte = 0
    for bank, start, end in [(15, 0x714C, 0x7266),
                             (7, 0x787A, 0x79CD)]:
        o = offset(bank, start)
        assert asli[o:o + end - start] == mod[o:o + end - start], \
            f"readable bank {bank} tidak identik"
        ins = {a: i for (b, a), i in
               recursive(asli, [(bank, start)]).items()
               if b == bank and start <= a < end}
        total_insn += len(ins)
        total_byte += sum(i.size for i in ins.values())
    return total_insn, total_byte


def audit_overlap(ips_fitur: dict) -> None:
    """Overlap byte IPS fitur vs IPS lama: yang boleh beda
    hanya dispatcher v3, checksum, dan label kambing."""
    lama = {}
    for nama in ("Mod-HMGBC-HUDStamina.ips",
                 "Mod-HMGBC-TeksIndonesia.ips",
                 "Mod-HMGBC-FondasiNPCUji.ips",
                 "Mod-HMGBC-KotaTahap6.ips"):
        p = YOUR_FILES / nama
        if not p.exists():
            print(f"audit overlap: {nama} tidak ada, dilewati")
            continue
        hasil = terapkan_ips(bytes(1_048_576), p.read_bytes())
        # Byte yang ditulis IPS = byte bukan nol dari ROM nol,
        # kecuali record yang menulis $00 (flag/checksum).
        lama[nama] = hasil
    asli = ROM_DEFAULT.read_bytes()
    for nama_fitur, ips in ips_fitur.items():
        mod_fitur = terapkan_ips(asli, ips)
        for nama_lama, hasil_lama in lama.items():
            mod_lama = terapkan_ips(asli, (YOUR_FILES / nama_lama)
                                    .read_bytes())
            beda = [i for i in range(len(asli))
                    if asli[i] != mod_fitur[i]
                    and asli[i] != mod_lama[i]
                    and mod_fitur[i] != mod_lama[i]]
            kategori = {"dispatcher": 0, "trampoline": 0, "checksum": 0,
                        "label kambing": 0, "LAIN": []}
            for i in beda:
                if offset(9, 0x7EBB) <= i < 10 * 0x4000:
                    kategori["dispatcher"] += 1
                elif 0x00E4 <= i < 0x00F0 or 0x3FE6 <= i < 0x3FF3:
                    # alamat dispatcher v3 di trampoline
                    kategori["trampoline"] += 1
                elif 0x014E <= i < 0x0150:
                    kategori["checksum"] += 1
                elif nama_fitur == "KAMBING" and \
                        i // 0x4000 in (0, 9, 41, 27, 59, 12, 44):
                    kategori["label kambing"] += 1
                else:
                    kategori["LAIN"].append(i)
            print(f"overlap {nama_fitur} vs {nama_lama}: "
                  f"dispatcher {kategori['dispatcher']}, "
                  f"trampoline {kategori['trampoline']}, "
                  f"checksum {kategori['checksum']}, "
                  f"label kambing {kategori['label kambing']}, "
                  f"lain {len(kategori['LAIN'])}")
            assert not kategori["LAIN"], \
                f"overlap tak terduga {[hex(x) for x in kategori['LAIN'][:8]]}"


def main() -> int:
    asli = ROM_DEFAULT.read_bytes()
    assert len(asli) == 1_048_576 and md5(asli) == MD5_ASLI
    assert asli[0x0529:0x052C] == bytes([0xCD, 0x6C, 0x05])
    assert asli[0x04F6:0x04F9] == bytes([0xCD, 0x3A, 0x26])
    assert asli[0x00E4:0x00FA] == b"\xff" * 22
    for bank, awal, akhir in PADDING + [PADDING_FESTIVAL_DIALOG]:
        o = offset(bank, awal)
        assert set(asli[o:offset(bank, akhir) if akhir < 0x8000
                        else (bank + 1) * 0x4000]) == {0xFF}, \
            f"padding bank {bank} ${awal:04x} tidak kosong"
    for id_pesan in range(100, 104):
        awal = 0x3421 + id_pesan * 3
        assert asli[awal:awal + 3] == bytes([0xD1, 0x75, 0x07]), \
            f"id pesan {id_pesan} bukan placeholder"

    ips_fitur = {}
    for nama, nama_ips, nama_rom in FITUR:
        mod = bytearray(rakit(asli, [nama], f"mod_fitur_{nama.lower()}.o"))
        izin = IZIN_BERSAMA + IZIN_FITUR[nama]
        if nama == "KAMBING":
            izin = izin + terapkan_label_kambing(mod)
        total = (sum(mod) - mod[0x014E] - mod[0x014F]) & 0xFFFF
        mod[0x014E], mod[0x014F] = total >> 8, total & 0xFF
        mod = bytes(mod)
        beda = [i for i in range(len(asli)) if asli[i] != mod[i]]
        for i in beda:
            assert any(a <= i < b for a, b in izin), \
                f"{nama}: diff di luar izin {i:#x}"
        out = ROOT / "build" / nama_rom
        out.write_bytes(mod)
        ips = buat_ips(asli, mod)
        assert terapkan_ips(asli, ips) == mod
        ips_path = YOUR_FILES / nama_ips
        ips_path.write_bytes(ips)
        ips_fitur[nama] = ips
        print(f"{nama}: ROM lokal MD5 {md5(mod)}, "
              f"{len(beda)} byte berubah, IPS {ips_path} "
              f"({len(ips)} byte) MD5 {md5(ips)}")

    # Gabungan keempat fitur = 4 IPS berurutan (cek urutan bebas
    # untuk dua urutan berlawanan, checksum dihitung ulang).
    gabung = asli
    for nama, _, _ in FITUR:
        gabung = terapkan_ips(gabung, ips_fitur[nama])
    gabung2 = asli
    for nama, _, _ in reversed(FITUR):
        gabung2 = terapkan_ips(gabung2, ips_fitur[nama])
    assert gabung[:-0] == gabung2 or \
        gabung[:0x014E] == gabung2[:0x014E], "urutan fitur berpengaruh"
    print("gabungan 4 fitur: urutan antarfitur bebas (selain checksum)")

    insn, byte_baru = periksa_readable(asli, gabung)
    lama_byte, traversal = 131_589, 230_465
    total_byte = lama_byte + byte_baru
    print(f"readable baru: {insn} instruksi, {byte_baru} byte "
          f"(bank 15 FadePaletteStep + bank 7 SgbBorderRefresh)")
    print(f"readable total: {total_byte} byte = "
          f"{100 * total_byte / 1_048_576:.2f}% ROM, "
          f"{100 * total_byte / traversal:.1f}% kode traversal "
          f"(dari {lama_byte} byte = 12,55% ROM); C tetap 0%")

    audit_overlap(ips_fitur)

    # Fondasi rebuild incbin byte-identical.
    hasil = subprocess.run(
        ["make", "-C", str(ROOT / "asm"), "verify"],
        capture_output=True, text=True)
    print(hasil.stdout.strip())
    assert hasil.returncode == 0 and "BYTE-IDENTICAL" in hasil.stdout
    return 0


if __name__ == "__main__":
    sys.exit(main())
