#!/usr/bin/env python3
"""Tes emulator Harvest Moon GBC (USA) pakai PyBoy — jalur stamina.

ROM pribadi user, tidak didistribusikan. Skrip ini bersih: boot mode CGB,
masuk new game, ambil cangkul di gudang alat, ayunkan berulang, lalu diff
RAM untuk menemukan byte stamina. Jalankan dengan venv workspace:

    ~/workspace/hm-gbc-decomp/.venv/bin/python tools/tes_emulator.py

Alamat penting hasil tes (lihat research/emulator-stamina.md):
    SRAM B8ED = stamina sekarang (0..100), B8EE = 100 (dugaan maks)
    SRAM B8EF-B8F0 / WRAM CCCA-CCCB = uang (little-endian)
    SRAM B881/B882 = menit (0..14) / jam, B88B = tanggal, B883 = hari berlalu
    WRAM C606-C607 / C608-C609 = posisi pemain X/Y (pixel, little-endian)
Catatan: alamat SRAM dibaca saat bank SRAM game sedang aktif di area save;
nomor bank persisnya belum dipastikan dari PyBoy.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROM = Path.home() / "workspace/user/files/Harvest_Moon_GBC__USA___SGB_Enhanced___GB_Compatible.gbc"

STAMINA = 0xB8ED
STAMINA_MAKS_DUGAAN = 0xB8EE
UANG_SRAM = 0xB8EF
UANG_WRAM = 0xCCCA
MENIT, JAM, TANGGAL = 0xB881, 0xB882, 0xB88B


def boot():
    from pyboy import PyBoy

    pb = PyBoy(str(ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)  # unlimited
    return pb


def tick(pb, n=1):
    for _ in range(n):
        pb.tick()


def press(pb, btn, hold=8, wait=12):
    pb.button_press(btn)
    tick(pb, hold)
    pb.button_release(btn)
    tick(pb, wait)


def hold(pb, btns, n):
    """Tahan tombol (list) selama n frame. B+arah = lari."""
    for b in btns:
        pb.button_press(b)
    tick(pb, n)
    for b in btns:
        pb.button_release(b)
    tick(pb, 10)


def shot(pb, name, scale=4):
    img = pb.screen.image.convert("RGB")
    if scale != 1:
        img = img.resize((img.width * scale, img.height * scale), 0)  # NEAREST
    p = ROOT / name
    img.save(p)
    print("shot", p)
    return p


def snapshot(pb):
    m = pb.memory
    return {
        "C000": bytes(m[0xC000:0xD000]),   # WRAM bank 0
        "D000": bytes(m[0xD000:0xE000]),   # WRAM bank aktif (SVBK)
        "HRAM": bytes(m[0xFF80:0xFFFF]),
        "SRAM": bytes(m[0xA000:0xC000]),   # bank SRAM aktif
    }


def diff(a, b, label=""):
    out = []
    for region, base in [("C000", 0xC000), ("D000", 0xD000),
                         ("HRAM", 0xFF80), ("SRAM", 0xA000)]:
        x, y = a[region], b[region]
        for i in range(min(len(x), len(y))):
            if x[i] != y[i]:
                out.append((region, base + i, x[i], y[i]))
    if label:
        print(f"== diff {label}: {len(out)} byte berubah")
    for r, addr, old, new in out:
        print(f"  {r}:{addr:04X} {old:3d} -> {new:3d} delta {new - old:+d}")
    return out


def stamina(pb):
    return pb.memory[STAMINA]


def new_game(pb):
    """Title -> nama AAAA -> Male -> Dog -> nama hewan AAAA -> dialog pembuka."""
    tick(pb, 1800)                      # intro sampai title START
    shot(pb, "screenshot-title.png")
    press(pb, "start", 8, 60)           # langsung layar Name? (tanpa save)
    for _ in range(4):
        press(pb, "a", 8, 30)           # AAAA
    press(pb, "start", 8, 40)           # kursor lompat ke END
    press(pb, "a", 8, 80)               # konfirmasi nama
    press(pb, "a", 8, 80)               # Male
    press(pb, "a", 8, 80)               # Dog
    for _ in range(4):
        press(pb, "a", 8, 30)           # nama hewan AAAA
    press(pb, "start", 8, 40)
    press(pb, "a", 8, 120)
    for _ in range(80):                 # dialog peri + tur farm
        press(pb, "a", 6, 90)
    tick(pb, 60)
    shot(pb, "screenshot-farm-rumah.png")


def keluar_rumah(pb):
    hold(pb, ["left"], 40)
    hold(pb, ["down"], 140)
    shot(pb, "screenshot-farm-luar.png")


def posisi(pb):
    m = pb.memory
    return (m[0xC606] + 256 * m[0xC607], m[0xC608] + 256 * m[0xC609])


def goto(pb, x=None, y=None, lari=True, tol=4, maks=400):
    """Jalan closed-loop ke koordinat pixel (satu sumbu) pakai C606/C608."""
    for _ in range(maks):
        px, py = posisi(pb)
        if x is not None and abs(px - x) <= tol:
            return True
        if y is not None and abs(py - y) <= tol:
            return True
        if x is not None:
            arah = "right" if px < x else "left"
        else:
            arah = "down" if py < y else "up"
        hold(pb, (["b", arah] if lari else [arah]), 4)
    print("goto mentok", x, y, "di", posisi(pb))
    return False


def ke_gudang_alat(pb):
    """Dari depan rumah ke gudang alat kecil di tenggara farm (waypoint)."""
    goto(pb, y=414)
    goto(pb, x=184)
    goto(pb, y=381)
    goto(pb, x=296)
    goto(pb, y=365)
    goto(pb, x=344)
    goto(pb, x=328, tol=2)
    goto(pb, y=428)
    goto(pb, x=388)
    hold(pb, ["b", "up"], 90)  # masuk pintu
    shot(pb, "screenshot-gudang-alat.png")


def ambil_cangkul_dan_keluar(pb):
    # Rak bawah kanan: Sickle, Hoe, Hammer, Ax. Cangkul di x=116.
    goto(pb, x=116, lari=False)
    hold(pb, ["up"], 10)
    press(pb, "a", 8, 60)
    shot(pb, "screenshot-ambil-hoe.png")
    goto(pb, x=88, lari=False)
    hold(pb, ["down"], 90)
    shot(pb, "screenshot-keluar-gudang.png")


def main():
    pb = boot()
    new_game(pb)
    print("status awal: tanggal", pb.memory[TANGGAL],
          "jam", pb.memory[JAM], "menit", pb.memory[MENIT],
          "uang", pb.memory[UANG_SRAM] + 256 * pb.memory[UANG_SRAM + 1],
          "stamina", stamina(pb), "/", pb.memory[STAMINA_MAKS_DUGAAN])
    keluar_rumah(pb)
    ke_gudang_alat(pb)
    ambil_cangkul_dan_keluar(pb)

    # Diam dulu: stamina tidak berubah.
    s0 = stamina(pb)
    tick(pb, 1800)
    print(f"diam 1800 frame: stamina {s0} -> {stamina(pb)}")

    # Ayunkan cangkul 20x, snapshot tiap ayunan, cari byte turun konsisten.
    snaps = [snapshot(pb)]
    vals = [stamina(pb)]
    for i in range(20):
        press(pb, "a", 8, 70)
        snaps.append(snapshot(pb))
        vals.append(stamina(pb))
        print(f"ayunan {i + 1:2d}: stamina B8ED = {vals[-1]}")
    shot(pb, "screenshot-setelah-kerja.png")

    print("byte yang berubah searah >=5x selama 20 ayunan:")
    for region, base in [("C000", 0xC000), ("D000", 0xD000), ("SRAM", 0xA000)]:
        for idx in range(len(snaps[0][region])):
            v = [s[region][idx] for s in snaps]
            deltas = [v[i + 1] - v[i] for i in range(len(v) - 1)]
            nz = [d for d in deltas if d != 0]
            if len(nz) >= 5 and (all(d < 0 for d in nz) or all(d > 0 for d in nz)):
                print(f"  {region}:{base + idx:04X} {v[0]} -> {v[-1]} deltas {deltas}")
    pb.stop(save=False)


if __name__ == "__main__":
    main()
