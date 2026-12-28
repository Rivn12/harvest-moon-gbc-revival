#!/usr/bin/env python3
"""
Analisis traversal Harvest Moon GBC (USA) — RE mandiri dari ROM user lokal.

Ekspansi seed iteratif:
 1. entry $0100 + vektor rst/interrupt bank 0.
 2. Tabel inline rst $00 (entri 2 byte) & rst $08 (entri 3 byte: alamat+bank),
    dibaca selama entri masuk akal (alamat $0150-$7FFF, bank <= 63,
    alamat <$4000 hanya bank 0), maks 128 entri.
 3. Pola far-call langsung: ld h/l,imm + ld a,bank + call $217f.
 4. Pola switch+call: ld a,bank + ld [$2100],a + call $4000-$7FFF.
 5. Tabel handler STAT $3345 (42 entri, diindeks mode $c0a7) — ditemukan manual.
Hasil: disassembly/bank_XX.asm (kode terjangkau + db untuk sisanya,
label otomatis) dan disassembly/stats.json. ROM tidak disalin ke output;
byte db di listing adalah representasi disassembly, bukan file ROM.
"""
import json, os, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gbdis import decode, recursive

ROM_PATH = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else "disassembly"
rom = open(ROM_PATH, "rb").read()
NB = len(rom) // 0x4000

def off(bank, addr):
    return addr if addr < 0x4000 else bank * 0x4000 + addr - 0x4000

def table_entries(bank, addr, size):
    """Entri tabel inline sesudah rst; berhenti saat tak masuk akal."""
    out = []
    for i in range(128):
        o = off(bank, addr) + i * size
        if o + size > len(rom): break
        a = rom[o] | (rom[o + 1] << 8)
        b = rom[o + 2] if size == 3 else (0 if a < 0x4000 else bank)
        if not (0x150 <= a <= 0x7FFF) or b >= NB: break
        if a < 0x4000 and b != 0: break
        out.append((b, a))
    return out

seeds = {(0, 0x100)} | {(0, v) for v in
        (0x00, 0x08, 0x10, 0x18, 0x20, 0x28, 0x30, 0x38, 0x40, 0x48, 0x50, 0x58, 0x60)}
# tabel STAT manual: 42 entri di $3345
stat_table = table_entries(0, 0x3345, 3)[:42]
seeds |= set(stat_table)

rst_sites, farcalls, switch_calls = set(), set(), set()
RE_A = re.compile(r"ld a, \$([0-9a-f]{2})$"); RE_H = re.compile(r"ld h, \$([0-9a-f]{2})$")
RE_L = re.compile(r"ld l, \$([0-9a-f]{2})$"); RE_HL = re.compile(r"ld hl, \$([0-9a-f]{4})$")
cache = {}
for iteration in range(10):
    insns = recursive(rom, sorted(seeds), cache)
    new = set()
    by_bank = defaultdict(list)
    for (bank, addr), ins in insns.items():
        by_bank[bank].append(ins)
    for bank, lst in by_bank.items():
        lst.sort(key=lambda i: i.addr)
        for idx, ins in enumerate(lst):
            if ins.kind == "rst" and ins.target in (0x00, 0x08):
                if (bank, ins.addr) in rst_sites: continue
                rst_sites.add((bank, ins.addr))
                size = 2 if ins.target == 0 else 3
                for e in table_entries(bank, ins.addr + 1, size):
                    if e not in seeds: new.add(e)
            if ins.kind in ("call", "call_cc") and ins.target is not None and (ins.target == 0x217F or (ins.target >= 0x4000 and any(p.text == "ld [$2100], a" for p in lst[max(0, idx-3):idx]))):
                # lihat ke belakang <=8 instruksi berurutan di bank sama
                a_imm = h_imm = l_imm = hl_imm = None
                switched = False
                for j in range(idx - 1, max(-1, idx - 9), -1):
                    p = lst[j]
                    if p.addr + p.size != lst[j + 1].addr: break
                    m = RE_A.match(p.text)
                    if m and a_imm is None: a_imm = int(m.group(1), 16)
                    m = RE_H.match(p.text)
                    if m and h_imm is None: h_imm = int(m.group(1), 16)
                    m = RE_L.match(p.text)
                    if m and l_imm is None: l_imm = int(m.group(1), 16)
                    m = RE_HL.match(p.text)
                    if m and hl_imm is None: hl_imm = int(m.group(1), 16)
                    if p.text == "ld [$2100], a": switched = True
                if ins.target == 0x217F and a_imm is not None and a_imm < NB:
                    tgt = hl_imm if hl_imm is not None else (
                        (h_imm << 8 | l_imm) if h_imm is not None and l_imm is not None else None)
                    if tgt is not None and 0x150 <= tgt <= 0x7FFF:
                        farcalls.add((bank, ins.addr, a_imm, tgt))
                        if (a_imm, tgt) not in seeds: new.add((a_imm, tgt))
                if switched and a_imm is not None and a_imm < NB and ins.target >= 0x4000:
                    switch_calls.add((bank, ins.addr, a_imm, ins.target))
                    if (a_imm, ins.target) not in seeds: new.add((a_imm, ins.target))
    print(f"iter {iteration}: insns={len(insns)} seeds={len(seeds)} baru={len(new)}")
    if not new:
        break
    seeds |= new

# insns dari iterasi terakhir dipakai ulang (seed sudah konvergen)

