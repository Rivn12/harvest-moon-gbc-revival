#!/usr/bin/env python3
"""Buktikan byte banks_readable.gbc == ROM asli pada tiap rentang
`; RENTANG bank=N awal=$xxxx akhir=$yyyy` di banks_readable.asm.
Di luar rentang = padding $ff, diabaikan."""
import re, sys

rom = open(sys.argv[1], "rb").read()
built = open(sys.argv[2], "rb").read()
src = open(sys.argv[3]).read()
blocks = [(int(b), int(s, 16), int(e, 16)) for b, s, e in
          re.findall(r"; RENTANG bank=(\d+) awal=\$([0-9a-f]+) akhir=\$([0-9a-f]+)", src)]
assert blocks, "tidak ada komentar RENTANG"
ok = True
for bank, start, end in blocks:
    off = bank * 0x4000 + (start - 0x4000)
    same = built[off:off + (end - start)] == rom[off:off + (end - start)]
    print(f"bank {bank:2d} ${start:04x}-${end-1:04x} ({end-start} byte): "
          f"{'IDENTIK' if same else 'BEDA!'}")
    if not same:
        ok = False
        for i in range(end - start):
            if built[off + i] != rom[off + i]:
                print(f"  beda pertama ${start+i:04x}: build "
                      f"${built[off+i]:02x} vs asli ${rom[off+i]:02x}")
                break
print("SEMUA RENTANG IDENTIK" if ok else "ADA PERBEDAAN")
sys.exit(0 if ok else 1)
