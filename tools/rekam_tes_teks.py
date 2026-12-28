#!/usr/bin/env python3
"""Rekam tes mod teks Bahasa Indonesia + Rupiah jadi MP4.

Rute input berskrip PyBoy (bukan main manual): title -> Nama? ->
gender -> hewan -> dialog pembuka -> farm/SELECT -> gudang alat ->
ayun cangkul -> pulang -> prompt tidur YA/TDK -> bangun hari 2/SELECT.
ROM mod lokal di build/ hanya untuk pemilik ROM dan tidak dibagikan;
deliverable hanya video tes ini.

Jalankan: .venv/bin/python tools/rekam_tes_teks.py
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T

MOD_ROM = ROOT / "build/HarvestMoonGBC-TeksIndonesia-mod.gbc"
YOUR_FILES = Path.home() / "workspace/your_files"
VIDEO = YOUR_FILES / "Video-Tes-HMGBC-TeksIndonesia.mp4"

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
        badge = "Teks ID + Rp"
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


def main():
    assert MOD_ROM.exists(), "jalankan tools/build_mod_teks.py dulu"
    from pyboy import PyBoy

    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    r = Rekam(pb)
    try:
        T.tick(pb, 1650)
        r.segmen("1. Title - mod teks Indonesia",
                 "Boot CGB; intro awal dipercepat tanpa direkam.", every=3)
        r.tick(240)

        r.segmen("2. Layar Nama?",
                 "START membuka layar nama: Name? menjadi Nama?.", every=3)
        r.press("start", 8, 90)
        r.tick(90)
        for _ in range(4):
            r.press("a", 8, 30)
        r.press("start", 8, 40)
        r.press("a", 8, 90)

        r.segmen("3. Gender dan hewan",
                 "Male/Female dan Dog/Cat dipertahankan: slotnya sempit.",
                 every=3)
        r.tick(120)
        r.press("a", 8, 90)       # Male
        r.tick(120)
        r.press("a", 8, 90)       # Dog
        for _ in range(4):
            r.press("a", 8, 30)
        r.press("start", 8, 40)
        r.press("a", 8, 120)

        r.segmen("4. Dialog pembuka",
                 "Dialog peri berbahasa Indonesia.", every=3)
        r.press("a", 6, 90)
        r.press("a", 6, 90)
        r.tick(120)
        r.segmen("5. Tur farm (dipercepat)",
                 "Sisa dialog pembuka dipercepat.", every=36)
        for _ in range(78):
            r.press("a", 6, 90)
        r.tick(60)
        assert pb.memory[0xC0A7] == 2, "tidak sampai rumah"
        assert T.stamina(pb) == 100

        r.segmen("6. Keluar rumah ke farm",
                 "Gameplay berjalan normal setelah dialog.", every=3)
        r.tick(60)
        r.hold(["left"], 40)
        r.hold(["down"], 140)
        r.tick(30)
        assert pb.memory[0xC0A7] == 1, "tidak sampai farm"

        r.segmen("7. Status SELECT",
                 "01 Semi (Sen) 06AM dan uang 500Rp.", every=2)
        pb.button_press("select")
        r.tick(180)
        pb.button_release("select")
        r.tick(30)

        r.segmen("8. Ke gudang alat (dipercepat)",
                 "Jalan ke gudang alat di tenggara farm.", every=6)
        for kw in [dict(y=414), dict(x=184), dict(y=381), dict(x=296),
                   dict(y=365), dict(x=344), dict(x=328, tol=2),
                   dict(y=428), dict(x=388)]:
            assert r.goto(**kw), f"rute gudang mentok di {kw}"
        r.hold(["b", "up"], 90)
        r.segmen("9. Ambil cangkul",
                 "Ambil Hoe/Cangkul dari rak alat.", every=3)
        r.tick(45)
        assert r.goto(x=116, run=False)
        r.hold(["up"], 10)
        r.press("a", 8, 60)
        r.tick(30)
        assert r.goto(x=88, run=False)
        r.hold(["down"], 90)
        r.tick(30)

        s_awal = T.stamina(pb)
        r.segmen("10. Ayun cangkul",
                 "Gameplay tidak macet; stamina turun seperti biasa.",
                 every=3)
        for _ in range(5):
            r.press("a", 8, 70)
        print(f"ayun cangkul 5x: stamina {s_awal} -> {T.stamina(pb)}",
              flush=True)
        assert T.stamina(pb) < s_awal
        r.tick(60)

        r.segmen("11. Pulang (dipercepat)",
                 "Kembali ke rumah untuk prompt tidur.", every=6)
        for kw in [dict(x=328), dict(y=365), dict(x=296), dict(y=381),
                   dict(x=184), dict(y=414), dict(x=120), dict(y=312)]:
            assert r.goto(**kw), f"rute pulang mentok di {kw}"
        r.hold(["b", "up"], 120)
        r.tick(30)
        assert pb.memory[0xC0A7] == 2, "tidak masuk rumah"

        r.segmen("12. Prompt tidur",
                 "Tidur sekarang? dengan pilihan YA / TDK.", every=2)
        assert r.goto(y=80)
        assert r.goto(x=56)
        assert r.goto(y=64)
        r.hold(["left"], 8)
        r.press("a", 8, 90)
        r.tick(180)
        r.press("a", 8, 120)      # YA
        r.tick(120)
        print(f"bangun: stamina {T.stamina(pb)} "
              f"tgl {pb.memory[T.TANGGAL]}", flush=True)
        assert T.stamina(pb) == 100 and pb.memory[T.TANGGAL] == 2

        r.segmen("13. Bangun hari 2",
                 "Keluar rumah lalu cek status hari kedua.", every=3)
        r.hold(["left"], 40)
        r.hold(["down"], 140)
        r.tick(30)
        r.segmen("14. Status hari 2",
                 "02 Semi (Sel) 06AM dan uang 500Rp.", every=2)
        pb.button_press("select")
        r.tick(180)
        pb.button_release("select")
        r.tick(60)
        r.segmen("15. Selesai",
                 "Tes rute utama lulus tanpa crash.", every=3)
        r.tick(90)
    finally:
        r.tutup()
        pb.stop(save=False)
    print("SELESAI")


if __name__ == "__main__":
    main()
