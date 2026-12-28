#!/usr/bin/env python3
"""Tes dialog toko lanjutan tahap 3 di PyBoy (input berskrip).

Rute: new game -> farm -> barat ke kota node mode 19 -> Juice Bar
malam (mode 21), lalu sesi baru Carpenter (22), Church (26), dan
Restaurant (24) siang. Jam diset khusus tes karena jam buka toko
berbeda. Screenshot ke ~/workspace/your_files/.
Jalankan: .venv/bin/python tools/tes_tahap3_toko.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T

MOD_ROM = ROOT / "build/HarvestMoonGBC-TeksIndonesia-mod.gbc"
YOUR_FILES = Path.home() / "workspace/your_files"


def shot(pb, nama):
    p = YOUR_FILES / nama
    pb.screen.image.convert("RGB").resize((640, 576), 0).save(p)
    print(f"shot {p.name} mode={pb.memory[0xC0A7]} node={pb.memory[0xCD2A]}")
    return p


def ke_kota(pb, jam):
    T.new_game(pb)
    T.keluar_rumah(pb)
    pb.memory[T.JAM] = jam
    assert T.goto(pb, y=400)
    for _ in range(40):
        T.hold(pb, ["b", "left"], 30)
        if pb.memory[0xC0A7] == 19:
            break
    T.tick(pb, 120)
    assert pb.memory[0xC0A7] == 19, f"tidak masuk kota, mode {pb.memory[0xC0A7]}"


def masuk_toko(pb, node, mode, nama, langkah=8):
    for _ in range(node):
        T.press(pb, "left", 8, 60)
    assert pb.memory[0xCD2A] == node, f"node {pb.memory[0xCD2A]} != {node}"
    shot(pb, f"Screenshot-HMGBC-Tahap3-Node-{nama}.png")
    T.press(pb, "a", 8, 150)
    assert pb.memory[0xC0A7] == mode, f"{nama}: mode {pb.memory[0xC0A7]} != {mode}"
    shot(pb, f"Screenshot-HMGBC-Tahap3-{nama}-1.png")
    for i in range(2, langkah + 1):
        T.press(pb, "a", 8, 90)
        shot(pb, f"Screenshot-HMGBC-Tahap3-{nama}-{i}.png")


def sesi(jam, node, mode, nama):
    from pyboy import PyBoy
    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    ke_kota(pb, jam)
    masuk_toko(pb, node, mode, nama)
    pb.stop(save=False)


def main():
    assert MOD_ROM.exists(), "jalankan tools/build_mod_teks.py dulu"
    T.shot = lambda pb, name, scale=4: None
    sesi(19, 2, 21, "TokoJus")
    sesi(10, 3, 22, "TukangKayu")
    sesi(10, 4, 26, "Gereja")
    sesi(10, 6, 24, "Restoran")
    print("SEMUA TES TOKO TAHAP3 LULUS")


if __name__ == "__main__":
    main()
