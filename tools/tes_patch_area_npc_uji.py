#!/usr/bin/env python3
"""Tes patch uji area + NPC diam di PyBoy (CGB).

ROM mod lokal hasil tools/build_patch_area_npc_uji.py (build/),
tidak didistribusikan. Rute: new game -> keluar rumah -> area uji
pagar selatan rumah -> NPC diam di (168, 320) -> dialog tombol A
(pesan lama id 49) -> bukti collision sel NPC dan pagar, celah
pagar bisa dilewati. Screenshot ke ~/workspace/your_files/.

Jalankan: .venv/bin/python tools/tes_patch_area_npc_uji.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T

MOD_ROM = ROOT / "build/HarvestMoonGBC-AreaNPCUji-mod.gbc"
YOUR_FILES = Path.home() / "workspace/your_files"


def shot(pb, nama):
    img = pb.screen.image.convert("RGB")
    img = img.resize((img.width * 4, img.height * 4), 0)
    p = YOUR_FILES / nama
    img.save(p)
    print("shot", p)


def sprite_npc(pb):
    """Entri OAM NPC: tile $D0-$D5, attr $0F."""
    m = pb.memory
    return [(m[0xFE00 + i * 4], m[0xFE00 + i * 4 + 1],
             m[0xFE00 + i * 4 + 2], m[0xFE00 + i * 4 + 3])
            for i in range(40)
            if 0xD0 <= m[0xFE00 + i * 4 + 2] <= 0xD5
            and m[0xFE00 + i * 4 + 3] == 0x0F]


def lapor(pb, label):
    npc = sprite_npc(pb)
    print(f"{label}: mode={pb.memory[0xC0A7]} pos={T.posisi(pb)} "
          f"dialog={pb.memory[0xCB52]} sprite_npc={len(npc)} {npc}")
    return npc


def main():
    assert MOD_ROM.exists(), "jalankan tools/build_patch_area_npc_uji.py dulu"
    from pyboy import PyBoy

    # Screenshot bawaan tes_emulator jangan menimpa bukti tahap 1.
    T.shot = lambda pb, name, scale=4: None

    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.tick(pb, 60)
    npc = lapor(pb, "depan rumah")
    assert pb.memory[0xC0A7] == 1, "harus di farm mode 1"
    assert len(npc) == 6, "NPC harus tampil 6 sprite di area uji"
    shot(pb, "Screenshot-HMGBC-AreaNPCUji-Farm.png")

    # Ke barat NPC: x 144 (kolom 9), y 320 (baris 21).
    T.goto(pb, y=320, tol=2)
    T.goto(pb, x=144, tol=2)
    T.tick(pb, 30)
    npc = lapor(pb, "barat NPC")
    assert len(npc) == 6
    shot(pb, "Screenshot-HMGBC-AreaNPCUji-NPC.png")

    # Collision sel NPC: jalan kanan menabrak, tidak menembus x 160.
    T.hold(pb, ["right"], 90)
    x, y = T.posisi(pb)
    print(f"tabrak NPC: pos=({x},{y})")
    assert x < 160, "pemain menembus sel NPC"

    # Dialog tombol A: pesan lama id 49, dua halaman.
    T.goto(pb, x=144, tol=2)
    T.press(pb, "a", 8, 150)
    lapor(pb, "dialog halaman 1")
    assert pb.memory[0xCB52] == 49, "dialog NPC id 49 harus aktif"
    shot(pb, "Screenshot-HMGBC-AreaNPCUji-Dialog1.png")
    T.press(pb, "a", 8, 150)
    lapor(pb, "dialog halaman 2")
    shot(pb, "Screenshot-HMGBC-AreaNPCUji-Dialog2.png")
    T.press(pb, "a", 8, 90)
    lapor(pb, "dialog selesai")
    assert pb.memory[0xCB52] == 0xFF, "dialog harus selesai"

    # Collision pagar: di kolom 5 jalan selatan mentok sebelum
    # baris pagar 22 (piksel atas sel 352).
    T.goto(pb, x=88, tol=2)
    T.goto(pb, y=320, tol=2)
    T.hold(pb, ["down"], 120)
    x, y = T.posisi(pb)
    print(f"tabrak pagar: pos=({x},{y})")
    assert y < 340, "pemain menembus pagar area uji"
    shot(pb, "Screenshot-HMGBC-AreaNPCUji-Pagar.png")

    # Celah pagar kolom 7 (x 120) bisa dilewati ke selatan.
    T.goto(pb, y=320, tol=2)
    T.goto(pb, x=120, tol=2)
    T.hold(pb, ["down"], 160)
    x, y = T.posisi(pb)
    print(f"lewat celah: pos=({x},{y})")
    assert y > 352, "celah pagar harus bisa dilewati"
    lapor(pb, "selatan pagar")
    shot(pb, "Screenshot-HMGBC-AreaNPCUji-Celah.png")

    pb.stop(save=False)
    print("SEMUA TES LULUS")


if __name__ == "__main__":
    main()
