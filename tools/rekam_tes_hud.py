#!/usr/bin/env python3
"""Rekam tes gameplay mod HUD stamina jadi MP4 (input berskrip, PyBoy).

Rute sama dengan tools/tes_emulator.py + tes_mod_hud.py: boot CGB ->
new game AAAA -> dialog (timelapse) -> keluar rumah -> jalan di farm ->
gudang alat ambil cangkul -> ayun sampai stamina 50 (kuning) lalu 20
(merah, timelapse 3x) -> pulang -> kasur "Go to sleep? YES" -> bangun
hari 2 stamina 100. Overlay: judul segmen + nilai stamina SRAM B8ED.
ROM mod lokal build/, tidak didistribusikan; deliverable hanya video +
screenshot.

Jalankan: .venv/bin/python tools/rekam_tes_hud.py
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T

MOD_ROM = ROOT / "build/HarvestMoonGBC-HUDStamina-mod.gbc"
YOUR_FILES = Path.home() / "workspace/your_files"
VIDEO = YOUR_FILES / "Video-Tes-HMGBC-HUDStamina.mp4"

W, H = 720, 756          # kanvas; game 160x144 x4 = 640x576 di tengah
GX, GY = 40, 84
FPS = 30
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_TITLE = ImageFont.truetype(FONT_B, 30)
F_CAP = ImageFont.truetype(FONT_R, 24)
F_SMALL = ImageFont.truetype(FONT_R, 20)
F_BADGE = ImageFont.truetype(FONT_B, 28)


def warna_stamina(s):
    if s is None:
        return (120, 128, 140)
    if s > 50:
        return (46, 204, 64)
    if s > 25:
        return (245, 197, 24)
    return (235, 51, 36)


class Rekam:
    def __init__(self, pb):
        self.pb = pb
        self.every = 2            # 1 frame video per N frame emulator
        self.counter = 0
        self.frames = 0
        self.judul = ""
        self.caption = ""
        self.tampil_stamina = False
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
        print(f"[{self.frames / FPS:6.1f}s] {judul} | stamina={T.stamina(self.pb)} "
              f"jam={self.pb.memory[T.JAM]}:{self.pb.memory[T.MENIT]:02d} "
              f"tgl={self.pb.memory[T.TANGGAL]} pos={T.posisi(self.pb)}",
              flush=True)

    def _gambar(self):
        s = T.stamina(self.pb) if self.tampil_stamina else None
        img = Image.new("RGB", (W, H), (24, 27, 34))
        d = ImageDraw.Draw(img)
        badge = f"Stamina {s}" if s is not None else "Stamina -"
        bw = d.textlength(badge, font=F_BADGE) + 28
        font_judul = F_TITLE
        for ukuran in (30, 27, 24, 21):
            font_judul = ImageFont.truetype(FONT_B, ukuran)
            if d.textlength(self.judul, font=font_judul) <= W - bw - 64:
                break
        d.text((28, 22), self.judul, font=font_judul, fill=(240, 243, 248))
        d.rounded_rectangle([W - 24 - bw, 16, W - 24, 62], 10,
                            fill=warna_stamina(s))
        d.text((W - 24 - bw + 14, 24), badge, font=F_BADGE, fill=(16, 18, 22))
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
               "Input berskrip PyBoy - bukan main manual. Nilai: SRAM B8ED.",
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

    def shot(self, nama):
        p = YOUR_FILES / nama
        self.pb.screen.image.convert("RGB").resize((640, 576), 0).save(p)
        print("shot", p, "stamina", T.stamina(self.pb), flush=True)

    def tutup(self):
        self.ff.stdin.close()
        self.ff.wait()
        print(f"video: {self.frames} frame = {self.frames / FPS:.1f} detik -> {VIDEO}")


def main():
    assert MOD_ROM.exists(), "jalankan tools/build_mod_hud.py dulu"
    from pyboy import PyBoy

    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    r = Rekam(pb)
    try:
        # --- Title singkat (intro di-fast-forward tanpa rekam) ---
        T.tick(pb, 1650)
        r.segmen("1. Title - mod HUD Stamina",
                 "Bar stamina belum tampil di title (memang begitu).", every=3)
        r.tick(300)

        # --- New game: nama AAAA, Male, Dog, nama hewan (timelapse) ---
        r.segmen("2. New game (dipercepat)",
                 "Nama AAAA, Male, Dog - bagian ini timelapse.", every=10)
        r.press("start", 8, 60)
        for _ in range(4):
            r.press("a", 8, 30)
        r.press("start", 8, 40)
        r.press("a", 8, 80)      # konfirmasi nama
        r.press("a", 8, 80)      # Male
        r.press("a", 8, 80)      # Dog
        for _ in range(4):
            r.press("a", 8, 30)
        r.press("start", 8, 40)
        r.press("a", 8, 120)

        # --- Dialog pembuka (timelapse) ---
        r.segmen("3. Dialog pembuka (dipercepat)",
                 "Dialog peri + tur farm, dipercepat biar tidak kelamaan.",
                 every=24)
        for _ in range(80):
            r.press("a", 6, 90)
        r.tick(60)
        r.tampil_stamina = True
        assert T.stamina(pb) == 100, f"stamina awal {T.stamina(pb)} != 100"

        # --- Di rumah, lalu keluar ---
        r.segmen("4. Masuk game - stamina 100",
                 "Bar hijau penuh di pojok kiri atas.")
        r.tick(90)
        r.segmen("5. Keluar rumah ke farm",
                 "Jalan-jalan di farm menuju gudang alat.")
        r.hold(["left"], 40)
        r.hold(["down"], 140)
        r.tick(30)

        # --- Jalan di farm ke gudang alat (waypoint rute terbukti) ---
        r.goto(y=414)
        r.goto(x=184)
        r.tick(45)
        r.shot("Screenshot-Tes-HMGBC-1-Jalan-di-Farm.png")
        r.goto(y=381)
        r.goto(x=296)
        r.goto(y=365)
        r.goto(x=344)
        r.goto(x=328, tol=2)
        r.goto(y=428)
        r.goto(x=388)
        r.hold(["b", "up"], 90)          # masuk pintu gudang

        # --- Ambil cangkul ---
        r.segmen("6. Gudang alat - ambil cangkul",
                 "Rak bawah kanan: Sickle, Hoe, Hammer, Ax.")
        r.tick(30)
        r.goto(x=116, run=False)
        r.hold(["up"], 10)
        r.press("a", 8, 60)
        r.tick(30)
        r.goto(x=88, run=False)
        r.hold(["down"], 90)
        r.tick(30)
        assert T.stamina(pb) == 100

        # --- Ayun cangkul sampai kuning (<=50) lalu merah (<=20) ---
        r.segmen("7. Ayun cangkul (timelapse 3x)",
                 "Stamina turun 2 per ayunan - perhatikan barnya.",
                 every=6)
        ayun = 0
        while T.stamina(pb) > 50 and ayun < 80:
            r.press("a", 8, 45)
            ayun += 1
        r.tick(30)
        s_kuning = T.stamina(pb)
        print(f"kuning: {ayun} ayunan -> stamina {s_kuning}", flush=True)
        assert s_kuning <= 50
        r.segmen("8. Stamina kuning",
                 f"Stamina {s_kuning} (26-50) - bar berubah kuning.")
        r.tick(90)
        r.shot("Screenshot-Tes-HMGBC-2-Stamina-Kuning.png")

        r.segmen("9. Ayun terus (timelapse 3x)",
                 "Lanjut menguras stamina sampai merah.", every=6)
        while T.stamina(pb) > 20 and ayun < 120:
            r.press("a", 8, 45)
            ayun += 1
        r.tick(30)
        s_merah = T.stamina(pb)
        print(f"merah: total {ayun} ayunan -> stamina {s_merah}", flush=True)
        assert s_merah <= 25
        r.segmen("10. Stamina merah",
                 f"Stamina {s_merah} (<=25) - bar berubah merah.")
        r.tick(120)
        r.shot("Screenshot-Tes-HMGBC-3-Stamina-Merah.png")

        # --- Pulang ke rumah ---
        r.segmen("11. Pulang ke rumah",
                 "Stamina tetap merah selama perjalanan pulang.", every=3)
        for kw in [dict(x=328), dict(y=365), dict(x=296), dict(y=381),
                   dict(x=184), dict(y=414), dict(x=120), dict(y=312)]:
            assert r.goto(**kw), f"rute pulang mentok di {kw}"
        r.segmen("12. Masuk rumah, ke kasur",
                 "Ke sisi kasur, tekan A untuk prompt tidur.")
        r.hold(["b", "up"], 120)
        r.tick(30)
        assert pb.memory[0xC0A7] == 2, "tidak masuk rumah"
        s_pulang = T.stamina(pb)
        print(f"sampai rumah: stamina {s_pulang} jam {pb.memory[T.JAM]}",
              flush=True)
        r.goto(y=80)
        r.goto(x=56)
        r.goto(y=64)
        r.hold(["left"], 8)
        r.press("a", 8, 90)
        r.segmen("13. Go to sleep? YES",
                 f"Tidur dengan stamina {s_pulang}...")
        r.tick(90)
        r.shot("Screenshot-Tes-HMGBC-4-Prompt-Tidur.png")
        r.press("a", 8, 120)             # YES

        # --- Bangun hari 2, stamina 100 ---
        s_bangun = T.stamina(pb)
        print(f"bangun: stamina {s_bangun} jam {pb.memory[T.JAM]} "
              f"tgl {pb.memory[T.TANGGAL]}", flush=True)
        assert s_bangun == 100 and pb.memory[T.TANGGAL] == 2
        r.segmen("14. Bangun hari 2 - stamina 100",
                 "Bar hijau penuh lagi setelah tidur.")
        r.tick(120)
        r.shot("Screenshot-Tes-HMGBC-5-Bangun-Bar-Penuh.png")
        r.hold(["left"], 40)
        r.hold(["down"], 140)
        r.tick(90)
        r.segmen("15. Selesai - tes HUD stamina",
                 "Hijau >50, kuning 26-50, merah <=25. Tidur = pulih 100.")
        r.tick(120)
    finally:
        r.tutup()
        pb.stop(save=False)
    print("SELESAI")


if __name__ == "__main__":
    main()
