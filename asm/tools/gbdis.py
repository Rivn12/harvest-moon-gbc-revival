#!/usr/bin/env python3
"""
Disassembler Game Boy (SM83) mandiri, ditulis untuk proyek ini.
Bukan salinan mgbdis/repo komunitas: tabel opcode dibangun dari pola
reguler instruksi SM83 (register r, pasangan rp, kondisi cc, ALU).

Mode:
  gbdis.py ROM --bank 0 --start 0x150 --end 0x4000   # linear sweep
  gbdis.py ROM --recursive                          # traversal dari entry+vektor
  gbdis.py ROM --stats                              # ringkasan JSON
ROM hanya dibaca lokal; output tidak menyertakan ROM.
"""
import argparse, json, sys
from collections import Counter, defaultdict, deque

R = ["b", "c", "d", "e", "h", "l", "[hl]", "a"]
RP = ["bc", "de", "hl", "sp"]
RP2 = ["bc", "de", "hl", "af"]
CC = ["nz", "z", "nc", "c"]
ALU = ["add", "adc", "sub", "sbc", "and", "xor", "or", "cp"]
CBROT = ["rlc", "rrc", "rl", "rr", "sla", "sra", "swap", "srl"]
# opcode ilegal SM83
ILLEGAL = {0xD3, 0xDB, 0xDD, 0xE3, 0xE4, 0xEB, 0xEC, 0xED, 0xF4, 0xFC, 0xFD}

class Insn:
    __slots__ = ("addr", "bank", "data", "text", "kind", "target", "mem")
    def __init__(self, addr, bank, data, text, kind="seq", target=None, mem=None):
        self.addr, self.bank, self.data, self.text = addr, bank, data, text
        self.kind, self.target, self.mem = kind, target, mem  # mem=(addr, is_write)
    @property
    def size(self): return len(self.data)

