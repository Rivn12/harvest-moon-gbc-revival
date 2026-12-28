#!/usr/bin/env python3
"""Buktikan byte readable.gbc == ROM asli pada tiap rentang SECTION
di bank0_readable.asm (di luar rentang = padding $ff, diabaikan)."""
import re, sys

rom = open(sys.argv[1], "rb").read()
built = open(sys.argv[2], "rb").read()
src = open(sys.argv[3]).read()
starts = [int(m, 16) for m in re.findall(r'ROM0\[\$([0-9a-f]+)\]', src)]
# akhir rentang = awal SECTION berikutnya yang lebih besar, atau cari dari
# komentar alamat terakhir; cara aman: bandingkan sampai padding $ff panjang
# yang sama di ROM asli tidak ada — pakai daftar akhir dari make_readable.
# parse daftar blok dari teks make_readable.py (jangan dieksekusi: butuh argv)
blocks = [(int(a, 16), int(b, 16)) for a, b in
          re.findall(r'\((0x[0-9A-Fa-f]+), (0x[0-9A-Fa-f]+), \[', open("tools/make_readable.py").read())]
assert [s for s, _ in blocks] == starts, (blocks, starts)
ok = True
for s, e in blocks:
    same = built[s:e] == rom[s:e]
    print(f"${s:04x}-${e-1:04x} ({e-s} byte): {'IDENTIK' if same else 'BEDA!'}")
    if not same:
        ok = False
        for i in range(s, e):
            if built[i] != rom[i]:
                print(f"  beda pertama ${i:04x}: build ${built[i]:02x} vs asli ${rom[i]:02x}")
                break
print("SEMUA RENTANG IDENTIK" if ok else "ADA PERBEDAAN")
sys.exit(0 if ok else 1)
