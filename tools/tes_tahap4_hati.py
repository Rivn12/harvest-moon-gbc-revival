#!/usr/bin/env python3
"""Tes tahap 4 jalur C: fondasi hati NPC + NPC tampil di DMG.

ROM gabungan lokal (HUD stamina + teks Indonesia + fondasi NPC
hati) dibuat dari tiga IPS + checksum ulang seperti launcher,
disalin ke /tmp supaya .ram tes tidak menyentuh folder proyek.
Rute CGB input berskrip PyBoy: new game -> farm (bar+NPC+hati)
-> ngobrol (+5, sekali sehari) -> hadiah tanpa benih -> hadiah
benih (+10, benih dikonsumsi, level 0->1, dialog berubah) ->
tembus NPC -> tidur -> hari 2 ngobrol lagi (+5) -> simpan,
reboot, CONTINUE (hati utuh). Lalu DMG: NPC + hati + dialog +
hadiah tampil dan jalan. Video tes singkat direkam dari rute CGB.

Catatan jujur: benih hadiah disemai ke slot inventaris lewat
memori emulator (simulasi punya benih turnip); mekanisme
konsumsi/poin/dialognya yang diuji, bukan rute beli benih.

Jalankan: .venv/bin/python tools/tes_tahap4_hati.py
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
GABUNG_ROM = ROOT / "build/HarvestMoonGBC-GabunganTahap4-mod.gbc"
TMP_ROM = Path("/tmp/hm-gbc-tahap4.gbc")
VIDEO = YOUR_FILES / "Video-Tes-HMGBC-Tahap4-HatiNPC.mp4"

POIN, LEVEL, FLAG = 0xBA60, 0xBA61, 0xBA65
NGOBROL, HADIAH, MAGIC = 0xBA66, 0xBA67, 0xBA68


def buat_rom_gabungan():
    asli = T.ROM.read_bytes()
    ips = {n: (YOUR_FILES / n).read_bytes() for n in
           ("Mod-HMGBC-HUDStamina.ips", "Mod-HMGBC-TeksIndonesia.ips",
            "Mod-HMGBC-FondasiNPCUji.ips")}
    hasil = asli
    for nama in ips:
        hasil = terapkan_ips(hasil, ips[nama])
    balik = asli
    for nama in reversed(list(ips)):
        balik = terapkan_ips(balik, ips[nama])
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
    print(f"ROM gabungan tahap 4 lokal MD5 {md5(bytes(hasil))}, "
          "urutan IPS apa pun sama")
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


def pemain(pb):
    return [e for e in oam(pb) if e[2] <= 5 and e[3] in (0x00, 0x10, 0x11, 0x20)]


def hati(pb):
    m = pb.memory
    return (m[POIN], m[LEVEL], m[FLAG], m[NGOBROL], m[HADIAH])


def shot(pb, nama):
    p = YOUR_FILES / nama
    pb.screen.image.convert("RGB").resize((640, 576), 0).save(p)
    print(f"shot {p.name} pos={T.posisi(pb)} hati(poin,level,flag,"
          f"ngobrol,hadiah)={hati(pb)} dialog={pb.memory[0xCB52]}")
    return p


def tunggu_sprite(pb, cek, label):
    for _ in range(60):
        if cek(pb):
            return
        T.tick(pb, 5)
    raise AssertionError(f"sprite tidak lengkap: {label}")


def interaksi(pb, tombol, label, nama_shot=None):
    """Tekan tombol di dekat NPC, screenshot dialog, tutup dialog."""
    T.press(pb, tombol, 8, 40)
    assert pb.memory[0xCB52] == 11, f"{label}: dialog NPC harus aktif"
    # $CB53 maju seiring karakter digambar; indeks dialog = offset//86.
    offset = (pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)) // 86
    T.tick(pb, 110)
    print(f"{label}: indeks dialog={offset} hati={hati(pb)}")
    if nama_shot:
        shot(pb, nama_shot)
    T.press(pb, "a", 8, 30)       # halaman 2
    T.tick(pb, 110)
    assert pb.memory[0xCB52] == 0xFF, f"{label}: dialog harus selesai"
    T.press(pb, "a", 8, 50)       # tutup window (pola game)
    assert pb.memory[0xCB56] == 0, f"{label}: state dialog harus bersih"
    return offset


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
        rekam.segmen("Fondasi hati NPC", "Bar stamina + NPC + hati level 0.")
        tunggu_sprite(pb, lambda p: len(bar(p)) == 6 and len(npc_cgb(p)) == 6
                      and len(hati_cgb(p)) == 1 and len(pemain(p)) == 6,
                      "farm awal")
        assert pb.memory[MAGIC] == 0xA7 and hati(pb) == (0, 0, 0, 0, 0), hati(pb)
        shot(pb, "Screenshot-HMGBC-Tahap4-Farm-Hati0.png")

        T.goto(pb, y=320, tol=2)
        T.goto(pb, x=144, tol=2)
        T.tick(pb, 30)
        rekam.segmen("Ngobrol pertama", "Tombol A: hati +5, dialog Hati 0.")
        off0 = interaksi(pb, "a", "ngobrol hari1",
                         "Screenshot-HMGBC-Tahap4-Dialog-Hati0.png")
        assert hati(pb) == (5, 0, 1, 1, 0), hati(pb)
        assert off0 in (0, 1), off0

        rekam.segmen("Ngobrol lagi hari yang sama", "Poin tidak naik dua kali.")
        interaksi(pb, "a", "ngobrol kedua")
        assert hati(pb) == (5, 0, 1, 1, 0), hati(pb)

        rekam.segmen("Hadiah tanpa benih", "Tombol B: diminta pilih benih.")
        off = interaksi(pb, "b", "hadiah tanpa benih")
        assert off == 11 and hati(pb) == (5, 0, 1, 1, 0), (off, hati(pb))

        # Semai benih turnip ke slot terpilih (simulasi punya benih).
        pb.memory[0xB8F8] = 0x04
        pb.memory[0xB8FB] = 0
        rekam.segmen("Hadiah benih", "Benih dikonsumsi, hati +10, level 1.")
        off = interaksi(pb, "b", "hadiah benih",
                        "Screenshot-HMGBC-Tahap4-Dialog-Hadiah.png")
        assert off == 10, off
        assert hati(pb) == (15, 1, 3, 1, 1), hati(pb)
        assert pb.memory[0xB8F8] == 0xFF, "benih harus dikonsumsi"
        T.tick(pb, 60)
        tunggu_sprite(pb, lambda p: len(hati_cgb(p)) == 1, "hati level1")
        shot(pb, "Screenshot-HMGBC-Tahap4-Farm-Hati1.png")

        rekam.segmen("Hadiah kedua hari yang sama", "Sekali sehari saja.")
        off = interaksi(pb, "b", "hadiah kedua")
        assert off == 12 and hati(pb) == (15, 1, 3, 1, 1), (off, hati(pb))

        rekam.segmen("Dialog berubah: Hati 1", "Level naik, sapaan ikut berubah.")
        off1 = interaksi(pb, "a", "ngobrol level1",
                         "Screenshot-HMGBC-Tahap4-Dialog-Hati1.png")
        assert off1 in (2, 3), off1
        assert hati(pb) == (15, 1, 3, 1, 1), hati(pb)

        rekam.segmen("Jalan melewati NPC", "Tidak ada penghalang tak terlihat.")
        T.hold(pb, ["right"], 90)
        x, y = T.posisi(pb)
        assert x > 184, f"pemain terhalang NPC di {(x, y)}"
        # Tile pemain berubah saat jalan; cukup bar+NPC+hati utuh
        # dan total OAM >= 18 (6 bar + 6 NPC + 1 hati + pemain).
        tunggu_sprite(pb, lambda p: len(bar(p)) == 6
                      and len(npc_cgb(p)) == 6 and len(hati_cgb(p)) == 1
                      and len(oam(p)) >= 18, "sprite utuh sesudah lewat")

        # Tidur -> hari 2, hati utuh, ngobrol naik lagi.
        rekam.segmen("Tidur, hari kedua", "Hati tersimpan, flag harian reset.")
        T.goto(pb, x=144, tol=2)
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
        print(f"bangun hari2: tgl={pb.memory[0xB88B]} hati={hati(pb)}")
        assert pb.memory[0xB88B] == 2 and hati(pb) == (15, 1, 3, 1, 1), hati(pb)
        T.keluar_rumah(pb)
        tunggu_sprite(pb, lambda p: len(bar(p)) == 6 and len(npc_cgb(p)) == 6
                      and len(hati_cgb(p)) == 1, "farm hari2")
        T.goto(pb, y=320, tol=2)
        T.goto(pb, x=144, tol=2)
        T.tick(pb, 30)
        interaksi(pb, "a", "ngobrol hari2",
                  "Screenshot-HMGBC-Tahap4-Dialog-Hari2.png")
        assert hati(pb) == (20, 1, 1, 2, 1), hati(pb)
        shot(pb, "Screenshot-HMGBC-Tahap4-Farm-Hari2.png")
    finally:
        T.tick = tick_asli
        rekam.tutup()
    pb.stop(save=True)            # simpan SRAM ke /tmp .ram

    # Reboot + CONTINUE: hati harus utuh persis.
    pb = PyBoy(str(rom), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.tick(pb, 1800)
    T.press(pb, "start", 8, 120)
    T.tick(pb, 120)
    print(f"reboot CONTINUE: mode={pb.memory[0xC0A7]} hati={hati(pb)}")
    assert pb.memory[0xC0A7] == 2 and hati(pb) == (20, 1, 1, 2, 1), hati(pb)
    print(f"sesudah CONTINUE pos={T.posisi(pb)} mode={pb.memory[0xC0A7]}")
    # Spawn CONTINUE di rumah (88,128): pintu di selatan x~88.
    T.goto(pb, x=88, tol=2)
    T.hold(pb, ["down"], 240)
    print(f"keluar rumah reboot pos={T.posisi(pb)} mode={pb.memory[0xC0A7]}")
    assert pb.memory[0xC0A7] == 1, "tidak keluar rumah sesudah reboot"
    T.tick(pb, 90)
    T.goto(pb, y=320, tol=2)
    T.goto(pb, x=144, tol=2)
    T.tick(pb, 30)
    tunggu_sprite(pb, lambda p: len(npc_cgb(p)) == 6 and len(hati_cgb(p)) == 1,
                  "farm sesudah reboot")
    shot(pb, "Screenshot-HMGBC-Tahap4-Reboot.png")
    pb.stop(save=False)


def tes_dmg(rom):
    from pyboy import PyBoy
    # Hapus save CGB supaya DMG mulai new game bersih.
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
                  "farm DMG")
    print(f"DMG farm: bar={len(bar(pb))} npc={len(npc_dmg(pb))} "
          f"hati={len(hati_dmg(pb))} pemain={len(pemain(pb))} "
          f"tile npc={sorted(hex(e[2]) for e in npc_dmg(pb))}")
    shot(pb, "Screenshot-HMGBC-Tahap4-DMG-Farm.png")
    T.goto(pb, y=320, tol=2)
    T.goto(pb, x=144, tol=2)
    T.tick(pb, 60)
    shot(pb, "Screenshot-HMGBC-Tahap4-DMG-Dekat.png")
    off = interaksi(pb, "a", "DMG ngobrol",
                    "Screenshot-HMGBC-Tahap4-DMG-Dialog.png")
    assert off in (0, 1) and hati(pb) == (5, 0, 1, 1, 0), (off, hati(pb))
    pb.memory[0xB8F8] = 0x04
    pb.memory[0xB8FB] = 0
    off = interaksi(pb, "b", "DMG hadiah benih")
    assert off == 10 and hati(pb) == (15, 1, 3, 1, 1), (off, hati(pb))
    # SELECT status tidak rusak oleh tile NPC DMG.
    pb.button_press("select")
    T.tick(pb, 60)
    shot(pb, "Screenshot-HMGBC-Tahap4-DMG-Select.png")
    pb.button_release("select")
    T.tick(pb, 30)
    tunggu_sprite(pb, lambda p: len(npc_dmg(p)) == 6 and len(hati_dmg(p)) == 1,
                  "DMG sesudah SELECT")
    pb.stop(save=False)


def tes_level_tinggi():
    """Level 4 + cap 100: poin disemai 95 lewat memori (simulasi
    hati sudah tinggi), lalu ngobrol asli +5 harus jenuh di 100
    dan dialog label Hati 4. Sekalian ROM hanya NPC tanpa HUD."""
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
    tunggu_sprite(pb, lambda p: len(npc_cgb(p)) == 6
                  and len(hati_cgb(p)) == 1 and len(bar(p)) == 0,
                  "NPC saja level4")
    T.goto(pb, y=320, tol=2)
    T.goto(pb, x=144, tol=2)
    T.tick(pb, 60)
    shot(pb, "Screenshot-HMGBC-Tahap4-Farm-Hati4.png")
    off = interaksi(pb, "a", "ngobrol level4",
                    "Screenshot-HMGBC-Tahap4-Dialog-Hati4.png")
    assert off in (8, 9) and hati(pb) == (100, 4, 1, 1, 0), (off, hati(pb))
    pb.stop(save=False)


def main():
    T.shot = lambda pb, name, scale=4: None
    rom = buat_rom_gabungan()
    tes_cgb(rom)
    tes_dmg(rom)
    tes_level_tinggi()
    print("SEMUA TES TAHAP 4 LULUS")


if __name__ == "__main__":
    main()
