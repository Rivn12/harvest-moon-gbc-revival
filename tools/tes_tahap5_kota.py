#!/usr/bin/env python3
"""Tes kota tahap 5 jalur B di PyBoy (input berskrip).

Rute kota saja CGB: gudang -> pusat -> pintu kedai -> interior
mode 12 -> dialog Sari 2 varian -> tabrak meja/rak -> keluar
depan kedai (72,72) -> district barat mode 11 -> plaza ->
tabrak bangunan -> balik pusat -> utara -> kolam timur ->
balik gudang. DMG: pusat -> interior -> dialog -> keluar ->
barat. Gabungan 4 toggle urutan launcher (HUD, teks, NPC,
kota terakhir): farm bar+NPC+hati+dialog -> pusat -> interior
dialog Sari -> keluar -> barat, direkam video berlabel.
Screenshot ke ~/workspace/your_files/ berlabel Tahap5.
ROM gabungan lokal di /tmp, save pengguna tidak disentuh.
Jalankan: .venv/bin/python tools/tes_tahap5_kota.py
"""
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T
from build_mod_teks import terapkan_ips, md5
from tes_tahap4_hati import bar, npc_cgb, hati_cgb, pemain, tunggu_sprite

MOD_ROM = ROOT / "build/HarvestMoonGBC-KotaUji-mod.gbc"
YOUR_FILES = Path.home() / "workspace/your_files"
TMP_ROM = Path("/tmp/hm-gbc-tahap5-gabungan.gbc")
VIDEO = YOUR_FILES / "Video-Tes-HMGBC-Tahap5-Kota.mp4"
IPS = ("Mod-HMGBC-HUDStamina.ips", "Mod-HMGBC-TeksIndonesia.ips",
       "Mod-HMGBC-FondasiNPCUji.ips", "Mod-HMGBC-KotaUji.ips")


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


def oam(pb):
    m = pb.memory
    return [tuple(m[0xFE00 + i * 4:0xFE00 + i * 4 + 4])
            for i in range(40) if m[0xFE00 + i * 4] > 0]


def sari_cgb(pb):
    return [s for s in oam(pb) if 0xD0 <= s[2] <= 0xD5 and s[3] == 0x0D]


def pemain_kota(pb):
    return [e for e in oam(pb) if e[2] <= 5]


def sari_dmg(pb):
    return [s for s in oam(pb)
            if s[2] in (0xCA, 0xCB, 0xCC, 0xCD, 0xDA, 0xDB)]


def dialog_sari(pb, label, nama_shot=None):
    T.press(pb, "a", 8, 40)
    assert pb.memory[0xCB52] == 84, \
        f"{label}: dialog Sari id 84 harus aktif, dapat {pb.memory[0xCB52]}"
    offset = (pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)) // 86
    T.tick(pb, 110)
    print(f"{label}: varian dialog={offset}")
    if nama_shot:
        shot(pb, nama_shot)
    T.press(pb, "a", 8, 30)
    T.tick(pb, 110)
    if nama_shot:
        shot(pb, nama_shot.replace(".png", "-Hal2.png"))
    T.press(pb, "a", 8, 50)
    assert pb.memory[0xCB52] == 0xFF, f"{label}: dialog harus selesai"
    for _ in range(20):
        T.tick(pb, 30)
        if pb.memory[0xCB56] == 0:
            break
    assert pb.memory[0xCB56] == 0, f"{label}: state dialog harus bersih"
    return offset


def ke_pusat(pb):
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.ke_gudang_alat(pb)
    assert pb.memory[0xC0A7] == 5, "harus gudang mode 5"
    warp(pb, "up", 8, "gudang -> pusat kota")


def ke_kedai(pb, label=""):
    """Dari spawn pusat (120,208) ke depan pintu kedai (72,72)."""
    assert T.goto(pb, y=120), f"{label} ke plaza mentok {T.posisi(pb)}"
    assert T.goto(pb, x=72), f"{label} ke kolom kedai mentok {T.posisi(pb)}"
    assert T.goto(pb, y=72, tol=2), \
        f"{label} ke depan kedai mentok {T.posisi(pb)}"
    warp(pb, "up", 12, f"{label} pusat -> interior kedai")
    assert T.posisi(pb) == (120, 208), T.posisi(pb)


def keluar_kedai(pb, label=""):
    assert T.goto(pb, x=120, tol=2), f"{label} ke kolom pintu {T.posisi(pb)}"
    assert T.goto(pb, y=208), f"{label} ke pintu keluar {T.posisi(pb)}"
    warp(pb, "down", 8, f"{label} interior -> pusat")
    x, y = T.posisi(pb)
    assert abs(x - 72) <= 2 and abs(y - 72) <= 2, \
        f"{label} spawn keluar harus depan kedai (72,72), dapat {(x, y)}"


