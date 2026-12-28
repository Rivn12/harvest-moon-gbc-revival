#!/usr/bin/env python3
"""Hasilkan src/banks.asm: SECTION ROMX incbin per bank 1..N-1."""
import glob, sys
n = len(glob.glob("build/banks/bank_*.bin"))
with open(sys.argv[1], "w") as f:
    for b in range(1, n):
        f.write(f'SECTION "bank{b:02x}", ROMX[$4000], BANK[{b}]\n')
        f.write(f'    incbin "build/banks/bank_{b:02d}.bin"\n\n')
print(f"{n-1} section bank switchable")
