#!/usr/bin/env python3
"""Pecah ROM user lokal menjadi build/banks/bank_XX.bin (16 KiB/bank).
File hasil pecahan adalah salinan ROM: hanya lokal, jangan didistribusikan,
sudah masuk .gitignore. Skrip ini tidak menyertakan ROM apa pun."""
import hashlib, os, sys

rom_path, out_dir = sys.argv[1], sys.argv[2]
rom = open(rom_path, "rb").read()
assert len(rom) % 0x4000 == 0, f"ukuran ROM {len(rom)} bukan kelipatan 16 KiB"
os.makedirs(out_dir, exist_ok=True)
for b in range(len(rom) // 0x4000):
    open(os.path.join(out_dir, f"bank_{b:02d}.bin"), "wb").write(rom[b*0x4000:(b+1)*0x4000])
print(f"{len(rom)//0x4000} bank, MD5 {hashlib.md5(rom).hexdigest()}")