# ---- statistik ----
per_bank_bytes, per_bank_insns = Counter(), Counter()
call_targets = Counter(); mem_writes = Counter(); mem_reads = Counter()
mbc = Counter(); unknown_bank_calls = []
for (bank, addr), ins in sorted(insns.items()):
    per_bank_bytes[bank] += ins.size; per_bank_insns[bank] += 1
    if ins.kind in ("call", "call_cc", "jp", "jp_cc") and ins.target is not None:
        tb = 0 if ins.target < 0x4000 else bank
        call_targets[(tb, ins.target)] += 1
        if addr < 0x4000 and ins.target >= 0x4000:
            unknown_bank_calls.append([bank, addr, ins.target])
    if ins.mem:
        (mem_writes if ins.mem[1] else mem_reads)[ins.mem[0]] += 1
        a = ins.mem[0]
        if ins.mem[1]:
            if a < 0x2000: mbc["ram_enable_0000-1fff"] += 1
            elif a < 0x4000: mbc["rom_bank_2000-3fff"] += 1
            elif a < 0x6000: mbc["ram_bank_rtc_4000-5fff"] += 1
            elif a < 0x8000: mbc["rtc_latch_6000-7fff"] += 1

stats = {
    "rom_bytes": len(rom), "banks": NB,
    "code_insns": len(insns), "code_bytes": sum(per_bank_bytes.values()),
    "code_pct": round(100 * sum(per_bank_bytes.values()) / len(rom), 2),
    "per_bank_code_bytes": {str(b): per_bank_bytes.get(b, 0) for b in range(NB)},
    "per_bank_insns": {str(b): per_bank_insns.get(b, 0) for b in range(NB)},
    "banks_with_code": sorted(per_bank_bytes),
    "seeds": len(seeds), "rst_table_sites": len(rst_sites),
    "farcall_217f_sites": len(farcalls), "switch_call_sites": len(switch_calls),
    "distinct_call_jp_targets": len(call_targets),
    "call_targets_bank0": {f"{t:04x}": c for (b, t), c in sorted(call_targets.items()) if b == 0},
    "mbc_writes_in_code": dict(mbc),
    "mem_writes_below_8000": {f"{a:04x}": c for a, c in sorted(mem_writes.items()) if a < 0x8000},
    "mem_reads_below_8000": {f"{a:04x}": c for a, c in sorted(mem_reads.items()) if a < 0x8000},
    "unknown_bank_calls_from_bank0": unknown_bank_calls[:50],
    "unknown_bank_calls_count": len(unknown_bank_calls),
}

# ---- listing per bank dengan label otomatis ----
os.makedirs(OUT, exist_ok=True)
labels = defaultdict(set)  # bank -> addrs
for (bank, addr), ins in insns.items():
    if ins.kind in ("call", "call_cc", "jp", "jp_cc", "jr", "jr_cc", "rst") and ins.target is not None:
        tb = 0 if ins.target < 0x4000 else bank
        if not (addr < 0x4000 and ins.target >= 0x4000):
            labels[tb].add(ins.target)
for b, a in seeds:
    labels[b].add(a)

def rewrite(ins):
    t = ins.text
    if ins.target is not None and ins.kind in ("call", "call_cc", "jp", "jp_cc", "jr", "jr_cc"):
        tb = 0 if ins.target < 0x4000 else ins.bank
        if ins.target in labels[tb] and not (ins.addr < 0x4000 and ins.target >= 0x4000):
            t = t.replace(f"${ins.target:04x}", f"Func_{tb:02x}_{ins.target:04x}")
    return t

grouped = defaultdict(dict)
for (b, a), i in insns.items(): grouped[b][a] = i
print('stats+label selesai, mulai listing', flush=True)
for bank in range(NB):
    base = 0x0000 if bank == 0 else 0x4000
    lines = [f"; Bank {bank} — listing traversal otomatis (kode terjangkau + db data).",
             f"; Bukan sumber rebuild; rebuild memakai incbin dari ROM user lokal.",
             f'SECTION "bank{bank:02x}", {"ROM0" if bank == 0 else f"ROMX[$4000], BANK[{bank}]"}', ""]
    addr = base
    bank_insns = grouped.get(bank, {})
    stops = sorted(set(bank_insns) | labels[bank])
    import bisect
    while addr < base + 0x4000:
        if addr in labels[bank]:
            lines.append(f"Func_{bank:02x}_{addr:04x}:")
        if addr in bank_insns:
            ins = bank_insns[addr]
            lines.append(f"    {rewrite(ins):<28} ; {bank:02x}:{addr:04x} {ins.data.hex(' ')}")
            addr += ins.size
        else:
            # db sampai instruksi/label berikutnya, maks 16 byte/baris
            k = bisect.bisect_right(stops, addr)
            nxt = stops[k] if k < len(stops) else base + 0x4000
            end = min(nxt, addr + 16, base + 0x4000)
            start_off = bank * 0x4000 + (addr - base)
            chunk = rom[start_off:start_off + (end - addr)]
            lines.append("    db " + ", ".join(f"${c:02x}" for c in chunk) + f" ; {bank:02x}:{addr:04x} data")
            addr += len(chunk)
    open(os.path.join(OUT, f"bank_{bank:02d}.asm"), "w").write("\n".join(lines) + "\n")
    print('bank', bank, 'lines', len(lines), flush=True)

json.dump(stats, open(os.path.join(OUT, "stats.json"), "w"), indent=1)
print(json.dumps({k: stats[k] for k in
      ("code_insns", "code_bytes", "code_pct", "banks_with_code", "seeds",
       "rst_table_sites", "farcall_217f_sites", "switch_call_sites",
       "distinct_call_jp_targets", "mbc_writes_in_code",
       "unknown_bank_calls_count")}, indent=1))
print("mem_writes<8000", stats["mem_writes_below_8000"])
print("mem_reads<8000", stats["mem_reads_below_8000"])
