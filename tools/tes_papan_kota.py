#!/usr/bin/env python3
"""Tes papan nama kota Bahasa Indonesia tahap 4 di PyBoy.

Rute: new game -> farm -> barat ke kota node mode 19, lalu
keliling 8 node dan screenshot papan namanya (Balik, Toko
Bunga, Kedai Jus, Tukang Kayu, Gereja, Toko Alat, Restoran,
Toko Hewan). DMG: dua node pertama. Input berskrip, bukan
main manual. Screenshot ke ~/workspace/your_files/.
Jalankan: .venv/bin/python tools/tes_papan_kota.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T
from tes_tahap3_toko import ke_kota, shot, MOD_ROM

NODE = ["Balik", "TokoBunga", "KedaiJus", "TukangKayu",
        "Gereja", "TokoAlat", "Restoran", "TokoHewan"]


def keliling(cgb, jumlah):
    from pyboy import PyBoy
    pb = PyBoy(str(MOD_ROM), window="null", cgb=cgb)
    pb.set_emulation_speed(0)
    ke_kota(pb, 10)
    awalan = "Screenshot-HMGBC-PapanKota" + ("" if cgb else "-DMG")
    for node in range(jumlah):
        if node:
            T.press(pb, "left", 8, 60)
        assert pb.memory[0xCD2A] == node, \
            f"node {pb.memory[0xCD2A]} != {node}"
        shot(pb, f"{awalan}-{node}-{NODE[node]}.png")
    pb.stop(save=False)


def main():
    assert MOD_ROM.exists(), "jalankan tools/build_mod_teks.py dulu"
    T.shot = lambda pb, name, scale=4: None
    keliling(cgb=True, jumlah=8)
    keliling(cgb=False, jumlah=2)
    print("SEMUA TES PAPAN KOTA TAHAP 4 LULUS")


if __name__ == "__main__":
    main()