def decode(rom, bank, addr):
    """Decode 1 instruksi. bank = bank terpetakan di 0x4000-0x7FFF saat ini."""
    off = (addr if addr < 0x4000 else bank * 0x4000 + (addr - 0x4000))
    op = rom[off]
    b1 = rom[off + 1] if off + 1 < len(rom) else 0
    b2 = rom[off + 2] if off + 2 < len(rom) else 0
    imm16 = b1 | (b2 << 8)
    def I(n, text, kind="seq", target=None, mem=None):
        return Insn(addr, bank if addr >= 0x4000 else 0, rom[off:off + n], text, kind, target, mem)
    if op in ILLEGAL:
        return I(1, f"db ${op:02x} ; ilegal", "data")
    if op == 0xCB:
        x, y, z = b1 >> 6, (b1 >> 3) & 7, b1 & 7
        if x == 0: return I(2, f"{CBROT[y]} {R[z]}")
        return I(2, f"{['bit','res','set'][x-1]} {y}, {R[z]}")
    # pola reguler 0x40-0xBF
    if 0x40 <= op <= 0x7F:
        if op == 0x76: return I(1, "halt", "halt")
        return I(1, f"ld {R[(op >> 3) & 7]}, {R[op & 7]}")
    if 0x80 <= op <= 0xBF:
        m = ALU[(op >> 3) & 7]
        return I(1, f"{m} a, {R[op & 7]}" if m in ("add", "adc", "sbc") else f"{m} {R[op & 7]}")
    x, y, z, p, q = op >> 6, (op >> 3) & 7, op & 7, (op >> 4) & 3, (op >> 3) & 1
    if x == 0:
        if z == 0:
            if y == 0: return I(1, "nop")
            if y == 1: return I(3, f"ld [${imm16:04x}], sp", mem=(imm16, True))
            if y == 2: return I(1, "stop", "stop")
            if y == 3:
                t = addr + 2 + (b1 - 256 if b1 >= 128 else b1)
                return I(2, f"jr ${t:04x}", "jr", t)
            t = addr + 2 + (b1 - 256 if b1 >= 128 else b1)
            return I(2, f"jr {CC[y-4]}, ${t:04x}", "jr_cc", t)
        if z == 1:
            if q == 0: return I(3, f"ld {RP[p]}, ${imm16:04x}")
            return I(1, f"add hl, {RP[p]}")
        if z == 2:
            tbl = {0: ("ld [bc], a", None, True), 1: ("ld a, [bc]", None, False),
                   2: ("ld [de], a", None, True), 3: ("ld a, [de]", None, False),
                   4: ("ld [hl+], a", None, True), 5: ("ld a, [hl+]", None, False),
                   6: ("ld [hl-], a", None, True), 7: ("ld a, [hl-]", None, False)}
            return I(1, tbl[y][0])
        if z == 3: return I(1, f"{'dec' if q else 'inc'} {RP[p]}")
        if z == 4: return I(1, f"inc {R[y]}")
        if z == 5: return I(1, f"dec {R[y]}")
        if z == 6: return I(2, f"ld {R[y]}, ${b1:02x}")
        return I(1, ["rlca", "rrca", "rla", "rra", "daa", "cpl", "scf", "ccf"][y])
    if x == 3:
        if z == 0:
            if y < 4: return I(1, f"ret {CC[y]}", "ret_cc")
            if y == 4: return I(2, f"ldh [${0xFF00+b1:04x}], a", mem=(0xFF00 + b1, True))
            if y == 5: return I(2, f"add sp, {b1-256 if b1>=128 else b1}")
            if y == 6: return I(2, f"ldh a, [${0xFF00+b1:04x}]", mem=(0xFF00 + b1, False))
            return I(2, f"ld hl, sp+{b1-256 if b1>=128 else b1}")
        if z == 1:
            if q == 0: return I(1, f"pop {RP2[p]}")
            return I(1, ["ret", "reti", "jp hl", "ld sp, hl"][p],
                     ["ret", "reti", "jp_hl", "seq"][p])
        if z == 2:
            if y < 4: return I(3, f"jp {CC[y]}, ${imm16:04x}", "jp_cc", imm16)
            if y == 4: return I(1, "ldh [c], a", mem=(0xFF00, True))  # $FF00+c
            if y == 5: return I(3, f"ld [${imm16:04x}], a", mem=(imm16, True))
            if y == 6: return I(1, "ldh a, [c]", mem=(0xFF00, False))
            return I(3, f"ld a, [${imm16:04x}]", mem=(imm16, False))
        if z == 3:
            if y == 0: return I(3, f"jp ${imm16:04x}", "jp", imm16)
            if y == 6: return I(1, "di")
            if y == 7: return I(1, "ei")
            return I(1, f"db ${op:02x} ; ilegal", "data")
        if z == 4:
            if y < 4: return I(3, f"call {CC[y]}, ${imm16:04x}", "call_cc", imm16)
            return I(1, f"db ${op:02x} ; ilegal", "data")
        if z == 5:
            if q == 0: return I(1, f"push {RP2[p]}")
            if p == 0: return I(3, f"call ${imm16:04x}", "call", imm16)
            return I(1, f"db ${op:02x} ; ilegal", "data")
        if z == 6:
            m = ALU[y]
            return I(2, f"{m} a, ${b1:02x}" if m in ("add", "adc", "sbc") else f"{m} ${b1:02x}")
        return I(1, f"rst ${y*8:02x}", "rst", y * 8)
    return I(1, f"db ${op:02x}", "data")

