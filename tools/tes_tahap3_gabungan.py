#!/usr/bin/env python3
"""Tes tahap 3 jalur B: trampoline gabungan HUD stamina + fondasi
NPC uji + teks Indonesia, dialog NPC bergilir, di PyBoy (CGB).

ROM gabungan lokal build/ dibuat dari tiga IPS terpisah diterapkan
berurutan + global checksum dihitung ulang (persis cara launcher).
Rute: new game -> farm (bar + NPC bersamaan) -> tembus NPC ->
dialog varian 0 -> dialog varian 1 -> pagar/celah -> tidur ->
hari 2 dialog varian 3 (bergeser karena tanggal) -> screenshot.
Lalu ROM hanya NPC: NPC tampil, bar tidak ada.

Jalankan: .venv/bin/python tools/tes_tahap3_gabungan.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T
from build_mod_hud import terapkan_ips, md5

YOUR_FILES = Path.home() / "workspace/your_files"
GABUNG_ROM = ROOT / "build/HarvestMoonGBC-GabunganTahap3-mod.gbc"
NPC_ROM = ROOT / "build/HarvestMoonGBC-FondasiNPCUji-mod.gbc"


def buat_rom_gabungan():
    asli = T.ROM.read_bytes()
    hasil = asli
    for nama in ("Mod-HMGBC-HUDStamina.ips",
                 "Mod-HMGBC-TeksIndonesia.ips",
                 "Mod-HMGBC-FondasiNPCUji.ips"):
        hasil = terapkan_ips(hasil, (YOUR_FILES / nama).read_bytes())
    hasil = bytearray(hasil)
    total = (sum(hasil) - hasil[0x014E] - hasil[0x014F]) & 0xFFFF
    hasil[0x014E] = total >> 8
    hasil[0x014F] = total & 0xFF
    GABUNG_ROM.write_bytes(hasil)
    print(f"ROM gabungan tahap 3 lokal MD5 {md5(bytes(hasil))}")
    return GABUNG_ROM


def shot(pb, nama):
    p = YOUR_FILES / nama
    pb.screen.image.convert("RGB").resize((640, 576), 0).save(p)
    print(f"shot {p} mode={pb.memory[0xC0A7]} pos={T.posisi(pb)} "
          f"dialog={pb.memory[0xCB52]} hitung={pb.memory[0xCEF1]} "
          f"tgl={pb.memory[0xB88B]}")


def oam(pb):
    m = pb.memory
    return [(m[0xFE00 + i * 4], m[0xFE00 + i * 4 + 1],
             m[0xFE00 + i * 4 + 2], m[0xFE00 + i * 4 + 3])
            for i in range(40) if m[0xFE00 + i * 4] > 0]


def bar(pb):
    return [e for e in oam(pb) if e[3] == 0x1F and 0xE0 <= e[2] <= 0xED]


def npc(pb):
    return [e for e in oam(pb) if e[3] == 0x0E and 0xD0 <= e[2] <= 0xD5]


def pemain(pb):
    return [e for e in oam(pb) if e[3] in (0x10, 0x11) and e[2] <= 5]


def lapor(pb, label):
    print(f"{label}: mode={pb.memory[0xC0A7]} pos={T.posisi(pb)} "
          f"bar={len(bar(pb))} npc={len(npc(pb))} pemain={len(pemain(pb))} "
          f"dialog={pb.memory[0xCB52]} hitung={pb.memory[0xCEF1]}")


def bicara(pb, label, shot1, shot2):
    """Tekan A di barat NPC, lewati 2 halaman dialog, pastikan selesai."""
    T.press(pb, "a", 8, 170)
    lapor(pb, label + " hal1")
    assert pb.memory[0xCB52] == 11, "dialog NPC id 11 harus aktif"
    for _ in range(30):  # snapshot OAM bisa kena frame transisi
        if len(bar(pb)) == 6 and len(npc(pb)) == 6:
            break
        T.tick(pb, 5)
    assert len(bar(pb)) == 6 and len(npc(pb)) == 6, \
        "bar + NPC harus tetap tampil selama dialog"
    shot(pb, shot1)
    # Halaman 2 berpenutup $FF: dialog menutup sendiri sesudah
    # teksnya selesai digambar (~32 frame), jadi screenshot dulu
    # sebelum tertutup, lalu pastikan memang tertutup.
    T.press(pb, "a", 8, 30)
    lapor(pb, label + " hal2")
    shot(pb, shot2)
    T.tick(pb, 120)
    assert pb.memory[0xCB52] == 0xFF, "dialog harus selesai"
    # Tekan A sekali lagi: pola game untuk menutup window dialog
    # (membersihkan $CB56) sesudah halaman terakhir selesai.
    T.press(pb, "a", 8, 60)
    assert pb.memory[0xCB56] == 0, "state dialog harus bersih"


def main():
    from pyboy import PyBoy
    T.shot = lambda pb, name, scale=4: None
    gabung = buat_rom_gabungan()

    pb = PyBoy(str(gabung), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.tick(pb, 90)
    lapor(pb, "farm gabungan")
    assert pb.memory[0xC0A7] == 1
    assert len(bar(pb)) == 6, "bar stamina harus tampil bersama NPC"
    assert [e[2] for e in bar(pb)] == [0xEC] * 6, "bar penuh tile $EC"
    assert len(npc(pb)) == 6, "NPC harus tampil bersama bar"
    assert len(pemain(pb)) == 6, "sprite pemain harus utuh"
    shot(pb, "Screenshot-HMGBC-Tahap3-Farm-BarNPC.png")

    # Ke barat NPC, collision, lalu dialog varian 0 dan 1.
    T.goto(pb, y=320, tol=2)
    T.goto(pb, x=144, tol=2)
    T.tick(pb, 30)
    lapor(pb, "barat NPC")
    assert len(bar(pb)) == 6 and len(npc(pb)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap3-NPC-Bar.png")
    # Perbaikan collision: NPC tidak lagi sel solid tak terlihat,
    # pemain harus bisa jalan ke timur melewati NPC (laporan user).
    T.hold(pb, ["right"], 90)
    x, y = T.posisi(pb)
    print(f"tembus NPC ke timur: pos=({x},{y})")
    assert x > 184, "pemain masih terhalang NPC"
    T.goto(pb, x=144, tol=2)
    bicara(pb, "dialog varian0",
           "Screenshot-HMGBC-Tahap3-Dialog-V0Hal1.png",
           "Screenshot-HMGBC-Tahap3-Dialog-V0Hal2.png")
    assert pb.memory[0xCEF1] == 1
    bicara(pb, "dialog varian1",
           "Screenshot-HMGBC-Tahap3-Dialog-V1Hal1.png",
           "Screenshot-HMGBC-Tahap3-Dialog-V1Hal2.png")
    assert pb.memory[0xCEF1] == 2

    # Pagar + celah tetap jalan di ROM gabungan.
    T.goto(pb, x=88, tol=2)
    T.goto(pb, y=320, tol=2)
    T.hold(pb, ["down"], 120)
    x, y = T.posisi(pb)
    print(f"tabrak pagar: pos=({x},{y})")
    assert y < 340, "pemain menembus pagar area uji"
    shot(pb, "Screenshot-HMGBC-Tahap3-Pagar.png")
    T.goto(pb, y=320, tol=2)
    T.goto(pb, x=120, tol=2)
    T.hold(pb, ["down"], 160)
    x, y = T.posisi(pb)
    print(f"lewat celah: pos=({x},{y})")
    assert y > 352, "celah pagar harus bisa dilewati"
    shot(pb, "Screenshot-HMGBC-Tahap3-Celah.png")

    # Tidur -> hari 2. Penghitung 2 + tanggal-1 (1) = varian 3,
    # bukan varian 2 seperti kalau masih hari yang sama.
    T.goto(pb, y=320, tol=2)
    T.goto(pb, x=120, tol=2)
    T.hold(pb, ["b", "up"], 120)
    T.tick(pb, 30)
    assert pb.memory[0xC0A7] == 2, "tidak masuk rumah"
    T.goto(pb, y=80)
    T.goto(pb, x=56)
    T.goto(pb, y=64)
    T.hold(pb, ["left"], 8)
    T.press(pb, "a", 8, 90)
    shot(pb, "Screenshot-HMGBC-Tahap3-PromptTidur.png")
    T.press(pb, "a", 8, 120)
    T.tick(pb, 180)
    print(f"bangun hari2: tgl={pb.memory[0xB88B]} stamina={T.stamina(pb)}")
    assert pb.memory[0xB88B] == 2 and T.stamina(pb) == 100
    T.keluar_rumah(pb)
    for _ in range(60):
        T.tick(pb, 10)
        if len(bar(pb)) == 6 and len(npc(pb)) == 6:
            break
    lapor(pb, "farm hari2")
    assert len(bar(pb)) == 6 and len(npc(pb)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap3-Hari2-BarNPC.png")
    T.goto(pb, y=320, tol=2)
    T.goto(pb, x=144, tol=2)
    T.tick(pb, 30)
    bicara(pb, "dialog hari2 varian3",
           "Screenshot-HMGBC-Tahap3-Dialog-Hari2Hal1.png",
           "Screenshot-HMGBC-Tahap3-Dialog-Hari2Hal2.png")
    assert pb.memory[0xCEF1] == 3
    pb.stop(save=False)

    # ROM hanya NPC (tanpa HUD): NPC tampil, bar tidak ada.
    assert NPC_ROM.exists(), "jalankan tools/build_mod_fondasi_npc.py dulu"
    pb = PyBoy(str(NPC_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.tick(pb, 90)
    lapor(pb, "farm hanya NPC")
    assert len(npc(pb)) == 6 and len(bar(pb)) == 0
    shot(pb, "Screenshot-HMGBC-Tahap3-HanyaNPC.png")
    pb.stop(save=False)
    print("SEMUA TES LULUS")


if __name__ == "__main__":
    main()
