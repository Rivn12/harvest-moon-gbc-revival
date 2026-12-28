#!/usr/bin/env python3
"""Tes mod teks Indonesia + Rupiah di PyBoy (input berskrip).

Rute: boot CGB -> layar Nama?/gender/hewan -> dialog pembuka ->
rumah -> farm (SELECT: musim/hari/uang) -> gudang alat -> ambil
cangkul -> ayun -> pulang -> prompt tidur YA/TIDAK -> bangun hari 2.
Lalu sisi DMG (nama/gender/status) dan ROM gabungan HUD Stamina +
teks (kedua IPS diterapkan berurutan, global checksum dihitung ulang
seperti yang dilakukan launcher). Screenshot ke ~/workspace/your_files/.

ROM mod lokal build/, tidak didistribusikan; deliverable hanya IPS,
screenshot, dan video tes.

Jalankan: .venv/bin/python tools/tes_mod_teks.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T
from build_mod_teks import terapkan_ips, md5

MOD_ROM = ROOT / "build/HarvestMoonGBC-TeksIndonesia-mod.gbc"
GABUNG_ROM = ROOT / "build/HarvestMoonGBC-HUDStamina-TeksIndonesia-mod.gbc"
YOUR_FILES = Path.home() / "workspace/your_files"


def shot(pb, nama):
    p = YOUR_FILES / nama
    pb.screen.image.convert("RGB").resize((640, 576), 0).save(p)
    print(f"shot {p} mode={pb.memory[0xC0A7]} pos={T.posisi(pb)} "
          f"stamina={T.stamina(pb)} tgl={pb.memory[T.TANGGAL]}")
    return p


def layar_awal(pb, awalan):
    """Title -> Nama? -> gender -> hewan -> nama hewan -> dialog pembuka."""
    T.tick(pb, 1800)
    shot(pb, f"{awalan}-Title.png")
    T.press(pb, "start", 8, 60)
    shot(pb, f"{awalan}-Nama.png")
    for _ in range(4):
        T.press(pb, "a", 8, 30)
    T.press(pb, "start", 8, 40)
    T.press(pb, "a", 8, 80)
    shot(pb, f"{awalan}-Gender.png")
    T.press(pb, "a", 8, 80)          # Male
    shot(pb, f"{awalan}-Hewan.png")
    T.press(pb, "a", 8, 80)          # Dog
    for _ in range(4):
        T.press(pb, "a", 8, 30)
    T.press(pb, "start", 8, 40)
    T.press(pb, "a", 8, 120)
    T.press(pb, "a", 6, 90)
    T.press(pb, "a", 6, 90)
    shot(pb, f"{awalan}-Dialog-Pembuka.png")
    for _ in range(78):
        T.press(pb, "a", 6, 90)
    T.tick(pb, 60)
    assert pb.memory[0xC0A7] == 2, f"tidak sampai rumah, mode {pb.memory[0xC0A7]}"


def status_select(pb, nama):
    T.tick(pb, 60)
    pb.button_press("select")
    T.tick(pb, 60)
    shot(pb, nama)
    pb.button_release("select")
    T.tick(pb, 30)


def buat_rom_gabungan():
    asli = T.ROM.read_bytes()
    hud = (YOUR_FILES / "Mod-HMGBC-HUDStamina.ips").read_bytes()
    teks = (YOUR_FILES / "Mod-HMGBC-TeksIndonesia.ips").read_bytes()
    gabung = bytearray(terapkan_ips(terapkan_ips(asli, hud), teks))
    # Dua IPS hanya tumpang tindih di global checksum; hitung ulang
    # supaya checksum ROM gabungan benar (launcher melakukan hal sama).
    total = (sum(gabung) - gabung[0x014E] - gabung[0x014F]) & 0xFFFF
    gabung[0x014E] = total >> 8
    gabung[0x014F] = total & 0xFF
    GABUNG_ROM.write_bytes(gabung)
    print(f"ROM gabungan lokal: {GABUNG_ROM} MD5 {md5(bytes(gabung))}")
    return GABUNG_ROM


def main():
    assert MOD_ROM.exists(), "jalankan tools/build_mod_teks.py dulu"
    from pyboy import PyBoy

    # --- CGB: jalur utama ---
    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    layar_awal(pb, "Screenshot-Tes-HMGBC-Teks-1")
    shot(pb, "Screenshot-Tes-HMGBC-Teks-2-Rumah.png")
    T.keluar_rumah(pb)
    assert pb.memory[0xC0A7] == 1, "tidak sampai farm"
    status_select(pb, "Screenshot-Tes-HMGBC-Teks-3-Status-SELECT.png")

    T.ke_gudang_alat(pb)
    shot(pb, "Screenshot-Tes-HMGBC-Teks-4-Gudang-Alat.png")
    T.ambil_cangkul_dan_keluar(pb)
    s_awal = T.stamina(pb)
    for _ in range(5):
        T.press(pb, "a", 8, 70)
    print(f"ayun cangkul 5x: stamina {s_awal} -> {T.stamina(pb)}")
    assert T.stamina(pb) < s_awal, "stamina tidak turun, gameplay macet?"
    shot(pb, "Screenshot-Tes-HMGBC-Teks-5-Gameplay-Farm.png")

    # Pulang dan prompt tidur.
    for kw in [dict(x=328), dict(y=365), dict(x=296), dict(y=381),
               dict(x=184), dict(y=414), dict(x=120), dict(y=312)]:
        assert T.goto(pb, **kw), f"rute pulang mentok di {kw}"
    T.hold(pb, ["b", "up"], 120)
    T.tick(pb, 30)
    assert pb.memory[0xC0A7] == 2, "tidak masuk rumah"
    T.goto(pb, y=80)
    T.goto(pb, x=56)
    T.goto(pb, y=64)
    T.hold(pb, ["left"], 8)
    T.press(pb, "a", 8, 90)
    shot(pb, "Screenshot-Tes-HMGBC-Teks-6-Prompt-Tidur.png")
    T.press(pb, "a", 8, 120)         # YA
    T.tick(pb, 120)
    print(f"bangun: stamina {T.stamina(pb)} tgl {pb.memory[T.TANGGAL]}")
    assert T.stamina(pb) == 100 and pb.memory[T.TANGGAL] == 2
    T.keluar_rumah(pb)
    status_select(pb, "Screenshot-Tes-HMGBC-Teks-7-Status-Hari2.png")
    pb.stop(save=False)

    # --- DMG: sisi bank DMG ---
    pb = PyBoy(str(MOD_ROM), window="null", cgb=False)
    pb.set_emulation_speed(0)
    layar_awal(pb, "Screenshot-Tes-HMGBC-Teks-DMG")
    T.keluar_rumah(pb)
    status_select(pb, "Screenshot-Tes-HMGBC-Teks-DMG-Status-SELECT.png")
    pb.stop(save=False)

    # --- Gabungan HUD Stamina + teks ---
    gabung = buat_rom_gabungan()
    pb = PyBoy(str(gabung), window="null", cgb=True)
    pb.set_emulation_speed(0)
    layar_awal(pb, "Screenshot-Tes-HMGBC-Gabungan")
    T.keluar_rumah(pb)
    status_select(pb, "Screenshot-Tes-HMGBC-Gabungan-Status-HUD.png")
    pb.stop(save=False)
    print("SEMUA TES LULUS")


if __name__ == "__main__":
    main()
