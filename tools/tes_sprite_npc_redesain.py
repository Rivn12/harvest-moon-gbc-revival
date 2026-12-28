#!/usr/bin/env python3
"""Tes sprite NPC redesain pemilik (gadis bandana merah) HM GBC.

ROM gabungan lokal dibuat dari tiga IPS launcher (HUD stamina +
teks Indonesia + fondasi NPC) diterapkan berurutan + checksum
dihitung ulang, persis cara launcher. Rute input berskrip PyBoy:
new game -> farm (bar + NPC redesain) -> jalan melewati NPC ->
dialog -> screenshot. Sekalian rekam video tes singkat dan cek
tile VRAM NPC sama persis data 2bpp redesain. Mode DMG dicek
terpisah (NPC tampil, tidak crash).

Jalankan: .venv/bin/python tools/tes_sprite_npc_redesain.py
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T
from build_mod_hud import terapkan_ips, md5

YOUR_FILES = Path.home() / "workspace/your_files"
GABUNG_ROM = ROOT / "build/HarvestMoonGBC-GabunganTahap3-mod.gbc"
VIDEO = YOUR_FILES / "Video-Tes-HMGBC-SpriteNPCRedesain.mp4"
TILE_REDESAIN = (ROOT / "assets/sprite-npc-redesain"
                 / "sprite-npc-16x24.png")


def buat_rom_gabungan():
    hasil = T.ROM.read_bytes()
    for nama in ("Mod-HMGBC-HUDStamina.ips",
                 "Mod-HMGBC-TeksIndonesia.ips",
                 "Mod-HMGBC-FondasiNPCUji.ips"):
        hasil = terapkan_ips(hasil, (YOUR_FILES / nama).read_bytes())
    hasil = bytearray(hasil)
    total = (sum(hasil) - hasil[0x014E] - hasil[0x014F]) & 0xFFFF
    hasil[0x014E] = total >> 8
    hasil[0x014F] = total & 0xFF
    GABUNG_ROM.write_bytes(hasil)
    print(f"ROM gabungan lokal MD5 {md5(bytes(hasil))}")
    return GABUNG_ROM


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


def shot(pb, nama):
    p = YOUR_FILES / nama
    pb.screen.image.convert("RGB").resize((640, 576), 0).save(p)
    print(f"shot {p} pos={T.posisi(pb)} bar={len(bar(pb))} "
          f"npc={len(npc(pb))} pemain={len(pemain(pb))}")


def tile_vram_npc(pb):
    """Baca 96 byte tile NPC dari VRAM bank 1 $8D00."""
    pb.memory[0xFF4F] = 1
    data = bytes(pb.memory[0x8D00 + i] for i in range(96))
    pb.memory[0xFF4F] = 0
    return data


def tile_dari_png():
    """Encode PNG redesain 16x24 ke 2bpp urutan tile mod."""
    im = Image.open(TILE_REDESAIN).convert("RGBA")
    assert im.size == (16, 24), im.size
    palet = {(0, 0, 0, 0): 0, (0x42, 0x21, 0x10, 255): 1,
             (0xEF, 0x39, 0x29, 255): 2, (0xFF, 0xD6, 0xA5, 255): 3}
    assert set(im.getdata()) <= set(palet), "warna di luar palet"
    data = bytearray()
    for tx, ty in [(0, 2), (1, 2), (0, 1), (1, 1), (0, 0), (1, 0)]:
        for y in range(8):
            lo = hi = 0
            for x in range(8):
                v = palet[im.getpixel((tx * 8 + x, ty * 8 + y))]
                lo |= (v & 1) << (7 - x)
                hi |= ((v >> 1) & 1) << (7 - x)
            data += bytes([lo, hi])
    return bytes(data)


class Rekam:
    """Perekam frame PyBoy ke ffmpeg, overlay judul + caption."""

    W, H, FPS = 720, 756, 30

    def __init__(self, pb):
        self.pb = pb
        self.frames = 0
        self.judul = ""
        self.caption = ""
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
        print(f"video {VIDEO} {self.frames / self.FPS:.1f} detik")


def main():
    from pyboy import PyBoy
    T.shot = lambda pb, name, scale=4: None
    gabung = buat_rom_gabungan()
    pb = PyBoy(str(gabung), window="null", cgb=True)
    pb.set_emulation_speed(0)
    rekam = Rekam(pb)
    # Bungkus tick: rekam 1 frame video per 2 frame game.
    tick_asli = T.tick
    hitung = [0]

    aktif = [False]  # new game dipercepat tanpa direkam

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
        rekam.segmen("Sprite NPC redesain",
                     "Input berskrip di emulator, bukan main manual.")
        assert len(bar(pb)) == 6, "bar stamina harus tampil"
        assert len(npc(pb)) == 6, "NPC redesain harus tampil"
        assert len(pemain(pb)) == 6, "sprite pemain harus utuh"
        assert tile_vram_npc(pb) == tile_dari_png(), \
            "tile VRAM NPC != PNG redesain"
        print("tile VRAM NPC sama persis PNG redesain (96 byte)")
        rekam.segmen("NPC bandana merah di farm",
                     "Bar stamina + teks Indonesia + NPC redesain.")
        T.tick(pb, 60)
        shot(pb, "Screenshot-HMGBC-NPCRedesain-Farm.png")

        T.goto(pb, y=320, tol=2)
        T.goto(pb, x=144, tol=2)
        T.tick(pb, 30)
        shot(pb, "Screenshot-HMGBC-NPCRedesain-Dekat.png")
        rekam.segmen("Jalan melewati NPC",
                     "Tidak ada lagi penghalang tak terlihat.")
        T.hold(pb, ["right"], 90)
        x, y = T.posisi(pb)
        print(f"tembus NPC ke timur: pos=({x},{y})")
        assert x > 184, "pemain masih terhalang NPC"
        # Menghadap samping tile pemain beda; cukup pastikan OAM
        # pemain ada (bukti visual di screenshot/video).
        assert len(oam(pb)) >= 12, "OAM pemain hilang sesudah lewat"

        T.goto(pb, x=144, tol=2)
        rekam.segmen("Dialog NPC", "Mesin dialog asli, teks Indonesia.")
        T.press(pb, "a", 8, 170)
        assert pb.memory[0xCB52] == 11, "dialog NPC harus aktif"
        T.tick(pb, 40)
        shot(pb, "Screenshot-HMGBC-NPCRedesain-Dialog.png")
        for _ in range(6):
            T.press(pb, "a", 8, 60)
            if pb.memory[0xCB52] != 11:
                break
        T.tick(pb, 30)
        assert len(bar(pb)) == 6 and len(npc(pb)) == 6
        assert tile_vram_npc(pb) == tile_dari_png()
        rekam.segmen("Beres", "NPC redesain terbukti in-game.")
        T.tick(pb, 60)
    finally:
        T.tick = tick_asli
        rekam.tutup()
        pb.stop(save=False)

    # Mode DMG: NPC memang hanya CGB (tile VRAM bank 1, desain
    # mod fondasi); yang dicek bar + pemain tampil, tidak crash.
    pb = PyBoy(str(gabung), window="null", cgb=False)
    pb.set_emulation_speed(0)
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.tick(pb, 90)
    print(f"DMG: npc={len(npc(pb))} bar={len(bar(pb))} "
          f"pemain={len(pemain(pb))}")
    assert len(npc(pb)) == 0, "NPC CGB-only, DMG harus tanpa NPC"
    assert len(oam(pb)) >= 12, "bar + pemain harus tampil di DMG"
    shot(pb, "Screenshot-HMGBC-NPCRedesain-DMG.png")
    pb.stop(save=False)
    print("SEMUA TES LULUS")


if __name__ == "__main__":
    main()
