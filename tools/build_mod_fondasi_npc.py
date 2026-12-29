#!/usr/bin/env python3
"""Bangun mod fondasi NPC uji + hati Harvest Moon GBC (USA), tahap 5.

Merakit asm/src/mod_fondasi_npc.asm dengan RGBDS lokal,
men-overlay hasilnya ke ROM asli pemiliknya (rgblink -O),
memperbaiki global checksum, lalu menulis ROM mod lokal + patch
IPS terpisah. ROM mod hanya untuk pemilik ROM asli dan tidak
didistribusikan; yang dibagikan cukup IPS-nya. Hook/trampoline/
dispatcher bersama mod HUD stamina (mod_bersama.inc) identik di
kedua patch + flag per mod, jadi patch ini bisa digabung dengan
patch HUD dan teks Indonesia urutan apa pun (toggle launcher).

Pakai:
    python3 tools/build_mod_fondasi_npc.py [--rom PATH]
        [--out PATH] [--ips PATH]

Verifikasi bawaan: MD5 ROM asli harus cocok, byte hook/padding/
template harus sesuai dugaan, diff hanya di wilayah yang
diizinkan, dan IPS yang diterapkan ke ROM asli harus
menghasilkan ROM mod persis.
"""
import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROM_DEFAULT = (Path.home() / "workspace/user/files"
               / "Harvest_Moon_GBC__USA___SGB_Enhanced___GB_Compatible.gbc")
MD5_ASLI = "498c0a50a5e5cde16127617a97ad6162"
UKURAN_ASLI = 1_048_576


def offset(bank: int, alamat: int) -> int:
    """Offset file untuk alamat CPU di bank switchable."""
    return bank * 0x4000 + (alamat - 0x4000)


# Wilayah file yang boleh berubah: (awal, akhir eksklusif, nama).
WILAYAH_IZIN = [
    (0x00E4, 0x00F1, "trampoline bersama bank 0"),
    (0x00F2, 0x00F3, "flag mod NPC"),
    (0x0529, 0x052C, "hook call ModeVBlankDispatch"),
    (0x04F6, 0x04F9, "hook call SoundUpdate di VBlankHandler"),
    (0x3FE6, 0x3FF3, "trampoline VBlank akhir bank 0"),
    (0x3421 + 11 * 3, 0x3421 + 11 * 3 + 3, "entri tabel pesan id 11"),
    (offset(9, 0x7700), 10 * 0x4000, "dialog NPC + dispatcher v4 bank 9"),
    (offset(17, 0x5295), offset(17, 0x5297), "sel NPC atas template farm"),
    (offset(17, 0x52B5), offset(17, 0x52B7), "sel NPC template farm"),
    (offset(17, 0x52CB), offset(17, 0x52D5), "pagar area uji template farm"),
    (offset(41, 0x7600), offset(41, 0x7C99), "kode NPC bank 41"),
    (offset(39, 0x7E69), 40 * 0x4000, "sprite jalan farm bank 39"),
    (offset(42, 0x7EB3), 43 * 0x4000, "salin tile jalan farm bank 42"),
    (offset(43, 0x7E77), 44 * 0x4000, "gerak jalan farm bank 43"),
    (offset(44, 0x7EA8), 45 * 0x4000, "helper jalan farm bank 44"),
    (0x014E, 0x0150, "global checksum"),
]


