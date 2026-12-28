#!/usr/bin/env python3
"""Rekam tes tahap 3 jalur B jadi MP4: HUD stamina + fondasi NPC
uji + teks Indonesia jalan bersamaan.

Rute input berskrip PyBoy (bukan main manual): new game dipercepat
-> farm (bar hijau + NPC pink bersamaan) -> jalan ke NPC -> tabrak
collision -> dialog varian 0 -> dialog varian 1 -> pagar/celah ->
tidur -> hari 2 dialog varian 3 (bergeser karena tanggal).
ROM gabungan lokal di build/ hanya untuk pemilik ROM dan tidak
dibagikan; deliverable hanya video tes ini.

Jalankan: .venv/bin/python tools/rekam_tes_tahap3.py
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T

MOD_ROM = ROOT / "build/HarvestMoonGBC-GabunganTahap3-mod.gbc"
YOUR_FILES = Path.home() / "workspace/your_files"
VIDEO = YOUR_FILES / "Video-Tes-HMGBC-Tahap3-HUD-NPC.mp4"

W, H = 720, 756
GX, GY = 40, 84
FPS = 30
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_TITLE = ImageFont.truetype(FONT_B, 30)
F_CAP = ImageFont.truetype(FONT_R, 24)
F_SMALL = ImageFont.truetype(FONT_R, 20)
F_BADGE = ImageFont.truetype(FONT_B, 24)


class Rekam:
    """Perekam frame PyBoy ke ffmpeg dengan overlay penjelasan."""

    def __init__(self, pb):
        self.pb = pb
        self.every = 2
        self.counter = 0
        self.frames = 0
        self.judul = ""
        self.caption = ""
        self.ff = subprocess.Popen(
            ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
             "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(VIDEO)],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL)

    def segmen(self, judul, caption, every=2):
        self.judul, self.caption, self.every = judul, caption, every
        self.counter = 0
        print(f"[{self.frames / FPS:6.1f}s] {judul} | "
              f"stamina={T.stamina(self.pb)} tgl={self.pb.memory[T.TANGGAL]} "
              f"pos={T.posisi(self.pb)}", flush=True)

    def _gambar(self):
        img = Image.new("RGB", (W, H), (24, 27, 34))
        d = ImageDraw.Draw(img)
        badge = "Tahap 3"
        bw = d.textlength(badge, font=F_BADGE) + 28
        font_judul = F_TITLE
        for ukuran in (30, 27, 24, 21):
            font_judul = ImageFont.truetype(FONT_B, ukuran)
            if d.textlength(self.judul, font=font_judul) <= W - bw - 64:
                break
        d.text((28, 22), self.judul, font=font_judul, fill=(240, 243, 248))
        d.rounded_rectangle([W - 24 - bw, 16, W - 24, 62], 10,
                            fill=(46, 204, 64))
        d.text((W - 24 - bw + 14, 24), badge, font=F_BADGE,
               fill=(16, 18, 22))
        game = self.pb.screen.image.convert("RGB").resize((640, 576), 0)
        img.paste(game, (GX, GY))
        d.rectangle([GX - 2, GY - 2, GX + 641, GY + 577],
                    outline=(70, 78, 92), width=2)
        font_cap = F_CAP
        for ukuran in (24, 22, 20):
            font_cap = ImageFont.truetype(FONT_R, ukuran)
            if d.textlength(self.caption, font=font_cap) <= W - 56:
                break
        d.text((28, GY + 592), self.caption, font=font_cap,
               fill=(214, 220, 230))
        d.text((28, GY + 630),
               "Input berskrip PyBoy - bukan main manual.",
               font=F_SMALL, fill=(150, 158, 172))
        self.ff.stdin.write(img.tobytes())
        self.frames += 1

    def tick(self, n=1):
        for _ in range(n):
            self.pb.tick()
            self.counter += 1
            if self.counter >= self.every:
                self.counter = 0
                self._gambar()

    def press(self, btn, hold=8, wait=12):
        self.pb.button_press(btn)
        self.tick(hold)
        self.pb.button_release(btn)
        self.tick(wait)

    def hold(self, btns, n):
        for b in btns:
            self.pb.button_press(b)
        self.tick(n)
        for b in btns:
            self.pb.button_release(b)
        self.tick(6)

    def goto(self, x=None, y=None, run=True, tol=3, maks=3000):
        for _ in range(maks):
            px, py = T.posisi(self.pb)
            if x is not None and abs(px - x) <= tol:
                return True
            if y is not None and abs(py - y) <= tol:
                return True
            arah = (("right" if px < x else "left") if x is not None
                    else ("down" if py < y else "up"))
            btns = ["b", arah] if run else [arah]
            for b in btns:
                self.pb.button_press(b)
            self.tick(1)
            for b in btns:
                self.pb.button_release(b)
        print("goto mentok", x, y, T.posisi(self.pb), flush=True)
        return False

    def tutup(self):
        self.ff.stdin.close()
        self.ff.wait()
        print(f"video: {self.frames} frame = {self.frames / FPS:.1f} detik "
              f"-> {VIDEO}")


def bicara(r, pb):
    r.press("a", 8, 170)       # halaman 1
    assert pb.memory[0xCB52] == 11, "dialog NPC harus aktif"
    r.tick(60)
    r.press("a", 8, 90)        # halaman 2 (menutup sendiri)
    r.tick(90)
    r.press("a", 8, 60)        # tutup window (pola game)
    assert pb.memory[0xCB56] == 0


def main():
    assert MOD_ROM.exists(), "jalankan tools/tes_tahap3_gabungan.py dulu"
    from pyboy import PyBoy

    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    r = Rekam(pb)
    try:
        # New game dipercepat, tidak direkam.
        T.tick(pb, 1800)
        T.press(pb, "start", 8, 60)
        for _ in range(4):
            T.press(pb, "a", 8, 30)
        T.press(pb, "start", 8, 40)
        T.press(pb, "a", 8, 80)
        T.press(pb, "a", 8, 80)
        T.press(pb, "a", 8, 80)
        for _ in range(4):
            T.press(pb, "a", 8, 30)
        T.press(pb, "start", 8, 40)
        T.press(pb, "a", 8, 120)
        for _ in range(80):
            T.press(pb, "a", 6, 90)
        T.tick(pb, 60)
        assert pb.memory[0xC0A7] == 2, "tidak sampai rumah"

        r.segmen("1. Keluar rumah: bar + NPC",
                 "Bar stamina hijau dan NPC pink tampil bersamaan.",
                 every=2)
        r.hold(["left"], 40)
        r.hold(["down"], 140)
        r.tick(120)
        assert pb.memory[0xC0A7] == 1, "tidak sampai farm"

        r.segmen("2. Jalan ke NPC uji",
                 "NPC diam di selatan rumah, pagar area uji terlihat.",
                 every=2)
        assert r.goto(y=320, tol=2)
        assert r.goto(x=144, tol=2)
        r.tick(60)

        r.segmen("3. Collision NPC",
                 "Jalan kanan menabrak sel NPC, tidak menembus.",
                 every=2)
        r.hold(["right"], 90)
        assert T.posisi(pb)[0] < 160
        assert r.goto(x=144, tol=2)
        r.tick(30)

        r.segmen("4. Dialog varian 0",
                 "NPC UJI Halo! Dialog baru Bahasa Indonesia.",
                 every=2)
        bicara(r, pb)

        r.segmen("5. Dialog varian 1",
                 "Diajak bicara lagi, dialognya berganti.",
                 every=2)
        bicara(r, pb)

        r.segmen("6. Pagar dan celah",
                 "Pagar menahan, celah kolom 7 bisa dilewati.",
                 every=3)
        assert r.goto(x=88, tol=2)
        assert r.goto(y=320, tol=2)
        r.hold(["down"], 120)
        assert T.posisi(pb)[1] < 340
        assert r.goto(y=320, tol=2)
        assert r.goto(x=120, tol=2)
        r.hold(["down"], 160)
        assert T.posisi(pb)[1] > 352
        r.tick(60)

        r.segmen("7. Tidur ke hari 2",
                 "Prompt Tidur sekarang? YA/TDK (teks Indonesia).",
                 every=3)
        assert r.goto(y=320, tol=2)
        assert r.goto(x=120, tol=2)
        r.hold(["b", "up"], 120)
        r.tick(30)
        assert pb.memory[0xC0A7] == 2, "tidak masuk rumah"
        assert r.goto(y=80)
        assert r.goto(x=56)
        assert r.goto(y=64)
        r.hold(["left"], 8)
        r.press("a", 8, 150)
        r.tick(90)
        r.press("a", 8, 120)
        r.tick(180)
        assert pb.memory[0xB88B] == 2, "tidak bangun hari 2"

        r.segmen("8. Hari 2: dialog bergeser",
                 "Bar + NPC tetap tampil; dialog varian hari baru.",
                 every=2)
        r.hold(["left"], 40)
        r.hold(["down"], 140)
        r.tick(90)
        assert pb.memory[0xC0A7] == 1
        assert r.goto(y=320, tol=2)
        assert r.goto(x=144, tol=2)
        r.tick(60)
        bicara(r, pb)
        r.tick(90)
    finally:
        r.tutup()
        pb.stop(save=False)
    print("SELESAI")


if __name__ == "__main__":
    main()
