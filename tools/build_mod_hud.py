#!/usr/bin/env python3
"""Bangun mod HUD stamina Harvest Moon GBC (USA) dari ROM pemiliknya.

Merakit asm/src/mod_hud_stamina.asm dengan RGBDS lokal, men-overlay
hasilnya ke ROM asli (rgblink -O), memperbaiki global checksum,
lalu menulis ROM mod lokal + patch IPS. ROM mod hanya untuk pemilik
ROM asli dan tidak didistribusikan; yang dibagikan cukup IPS-nya.

Pakai:
    python3 tools/build_mod_hud.py [--rom PATH] [--out PATH] [--ips PATH]

Default: ROM di ~/workspace/user/files/, ROM mod di build/ proyek,
IPS di ~/workspace/your_files/Mod-HMGBC-HUDStamina.ips.
Verifikasi bawaan: MD5 ROM asli harus cocok, byte hook/padding harus
sesuai dugaan, diff hanya di wilayah yang diizinkan, dan IPS yang
diterapkan ke ROM asli harus menghasilkan ROM mod persis.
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

# Wilayah file yang boleh berubah: (awal, akhir eksklusif, nama).
# Trampoline di padding bank 0, hook call DMA, kode mod di padding
# akhir bank 32 (offset file 32*0x4000 + ($7200-$4000)), checksum global.
WILAYAH_IZIN = [
    (0x00E4, 0x00F1, "trampoline bersama bank 0"),
    (0x00F1, 0x00F2, "flag mod HUD"),
    (0x0529, 0x052C, "hook call ModeVBlankDispatch"),
    (0x04F6, 0x04F9, "hook call SoundUpdate di VBlankHandler"),
    (0x3FE6, 0x3FF3, "trampoline VBlank akhir bank 0"),
    (9 * 0x4000 + 0x3600, 9 * 0x4000 + 0x3700, "dispatcher bersama bank 9"),
    (32 * 0x4000 + 0x3200, 33 * 0x4000, "kode mod bank 32"),
    (0x014E, 0x0150, "global checksum"),
]


def md5(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def buat_ips(asli: bytes, mod: bytes) -> bytes:
    """Patch IPS standar dari diff asli->mod (tanpa RLE, cukup kecil)."""
    out = bytearray(b"PATCH")
    i, n = 0, len(asli)
    while i < n:
        if asli[i] == mod[i]:
            i += 1
            continue
        awal = i
        while i < n and asli[i] != mod[i]:
            i += 1
        # Gabung celah sama <= 8 byte supaya record tidak pecah-pecah.
        while True:
            j = i
            while j < n and asli[j] == mod[j] and j - i <= 8:
                j += 1
            # Jangan gabung celah yang melintasi byte flag mod
            # ($00F1 HUD / $00F2 NPC): record gabungan akan menulis
            # ulang flag mod lain dengan $FF dan mematikannya saat
            # kedua patch diterapkan berurutan.
            if (j < n and asli[j] != mod[j] and j - i <= 8
                    and not any(i <= f < j for f in (0x00F1, 0x00F2))):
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
        offset = int.from_bytes(ips[i:i + 3], "big")
        ukuran = int.from_bytes(ips[i + 3:i + 5], "big")
        i += 5
        if ukuran == 0:  # record RLE
            ukuran = int.from_bytes(ips[i:i + 2], "big")
            out[offset:offset + ukuran] = bytes([ips[i + 2]]) * ukuran
            i += 3
        else:
            out[offset:offset + ukuran] = ips[i:i + ukuran]
            i += ukuran
    return bytes(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rom", type=Path, default=ROM_DEFAULT)
    ap.add_argument("--out", type=Path,
                    default=ROOT / "build/HarvestMoonGBC-HUDStamina-mod.gbc")
    ap.add_argument("--ips", type=Path,
                    default=Path.home() / "workspace/your_files/Mod-HMGBC-HUDStamina.ips")
    args = ap.parse_args()

    asli = args.rom.read_bytes()
    if len(asli) != UKURAN_ASLI or md5(asli) != MD5_ASLI:
        print(f"ROM tidak cocok: ukuran {len(asli)}, MD5 {md5(asli)}")
        print(f"Mod ini hanya untuk ROM MD5 {MD5_ASLI}.")
        return 1

    # Pastikan dugaan alamat masih benar sebelum menimpa apa pun.
    assert asli[0x0529:0x052C] == bytes([0xCD, 0x6C, 0x05]), \
        "hook ModeVBlankDispatch berubah"
    assert asli[0x04F6:0x04F9] == bytes([0xCD, 0x3A, 0x26]), \
        "hook SoundUpdate berubah"
    assert asli[0x3FE6:0x3FF3] == b"\xff" * 13, \
        "padding trampoline VBlank tidak kosong"
    assert asli[0x00E4:0x00F3] == b"\xff" * 15, "padding trampoline/flag tidak kosong"
    awal_disp = 9 * 0x4000 + 0x3600
    assert asli[awal_disp:awal_disp + 0x100] == b"\xff" * 0x100, \
        "padding dispatcher bank 9 tidak kosong"
    awal_mod = 32 * 0x4000 + 0x3200
    assert asli[awal_mod:awal_mod + 0x400] == b"\xff" * 0x400, \
        "padding bank 32 tidak kosong"

    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    obj = build / "mod_hud_stamina.o"
    rgbds = ROOT / "tools/rgbds"
    subprocess.run([str(rgbds / "rgbasm"), "-i", str(ROOT / "asm/src"),
                    "-o", str(obj),
                    str(ROOT / "asm/src/mod_hud_stamina.asm")], check=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(rgbds / "rgblink"), "-O", str(args.rom),
                    "-o", str(args.out), str(obj)], check=True)

    mod = bytearray(args.out.read_bytes())
    assert len(mod) == UKURAN_ASLI, f"ukuran ROM mod {len(mod)}"

    # Global checksum: jumlah semua byte kecuali dua byte checksum itu.
    total = (sum(mod) - mod[0x014E] - mod[0x014F]) & 0xFFFF
    mod[0x014E] = total >> 8
    mod[0x014F] = total & 0xFF
    mod = bytes(mod)
    args.out.write_bytes(mod)

    # Diff hanya boleh di wilayah izin; laporkan rentangnya.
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
    # Verifikasi: IPS diterapkan ke ROM asli = ROM mod persis.
    assert terapkan_ips(asli, ips) == mod, "IPS tidak menghasilkan ROM mod"
    print(f"IPS     : {args.ips} ({len(ips)} byte, terverifikasi = ROM mod)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