def md5(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def buat_ips(asli: bytes, mod: bytes) -> bytes:
    """Patch IPS standar dari diff asli->mod (tanpa RLE)."""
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
            # Jangan gabung celah yang melintasi byte flag mod
            # ($00F1 HUD / $00F2 NPC): record gabungan akan menulis
            # ulang flag mod lain dengan $FF dan mematikannya saat
            # kedua patch diterapkan berurutan.
            if (j < n and asli[j] != mod[j] and j - i <= 8
                    and not any(i <= f < j for f in range(0x00F1, 0x00FA))):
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


def terapkan_ips(asli: bytes, ips: bytes) -> bytes:
    assert ips[:5] == b"PATCH" and ips[-3:] == b"EOF"
    out = bytearray(asli)
    i = 5
    while i < len(ips) - 3:
        off = int.from_bytes(ips[i:i + 3], "big")
        ukuran = int.from_bytes(ips[i + 3:i + 5], "big")
        i += 5
        if ukuran == 0:  # record RLE
            ukuran = int.from_bytes(ips[i:i + 2], "big")
            out[off:off + ukuran] = bytes([ips[i + 2]]) * ukuran
            i += 3
        else:
            out[off:off + ukuran] = ips[i:i + ukuran]
            i += ukuran
    return bytes(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rom", type=Path, default=ROM_DEFAULT)
    ap.add_argument("--out", type=Path,
                    default=ROOT / "build/HarvestMoonGBC-FondasiNPCUji-mod.gbc")
    ap.add_argument("--ips", type=Path,
                    default=Path.home() / "workspace/your_files"
                    / "Mod-HMGBC-FondasiNPCUji.ips")
    args = ap.parse_args()

    asli = args.rom.read_bytes()
    if len(asli) != UKURAN_ASLI or md5(asli) != MD5_ASLI:
        print(f"ROM tidak cocok: ukuran {len(asli)}, MD5 {md5(asli)}")
        print(f"Patch ini hanya untuk ROM MD5 {MD5_ASLI}.")
        return 1

    # Pastikan dugaan alamat masih benar sebelum menimpa apa pun.
    assert asli[0x0529:0x052C] == bytes([0xCD, 0x6C, 0x05]), \
        "hook ModeVBlankDispatch berubah"
    assert asli[0x04F6:0x04F9] == bytes([0xCD, 0x3A, 0x26]), \
        "hook SoundUpdate berubah"
    assert asli[0x3FE6:0x3FF3] == b"\xff" * 13, \
        "padding trampoline VBlank tidak kosong"
    assert asli[0x00E4:0x00F3] == b"\xff" * 15, "padding trampoline/flag tidak kosong"
    awal_disp = offset(9, 0x7600)
    assert asli[awal_disp:awal_disp + 0x100] == b"\xff" * 0x100, \
        "padding dispatcher bank 9 tidak kosong"
    # Entri tabel pesan id 11 asli harus sampah yang dikenal.
    assert asli[0x3442:0x3445] == bytes([0x86, 0x47, 0x07]), \
        asli[0x3442:0x3445].hex()
    awal_dialog = offset(9, 0x7700)
    assert asli[awal_dialog:10 * 0x4000] == b"\xff" * (10 * 0x4000 - awal_dialog), \
        "padding dialog bank 9 tidak kosong"
    awal_kode = offset(41, 0x7600)
    assert asli[awal_kode:awal_kode + 0x400] == b"\xff" * 0x400, \
        "padding bank 41 tidak kosong"
    # Sel template farm yang akan diubah harus berisi nilai aslinya:
    # sel NPC kosong, pagar menggantikan tanah/jalan kosong.
    assert asli[offset(17, 0x5295):offset(17, 0x5297)] == b"\x10\x00"
    assert asli[offset(17, 0x52B5):offset(17, 0x52B7)] == b"\x00\x00"
    for alamat in (0x52CB, 0x52CD, 0x52D1, 0x52D3):
        sel = asli[offset(17, alamat):offset(17, alamat) + 2]
        assert sel in (b"\x00\x00", b"\x10\x00"), (hex(alamat), sel.hex())

    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    obj = build / "mod_fondasi_npc.o"
    rgbds = ROOT / "tools/rgbds"
    subprocess.run([str(rgbds / "rgbasm"), "-i", str(ROOT / "asm/src"),
                    "-o", str(obj),
                    str(ROOT / "asm/src/mod_fondasi_npc.asm")], check=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(rgbds / "rgblink"), "-O", str(args.rom),
                    "-o", str(args.out), str(obj)], check=True)

    mod = bytearray(args.out.read_bytes())
    assert len(mod) == UKURAN_ASLI, f"ukuran ROM mod {len(mod)}"

    total = (sum(mod) - mod[0x014E] - mod[0x014F]) & 0xFFFF
    mod[0x014E] = total >> 8
    mod[0x014F] = total & 0xFF
    mod = bytes(mod)
    args.out.write_bytes(mod)

    beda = [i for i in range(UKURAN_ASLI) if asli[i] != mod[i]]
    for i in beda:
        if not any(a <= i < b for a, b, _ in WILAYAH_IZIN):
            print(f"diff di luar wilayah izin: offset {i:#x}")
            return 1
    rentang = []
    for i in beda:
        if rentang and i == rentang[-1][1]:
            rentang[-1][1] = i + 1
        else:
            rentang.append([i, i + 1])
    print(f"ROM mod : {args.out}")
    print(f"MD5 mod : {md5(mod)}")
    print(f"Byte berubah: {len(beda)} dalam {len(rentang)} rentang")
    for a, b in rentang:
        nama = next(n for x, y, n in WILAYAH_IZIN if x <= a < y)
        print(f"  {a:#08x}..{b - 1:#08x} ({b - a} byte) {nama}")

    ips = buat_ips(asli, mod)
    args.ips.parent.mkdir(parents=True, exist_ok=True)
    args.ips.write_bytes(ips)
    assert terapkan_ips(asli, ips) == mod, "IPS tidak menghasilkan ROM mod"
    print(f"IPS     : {args.ips} ({len(ips)} byte, terverifikasi = ROM mod)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
