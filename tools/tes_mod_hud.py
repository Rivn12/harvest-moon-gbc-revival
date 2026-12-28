#!/usr/bin/env python3
"""Tes mod HUD stamina di PyBoy: boot, gameplay, ayunan, screenshot.

ROM mod lokal hasil tools/build_mod_hud.py (build/), tidak
didistribusikan. Rute memakai tools/tes_emulator.py: new game ->
keluar rumah -> gudang alat -> ambil cangkul -> ayun sampai stamina
50 (setengah) lalu 20 (rendah). Screenshot penuh/setengah/rendah +
gameplay SELECT ke ~/workspace/your_files/.

Jalankan: .venv/bin/python tools/tes_mod_hud.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T

MOD_ROM = ROOT / "build/HarvestMoonGBC-HUDStamina-mod.gbc"
YOUR_FILES = Path.home() / "workspace/your_files"


def bar_oam(pb):
    """Entri OAM bar: Y=18, attr $1F (palet 7 + VRAM bank 1 + OBP1)."""
    m = pb.memory
    return [(i, list(m[0xFE00 + i * 4:0xFE00 + i * 4 + 4]))
            for i in range(40)
            if m[0xFE00 + i * 4] == 18 and m[0xFE00 + i * 4 + 3] == 0x1F]


def warna_isi(pb):
    """Warna 2 palet OBJ 7 (BGR555) dari register CGB."""
    m = pb.memory
    m[0xFF6A] = 7 * 8 + 4
    lo = m[0xFF6B]
    m[0xFF6A] = 7 * 8 + 5
    return (m[0xFF6B] << 8) | lo


def lapor(pb, label):
    bar = bar_oam(pb)
    tiles = [e[2] for _, e in bar]
    print(f"{label}: mode={pb.memory[0xC0A7]} stamina={T.stamina(pb)} "
          f"bar {len(bar)} segmen slot={[i for i, _ in bar]} "
          f"tile={[hex(t) for t in tiles]} warna_isi=${warna_isi(pb):04X}")
    return bar


def ayun_sampai(pb, target, maks=80):
    n = 0
    while T.stamina(pb) > target and n < maks:
        T.press(pb, "a", 8, 70)
        n += 1
    print(f"  ayun {n}x -> stamina {T.stamina(pb)} (target <= {target})")
    assert T.stamina(pb) <= target, "stamina tidak turun sesuai target"
    T.tick(pb, 30)  # beri frame untuk hook memperbarui bar


def main():
    assert MOD_ROM.exists(), "jalankan tools/build_mod_hud.py dulu"
    from pyboy import PyBoy

    # --- CGB: jalur utama ---
    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.tick(pb, 1800)
    bar = lapor(pb, "title (bar harus kosong)")
    assert not bar, "bar muncul di title"
    # new_game mengulang tick title; pakai rute aslinya dari awal sesi
    # supaya timing sama persis dengan tes stamina asli.
    pb.stop(save=False)
    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.new_game(pb)
    bar = lapor(pb, "rumah")
    assert len(bar) == 6, "bar tidak tampil di rumah"
    T.keluar_rumah(pb)
    T.tick(pb, 30)
    bar = lapor(pb, "farm penuh")
    assert T.stamina(pb) == 100 and len(bar) == 6
    assert [e[2] for _, e in bar] == [0xEC] * 6, "segmen penuh harus tile $EC"
    assert warna_isi(pb) == 0x1384, "warna penuh harus hijau $1384"
    T.shot(pb, str(YOUR_FILES / "Screenshot-Mod-HMGBC-Stamina-Penuh.png"))

    T.ke_gudang_alat(pb)
    bar = lapor(pb, "gudang")
    assert len(bar) == 6, "bar tidak tampil di gudang"
    T.ambil_cangkul_dan_keluar(pb)

    ayun_sampai(pb, 50)
    bar = lapor(pb, "farm setengah")
    assert warna_isi(pb) == 0x0B1F, "warna setengah harus kuning $0B1F"
    T.shot(pb, str(YOUR_FILES / "Screenshot-Mod-HMGBC-Stamina-Setengah.png"))

    ayun_sampai(pb, 20)
    bar = lapor(pb, "farm rendah")
    assert warna_isi(pb) == 0x0CBF, "warna rendah harus merah $0CBF"
    T.shot(pb, str(YOUR_FILES / "Screenshot-Mod-HMGBC-Stamina-Rendah.png"))

    # SELECT: bar status bawah + bar stamina atas harus coexist.
    pb.button_press("select")
    T.tick(pb, 60)
    lapor(pb, "SELECT status")
    T.shot(pb, str(YOUR_FILES / "Screenshot-Mod-HMGBC-Stamina-Gameplay.png"))
    pb.button_release("select")
    T.tick(pb, 30)
    pb.stop(save=False)

    # --- DMG: bar monokrom segmen penuh/kosong ---
    pb = PyBoy(str(MOD_ROM), window="null", cgb=False)
    pb.set_emulation_speed(0)
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.tick(pb, 30)
    bar = lapor(pb, "DMG farm penuh")
    assert len(bar) == 6, "bar DMG tidak tampil"
    assert [e[2] for _, e in bar] == [0xF4] * 6, "segmen DMG penuh harus $F4"
    T.shot(pb, str(ROOT / "build/screenshot-mod-hud-dmg.png"))
    pb.stop(save=False)
    print("SEMUA TES LULUS")


if __name__ == "__main__":
    main()
