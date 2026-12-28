#!/usr/bin/env python3
"""Tes emulator tahap 5 jalur A: mesin interaksi area luar.

New game -> rumah -> farm -> gudang alat -> utara ke mode 8
(hub area luar asli), lalu ambil jamur forage sel grid (5,9)
id $26 dengan tangan kosong + A (handler 14:$48c7
OutdoorPickupOrNpc). Membuktikan: probe sel depan [$cb33]=$26,
id harga barang dipegang [$b93c]=60 (tabel harga bank 0 $1d4e
indeks 60 = 100G), flag jamur [$ba4e] bit0 terpasang, sel grid
D800 berubah $26 -> $03. Ini fondasi titik interaksi per sel
untuk fitur NPC/objek kota berikutnya.
ROM user disalin ke /tmp; save user tidak disentuh.
  .venv/bin/python tools/tes_sistem_tahap5.py
"""
import pathlib, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import tes_emulator as T
from pyboy import PyBoy

DST = pathlib.Path("/tmp/hmgbc-tahap5.gbc")


def main():
    shutil.copy(T.ROM, DST)
    for ext in (".ram", ".rtc"):
        p = DST.with_suffix(DST.suffix + ext)
        if p.exists():
            p.unlink()
    pb = PyBoy(str(DST), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.new_game(pb)
    m = pb.memory
    assert m[0xC0A7] == 2, f"mode awal {m[0xC0A7]}"
    T.keluar_rumah(pb)
    assert m[0xC0A7] == 1, f"mode farm {m[0xC0A7]}"
    T.ke_gudang_alat(pb)
    assert m[0xC0A7] == 5, f"mode gudang {m[0xC0A7]}"
    for _ in range(30):                  # utara keluar gudang
        T.hold(pb, ["up"], 20)
        if m[0xC0A7] == 8:
            break
    T.tick(pb, 120)
    assert m[0xC0A7] == 8, f"mode area luar {m[0xC0A7]}"
    print(f"mode 8 hub area luar: pos {T.posisi(pb)}, "
          f"[$cc79]={m[0xCC79]}, afeksi NPC [$b9d7]={m[0xB9D7]}")
    T.shot(pb, "screenshot-tahap5-mode8.png")

    sel_jamur = 0xD800 + 9 * 0x22 + 5 * 2   # grid (5,9), stride $22
    assert m[sel_jamur] == 0x26, f"sel jamur {hex(m[sel_jamur])}"
    assert m[0xBA4E] & 1 == 0
    T.goto(pb, y=160)
    T.goto(pb, x=88)
    T.hold(pb, ["up"], 6)                # hadap jamur di (5,9)
    print(f"depan jamur: pos {T.posisi(pb)}, arah {m[0xC60D]}, "
          f"probe [$cb33]={hex(m[0xCB33])}")
    assert m[0xCB33] == 0x26
    T.press(pb, "a", 8, 150)
    print(f"sesudah A: [$b93c]={m[0xB93C]}, [$ba4e]={hex(m[0xBA4E])}, "
          f"sel grid={hex(m[sel_jamur])}/{hex(m[sel_jamur + 1])}")
    assert m[0xB93C] == 60               # id harga forage 100G
    assert m[0xBA4E] & 1 == 1            # flag jamur barat terambil
    assert m[sel_jamur] == 0x03          # sel jadi tunggul biasa
    T.shot(pb, "screenshot-tahap5-forage.png")
    pb.stop(save=False)
    print("TES TAHAP 5 LULUS")


if __name__ == "__main__":
    main()
