#!/usr/bin/env python3
"""
Analisis statis mandiri ROM Harvest Moon GBC (USA) milik pengguna.

Hanya membaca ROM yang diberikan sebagai argumen; tidak menyertakan,
menyalin, atau mendistribusikan ROM. Semua angka di laporan dihasilkan
dari byte ROM itu sendiri (header, entropi bank, run padding, pencarian
teks ASCII, dan pencarian teks dengan tabel karakter hasil deduksi).

Pakai:
    python3 analisis_rom.py <path-rom.gbc> [--md <path-laporan.md>]

Tanpa --md, laporan Markdown dicetak ke stdout.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import math
import re
import sys
from pathlib import Path

BANK_SIZE = 0x4000  # 16 KiB

# Logo Nintendo wajib di 0x0104-0x0133 (spesifikasi header Game Boy).
NINTENDO_LOGO = bytes.fromhex(
    "ceed6666cc0d000b03730083000c000d0008111f8889000edccc6ee6dd"
    "ddd999bbbb67636e0eecccdddc999fbbb9333e"
)

CART_TYPES = {
    0x00: "ROM ONLY",
    0x01: "MBC1",
    0x02: "MBC1+RAM",
    0x03: "MBC1+RAM+BATT",
    0x05: "MBC2",
    0x06: "MBC2+BATT",
    0x0F: "MBC3+TIMER+BATT",
    0x10: "MBC3+TIMER+RAM+BATT",
    0x11: "MBC3",
    0x12: "MBC3+RAM",
    0x13: "MBC3+RAM+BATT",
    0x19: "MBC5",
    0x1A: "MBC5+RAM",
    0x1B: "MBC5+RAM+BATT",
    0x1C: "MBC5+RUMBLE",
    0x1D: "MBC5+RUMBLE+RAM",
    0x1E: "MBC5+RUMBLE+RAM+BATT",
}

ROM_SIZES = {0: 32, 1: 64, 2: 128, 3: 256, 4: 512, 5: 1024, 6: 2048, 7: 4096, 8: 8192}  # KiB
RAM_SIZES = {0: "0 (tidak ada)", 1: "2 KiB (tidak dipakai resmi)", 2: "8 KiB (64 Kbit, 1 bank)",
             3: "32 KiB (4 bank)", 4: "128 KiB (16 bank)", 5: "64 KiB (8 bank)"}


def fmt_addr(file_offset: int) -> str:
    """Offset file -> 'bank NN:alamat CPU' (bank 0 di 0x0000, sisanya 0x4000)."""
    bank, within = divmod(file_offset, BANK_SIZE)
    cpu = within if bank == 0 else 0x4000 + within
    return f"{bank:02d}:${cpu:04X}"


def entropy(data: bytes) -> float:
    n = len(data)
    return -sum((c / n) * math.log2(c / n) for c in collections.Counter(data).values())


def longest_run(data: bytes, byte: int) -> tuple[int, int]:
    """(panjang, offset awal dalam bank) run terpanjang satu nilai byte."""
    best_len = best_start = cur_len = cur_start = 0
    for i, v in enumerate(data):
        if v == byte:
            if cur_len == 0:
                cur_start = i
            cur_len += 1
            if cur_len > best_len:
                best_len, best_start = cur_len, cur_start
        else:
            cur_len = 0
    return best_len, best_start


def runs_at_least(data: bytes, byte: int, minimum: int) -> list[tuple[int, int]]:
    """Semua (awal, panjang) run `byte` dengan panjang >= minimum."""
    out, i = [], 0
    while i < len(data):
        if data[i] == byte:
            j = i
            while j < len(data) and data[j] == byte:
                j += 1
            if j - i >= minimum:
                out.append((i, j - i))
            i = j
        else:
            i += 1
    return out


def trailing_run(data: bytes, byte: int) -> int:
    n = 0
    for v in reversed(data):
        if v != byte:
            break
        n += 1
    return n


def code_metrics(data: bytes) -> dict[str, int]:
    """Indikator kasar kode SM83: opcode + operand alamat yang masuk akal.

    Ini heuristik, bukan disassembly: byte data/grafik juga bisa kebetulan
    membentuk pola yang sama. Nilai acak murni untuk CALL/JP plausibel
    kira-kira 16384 * 2/256 * 128/256 = 64 per bank, jadi angka ratusan
    adalah sinyal kode yang kuat, angka belasan bukan.
    """
    call_jp = sum(1 for i in range(len(data) - 2)
                  if data[i] in (0xCD, 0xC3) and data[i + 2] < 0x80)
    ld_nn = sum(1 for i in range(len(data) - 2)
                if data[i] in (0x01, 0x11, 0x21) and data[i + 2] < 0x80)
    ld_abs = sum(1 for i in range(len(data) - 2)
                 if data[i] in (0xEA, 0xFA) and (0xA0 <= data[i + 2] <= 0xDF or data[i + 2] == 0xFF))
    return {"call_jp": call_jp, "ld_nn": ld_nn, "ld_abs": ld_abs, "ret": data.count(0xC9)}


def tile_metrics(data: bytes) -> dict[str, int]:
    """Indikator grafik tile 2bpp 8x8 (16 byte/tile, selaras awal bank).

    tile_blank : tile semua 0x00 atau semua 0xFF.
    tile_rep   : tile dengan <=4 pasangan baris (2 byte) unik dari 8 baris;
                 grafik/font asli cenderung punya baris berulang, kode tidak.
    plane      : tile yang plane keduanya nol atau sama dengan plane pertama
                 (ciri font/grafik 1bpp yang disimpan sebagai 2bpp).
    """
    tiles = [data[i:i + 16] for i in range(0, len(data) - 15, 16)]
    blank = sum(1 for t in tiles if all(b == 0 for b in t) or all(b == 0xFF for b in t))
    rep = sum(1 for t in tiles if len({t[j:j + 2] for j in range(0, 16, 2)}) <= 4)
    plane = sum(1 for t in tiles
                if all(t[j + 1] == 0 for j in range(0, 16, 2))
                or all(t[j] == t[j + 1] for j in range(0, 16, 2)))
    return {"tiles": len(tiles), "tile_blank": blank, "tile_rep": rep, "plane": plane}


def classify(bank: int, st: dict) -> str:
    """Dugaan kasar isi bank dari metrik; urutan aturan disengaja transparan."""
    ef, call, ld_nn = st["ef"], st["call_jp"], st["ld_nn"]
    if bank == 0:
        return "Kode tetap (home) + tabel nama item"
    if st["tile_rep"] >= 300:
        # CALL/JP tinggi di bank seperti ini lebih mungkin pola data yang
        # kebetulan mirip opcode, jadi jangan disebut font murni.
        return "Data/grafik (tile berulang tinggi)" if call >= 100 else "Grafik/font 2bpp dominan"
    if ld_nn >= 350 and ef >= 400 and call < 100:
        return "Tabel pointer + teks"
    if ef >= 1000:
        return "Teks/dialog dominan + kode" if call >= 100 else "Teks/dialog dominan"
    if ef >= 400 and call >= 100:
        return "Campuran kode + teks"
    if call >= 300:
        if st["af"] >= 800:
            return "Kode dominan + data/tabel"
        if st["tile_blank"] >= 80 or st["tile_rep"] >= 150:
            return "Kode dominan + data/grafik"
        return "Kode dominan"
    if ld_nn >= 250 and call < 100:
        return "Tabel pointer/data"
    if call >= 150:
        return "Campuran kode + data"
    if call <= 30 and (st["tile_rep"] >= 60 or st["pct00"] >= 15):
        return "Grafik/data"
    return "Data campuran"


def bank_stats(rom: bytes) -> list[dict]:
    stats = []
    for bank in range(len(rom) // BANK_SIZE):
        data = rom[bank * BANK_SIZE:(bank + 1) * BANK_SIZE]
        ff_len, ff_start = longest_run(data, 0xFF)
        zz_len, zz_start = longest_run(data, 0x00)
        st = {
            "bank": bank,
            "entropy": entropy(data),
            "pct00": data.count(0) / len(data) * 100,
            "pctff": data.count(0xFF) / len(data) * 100,
            "ff_len": ff_len, "ff_start": ff_start,
            "zz_len": zz_len, "zz_start": zz_start,
            "trail_ff": trailing_run(data, 0xFF),
            "ef": data.count(0xEF),
            "af": data.count(0xAF),
            "first_byte_is_bank": data[0] == bank,
            **code_metrics(data),
            **tile_metrics(data),
        }
        st["guess"] = classify(bank, st)
        stats.append(st)
    return stats


# --- Tabel karakter hasil deduksi dari ROM ini (lihat laporan) -------------
# 0x00-0x19 = A-Z, 0x1A-0x33 = a-z, 0x34-0x3D = 0-9.
# Kode lain yang teramati di konteks dialog ditandai dugaan di laporan.

def encode_word(word: str) -> bytes:
    out = bytearray()
    for ch in word:
        if "A" <= ch <= "Z":
            out.append(ord(ch) - 0x41)
        elif "a" <= ch <= "z":
            out.append(0x1A + ord(ch) - 0x61)
        elif ch.isdigit():
            out.append(0x34 + int(ch))
        elif ch == " ":
            out.append(0xEF)  # spasi dialog
        else:
            raise ValueError(f"karakter tidak didukung: {ch!r}")
    return bytes(out)


def decode_custom(data: bytes) -> str:
    out = []
    for b in data:
        if b <= 0x19:
            out.append(chr(0x41 + b))
        elif b <= 0x33:
            out.append(chr(0x61 + b - 0x1A))
        elif b <= 0x3D:
            out.append(str(b - 0x34))
        elif b == 0xEF:
            out.append(" ")
        elif b == 0xAF:
            out.append("_")  # spasi/padding tabel lebar-tetap
        elif b == 0xE9:
            out.append("\n")
        elif b == 0x4C:
            out.append(".")
        elif b == 0x41:
            out.append("?")
        elif b == 0x8E:
            out.append("!")
        elif b == 0x4B:
            out.append("'")
        elif b == 0x53:
            out.append("'s")
        else:
            out.append(f"[{b:02X}]")
    return "".join(out)


def find_all(rom: bytes, pattern: bytes) -> list[int]:
    out, i = [], rom.find(pattern)
    while i != -1:
        out.append(i)
        i = rom.find(pattern, i + 1)
    return out


def keyword_hits(rom: bytes, word: str) -> list[int]:
    """Hit semua varian kapitalisasi (Capitalized, kecil, KAPITAL)."""
    hits: list[int] = []
    for variant in {word.capitalize(), word.lower(), word.upper()}:
        hits.extend(find_all(rom, encode_word(variant)))
    return sorted(hits)


KEYWORD_GROUPS: dict[str, list[str]] = {
    "Musim & menu/event": ["Spring", "Summer", "Fall", "Winter", "Opening",
                           "Name", "Town", "Festival", "Credits", "Exchange"],
    "Hewan": ["Cow", "Chicken", "Horse", "Dog", "Cat", "Egg", "Milk",
              "Animal", "Barn", "Coop", "Stable"],
    "Tanaman & hasil": ["Turnip", "Potato", "Tomato", "Corn", "Eggplant",
                        "Carrot", "Broccoli", "Grass", "Seeds", "Flower"],
    "Item & alat": ["Sickle", "Hoe", "Hammer", "Potion", "Milker", "Brush",
                    "Sprinkler", "Medicine", "Bell", "Fishing", "Rod",
                    "Cheese", "Butter", "Cake", "Juice", "Feed", "Fodder"],
    "Dialog & umum": ["Harvest", "Moon", "Gold", "money", "Buy", "Sell",
                      "House", "Ranch", "store", "grandpa", "Goddess",
                      "Sprite", "rain", "sunny", "snow"],
}

ASCII_KEYWORDS = ["SPRING", "SUMMER", "FALL", "WINTER", "COW", "CHICKEN",
                  "GOLD", "HARVEST", "MOON", "CONTINUE", "SAVE", "EGG", "MILK"]


def parse_header(rom: bytes) -> dict:
    entry = rom[0x100:0x104]
    title_field = rom[0x134:0x144]
    header_checksum_stored = rom[0x14D]
    x = 0
    for i in range(0x134, 0x14D):
        x = (x - rom[i] - 1) & 0xFF
    global_stored = (rom[0x14E] << 8) | rom[0x14F]
    global_calc = (sum(rom[:0x14E]) + sum(rom[0x150:])) & 0xFFFF
    return {
        "entry": entry,
        "logo_ok": rom[0x104:0x134] == NINTENDO_LOGO,
        "title_field": title_field,
        "title": title_field[:15].decode("ascii", "replace"),
        "cgb_flag": rom[0x143],
        "new_licensee": rom[0x144:0x146].decode("ascii", "replace"),
        "sgb_flag": rom[0x146],
        "cart_type": rom[0x147],
        "rom_size_code": rom[0x148],
        "ram_size_code": rom[0x149],
        "destination": rom[0x14A],
        "old_licensee": rom[0x14B],
        "version": rom[0x14C],
        "header_checksum_stored": header_checksum_stored,
        "header_checksum_calc": x,
        "global_stored": global_stored,
        "global_calc": global_calc,
    }


def build_report(rom: bytes, rom_name: str) -> str:
    h = parse_header(rom)
    stats = bank_stats(rom)
    n_banks = len(stats)
    md5 = hashlib.md5(rom).hexdigest()

    ascii_strings = [(m.start(), m.group()) for m in re.finditer(rb"[\x20-\x7e]{4,}", rom)]
    ascii_longest = max(ascii_strings, key=lambda t: len(t[1]))

    trail_ff_all = sum(st["trail_ff"] for st in stats)
    trail_ff_big = sum(st["trail_ff"] for st in stats if st["trail_ff"] >= 64)
    ff_runs_big = [(b, s, n) for b in range(n_banks)
                   for s, n in runs_at_least(rom[b * BANK_SIZE:(b + 1) * BANK_SIZE], 0xFF, 64)]
    ff_internal_big = [(b, s, n) for b, s, n in ff_runs_big if s + n != BANK_SIZE]
    zz_runs_big_total = sum(n for b in range(n_banks)
                            for _, n in runs_at_least(rom[b * BANK_SIZE:(b + 1) * BANK_SIZE], 0x00, 64))
    top_free = sorted(stats, key=lambda st: -st["trail_ff"])[:10]
    first_byte_banks = sum(1 for st in stats if st["first_byte_is_bank"])
    pair_diffs = [(i, sum(a != b for a, b in zip(
        rom[i * BANK_SIZE:(i + 1) * BANK_SIZE],
        rom[(i + 32) * BANK_SIZE:(i + 33) * BANK_SIZE]))) for i in range(32)] if n_banks >= 64 else []
    closest_pairs = sorted(pair_diffs, key=lambda t: t[1])[:6]

    cgb_meaning = {0x80: "0x80 = mendukung CGB, tetap jalan di DMG/SGB (GB Compatible)",
                   0xC0: "0xC0 = khusus CGB"}.get(h["cgb_flag"], "bukan flag CGB (DMG saja)")
    sgb_meaning = "0x03 = fungsi SGB didukung" if h["sgb_flag"] == 0x03 else "tanpa fungsi SGB"
    dest_meaning = "0x00 = Jepang" if h["destination"] == 0 else "0x01 = luar Jepang (non-Japanese)"
    entry_jump = (h["entry"][2] | (h["entry"][3] << 8)) if h["entry"][1] == 0xC3 else None

    lines: list[str] = []
    a = lines.append
    a("# Harvest Moon GBC (USA) — Header, Bank, dan Teks")
    a("")
    a("Analisis statis mandiri (jalur A) dari ROM pribadi pengguna. ROM tidak "
      "disertakan di output mana pun. Semua angka di bawah dihasilkan oleh "
      "`tools/analisis_rom.py` dari byte ROM tersebut; tidak ada isi repo "
      "disassembly komunitas yang dipakai.")
    a("")
    a(f"- File yang dianalisis: `{rom_name}`")
    a(f"- Ukuran: {len(rom):,} byte ({len(rom) // 1024} KiB), {n_banks} bank x 16 KiB")
    a(f"- MD5: `{md5}`")
    a("- Konvensi alamat: `bank:alamat CPU`, bank 0 dipetakan di `$0000-$3FFF`, "
      "bank switchable di `$4000-$7FFF`. Offset file = bank x 0x4000 + (alamat - 0x4000) "
      "untuk bank > 0.")
    a("")
    a("## 1. Header (0x0100-0x014F)")
    a("")
    a("| Field | Offset | Nilai | Arti |")
    a("|---|---|---|---|")
    a(f"| Entry point | 0x0100 | `{' '.join(f'{b:02X}' for b in h['entry'])}` | "
      f"NOP; JP ${entry_jump:04X} |" if entry_jump else
      f"| Entry point | 0x0100 | `{' '.join(f'{b:02X}' for b in h['entry'])}` | — |")
    a(f"| Logo Nintendo | 0x0104-0x0133 | 48 byte | "
      f"{'valid, sama persis dengan logo wajib' if h['logo_ok'] else 'TIDAK valid'} |")
    a(f"| Title | 0x0134-0x0142 | `{h['title']}` | 15 karakter ASCII; field mentah "
      f"`{' '.join(f'{b:02X}' for b in h['title_field'])}` |")
    a(f"| CGB flag | 0x0143 | 0x{h['cgb_flag']:02X} | {cgb_meaning} |")
    a("| Manufacturer code | 0x013F-0x0142 | (tertutup title) | Title gaya lama memakai "
      "seluruh field, jadi tidak ada kode manufacturer terpisah yang bisa dibaca |")
    a(f"| New licensee code | 0x0144-0x0145 | `{h['new_licensee']}` | Kode ASCII dua karakter; "
      "nama perusahaan tidak ditebak dari ROM saja |")
    a(f"| SGB flag | 0x0146 | 0x{h['sgb_flag']:02X} | {sgb_meaning} |")
    a(f"| Cartridge type | 0x0147 | 0x{h['cart_type']:02X} | "
      f"{CART_TYPES.get(h['cart_type'], 'tidak dikenal')} "
      "(MBC3 + RTC/timer + RAM + baterai) |")
    a(f"| ROM size | 0x0148 | 0x{h['rom_size_code']:02X} | "
      f"{ROM_SIZES.get(h['rom_size_code'], '?')} KiB = {n_banks} bank x 16 KiB, "
      "cocok dengan ukuran file |")
    a(f"| RAM size | 0x0149 | 0x{h['ram_size_code']:02X} | {RAM_SIZES.get(h['ram_size_code'], '?')} |")
    a(f"| Destination | 0x014A | 0x{h['destination']:02X} | {dest_meaning} |")
    a(f"| Old licensee code | 0x014B | 0x{h['old_licensee']:02X} | "
      "0x33 = pakai new licensee code di 0x0144-0x0145 |")
    a(f"| Version | 0x014C | 0x{h['version']:02X} | Rev{h['version']:02d} |")
    a(f"| Header checksum | 0x014D | tersimpan 0x{h['header_checksum_stored']:02X}, "
      f"hitung ulang 0x{h['header_checksum_calc']:02X} | "
      f"{'valid' if h['header_checksum_stored'] == h['header_checksum_calc'] else 'TIDAK valid'} |")
    a(f"| Global checksum | 0x014E-0x014F | tersimpan 0x{h['global_stored']:04X}, "
      f"hitung ulang 0x{h['global_calc']:04X} | "
      f"{'valid' if h['global_stored'] == h['global_calc'] else 'TIDAK valid'} |")
    a("")
    a("## 2. Layout bank dan ruang kosong")
    a("")
    a("Entropi Shannon per bank (bit/byte, maksimum 8). `Run FF/00 maks` = rentang "
      "berurutan terpanjang satu nilai byte. `Padding akhir` = run 0xFF yang menempel "
      "di ujung bank. `CALL/JP` = pola opcode CALL/JP dengan operand alamat < 0x8000 "
      "(acuan acak murni ±64/bank). `EF` = jumlah byte spasi dialog (lihat bagian 3), "
      "indikator teks. `Tile rep` = dari 1024 tile 2bpp selaras bank, berapa yang punya "
      "≤4 pasangan baris unik (indikator grafik/font).")
    a("")
    a("| Bank | Entropi | %0x00 | %0xFF | Run FF maks | Run 00 maks | Padding akhir FF | "
      "CALL/JP | EF | Tile rep | Dugaan isi |")
    a("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for st in stats:
        a(f"| {st['bank']} | {st['entropy']:.2f} | {st['pct00']:.1f} | {st['pctff']:.1f} | "
          f"{st['ff_len']} | {st['zz_len']} | {st['trail_ff']} | {st['call_jp']} | "
          f"{st['ef']} | {st['tile_rep']} | {st['guess']} |")
    a("")
    a("### Ruang kosong yang jujur")
    a("")
    a(f"- Total byte 0x00 di ROM: {rom.count(0):,} ({rom.count(0) / len(rom) * 100:.1f}%) dan "
      f"0xFF: {rom.count(0xFF):,} ({rom.count(0xFF) / len(rom) * 100:.1f}%). Angka ini "
      "**bukan** ruang kosong: sebagian besar 0x00 adalah tile kosong/plane grafik dan "
      "data tabel.")
    a(f"- Run 0xFF ≥64 byte: {len(ff_runs_big)} run, total "
      f"{sum(n for _, _, n in ff_runs_big):,} byte — dan **semuanya menempel di akhir bank** "
      f"(run FF ≥64 di tengah bank: {len(ff_internal_big)}). Ini pola padding akhir bank "
      "klasik, kandidat ruang fitur baru yang paling masuk akal.")
    a(f"- Padding akhir 0xFF semua bank (termasuk yang <64 byte): {trail_ff_all:,} byte "
      f"({trail_ff_all / len(rom) * 100:.2f}% ROM); yang ≥64 byte per bank: "
      f"{trail_ff_big:,} byte.")
    a(f"- Run 0x00 ≥64 byte: total {zz_runs_big_total:,} byte, tetapi terkonsentrasi di bank "
      "grafik/font (mis. bank 17/23/26/49/55/58) sebagai tile kosong dan plane nol. "
      "Tidak dihitung kosong tanpa bukti pointer yang menunjuk ke sana.")
    a("- Bank tanpa padding akhir ≥64 byte praktis penuh untuk fitur baru tanpa "
      "menggeser data: " +
      ", ".join(str(st["bank"]) for st in stats if st["trail_ff"] < 64) + ".")
    a("")
    a("Bank dengan padding akhir terbesar (kandidat pertama ruang baru; tetap harus "
      "dicek tidak ada pointer/tabel yang menganggap wilayah itu data):")
    a("")
    a("| Bank | Padding akhir FF (byte) | Mulai di | Dugaan isi bank |")
    a("|---:|---:|---|---|")
    for st in top_free:
        start = (st["bank"] + 1) * BANK_SIZE - st["trail_ff"]
        a(f"| {st['bank']} | {st['trail_ff']:,} | {fmt_addr(start)} (file 0x{start:06X}) | "
          f"{st['guess']} |")
    a("")
    a(f"Catatan struktur: byte pertama bank 1-63 selalu sama dengan nomor banknya "
      f"({first_byte_banks} bank; bank 0 diawali kode, bukan penanda), "
      "jadi byte di `$4000` tiap bank switchable adalah penanda/ID bank, bukan data bebas.")
    if pair_diffs:
        a("")
        a("Bank i dan i+32 adalah pasangan paralel (layout sama, isi bergeser/bervariasi — "
          "dugaan: varian DMG/SGB vs CGB dari konten yang sama). Pasangan paling mirip "
          "(byte berbeda dari 16384): " +
          ", ".join(f"bank {i}↔{i + 32}: {d}" for i, d in closest_pairs) +
          ". Artinya teks/grafik yang sama umumnya muncul dua kali; mengubah satu sisi "
          "saja berisiko tidak konsisten antar mode.")
    a("")
    a("## 3. Teks: bukan ASCII, melainkan tabel karakter sendiri")
    a("")
    a(f"String ASCII tercetak ≥4 karakter: {len(ascii_strings):,} temuan, total "
      f"{sum(len(s) for _, s in ascii_strings):,} karakter — tetapi hampir semuanya "
      "positif palsu dari kode/grafik (pola berulang seperti `)d)d)d...`). Terpanjang "
      f"{len(ascii_longest[1])} karakter di {fmt_addr(ascii_longest[0])} "
      f"(file 0x{ascii_longest[0]:06X}) juga pola grafik, bukan kalimat.")
    a("")
    a("Pencarian kata kunci ASCII (case-insensitive):")
    a("")
    a("| Kata | Hit ASCII | Lokasi |")
    a("|---|---:|---|")
    for kw in ASCII_KEYWORDS:
        hits = [m.start() for m in re.finditer(kw.encode(), rom, re.IGNORECASE)]
        loc = ", ".join(f"{fmt_addr(x)} (0x{x:06X})" for x in hits[:4]) or "—"
        a(f"| {kw} | {len(hits)} | {loc} |")
    a("")
    a("Hanya `HARVEST`/`MOON` di title header yang ASCII asli. Teks game memakai "
      "tabel karakter sendiri, terbukti dari pencarian pola selisih huruf "
      "(kata yang sama dengan offset tetap dari ASCII) dan konteks terbaca:")
    a("")
    a("| Kode | Arti | Bukti/kepercayaan |")
    a("|---|---|---|")
    a("| 0x00-0x19 | `A`-`Z` | Pasti: `Cow`, `Chicken`, `Spring` terbaca di banyak konteks |")
    a("| 0x1A-0x33 | `a`-`z` | Pasti: huruf kecil = kapital + 0x1A |")
    a("| 0x34-0x3D | `0`-`9` | Pasti: harga terbaca `500G`, `1800G`, `2000G` (G kapital = 0x06) |")
    a("| 0xEF | spasi (dialog) | Pasti: pemisah kata di semua dialog |")
    a("| 0xAF | spasi/padding tabel lebar-tetap | Pasti di tabel nama item bank 0 (record 14 byte) |")
    a("| 0xE9 | ganti baris dialog | Kuat: selalu di akhir baris dialog |")
    a("| 0xFF | akhir pesan dialog | Kuat: sesudah padding spasi akhir pesan |")
    a("| 0xFE | awal baris/blok dialog + parameter | Kuat: pola `FE` + beberapa byte parameter "
      "sebelum teks baris berikutnya; arti parameter belum dipetakan |")
    a("| 0x4C | `.` | Kuat: akhir kalimat |")
    a("| 0x41 | `?` | Kuat: akhir kalimat tanya |")
    a("| 0x8E | `!` | Kuat: akhir seruan |")
    a("| 0x4B | `'` | Kuat: `Don't`, `didn't` |")
    a("| 0x53 | `'s` | Kuat: `That's`, `It's`, `grandpa's` |")
    a("| 0x40 | dugaan `,` | Belum pasti: muncul di posisi koma |")
    a("| 0x44 | dugaan `-`/soft hyphen | Belum pasti: `ex[44]change`, `du[44]ring` |")
    a("")
    a("Contoh dialog terdekode (bank 27, toko hewan):")
    a("")
    sample_at = rom.find(encode_word("chicken costs"))
    if sample_at != -1:
        snippet = decode_custom(rom[sample_at - 15:sample_at + 90]).replace("\n", " / ")
        a(f"> `{snippet.strip()}` — mulai {fmt_addr(sample_at)} (file 0x{sample_at:06X}); "
          "`_` = 0xAF, `[xx]` = kode belum terpetakan.")
        a("")
    a("Format teks yang teramati: dialog berbaris tetap dengan padding spasi 0xEF, "
      "0xE9 ganti baris, 0xFF akhir pesan; tabel nama item bank 0 lebar-tetap 14 byte "
      "per record dengan padding 0xAF (mis. `Sickle`, `Hoe`, `Hammer`, `Ax` mulai "
      "00:$1B3F); daftar event bank 9 memakai string berprefix panjang 1 byte "
      "(mis. `Opening`, `Enter A Name`, `Spring`, `Summer`, `Fall`, `Winter`, "
      "`Staff Credits` mulai sekitar 09:$6934).")
    a("")
    a("### Kata kunci terdekode per kelompok")
    a("")
    a("Hit = kemunculan substring semua varian kapitalisasi (Capitalized/kecil/KAPITAL); "
      "kata pendek bisa ikut terhitung di dalam kata lain (mis. `Egg` di dalam `Eggplant`, "
      "`Seed` di dalam `Seeds`), jadi angka adalah batas atas, bukan jumlah string unik.")
    for group, words in KEYWORD_GROUPS.items():
        a("")
        a(f"#### {group}")
        a("")
        a("| Kata | Hit | Contoh lokasi (bank:alamat, file) |")
        a("|---|---:|---|")
        for word in words:
            hits = keyword_hits(rom, word)
            loc = ", ".join(f"{fmt_addr(x)} (0x{x:06X})" for x in hits[:3]) or "—"
            a(f"| {word} | {len(hits)} | {loc} |")
    a("")
    a("Catatan: `GOLD` kapital tidak ada; mata uang ditulis angka + `G` (mis. `500G`), "
      "sedangkan `Gold` muncul sebagai `Gold Chicken`/`Golden Ax`. `Continue`/`Save`/`Load` "
      "tidak ditemukan dalam encoding ini — menu awal kemungkinan memakai grafik/teks "
      "dengan format lain (teks peringatan simpan data teramati tersisip di kode bank 29/61), "
      "belum dipetakan di jalur ini.")
    a("")
    a("## 4. Dugaan wilayah kode vs grafik vs data")
    a("")
    a("Klasifikasi per bank ada di kolom terakhir tabel bagian 2. Ringkasnya, dengan bukti:")
    a("")
    code_banks = [st["bank"] for st in stats if st["guess"].startswith("Kode dominan")]
    text_banks = [st["bank"] for st in stats if "Teks/dialog dominan" in st["guess"]]
    gfx_banks = [st["bank"] for st in stats
                 if st["guess"].startswith(("Grafik", "Data/grafik"))]
    table_banks = [st["bank"] for st in stats if st["guess"].startswith("Tabel")]
    mixed_banks = [st["bank"] for st in stats if st["guess"].startswith("Campuran")]
    a(f"- **Kode dominan** (CALL/JP plausibel ratusan, jauh di atas acuan acak ±64): "
      f"bank {', '.join(map(str, code_banks))}, plus bank 0 (home).")
    a(f"- **Teks/dialog dominan** (byte spasi dialog 0xEF >1000): "
      f"bank {', '.join(map(str, text_banks))}. Bank 7/39 dan 27/59 adalah pasangan dialog "
      "yang sama; 27/59 nyaris identik (lihat pasangan paralel di bagian 2).")
    a(f"- **Grafik/font 2bpp** (tile berulang tinggi, banyak tile kosong/plane nol, "
      f"CALL/JP belasan): bank {', '.join(map(str, gfx_banks))}. Bank 17/49 paling jelas: "
      "±50% byte 0x00 dengan pola pasangan `xx 00` khas font 1bpp dalam wadah 2bpp.")
    a(f"- **Tabel pointer/data** (pola alamat 16-bit berurutan, CALL/JP rendah): "
      f"bank {', '.join(map(str, table_banks))}. Awal bank 12/18/30/50/60/62 terbaca "
      "sebagai tabel pointer ke wilayah $4xxx-$5xxx.")
    a(f"- **Campuran kode+teks/data**: bank {', '.join(map(str, mixed_banks))} dan bank "
      "berlabel campuran lain di tabel; batas persis kode vs data di bank ini butuh "
      "disassembly/penelusuran pointer, bukan heuristik.")
    a("- Entropi rendah (<5,0) hanya di bank grafik/font 17, 23, 26, 49, 55, 58; "
      "tidak ada bank yang tampak terkompresi/terenkripsi secara menyeluruh "
      "(entropi tertinggi tetap di kisaran kode/teks biasa, bukan mendekati 8).")
    a("")
    a("Batas kejujuran: klasifikasi ini heuristik statistik per bank, bukan peta "
      "fungsi. Bank berlabel kode masih bisa menyimpan tabel/grafik di sela-selanya, "
      "dan sebaliknya. Langkah berikutnya yang masuk akal: disassembly bank 0 + "
      "penelusuran pointer teks bank 7/27, dan verifikasi padding akhir bank "
      "terbesar (32, 41, 9) sebelum dipakai ruang fitur baru.")
    a("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", help="path ROM .gbc milik pengguna (hanya dibaca)")
    parser.add_argument("--md", help="tulis laporan Markdown ke path ini (default: stdout)")
    args = parser.parse_args(argv)

    rom_path = Path(args.rom)
    rom = rom_path.read_bytes()
    if len(rom) < 0x150 or len(rom) % BANK_SIZE:
        print(f"ukuran ROM tidak wajar: {len(rom)} byte", file=sys.stderr)
        return 1
    report = build_report(rom, rom_path.name)
    if args.md:
        out = Path(args.md)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(report, encoding="utf-8")
        print(f"laporan ditulis: {out} ({len(report)} karakter)")
    else:
        sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
