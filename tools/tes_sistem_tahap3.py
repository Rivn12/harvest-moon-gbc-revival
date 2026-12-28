#!/usr/bin/env python3
"""Tes emulator tahap 3 jalur A: sentinel SRAM bebas + tanaman hujan + warp.

ROM user disalin ke /tmp dulu supaya file .ram/.rtc tidak menyentuh folder
user dan tidak masuk deliverable. Jalankan dengan venv proyek:
  .venv/bin/python tools/tes_sistem_tahap3.py
"""
import pathlib, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import tes_emulator as T
from pyboy import PyBoy

DST = pathlib.Path("/tmp/hmgbc-tahap3.gbc")


def boot():
    pb = PyBoy(str(DST), window="null", cgb=True)
    pb.set_emulation_speed(0)
    return pb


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
    pb = boot()
    new_game(pb)
    m = pb.memory
    assert m[0xC0A7] == 2, f"mode awal {m[0xC0A7]}"
    print(f"new game: mode 2 rumah, tanggal-1={m[0xB883]}, musim={m[0xB884]}, "
          f"jam={m[0xB882]}, uang={m[0xB8EF] | m[0xB8F0] << 8}, "
          f"stamina={m[0xB8ED]}/{m[0xB8EE]}")
    nonzero = sum(1 for a in range(0xBA60, 0xBFF0) if m[a])
    print(f"SRAM BA60-BFEF nonzero sesudah new game: {nonzero} byte; "
          f"magic={bytes(m[0xBFF0:0xC000])!r}")

    # sentinel kandidat bebas: blok hati usulan + titik sebar sampai BFE0
    sent = {0xBA60 + i: 0x40 + i for i in range(32)}
    sent.update({a: 0xA5 for a in
                 (0xBA80, 0xBB00, 0xBC00, 0xBD00, 0xBE00, 0xBF00, 0xBFE0)})
    for a, v in sent.items():
        m[a] = v

    # injeksi tanaman baris 24 kolom 10..; cuaca besok hujan (B89F=1)
    cells = [(0x90, 0x48), (0x90, 0x40), (0x50, 0x48), (0x40, 0x40),
             (0x11, 0x00), (0x12, 0x00), (0x98, 0x41)]
    base = 0xA000 + 24 * 0x80 + 10 * 2
    for i, (cid, fl) in enumerate(cells):
        m[base + i * 2], m[base + i * 2 + 1] = cid, fl
    m[0xB89F] = 1
    # tidur lewat kasur rumah
    T.goto(pb, y=80); T.goto(pb, x=56); T.goto(pb, y=64)
    T.hold(pb, ["left"], 8)
    T.press(pb, "a", 8, 90)
    T.press(pb, "a", 8, 120)
    T.tick(pb, 180)
    got = [(m[base + i * 2], m[base + i * 2 + 1]) for i in range(len(cells))]
    print(f"bangun: tanggal-1={m[0xB883]}, cuaca hari ini={m[0xB8A0]}, "
          f"sel={[(hex(a), hex(b)) for a, b in got]}")
    # turnip disiram+hujan +2 & flag basah; kering +1 hujan; tomat musim
    # salah jadi tanah; rumput +1; tanah kering jadi basah; maks tetap
    assert got == [(0x92, 0x48), (0x91, 0x48), (0x12, 0x00), (0x41, 0x40),
                   (0x12, 0x00), (0x12, 0x00), (0x98, 0x41)], got

    # warp resmi CB50/CB4F ke kota, toko bunga, farm, gudang, kandang
    for mode in (19, 20, 1, 5, 3, 4, 8, 2):
        m[0xCB50] = mode
        m[0xCB4F] = 1
        T.tick(pb, 240)
        bad = [hex(a) for a, v in sent.items() if m[a] != v]
        print(f"warp mode {mode}: akhir={m[0xC0A7]}, sentinel berubah={bad}")
        assert m[0xC0A7] == mode and not bad
    pb.stop(save=True)

    # reboot: CONTINUE harus mengenali save + sentinel tetap
    pb = boot()
    T.tick(pb, 1800)
    T.press(pb, "start", 8, 120)
    T.tick(pb, 120)
    m = pb.memory
    bad = [hex(a) for a, v in sent.items() if m[a] != v]
    print(f"reboot continue: mode={m[0xC0A7]}, tanggal-1={m[0xB883]}, "
          f"sentinel berubah={bad}")
    assert m[0xC0A7] == 2 and not bad
    pb.stop(save=False)
    print("TES TAHAP 3 LULUS")


if __name__ == "__main__":
    main()
