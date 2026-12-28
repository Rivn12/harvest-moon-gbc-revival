#!/usr/bin/env python3
"""Tes integrasi tahap 4: SEMUA toggle launcher digabung (HUD stamina +
teks Indonesia + fondasi NPC+hati + kota uji) di PyBoy CGB dan DMG.

ROM gabungan lokal dibuat dari empat IPS + checksum ulang persis
launcher, disalin ke /tmp (save pengguna tidak disentuh, ROM tidak
dibagikan). Rute CGB direkam video singkat berlabel input berskrip:
farm (bar+NPC+hati) -> ngobrol +5 -> hadiah benih +10 level 1 ->
gudang -> pusat kota -> plaza -> district utara -> balik gudang.
Sesi papan kota mode 19 (Balik/Toko Bunga/Gereja) dan sesi DMG
(farm bar+NPC+hati+dialog -> pusat kota plaza) terpisah, ROM sama.
Benih hadiah disemai lewat memori emulator (simulasi punya benih).
Jalankan: .venv/bin/python tools/tes_tahap4_gabungan.py
"""
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T
from build_mod_hud import terapkan_ips, md5
from tes_tahap4_hati import bar, npc_cgb, hati_cgb, npc_dmg, hati_dmg, pemain, hati, tunggu_sprite

YOUR_FILES = Path.home() / "workspace/your_files"
GABUNG_ROM = ROOT / "build/HarvestMoonGBC-GabunganTahap4Final-mod.gbc"
TMP_ROM = Path("/tmp/hm-gbc-tahap4-gabungan.gbc")
VIDEO = YOUR_FILES / "Video-Tes-HMGBC-Tahap4-Gabungan.mp4"
IPS = ("Mod-HMGBC-HUDStamina.ips", "Mod-HMGBC-TeksIndonesia.ips",
       "Mod-HMGBC-FondasiNPCUji.ips", "Mod-HMGBC-KotaUji.ips")


def buat_rom_gabungan():
    asli = T.ROM.read_bytes()
    hasil = asli
    for nama in IPS:
        hasil = terapkan_ips(hasil, (YOUR_FILES / nama).read_bytes())
    balik = asli
    for nama in reversed(IPS):
        balik = terapkan_ips(balik, (YOUR_FILES / nama).read_bytes())
    beda = [i for i in range(len(hasil)) if hasil[i] != balik[i]]
    assert all(i in (0x14E, 0x14F) for i in beda), \
        f"urutan IPS beda di luar checksum: {[hex(i) for i in beda]}"
    hasil = bytearray(hasil)
    total = (sum(hasil) - hasil[0x014E] - hasil[0x014F]) & 0xFFFF
    hasil[0x014E], hasil[0x014F] = total >> 8, total & 0xFF
    GABUNG_ROM.write_bytes(hasil)
    shutil.copy(GABUNG_ROM, TMP_ROM)
    for ext in (".ram", ".rtc"):
        p = TMP_ROM.with_suffix(TMP_ROM.suffix + ext)
        if p.exists():
            p.unlink()
    print(f"ROM gabungan 4 toggle lokal MD5 {md5(bytes(hasil))}, "
          "urutan IPS apa pun sama di luar checksum")
    return TMP_ROM


def shot(pb, nama):
    p = YOUR_FILES / nama
    pb.screen.image.convert("RGB").resize((640, 576), 0).save(p)
    print(f"shot {p.name} mode={pb.memory[0xC0A7]} pos={T.posisi(pb)} "
          f"hati={hati(pb)}")
    return p


def interaksi(pb, tombol, label, nama_shot=None):
    T.press(pb, tombol, 8, 40)
    assert pb.memory[0xCB52] == 11, f"{label}: dialog NPC harus aktif"
    offset = (pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)) // 86
    T.tick(pb, 110)
    print(f"{label}: indeks dialog={offset} hati={hati(pb)}")
    if nama_shot:
        shot(pb, nama_shot)
    T.press(pb, "a", 8, 30)
    T.tick(pb, 110)
    assert pb.memory[0xCB52] == 0xFF, f"{label}: dialog harus selesai"
    T.press(pb, "a", 8, 50)
    assert pb.memory[0xCB56] == 0, f"{label}: state dialog harus bersih"
    return offset


def warp(pb, arah, mode_tujuan, label):
    for _ in range(60):
        T.hold(pb, ["b", arah], 20)
        if pb.memory[0xC0A7] == mode_tujuan:
            break
    T.tick(pb, 150)
    assert pb.memory[0xC0A7] == mode_tujuan, \
        f"warp {label}: mode {pb.memory[0xC0A7]}, harus {mode_tujuan}"
    print(f"warp {label}: mode {mode_tujuan} pos {T.posisi(pb)}")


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


