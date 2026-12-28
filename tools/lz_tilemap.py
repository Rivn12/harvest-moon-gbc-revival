#!/usr/bin/env python3
"""Encoder/decoder LZ tilemap Harvest Moon GBC (rutin bank 0 $31A0).

Format terbukti dari disassembly $31A0-$323C:
- 2 byte pertama: panjang output little-endian.
- Flag byte berikutnya, bit LSB-first: bit 1 = literal 1 byte;
  bit 0 = back-reference 2 byte b0,b1, panjang (b0 & $0F) + 3,
  offset (b1 << 4) | (b0 >> 4), disalin byte-per-byte dari
  output saat ini dikurangi offset (overlap boleh).
- Decoder asli punya jalur khusus offset melebihi output yang
  sudah ditulis (isi nol lalu dari awal); encoder ini tidak
  pernah mengeluarkan offset 0 atau offset > posisi output,
  jadi hasil encoder selalu di jalur salin biasa yang terbukti.

Pakai sebagai modul: kompres(data) -> bytes, dekompres(stream)
-> (data, byte_stream_terpakai).
"""
import sys
from pathlib import Path


def dekompres(stream: bytes):
    panjang = stream[0] | (stream[1] << 8)
    out = bytearray()
    i = 2
    while len(out) < panjang:
        flag = stream[i]; i += 1
        for bit in range(8):
            if len(out) >= panjang:
                break
            if flag & (1 << bit):
                out.append(stream[i]); i += 1
            else:
                b0, b1 = stream[i], stream[i + 1]; i += 2
                n = (b0 & 0x0F) + 3
                offset = (b1 << 4) | (b0 >> 4)
                if offset == 0 or offset > len(out):
                    # Jalur nol decoder asli: tidak dipakai encoder,
                    # ditiru kasar supaya stream asli tetap terbaca.
                    for _ in range(n):
                        out.append(out[-offset] if 0 < offset <= len(out) else 0)
                else:
                    for _ in range(n):
                        out.append(out[-offset])
    return bytes(out[:panjang]), i


def kompres(data: bytes) -> bytes:
    """Encoder greedy: cari match terpanjang offset <= 4095."""
    out = bytearray(len(data).to_bytes(2, "little"))
    pos = 0
    # Indeks posisi per 3-byte sequence untuk pencarian cepat.
    indeks = {}
    def catat(p):
        if p + 3 <= len(data):
            indeks.setdefault(data[p:p + 3], []).append(p)
    while pos < len(data):
        flag_pos = len(out)
        out.append(0)
        flag = 0
        for bit in range(8):
            if pos >= len(data):
                break
            best_len, best_off = 0, 0
            if pos + 3 <= len(data):
                for cand in reversed(indeks.get(data[pos:pos + 3], [])[-64:]):
                    off = pos - cand
                    if off == 0 or off > 4095:
                        continue
                    n = 0
                    while (n < 18 and pos + n < len(data)
                           and data[cand + n] == data[pos + n]):
                        n += 1
                    if n > best_len:
                        best_len, best_off = n, off
                        if n >= 18:
                            break
            if best_len >= 3:
                b0 = ((best_off & 0x0F) << 4) | (best_len - 3)
                b1 = best_off >> 4
                out += bytes([b0, b1])
                for p in range(pos, pos + best_len):
                    catat(p)
                pos += best_len
            else:
                flag |= 1 << bit
                out.append(data[pos])
                catat(pos)
                pos += 1
        out[flag_pos] = flag
    return bytes(out)

def kompres_optimal(data: bytes) -> bytes:
    """Encoder DP: token termurah (literal 9/8 byte, match 17/8).

    Dipakai bila slot stream asli sempit (district kota mode
    10-12, sprite papan nama kota mode 19): hasil greedy bisa
    1-8 byte lebih besar dari slot, DP biasanya muat. Format
    keluaran sama persis, round-trip lewat dekompres().
    """
    n = len(data)
    tak_terhingga = 10 ** 9
    biaya = [tak_terhingga] * (n + 1)
    biaya[0] = 0
    balik = [None] * (n + 1)
    indeks = {}
    for p in range(n - 2):
        indeks.setdefault(data[p:p + 3], []).append(p)
    for pos in range(n):
        if biaya[pos] == tak_terhingga:
            continue
        if biaya[pos] + 9 < biaya[pos + 1]:
            biaya[pos + 1] = biaya[pos] + 9
            balik[pos + 1] = (pos, None)
        terbaik = {}
        for cand in indeks.get(data[pos:pos + 3], []):
            offset = pos - cand
            if offset <= 0 or offset > 4095:
                continue
            panjang = 0
            while (panjang < 18 and pos + panjang < n
                   and data[cand + panjang] == data[pos + panjang]):
                panjang += 1
            if panjang >= 3 and panjang > terbaik.get(offset, 0):
                terbaik[offset] = panjang
        for offset, panjang in terbaik.items():
            for ll in range(3, panjang + 1):
                if biaya[pos] + 17 < biaya[pos + ll]:
                    biaya[pos + ll] = biaya[pos] + 17
                    balik[pos + ll] = (pos, offset)
    token = []
    pos = n
    while pos > 0:
        prev, offset = balik[pos]
        token.append((prev, pos - prev, offset))
        pos = prev
    token.reverse()
    out = bytearray(n.to_bytes(2, "little"))
    for i in range(0, len(token), 8):
        grup = token[i:i + 8]
        flag = 0
        body = bytearray()
        for bit, (p, panjang, offset) in enumerate(grup):
            if offset is None:
                flag |= 1 << bit
                body.append(data[p])
            else:
                body += bytes([((offset & 0x0F) << 4) | (panjang - 3),
                               offset >> 4])
        out.append(flag)
        out += body
    return bytes(out)


def _uji():
    rom_path = (Path.home() / "workspace/user/files"
                / "Harvest_Moon_GBC__USA___SGB_Enhanced___GB_Compatible.gbc")
    rom = rom_path.read_bytes()
    # Stream LZ yang sudah terpetakan di docs/keliling-map.md:
    # (bank, alamat, tujuan, keterangan)
    streams = [
        (7, 0x7BFF, "tilemap rumah"),
        (0x20, 0x6840, "atribut CGB rumah"),
        (2, 0x70AE, "tile BG rumah $8800"),
        (0x11, 0x785B, "tile BG rumah $9000"),
        (0x17, 0x66D8, "sprite rumah"),
        (10, 0x54E5, "tilemap mode 8 area luar"),
        (10, 0x668D, "tile BG mode 8 $8800"),
        (10, 0x5EB8, "tile BG mode 8 $9000"),
        (10, 0x58E8, "sprite mode 8"),
        (0x1C, 0x4FEA, "tilemap kota mode 19"),
    ]
    for bank, alamat, nama in streams:
        awal = bank * 0x4000 + (alamat - 0x4000)
        data, terpakai = dekompres(rom[awal:awal + 0x4000])
        hasil = kompres_optimal(data)
        data2, _ = dekompres(hasil)
        assert data2 == data, f"round-trip gagal: {nama}"
        print(f"{nama}: output {len(data)} byte, stream asli "
              f"{terpakai} byte, encoder baru {len(hasil)} byte, "
              f"round-trip OK")
    print("SEMUA UJI LZ LULUS")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "uji":
        _uji()
    else:
        print(__doc__)
