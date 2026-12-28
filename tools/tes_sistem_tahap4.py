#!/usr/bin/env python3
"""Tes emulator tahap 4 jalur A: harian sapi/ayam + stok makan.

Injeksi record SRAM lalu tidur resmi lewat kasur rumah (pola tahap 3).
Membuktikan: anak sapi umur 14 naik tahap, afeksi flag bit0 +3,
sapi dewasa afeksi 102 +1 (bit2) -8 (decay) = 95, anak ayam umur 7
jadi dewasa, ayam dewasa berpakan bertelur (mask B9A4), inkubasi
B9A5=1 menetas, stok makan jenis 5 (B8CC) berkurang dan CB8D=5.
ROM user disalin ke /tmp; save user tidak disentuh.
  .venv/bin/python tools/tes_sistem_tahap4.py
"""
import pathlib, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import tes_emulator as T
from pyboy import PyBoy

DST = pathlib.Path("/tmp/hmgbc-tahap4.gbc")


def new_game(pb):
    T.tick(pb, 1800)
    T.press(pb, "start", 8, 60)
    for _ in range(4):
        T.press(pb, "a", 8, 30)          # nama AAAA
    T.press(pb, "start", 8, 40)
    T.press(pb, "a", 8, 80)              # Male
    T.press(pb, "a", 8, 80)              # Dog
    T.press(pb, "a", 8, 80)
    for _ in range(4):
        T.press(pb, "a", 8, 30)          # nama hewan AAAA
    T.press(pb, "start", 8, 40)
    T.press(pb, "a", 8, 120)
    for _ in range(80):
        T.press(pb, "a", 6, 90)          # dialog pembuka -> rumah mode 2
    T.tick(pb, 60)


def main():
    shutil.copy(T.ROM, DST)
    for ext in (".ram", ".rtc"):
        p = DST.with_suffix(DST.suffix + ext)
        if p.exists():
            p.unlink()
    pb = PyBoy(str(DST), window="null", cgb=True)
    pb.set_emulation_speed(0)
    new_game(pb)
    m = pb.memory
    assert m[0xC0A7] == 2, f"mode awal {m[0xC0A7]}"
    print(f"new game: mode 2, stok makan B8C5-B8CC={list(m[0xB8C5:0xB8CD])}")

    # sapi slot0 anak umur 14 afeksi 50 flag bit0; slot1 dewasa
    # afeksi 102 flag bit2
    def cow(slot, stage, age, aff, flags):
        base = 0xB949 + slot * 22
        for i in range(22):
            m[base + i] = 0
        m[base], m[base + 5], m[base + 6], m[base + 10] = stage, age, aff, flags
        for i in range(1, 5):
            m[base + i] = 0xAF
    cow(0, 0, 14, 50, 0x01)
    cow(1, 2, 0, 102, 0x04)
    m[0xB948] = 0x03

    # ayam slot0 anak umur 7; slot1 dewasa status+2=2, pakan bit5
    def chick(slot, stage, age, st):
        base = 0xB9A7 + slot * 12
        for i in range(12):
            m[base + i] = 0
        m[base], m[base + 1], m[base + 2] = stage, age, st
    chick(0, 1, 7, 0)
    chick(1, 2, 0, 2)
    m[0xB9A6] = 0x20
    m[0xB9A4] = 0
    m[0xB9A5] = 1                        # inkubasi menetas malam ini

    # hanya stok makan jenis 5 yang ada: pilihan harus jatuh ke situ
    for a in range(0xB8C5, 0xB8CD):
        m[a] = 0
    m[0xB8CC] = 5
    m[0xB89F] = 0                        # besok cerah

    T.goto(pb, y=80); T.goto(pb, x=56); T.goto(pb, y=64)
    T.hold(pb, ["left"], 8)
    T.press(pb, "a", 8, 90)
    T.press(pb, "a", 8, 120)
    T.tick(pb, 240)

    cow0 = list(m[0xB949:0xB949 + 22])
    cow1 = list(m[0xB95F:0xB95F + 22])
    ch = [list(m[0xB9A7 + i * 12:0xB9A7 + i * 12 + 12]) for i in range(3)]
    print(f"bangun: tanggal-1={m[0xB883]}, cow0 tahap/umur/afeksi/flag="
          f"{cow0[0]}/{cow0[5]}/{cow0[6]}/{cow0[10]}, cow1 afeksi={cow1[6]}")
    print(f"ayam tahap/umur: {[(c[0], c[1]) for c in ch]}, "
          f"B9A4={m[0xB9A4]}, B9A5={m[0xB9A5]}, B9A6={hex(m[0xB9A6])}")
    print(f"makan: B8CC={m[0xB8CC]}, CB8D={m[0xCB8D]}, B948={hex(m[0xB948])}")
    assert cow0[0] == 1 and cow0[5] == 0 and cow0[6] == 53 and cow0[10] == 0
    assert cow1[6] == 95                 # 102 +1 bit2 -8 decay
    assert ch[0][0] == 2 and ch[0][1] == 0
    assert ch[1][1] == 1 and m[0xB9A4] == 0x02 and m[0xB9A6] == 0
    assert ch[2][0] == 1 and m[0xB9A5] == 0
    assert m[0xB8CC] == 4 and m[0xCB8D] == 5
    assert m[0xB948] == 0
    pb.stop(save=False)
    print("TES TAHAP 4 LULUS")


if __name__ == "__main__":
    main()