def tes_cgb(rom):
    from pyboy import PyBoy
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
        aktif[0] = True
        rekam.segmen("Gabungan tahap 4: farm",
                     "Bar stamina + NPC + hati, teks Indonesia aktif.")
        tunggu_sprite(pb, lambda p: len(bar(p)) == 6 and len(npc_cgb(p)) == 6
                      and len(hati_cgb(p)) == 1 and len(pemain(p)) == 6,
                      "farm gabungan CGB")
        assert hati(pb) == (0, 0, 0, 0, 0), hati(pb)
        shot(pb, "Screenshot-HMGBC-Tahap4Gabungan-1-Farm.png")

        T.goto(pb, y=320, tol=2)
        T.goto(pb, x=144, tol=2)
        T.tick(pb, 30)
        rekam.segmen("Ngobrol dengan NPC", "Hati +5, dialog Hati 0.")
        off = interaksi(pb, "a", "ngobrol gabungan",
                        "Screenshot-HMGBC-Tahap4Gabungan-2-Dialog.png")
        assert off in (0, 1) and hati(pb) == (5, 0, 1, 1, 0), (off, hati(pb))

        pb.memory[0xB8F8] = 0x04   # semai benih turnip (simulasi)
        pb.memory[0xB8FB] = 0
        rekam.segmen("Hadiah benih", "Tombol B: hati +10, naik level 1.")
        off = interaksi(pb, "b", "hadiah gabungan",
                        "Screenshot-HMGBC-Tahap4Gabungan-3-Hadiah.png")
        assert off == 10 and hati(pb) == (15, 1, 3, 1, 1), (off, hati(pb))
        assert pb.memory[0xB8F8] == 0xFF, "benih harus dikonsumsi"

        rekam.segmen("Ke kota uji", "Lewat gudang alat, pintu utara.")
        aktif[0] = False  # perjalanan ke gudang tidak direkam (lama)
        T.ke_gudang_alat(pb)
        aktif[0] = True
        assert pb.memory[0xC0A7] == 5, "harus gudang mode 5"
        warp(pb, "up", 8, "gudang -> pusat kota")
        shot(pb, "Screenshot-HMGBC-Tahap4Gabungan-4-PusatKota.png")
        assert T.goto(pb, y=120), f"ke plaza mentok {T.posisi(pb)}"
        T.tick(pb, 60)
        shot(pb, "Screenshot-HMGBC-Tahap4Gabungan-5-Plaza.png")
        rekam.segmen("Plaza pusat kota", "Bangunan dummy, kios, pohon, jalan.")
        T.tick(pb, 90)
        assert T.goto(pb, y=48), f"ke pintu utara mentok {T.posisi(pb)}"
        warp(pb, "up", 10, "pusat -> district utara")
        for lane in (104, 72, 136, 168, 56):
            if T.goto(pb, x=lane) and T.goto(pb, y=104):
                break
        else:
            raise AssertionError(f"district utara mentok {T.posisi(pb)}")
        shot(pb, "Screenshot-HMGBC-Tahap4Gabungan-6-Utara.png")
        rekam.segmen("District utara", "District baru tahap 4.")
        T.tick(pb, 90)
    finally:
        T.tick = tick_asli
        rekam.tutup()
    pb.stop(save=False)


def tes_papan(rom):
    from pyboy import PyBoy
    pb = PyBoy(str(rom), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.new_game(pb)
    T.keluar_rumah(pb)
    pb.memory[T.JAM] = 10
    assert T.goto(pb, y=400)
    for _ in range(40):
        T.hold(pb, ["b", "left"], 30)
        if pb.memory[0xC0A7] == 19:
            break
    T.tick(pb, 120)
    assert pb.memory[0xC0A7] == 19, f"tidak masuk kota node, mode {pb.memory[0xC0A7]}"
    for node, nama in ((0, "Balik"), (1, "TokoBunga"), (4, "Gereja")):
        while pb.memory[0xCD2A] != node:
            T.press(pb, "left", 8, 60)
        shot(pb, f"Screenshot-HMGBC-Tahap4Gabungan-Papan-{nama}.png")
    pb.stop(save=False)


def tes_dmg(rom):
    from pyboy import PyBoy
    for ext in (".ram", ".rtc"):
        p = rom.with_suffix(rom.suffix + ext)
        if p.exists():
            p.unlink()
    pb = PyBoy(str(rom), window="null", cgb=False)
    pb.set_emulation_speed(0)
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.tick(pb, 120)
    tunggu_sprite(pb, lambda p: len(bar(p)) == 6 and len(npc_dmg(p)) == 6
                  and len(hati_dmg(p)) == 1 and len(pemain(p)) == 6,
                  "farm gabungan DMG")
    print(f"DMG gabungan: bar={len(bar(pb))} npc={len(npc_dmg(pb))} "
          f"hati={len(hati_dmg(pb))} pemain={len(pemain(pb))}")
    shot(pb, "Screenshot-HMGBC-Tahap4Gabungan-DMG-1-Farm.png")
    T.goto(pb, y=320, tol=2)
    T.goto(pb, x=144, tol=2)
    T.tick(pb, 60)
    off = interaksi(pb, "a", "DMG ngobrol gabungan",
                    "Screenshot-HMGBC-Tahap4Gabungan-DMG-2-Dialog.png")
    assert off in (0, 1) and hati(pb) == (5, 0, 1, 1, 0), (off, hati(pb))
    T.ke_gudang_alat(pb)
    assert pb.memory[0xC0A7] == 5, "DMG harus gudang mode 5"
    warp(pb, "up", 8, "DMG gudang -> pusat kota")
    assert T.goto(pb, y=120), f"DMG ke plaza mentok {T.posisi(pb)}"
    T.tick(pb, 60)
    shot(pb, "Screenshot-HMGBC-Tahap4Gabungan-DMG-3-Plaza.png")
    pb.stop(save=False)


def main():
    T.shot = lambda pb, name, scale=4: None
    rom = buat_rom_gabungan()
    tes_cgb(rom)
    tes_papan(rom)
    tes_dmg(rom)
    print("SEMUA TES GABUNGAN TAHAP 4 LULUS")


if __name__ == "__main__":
    main()