def tes_kota_cgb():
    from pyboy import PyBoy
    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    ke_pusat(pb)
    shot(pb, "Screenshot-HMGBC-Tahap5-1-Pusat-Masuk.png")
    assert T.goto(pb, y=120)
    assert T.goto(pb, x=72)
    assert T.goto(pb, y=72, tol=2)
    shot(pb, "Screenshot-HMGBC-Tahap5-2-Pintu-Kedai.png")
    warp(pb, "up", 12, "pusat -> interior kedai")
    assert T.posisi(pb) == (120, 208), T.posisi(pb)
    T.tick(pb, 90)
    shot(pb, "Screenshot-HMGBC-Tahap5-3-Interior-Masuk.png")
    assert T.goto(pb, y=112), f"ke karpet mentok {T.posisi(pb)}"
    assert T.goto(pb, x=152), f"ke Sari mentok {T.posisi(pb)}"
    T.tick(pb, 60)
    assert len(sari_cgb(pb)) == 6, f"sprite Sari {len(sari_cgb(pb))} != 6"
    assert len(pemain_kota(pb)) == 6, f"pemain interior {oam(pb)}"
    shot(pb, "Screenshot-HMGBC-Tahap5-4-Sari.png")
    v0 = dialog_sari(pb, "dialog Sari 1",
                     "Screenshot-HMGBC-Tahap5-5-Dialog-Sari.png")
    v1 = dialog_sari(pb, "dialog Sari 2")
    assert (v0, v1) == (0, 1), (v0, v1)
    # Collision meja: dari selatan meja lari ke utara.
    assert T.goto(pb, x=72), f"ke selatan meja mentok {T.posisi(pb)}"
    T.hold(pb, ["b", "up"], 120)
    x, y = T.posisi(pb)
    print(f"tabrak meja: pos=({x},{y})")
    assert y >= 88, "pemain menembus meja kedai"
    shot(pb, "Screenshot-HMGBC-Tahap5-6-Tabrak-Meja.png")
    # Collision rak utara di kolom bebas.
    assert T.goto(pb, x=120)
    T.hold(pb, ["b", "up"], 160)
    x, y = T.posisi(pb)
    print(f"tabrak rak: pos=({x},{y})")
    assert 40 < y < 72, "pemain menembus rak / tidak sampai rak"
    shot(pb, "Screenshot-HMGBC-Tahap5-7-Interior-Rak.png")
    keluar_kedai(pb, "CGB")
    shot(pb, "Screenshot-HMGBC-Tahap5-8-Keluar-Kedai.png")
    # District barat.
    assert T.goto(pb, y=176), f"ke jalan barat mentok {T.posisi(pb)}"
    assert T.goto(pb, x=32), f"ke pintu barat mentok {T.posisi(pb)}"
    warp(pb, "left", 11, "pusat -> district barat")
    assert T.posisi(pb) == (208, 208), T.posisi(pb)
    shot(pb, "Screenshot-HMGBC-Tahap5-9-Barat-Masuk.png")
    assert T.goto(pb, x=168), f"geser barat mentok {T.posisi(pb)}"
    assert T.goto(pb, y=120), f"ke plaza barat mentok {T.posisi(pb)}"
    assert T.goto(pb, x=120), f"ke tengah barat mentok {T.posisi(pb)}"
    shot(pb, "Screenshot-HMGBC-Tahap5-10-Barat-Plaza.png")
    assert T.goto(pb, x=72)
    T.hold(pb, ["b", "up"], 160)
    x, y = T.posisi(pb)
    print(f"tabrak bangunan barat: pos=({x},{y})")
    assert y >= 40, "pemain menembus bangunan barat"
    shot(pb, "Screenshot-HMGBC-Tahap5-11-Barat-Bangunan.png")
    assert T.goto(pb, y=208, tol=1), f"ke jalan pulang barat mentok {T.posisi(pb)}"
    assert T.goto(pb, x=208), f"ke pintu timur barat mentok {T.posisi(pb)}"
    warp(pb, "right", 8, "barat -> pusat")
    assert T.posisi(pb) == (32, 176), T.posisi(pb)
    shot(pb, "Screenshot-HMGBC-Tahap5-12-Balik-Pusat-Barat.png")
    # Regresi utara + kolam timur + gudang.
    assert T.goto(pb, x=120, tol=2)
    assert T.goto(pb, y=48), f"ke pintu utara mentok {T.posisi(pb)}"
    warp(pb, "up", 10, "pusat -> utara")
    shot(pb, "Screenshot-HMGBC-Tahap5-13-Utara.png")
    for lane in (104, 72, 136):
        if T.goto(pb, x=lane) and T.goto(pb, y=192):
            break
    assert T.goto(pb, x=120, tol=2)
    warp(pb, "down", 8, "utara -> pusat")
    assert T.goto(pb, y=176)
    assert T.goto(pb, x=208)
    warp(pb, "right", 9, "pusat -> kolam timur")
    shot(pb, "Screenshot-HMGBC-Tahap5-14-Kolam-Timur.png")
    assert T.goto(pb, x=32)
    warp(pb, "left", 8, "kolam timur -> pusat")
    assert T.goto(pb, x=120, tol=2)
    assert T.goto(pb, y=208)
    warp(pb, "down", 5, "pusat -> gudang")
    shot(pb, "Screenshot-HMGBC-Tahap5-15-Balik-Gudang.png")
    pb.stop(save=False)
    print("TES KOTA CGB TAHAP 5 LULUS")