def successors(ins):
    """(bank, addr) penerus statis. Bank switchable diasumsikan tetap
    kecuali target <0x4000 (bank 0)."""
    nxt = ins.addr + ins.size
    b = ins.bank
    def S(a):
        # Dari bank 0, lompat ke $4000-$7FFF = bank terpetakan saat runtime
        # (tidak diketahui statis) -> jangan seed sebagai bank 0.
        if ins.addr < 0x4000 and a >= 0x4000: return None
        return (0 if a < 0x4000 else b, a)
    if ins.kind in ("ret", "reti", "jp_hl", "halt", "stop", "data"): return []
    if ins.kind == "jp": return [S(ins.target)] if ins.target < 0x8000 else []
    if ins.kind == "rst" and ins.target in (0x00, 0x08):
        # rst $00/$08: tabel inline sesudah instruksi, BUKAN kode penerus.
        # Dispatcher mem-pop alamat tabel; ret target kembali ke pemanggil rst.
        return [S(ins.target)]
    if ins.kind in ("jp_cc", "jr_cc", "call", "call_cc", "rst"):
        out = [S(nxt)]
        if ins.target is not None and ins.target < 0x8000: out.append(S(ins.target))
        return out
    if ins.kind == "jr": return [S(ins.target)] if ins.target < 0x8000 else []
    if ins.kind == "ret_cc": return [S(nxt)]
    return [S(nxt)] if nxt < 0x8000 else []

def recursive(rom, seeds, cache=None):
    seen, insns, queue = set(), {}, deque(seeds)
    if cache is None: cache = {}
    while queue:
        bank, addr = queue.popleft()
        if (bank, addr) in seen or addr >= 0x8000: continue
        # jangan telan header/logo sebagai kode
        if 0x104 <= addr < 0x150: continue
        ins = cache.get((bank, addr))
        if ins is None:
            ins = decode(rom, bank, addr); cache[(bank, addr)] = ins
        if ins.kind == "data":
            seen.add((bank, addr)); continue
        seen.add((bank, addr)); insns[(bank, addr)] = ins
        for s in successors(ins):
            if s is not None and s not in seen: queue.append(s)
    return insns

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--bank", type=int, default=0)
    ap.add_argument("--start", type=lambda s: int(s, 0), default=0x150)
    ap.add_argument("--end", type=lambda s: int(s, 0), default=0x4000)
    ap.add_argument("--recursive", action="store_true")
    ap.add_argument("--stats", action="store_true")
    a = ap.parse_args()
    rom = open(a.rom, "rb").read()
    if a.stats or a.recursive:
        seeds = [(0, 0x100)] + [(0, v) for v in (0x00, 0x08, 0x10, 0x18, 0x20, 0x28, 0x30, 0x40, 0x48, 0x50, 0x58, 0x60)]
        insns = recursive(rom, seeds)
        per_bank = Counter(); bytes_bank = Counter(); calls = Counter(); memw = Counter()
        for (bank, addr), ins in insns.items():
            per_bank[bank] += 1; bytes_bank[bank] += ins.size
            if ins.kind in ("call", "call_cc", "jp", "jp_cc", "rst") and ins.target is not None:
                calls[(0 if ins.target < 0x4000 else bank, ins.target)] += 1
            if ins.mem and ins.mem[1]: memw[ins.mem[0]] += 1
        if a.stats:
            print(json.dumps({
                "insns": len(insns), "code_bytes": sum(bytes_bank.values()),
                "per_bank_insns": dict(sorted(per_bank.items())),
                "per_bank_bytes": dict(sorted(bytes_bank.items())),
                "call_targets_bank0": {f"{t:04x}": c for (b, t), c in sorted(calls.items()) if b == 0},
                "mem_writes": {f"{t:04x}": c for t, c in sorted(memw.items())},
            }, indent=1))
            return
        for (bank, addr) in sorted(insns):
            ins = insns[(bank, addr)]
            print(f"{bank:02x}:{addr:04x}  {ins.data.hex(' '):<8}  {ins.text}")
        return
    addr = a.start
    while addr < a.end:
        ins = decode(rom, a.bank, addr)
        print(f"{a.bank:02x}:{addr:04x}  {ins.data.hex(' '):<8}  {ins.text}")
        addr += max(1, ins.size)

if __name__ == "__main__":
    main()
