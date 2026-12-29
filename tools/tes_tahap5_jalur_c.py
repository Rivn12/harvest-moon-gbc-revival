#!/usr/bin/env python3
"""Tes tahap 5 jalur C: hati lanjutan + jadwal NPC + teks sisa.

ROM gabungan lokal (HUD + teks Indonesia + fondasi NPC hati +
kota uji) dibuat dari empat IPS + checksum ulang seperti
launcher (kota terakhir, dispatcher superset jalur B);\nHUD/teks/NPC urutan apa pun di antaranya harus sama.
Rute CGB input berskrip PyBoy:
  pagi (jadwal 06-11) ngobrol pertama dialog jadwal +5, ngobrol
  lagi dialog level, hadiah kosong/alat ditolak tanpa poin,
  obat ditolak -3 sekali sehari, benih rumput +3;
  hari berikutnya (cap hari digeser lewat memori = simulasi
  hari baru) benih biasa +10 memicu event hati pertama
  (4 halaman, bonus +5, sekali saja), lalu favorit +15 dan
  pakan +5 di hari-hari berikutnya;
  siang (jam diset 12) NPC pindah timur + dialog siang;
  Minggu (tanggal diset) NPC libur di selatan pagar + dialog
  Minggu; malam (jam 18) NPC pulang tidak tampil;
  tidur asli -> hari baru hati utuh, simpan + reboot CONTINUE
  hati/event utuh. DMG: dialog jadwal + hadiah favorit memicu
  event. ROM hanya NPC: poin disemai 95, event susulan + cap 100.

Catatan jujur: item hadiah disemai ke slot inventaris dan
jam/tanggal untuk jadwal digeser lewat memori emulator
(simulasi punya item / waktu berlalu); mekanisme kategori,
poin, dialog, posisi, tidur asli, dan reboot yang diuji.

Jalankan: .venv/bin/python tools/tes_tahap5_jalur_c.py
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

YOUR_FILES = Path.home() / "workspace/your_files"
GABUNG_ROM = ROOT / "build/HarvestMoonGBC-GabunganTahap5-mod.gbc"
TMP_ROM = Path("/tmp/hm-gbc-tahap5.gbc")
VIDEO = YOUR_FILES / "Video-Tes-HMGBC-Tahap5-HatiJadwal.mp4"

POIN, LEVEL, FLAG = 0xBA60, 0xBA61, 0xBA65
NGOBROL, HADIAH, MAGIC = 0xBA66, 0xBA67, 0xBA68
EVENT, KATEGORI = 0xBA69, 0xBA6A
NPC_X, NPC_Y, NPC_ADA, JADWAL = 0xCEF7, 0xCEF8, 0xCEF9, 0xCEFA


def buat_rom_gabungan():
    asli = T.ROM.read_bytes()
    nama_ips = ("Mod-HMGBC-HUDStamina.ips", "Mod-HMGBC-TeksIndonesia.ips",
                "Mod-HMGBC-FondasiNPCUji.ips", "Mod-HMGBC-KotaUji.ips")
    ips = {n: (YOUR_FILES / n).read_bytes() for n in nama_ips}
    hasil = asli
    for n in nama_ips:
        hasil = terapkan_ips(hasil, ips[n])
    # Kota terakhir wajib (dispatcher superset tahap 5 jalur B);
    # HUD/teks/NPC di antaranya urutan apa pun harus sama.
    balik = asli
    for n in (nama_ips[2], nama_ips[0], nama_ips[1], nama_ips[3]):
        balik = terapkan_ips(balik, ips[n])
    beda = [i for i in range(len(hasil)) if hasil[i] != balik[i]]
    assert all(i in (0x14E, 0x14F) for i in beda), \
        f"urutan IPS (kota terakhir) beda di luar checksum: {[hex(i) for i in beda]}"
    hasil = bytearray(hasil)
    total = (sum(hasil) - hasil[0x014E] - hasil[0x014F]) & 0xFFFF
    hasil[0x014E], hasil[0x014F] = total >> 8, total & 0xFF
    GABUNG_ROM.write_bytes(hasil)
    shutil.copy(GABUNG_ROM, TMP_ROM)
    for ext in (".ram", ".rtc"):
        p = TMP_ROM.with_suffix(TMP_ROM.suffix + ext)
        if p.exists():
            p.unlink()
    print(f"ROM gabungan tahap 5 lokal MD5 {md5(bytes(hasil))}, "
          "HUD/teks/NPC urutan apa pun + kota terakhir sama")
    return TMP_ROM


def oam(pb):
    m = pb.memory
    return [(m[0xFE00 + i * 4], m[0xFE00 + i * 4 + 1],
             m[0xFE00 + i * 4 + 2], m[0xFE00 + i * 4 + 3])
            for i in range(40) if m[0xFE00 + i * 4] > 0]


def bar(pb):
    return [e for e in oam(pb)
            if e[3] == 0x1F and (0xE0 <= e[2] <= 0xED or e[2] in (0xF4, 0xF6))]


def npc_cgb(pb):
    return [e for e in oam(pb) if e[3] & 0x0F == 0x0E and 0xD0 <= e[2] <= 0xD7]


def hati_cgb(pb):
    return [e for e in oam(pb) if e[3] & 0x0F == 0x0E and e[2] == 0xD8]


def npc_dmg(pb):
    return [e for e in oam(pb)
            if e[3] == 0x00 and e[2] in (0xCA, 0xCB, 0xCC, 0xCD, 0xDA, 0xDB)]


def hati_dmg(pb):
    return [e for e in oam(pb) if e[3] == 0x00 and e[2] == 0xDC]


def hati(pb):
    m = pb.memory
    return (m[POIN], m[LEVEL], m[FLAG], m[NGOBROL], m[HADIAH],
            m[EVENT], m[KATEGORI])


def jadwal(pb):
    m = pb.memory
    return (m[NPC_X], m[NPC_Y] + 256, m[NPC_ADA], m[JADWAL])


def shot(pb, nama):
    p = YOUR_FILES / nama
    pb.screen.image.convert("RGB").resize((640, 576), 0).save(p)
    print(f"shot {p.name} pos={T.posisi(pb)} hati={hati(pb)} "
          f"jadwal={jadwal(pb)} jam={pb.memory[T.JAM]} "
          f"tgl-1={pb.memory[0xB883]}")
    return p


def tunggu_sprite(pb, cek, label):
    for _ in range(60):
        if cek(pb):
            return
        T.tick(pb, 5)
    raise AssertionError(f"sprite tidak lengkap: {label}")


def interaksi(pb, tombol, label, nama_shot=None, halaman=2):
    """Tekan tombol di dekat NPC, screenshot, tutup dialog."""
    T.press(pb, tombol, 8, 40)
    assert pb.memory[0xCB52] == 11, f"{label}: dialog NPC harus aktif"
    offset = (pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)) // 86
    T.tick(pb, 110)
    print(f"{label}: indeks dialog={offset} hati={hati(pb)}")
    if nama_shot:
        shot(pb, nama_shot)
    for _ in range(halaman - 1):
        T.press(pb, "a", 8, 30)
        T.tick(pb, 110)
    assert pb.memory[0xCB52] == 0xFF, f"{label}: dialog harus selesai"
    T.press(pb, "a", 8, 50)
    assert pb.memory[0xCB56] == 0, f"{label}: state dialog harus bersih"
    return offset


def semai_item(pb, item):
    pb.memory[0xB8F8] = item
    pb.memory[0xB8FB] = 0


def set_waktu(pb, jam=None, tanggal1=None):
    """Simulasi waktu berlalu: geser jam/tanggal SRAM."""
    if jam is not None:
        pb.memory[T.JAM] = jam
        pb.memory[T.MENIT] = 0
    if tanggal1 is not None:
        pb.memory[0xB883] = tanggal1
        pb.memory[0xB88B] = tanggal1 + 1
    T.tick(pb, 30)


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
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
        rekam.segmen("Jadwal pagi 06-11", "NPC timur rumah, bar + hati utuh.")
        tunggu_sprite(pb, lambda p: len(bar(p)) == 6 and len(npc_cgb(p)) == 6
                      and len(hati_cgb(p)) == 1, "farm pagi")
        assert jadwal(pb) == (168, 320, 1, 0), jadwal(pb)
        assert pb.memory[MAGIC] == 0xA7 and hati(pb) == (0, 0, 0, 0, 0, 0, 0)
        shot(pb, "Screenshot-HMGBC-Tahap5-Pagi.png")
        T.goto(pb, y=320, tol=2)
        T.goto(pb, x=144, tol=2)
        T.tick(pb, 30)

        rekam.segmen("Ngobrol pertama: dialog jadwal pagi",
                     "Hati +5, sapaan menurut jadwal.")
        off = interaksi(pb, "a", "ngobrol pagi",
                        "Screenshot-HMGBC-Tahap5-Dialog-Pagi.png")
        assert off == 18 and hati(pb) == (5, 0, 1, 1, 0, 0, 0), (off, hati(pb))

        rekam.segmen("Ngobrol lagi: dialog level hati",
                     "Poin tidak naik dua kali sehari.")
        off = interaksi(pb, "a", "ngobrol level0")
        assert off in (0, 1) and hati(pb)[0] == 5, (off, hati(pb))

        rekam.segmen("Hadiah kosong + alat ditolak",
                     "Item tidak hilang, poin tetap.")
        semai_item(pb, 0xFF)
        off = interaksi(pb, "b", "hadiah kosong")
        assert off == 11 and hati(pb)[0] == 5, (off, hati(pb))
        semai_item(pb, 0x0C)      # cangkul
        off = interaksi(pb, "b", "tolak alat",
                        "Screenshot-HMGBC-Tahap5-Tolak-Alat.png")
        assert off == 17 and hati(pb) == (5, 0, 1, 1, 0, 0, 6), (off, hati(pb))
        assert pb.memory[0xB8F8] == 0x0C, "alat tidak boleh dikonsumsi"

        rekam.segmen("Obat ditolak: hati -3",
                     "Sekali sehari, obat tidak hilang.")
        semai_item(pb, 0x00)      # obat sapi
        off = interaksi(pb, "b", "tolak obat",
                        "Screenshot-HMGBC-Tahap5-Tolak-Obat.png")
        assert off == 16 and hati(pb) == (2, 0, 5, 1, 0, 0, 5), (off, hati(pb))
        assert pb.memory[0xB8F8] == 0x00
        off = interaksi(pb, "b", "tolak obat kedua")
        assert off == 16 and hati(pb)[0] == 2, (off, hati(pb))

        rekam.segmen("Benih rumput: hati +3",
                     "Diterima sopan, kurang disukai.")
        semai_item(pb, 0x03)
        off = interaksi(pb, "b", "hadiah rumput",
                        "Screenshot-HMGBC-Tahap5-Hadiah-Rumput.png")
        assert off == 14 and hati(pb) == (5, 0, 7, 1, 1, 0, 3), (off, hati(pb))
        assert pb.memory[0xB8F8] == 0xFF

        rekam.segmen("Hari baru: benih biasa +10, event hati!",
                     "Level 1 pertama: event 4 halaman + bonus +5.")
        set_waktu(pb, jam=8, tanggal1=1)
        semai_item(pb, 0x04)      # benih lobak
        off = interaksi(pb, "b", "event hati pertama",
                        "Screenshot-HMGBC-Tahap5-Event-Hati.png", halaman=4)
        assert off == 21 and hati(pb) == (20, 1, 2, 1, 2, 1, 2), (off, hati(pb))

        rekam.segmen("Hadiah favorit wortel: hati +15",
                     "Event tidak berulang.")
        set_waktu(pb, jam=8, tanggal1=2)
        semai_item(pb, 0x50)      # benih wortel
        off = interaksi(pb, "b", "hadiah favorit",
                        "Screenshot-HMGBC-Tahap5-Hadiah-Favorit.png")
        assert off == 13 and hati(pb) == (35, 2, 2, 1, 3, 1, 1), (off, hati(pb))

        rekam.segmen("Hadiah pakan ayam: hati +5", "Buat hewan, diterima.")
        set_waktu(pb, jam=8, tanggal1=3)
        semai_item(pb, 0x11)      # pakan ayam
        off = interaksi(pb, "b", "hadiah pakan")
        assert off == 15 and hati(pb) == (40, 2, 2, 1, 4, 1, 4), (off, hati(pb))

        rekam.segmen("Jadwal siang 12-17: NPC pindah timur",
                     "Dialog siang, hati +5.")
        set_waktu(pb, jam=12, tanggal1=4)
        assert jadwal(pb) == (216, 320, 1, 1), jadwal(pb)
        T.goto(pb, x=192, tol=2)
        T.tick(pb, 60)
        tunggu_sprite(pb, lambda p: len(npc_cgb(p)) == 6
                      and len(hati_cgb(p)) == 1, "NPC siang")
        shot(pb, "Screenshot-HMGBC-Tahap5-Siang.png")
        off = interaksi(pb, "a", "ngobrol siang",
                        "Screenshot-HMGBC-Tahap5-Dialog-Siang.png")
        assert off == 19 and hati(pb) == (45, 2, 1, 2, 4, 1, 4), (off, hati(pb))

        rekam.segmen("Minggu libur: NPC di selatan pagar",
                     "Dialog Minggu, hati +5.")
        set_waktu(pb, jam=8, tanggal1=6)
        assert jadwal(pb) == (112, 384, 1, 2), jadwal(pb)
        T.goto(pb, y=384, tol=2)
        T.goto(pb, x=88, tol=2)
        T.tick(pb, 60)
        tunggu_sprite(pb, lambda p: len(npc_cgb(p)) == 6
                      and len(hati_cgb(p)) == 1, "NPC Minggu")
        shot(pb, "Screenshot-HMGBC-Tahap5-Minggu.png")
        off = interaksi(pb, "a", "ngobrol Minggu",
                        "Screenshot-HMGBC-Tahap5-Dialog-Minggu.png")
        assert off == 20 and hati(pb) == (50, 2, 1, 3, 4, 1, 4), (off, hati(pb))

        rekam.segmen("Malam 18.00: NPC pulang",
                     "Tidak tampil, tidak bisa diajak ngobrol.")
        set_waktu(pb, jam=18)
        assert jadwal(pb)[2:] == (0, 3), jadwal(pb)
        T.tick(pb, 60)
        assert len(npc_cgb(pb)) == 0 and len(hati_cgb(pb)) == 0, oam(pb)
        shot(pb, "Screenshot-HMGBC-Tahap5-Malam-Pulang.png")
        T.press(pb, "a", 8, 60)
        assert pb.memory[0xCB52] == 0xFF, "malam tidak boleh ada dialog NPC"
        assert hati(pb)[0] == 50

        rekam.segmen("Tidur asli, hari baru",
                     "Hati + event utuh, ngobrol pagi +5 lagi.")
        set_waktu(pb, jam=8)      # Minggu pagi lagi buat rute pulang
        T.goto(pb, x=112, tol=2)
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
        T.press(pb, "a", 8, 120)
        T.tick(pb, 180)
        print(f"bangun: tgl-1={pb.memory[0xB883]} hati={hati(pb)}")
        assert pb.memory[0xB883] == 7 and hati(pb) == (50, 2, 1, 3, 4, 1, 4), hati(pb)
        T.keluar_rumah(pb)
        T.tick(pb, 60)
        assert jadwal(pb) == (168, 320, 1, 0), jadwal(pb)
        T.goto(pb, y=320, tol=2)
        T.goto(pb, x=144, tol=2)
        T.tick(pb, 30)
        off = interaksi(pb, "a", "ngobrol sesudah tidur",
                        "Screenshot-HMGBC-Tahap5-Sesudah-Tidur.png")
        assert off == 18 and hati(pb) == (55, 2, 1, 4, 4, 1, 4), (off, hati(pb))
    finally:
        T.tick = tick_asli
        rekam.tutup()
    pb.stop(save=True)

    # Reboot + CONTINUE: hati/event/kategori utuh persis.
    pb = PyBoy(str(rom), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.tick(pb, 1800)
    T.press(pb, "start", 8, 120)
    T.tick(pb, 120)
    print(f"reboot CONTINUE: mode={pb.memory[0xC0A7]} hati={hati(pb)}")
    assert pb.memory[0xC0A7] == 2 and hati(pb) == (55, 2, 1, 4, 4, 1, 4), hati(pb)
    T.goto(pb, x=88, tol=2)
    T.hold(pb, ["down"], 240)
    assert pb.memory[0xC0A7] == 1, "tidak keluar rumah sesudah reboot"
    T.tick(pb, 90)
    T.goto(pb, y=320, tol=2)
    T.goto(pb, x=144, tol=2)
    T.tick(pb, 30)
    tunggu_sprite(pb, lambda p: len(npc_cgb(p)) == 6 and len(hati_cgb(p)) == 1,
                  "farm sesudah reboot")
    shot(pb, "Screenshot-HMGBC-Tahap5-Reboot.png")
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
                  and len(hati_dmg(p)) == 1, "farm DMG")
    assert jadwal(pb) == (168, 320, 1, 0), jadwal(pb)
    shot(pb, "Screenshot-HMGBC-Tahap5-DMG-Pagi.png")
    T.goto(pb, y=320, tol=2)
    T.goto(pb, x=144, tol=2)
    T.tick(pb, 60)
    off = interaksi(pb, "a", "DMG ngobrol pagi",
                    "Screenshot-HMGBC-Tahap5-DMG-Dialog-Pagi.png")
    assert off == 18 and hati(pb) == (5, 0, 1, 1, 0, 0, 0), (off, hati(pb))
    semai_item(pb, 0x51)          # benih brokoli favorit
    off = interaksi(pb, "b", "DMG event favorit",
                    "Screenshot-HMGBC-Tahap5-DMG-Event.png", halaman=4)
    assert off == 21 and hati(pb) == (25, 1, 3, 1, 1, 1, 1), (off, hati(pb))
    off = interaksi(pb, "a", "DMG dialog level1")
    assert off in (2, 3) and hati(pb)[0] == 25, (off, hati(pb))
    pb.stop(save=False)


def tes_level_tinggi():
    """ROM hanya NPC: poin disemai 95 (save lama level tinggi),
    ngobrol pertama memicu event susulan sekali + jenuh 100,
    lalu dialog level 4."""
    from pyboy import PyBoy
    rom = ROOT / "build/HarvestMoonGBC-FondasiNPCUji-mod.gbc"
    assert rom.exists(), "jalankan tools/build_mod_fondasi_npc.py dulu"
    pb = PyBoy(str(rom), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.tick(pb, 90)
    pb.memory[POIN] = 95
    T.tick(pb, 60)
    assert hati(pb)[:2] == (95, 4), hati(pb)
    T.goto(pb, y=320, tol=2)
    T.goto(pb, x=144, tol=2)
    T.tick(pb, 60)
    off = interaksi(pb, "a", "event susulan level4",
                    "Screenshot-HMGBC-Tahap5-Event-Susulan.png", halaman=4)
    assert off == 21 and hati(pb) == (100, 4, 1, 1, 0, 1, 0), (off, hati(pb))
    off = interaksi(pb, "a", "dialog level4",
                    "Screenshot-HMGBC-Tahap5-Dialog-Hati4.png")
    assert off in (8, 9) and hati(pb)[0] == 100, (off, hati(pb))
    pb.stop(save=False)


def ringkasan():
    nama = ["Pagi", "Dialog-Pagi", "Tolak-Obat", "Event-Hati",
            "Hadiah-Favorit", "Siang", "Minggu", "Malam-Pulang",
            "DMG-Event"]
    gambar = [Image.open(YOUR_FILES / f"Screenshot-HMGBC-Tahap5-{n}.png")
              .resize((320, 288), 0) for n in nama]
    kanvas = Image.new("RGB", (320 * 3, 288 * 3), (24, 24, 28))
    for i, g in enumerate(gambar):
        kanvas.paste(g, ((i % 3) * 320, (i // 3) * 288))
    p = YOUR_FILES / "Screenshot-HMGBC-Tahap5-Ringkasan.png"
    kanvas.save(p)
    print(f"ringkasan {p.name}")


def main():
    T.shot = lambda pb, name, scale=4: None
    rom = buat_rom_gabungan()
    tes_cgb(rom)
    tes_dmg(rom)
    tes_level_tinggi()
    ringkasan()
    print("SEMUA TES TAHAP 5 JALUR C LULUS")


if __name__ == "__main__":
    main()