def tes_kota_dmg():
    from pyboy import PyBoy
    pb = PyBoy(str(MOD_ROM), window="null", cgb=False)
    pb.set_emulation_speed(0)
    ke_pusat(pb)
    ke_kedai(pb, "DMG")
    T.tick(pb, 90)
    shot(pb, "Screenshot-HMGBC-Tahap5-DMG-1-Interior.png")
    assert T.goto(pb, y=112)
    assert T.goto(pb, x=152)
    T.tick(pb, 60)
    print(f"sprite Sari DMG terdeteksi: {len(sari_dmg(pb))}")
    shot(pb, "Screenshot-HMGBC-Tahap5-DMG-2-Sari.png")
    dialog_sari(pb, "dialog Sari DMG",
                "Screenshot-HMGBC-Tahap5-DMG-3-Dialog-Sari.png")
    keluar_kedai(pb, "DMG")
    shot(pb, "Screenshot-HMGBC-Tahap5-DMG-4-Keluar-Kedai.png")
    assert T.goto(pb, y=176)
    assert T.goto(pb, x=32)
    warp(pb, "left", 11, "DMG pusat -> barat")
    assert T.goto(pb, x=168)
    assert T.goto(pb, y=120)
    assert T.goto(pb, x=120)
    shot(pb, "Screenshot-HMGBC-Tahap5-DMG-5-Barat-Plaza.png")
    pb.stop(save=False)
    print("TES KOTA DMG TAHAP 5 LULUS")


class Rekam:
    W, H, FPS = 720, 756, 30

    def __init__(self, pb):
        self.pb, self.frames = pb, 0
        self.judul = self.caption = ""
        self.ff = subprocess.Popen(
            ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
             "-s", f"{self.W}x{self.H}", "-r", str(self.FPS), "-i", "-",
             "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(VIDEO)],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL)
        self.f_judul = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
        self.f_cap = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)

    def segmen(self, judul, caption):
        self.judul, self.caption = judul, caption
        print(f"[{self.frames / self.FPS:5.1f}s] {judul}")

    def frame(self):
        kanvas = Image.new("RGB", (self.W, self.H), (24, 24, 28))
        gambar = self.pb.screen.image.convert("RGB").resize((640, 576), 0)
        kanvas.paste(gambar, (40, 84))
        d = ImageDraw.Draw(kanvas)
        d.text((40, 28), self.judul, font=self.f_judul, fill=(255, 255, 255))
        d.text((40, 684), self.caption, font=self.f_cap, fill=(220, 220, 220))
        self.ff.stdin.write(kanvas.tobytes())
        self.frames += 1

    def tutup(self):
        self.ff.stdin.close()
        self.ff.wait()
        print(f"video {VIDEO.name} {self.frames / self.FPS:.1f} detik")


def buat_rom_gabungan():
    asli = T.ROM.read_bytes()
    hasil = asli
    for nama in IPS:  # urutan launcher: kota terakhir
        hasil = terapkan_ips(hasil, (YOUR_FILES / nama).read_bytes())
    hasil = bytearray(hasil)
    total = (sum(hasil) - hasil[0x014E] - hasil[0x014F]) & 0xFFFF
    hasil[0x014E], hasil[0x014F] = total >> 8, total & 0xFF
    TMP_ROM.write_bytes(hasil)
    for ext in (".ram", ".rtc"):
        p = TMP_ROM.with_suffix(TMP_ROM.suffix + ext)
        if p.exists():
            p.unlink()
    print(f"ROM gabungan 4 toggle lokal MD5 {md5(bytes(hasil))}")
    return TMP_ROM


