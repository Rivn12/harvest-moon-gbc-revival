#!/usr/bin/env python3
"""Tes patch kota jalan bebas tahap 4 di PyBoy (input berskrip).

Rute CGB: new game -> farm -> gudang alat -> pusat kota mode 8
-> plaza -> district utara mode 10 -> balik pusat -> taman
kolam timur mode 9 (asli) -> balik pusat -> tabrak bangunan
dummy -> warp selatan balik gudang mode 5. Rute DMG singkat:
pusat -> plaza -> utara. Mode 11/12 ladang Peri tidak diubah
(pemain terkunci di spawn bahkan di ROM asli).
Screenshot berlabel tahap 4 ke ~/workspace/your_files/.
Jalankan: .venv/bin/python tools/tes_patch_kota_uji.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T

MOD_ROM = ROOT / "build/HarvestMoonGBC-KotaUji-mod.gbc"
YOUR_FILES = Path.home() / "workspace/your_files"


def shot(pb, nama):
    p = YOUR_FILES / nama
    pb.screen.image.convert("RGB").resize((640, 576), 0).save(p)
    print(f"shot {p.name} mode={pb.memory[0xC0A7]} pos={T.posisi(pb)}")
    return p


def warp(pb, arah, mode_tujuan, label):
    for _ in range(60):
        T.hold(pb, ["b", arah], 20)
        if pb.memory[0xC0A7] == mode_tujuan:
            break
    T.tick(pb, 150)
    assert pb.memory[0xC0A7] == mode_tujuan, \
        f"warp {label}: mode {pb.memory[0xC0A7]}, harus {mode_tujuan}"
    print(f"warp {label}: mode {mode_tujuan} pos {T.posisi(pb)}")


def geser_naik(pb, y):
    """Naik/turun di jalan vertikal sambil menghindari sprite
    Peri asli yang berdiri di kolom tengah area luar."""
    for lane in (104, 72, 136, 168, 56):
        if T.goto(pb, x=lane) and T.goto(pb, y=y):
            break
    else:
        raise AssertionError(f"geser y{y} mentok {T.posisi(pb)}")


def ke_pusat(pb):
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.ke_gudang_alat(pb)
    assert pb.memory[0xC0A7] == 5, "harus gudang mode 5"
    warp(pb, "up", 8, "gudang -> pusat kota")


def main():
    assert MOD_ROM.exists(), "jalankan tools/build_patch_kota_uji.py dulu"
    from pyboy import PyBoy
    T.shot = lambda pb, name, scale=4: None

    # --- CGB rute lengkap empat district ---
    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    ke_pusat(pb)
    shot(pb, "Screenshot-HMGBC-KotaUji4-1-Pusat-Masuk.png")
    assert T.goto(pb, y=120), f"ke plaza mentok {T.posisi(pb)}"
    shot(pb, "Screenshot-HMGBC-KotaUji4-2-Pusat-Plaza.png")
    assert T.goto(pb, y=48), f"ke pintu utara mentok {T.posisi(pb)}"
    warp(pb, "up", 10, "pusat -> utara")
    shot(pb, "Screenshot-HMGBC-KotaUji4-3-Utara-Masuk.png")
    geser_naik(pb, 104)
    shot(pb, "Screenshot-HMGBC-KotaUji4-4-Utara-Plaza.png")
    geser_naik(pb, 192)
    assert T.goto(pb, x=120, tol=2), f"ke pintu selatan mentok {T.posisi(pb)}"
    warp(pb, "down", 8, "utara -> pusat")
    shot(pb, "Screenshot-HMGBC-KotaUji4-5-Pusat-DariUtara.png")
    # Timur ke taman kolam asli mode 9, lalu balik barat.
    assert T.goto(pb, y=176), f"ke jalan timur mentok {T.posisi(pb)}"
    assert T.goto(pb, x=208), f"ke pintu timur mentok {T.posisi(pb)}"
    warp(pb, "right", 9, "pusat -> timur kolam")
    shot(pb, "Screenshot-HMGBC-KotaUji4-6-Timur-Kolam-Masuk.png")
    assert T.goto(pb, x=136), f"jalan kolam mentok {T.posisi(pb)}"
    shot(pb, "Screenshot-HMGBC-KotaUji4-7-Timur-Kolam.png")
    assert T.goto(pb, x=32), f"balik pintu kolam mentok {T.posisi(pb)}"
    warp(pb, "left", 8, "timur kolam -> pusat")
    shot(pb, "Screenshot-HMGBC-KotaUji4-8-Pusat-DariTimur.png")
    assert T.goto(pb, x=120, tol=2), f"ke tengah mentok {T.posisi(pb)}"
    assert T.goto(pb, y=208), f"turun pusat mentok {T.posisi(pb)}"
    T.hold(pb, ["b", "right"], 120)
    x, y = T.posisi(pb)
    print(f"tabrak bangunan: pos=({x},{y})")
    assert x < 144, "pemain menembus bangunan dummy"
    shot(pb, "Screenshot-HMGBC-KotaUji4-9-Pusat-Bangunan.png")
    assert T.goto(pb, x=120, tol=2)
    warp(pb, "down", 5, "pusat -> gudang")
    shot(pb, "Screenshot-HMGBC-KotaUji4-10-BalikGudang.png")
    pb.stop(save=False)

    # --- DMG singkat: pusat + barat ---
    pb = PyBoy(str(MOD_ROM), window="null", cgb=False)
    pb.set_emulation_speed(0)
    ke_pusat(pb)
    assert T.goto(pb, y=120), f"DMG ke plaza mentok {T.posisi(pb)}"
    shot(pb, "Screenshot-HMGBC-KotaUji4-DMG-Pusat-Plaza.png")
    assert T.goto(pb, y=48), f"DMG ke pintu utara mentok {T.posisi(pb)}"
    warp(pb, "up", 10, "DMG pusat -> utara")
    shot(pb, "Screenshot-HMGBC-KotaUji4-DMG-Utara-Masuk.png")
    pb.stop(save=False)
    print("SEMUA TES KOTA UJI TAHAP 4 LULUS")


if __name__ == "__main__":
    main()