def tes_gabungan():
    from pyboy import PyBoy
    rom = buat_rom_gabungan()
    pb = PyBoy(str(rom), window="null", cgb=True)
    pb.set_emulation_speed(0)
    rekam = Rekam(pb)
    aktif, hitung = [False], [0]
    tick_asli = T.tick

    def tick_rekam(pb_, n=1):
        for _ in range(n):
            pb_.tick()
            hitung[0] += 1
            if aktif[0] and hitung[0] % 2 == 0:
                rekam.frame()

    T.tick = tick_rekam
    try:
        T.new_game(pb)
        T.keluar_rumah(pb)
        T.tick(pb, 90)
        rekam.segmen("Gabungan tahap 5: farm",
                     "Bar stamina + NPC farm + hati, teks Indonesia.")
        tunggu_sprite(pb, lambda p: len(bar(p)) == 6
                      and len(npc_cgb(p)) == 6 and len(hati_cgb(p)) == 1
                      and len(pemain(p)) == 6, "farm gabungan tahap 5")
        shot(pb, "Screenshot-HMGBC-Tahap5-Gabungan-1-Farm.png")
        assert T.goto(pb, y=336)
        assert T.goto(pb, x=152)
        assert T.goto(pb, y=320)
        T.press(pb, "a", 8, 40)
        assert pb.memory[0xCB52] == 11, "dialog NPC farm id 11 harus aktif"
        T.tick(pb, 110)
        shot(pb, "Screenshot-HMGBC-Tahap5-Gabungan-2-Dialog-Farm.png")
        T.press(pb, "a", 8, 30)
        T.tick(pb, 110)
        T.press(pb, "a", 8, 50)
        assert pb.memory[0xCB52] == 0xFF, "dialog farm harus selesai"
        for _ in range(20):
            T.tick(pb, 30)
            if pb.memory[0xCB56] == 0:
                break
        print(f"state dialog farm sesudah tutup: CB56={pb.memory[0xCB56]}")
        rekam.segmen("Gabungan tahap 5: ke kota",
                     "Gudang alat -> pusat kota jalan bebas.")
        assert T.goto(pb, x=120)
        assert T.goto(pb, y=304)
        T.ke_gudang_alat(pb)
        warp(pb, "up", 8, "gabungan gudang -> pusat")
        shot(pb, "Screenshot-HMGBC-Tahap5-Gabungan-3-Pusat.png")
        rekam.segmen("Gabungan tahap 5: kedai Sari",
                     "Interior bangunan pertama + NPC kota Sari.")
        aktif[0] = True
        ke_kedai(pb, "gabungan")
        assert T.goto(pb, y=112)
        assert T.goto(pb, x=152)
        T.tick(pb, 60)
        assert len(sari_cgb(pb)) == 6, "sprite Sari gabungan != 6"
        assert len(pemain_kota(pb)) == 6, "sprite pemain gabungan rusak"
        assert len(bar(pb)) == 6, "bar HUD gabungan hilang di interior"
        shot(pb, "Screenshot-HMGBC-Tahap5-Gabungan-4-Sari.png")
        dialog_sari(pb, "dialog Sari gabungan",
                    "Screenshot-HMGBC-Tahap5-Gabungan-5-Dialog-Sari.png")
        keluar_kedai(pb, "gabungan")
        rekam.segmen("Gabungan tahap 5: district barat",
                     "Barat dibuka, balik pusat aman.")
        assert T.goto(pb, y=176)
        assert T.goto(pb, x=32)
        warp(pb, "left", 11, "gabungan pusat -> barat")
        assert T.goto(pb, x=168)
        assert T.goto(pb, y=120)
        assert T.goto(pb, x=120)
        assert len(pemain_kota(pb)) == 6 and len(bar(pb)) == 6
        shot(pb, "Screenshot-HMGBC-Tahap5-Gabungan-6-Barat.png")
        assert T.goto(pb, y=208, tol=1)
        assert T.goto(pb, x=208)
        warp(pb, "right", 8, "gabungan barat -> pusat")
        T.tick(pb, 90)
    finally:
        T.tick = tick_asli
        rekam.tutup()
        pb.stop(save=False)
    print("TES GABUNGAN TAHAP 5 LULUS")


def main():
    assert MOD_ROM.exists(), "jalankan tools/build_patch_kota_uji.py dulu"
    T.shot = lambda pb, name, scale=4: None
    sesi = sys.argv[1:] or ["cgb", "dmg", "gabungan"]
    if "cgb" in sesi:
        tes_kota_cgb()
    if "dmg" in sesi:
        tes_kota_dmg()
    if "gabungan" in sesi:
        tes_gabungan()
    print("SEMUA TES KOTA TAHAP 5 LULUS")


if __name__ == "__main__":
    main()
