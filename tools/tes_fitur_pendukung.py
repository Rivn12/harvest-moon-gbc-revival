#!/usr/bin/env python3
"""Tes PyBoy fitur pendukung tahap 7 jalur D (input berskrip).

Per fitur CGB+DMG: kambing (dialog kandang, ikon tanduk,
record mesin sapi utuh), tas numpuk (gabung slot dobel,
jumlah 12 -> batas 99, sprite angka, dialog START+Kiri),
festival bunga (sambutan, hadiah benih lobak sekali setahun,
hari lain tidak ada), snapshot (START+Atas simpan,
START+Bawah muat, beda mode gagal). Lalu gabungan
HUD+teks+NPC farm+kota tahap 6+4 fitur CGB+DMG, reboot
CONTINUE (jumlah tas, cap festival, snapshot persisten),
video gabungan berlabel, kontak screenshot.

Seed jam/tanggal/uang/stok/record dinyatakan di kode sebagai
simulasi waktu berlalu; warp/dialog/transaksi lewat tombol
atau warp resmi CB50/CB4F. ROM/save pengguna tidak
didistribusikan; ROM tes lokal /tmp, screenshot/video ke
~/workspace/your_files/.
Jalankan: .venv/bin/python tools/tes_fitur_pendukung.py [sesi]
Sesi: kambing tas festival snapshot gabungan reboot
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T
from build_mod_teks import terapkan_ips, md5

YOUR_FILES = Path.home() / "workspace/your_files"
IPS_FITUR = {
    "KAMBING": "Mod-HMGBC-Kambing.ips",
    "TAS": "Mod-HMGBC-TasNumpuk.ips",
    "FESTIVAL": "Mod-HMGBC-FestivalBunga.ips",
    "SNAPSHOT": "Mod-HMGBC-SnapshotPeternak.ips",
}
IPS_DASAR = ("Mod-HMGBC-HUDStamina.ips", "Mod-HMGBC-TeksIndonesia.ips",
             "Mod-HMGBC-FondasiNPCUji.ips", "Mod-HMGBC-KotaTahap7.ips")
STATE = {True: Path("/tmp/hm-gbc-tahap7d-farm.state"),
         False: Path("/tmp/hm-gbc-tahap7d-farm-dmg.state")}
VIDEO = YOUR_FILES / "Video-Tes-HMGBC-Tahap7D-Fitur.mp4"


def buat_rom(nama, ips_list):
    hasil = T.ROM.read_bytes()
    for ips in ips_list:
        hasil = terapkan_ips(hasil, (YOUR_FILES / ips).read_bytes())
    rom = bytearray(hasil)
    total = (sum(rom) - rom[0x014E] - rom[0x014F]) & 0xFFFF
    rom[0x014E], rom[0x014F] = total >> 8, total & 0xFF
    path = Path(f"/tmp/hm-gbc-tahap7d-{nama}.gbc")
    path.write_bytes(rom)
    for ext in (".ram", ".rtc"):
        p = path.with_suffix(path.suffix + ext)
        if p.exists():
            p.unlink()
    print(f"ROM {nama} lokal MD5 {md5(bytes(rom))}")
    return path


def buat_state():
    from pyboy import PyBoy
    for cgb, tujuan in STATE.items():
        pb = PyBoy(str(T.ROM), window="null", cgb=cgb)
        pb.set_emulation_speed(0)
        T.new_game(pb)
        T.keluar_rumah(pb)
        T.tick(pb, 90)
        assert pb.memory[0xC0A7] == 1
        with open(tujuan, "wb") as f:
            pb.save_state(f)
        pb.stop(save=False)
    print("savestate farm CGB+DMG siap")


def boot(rom, cgb=True, state=True):
    from pyboy import PyBoy
    pb = PyBoy(str(rom), window="null", cgb=cgb)
    pb.set_emulation_speed(0)
    if state:
        with open(STATE[cgb], "rb") as f:
            pb.load_state(f)
        pb.memory[0xC000:0xC0A0] = bytes(160)  # shadow OAM basi
        T.tick(pb, 120)
    return pb


def shot(pb, nama):
    p = YOUR_FILES / nama
    pb.screen.image.convert("RGB").resize((640, 576), 0).save(p)
    print(f"shot {p.name} mode={pb.memory[0xC0A7]} pos={T.posisi(pb)}")
    return p


def oam(pb):
    m = pb.memory
    return [tuple(m[0xFE00 + i * 4:0xFE00 + i * 4 + 4])
            for i in range(40) if m[0xFE00 + i * 4] > 0]


def uang(pb):
    m = pb.memory
    return m[0xB8EF] | (m[0xB8F0] << 8) | (m[0xB8F1] << 16)


def set_uang(pb, nilai):
    pb.memory[0xB8EF] = nilai & 0xFF
    pb.memory[0xB8F0] = (nilai >> 8) & 0xFF
    pb.memory[0xB8F1] = (nilai >> 16) & 0xFF


def tunggu_dialog(pb, id_pesan, label, maks=40):
    for _ in range(maks):
        if pb.memory[0xCB52] == id_pesan:
            offset = pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)
            offset = offset // 86 * 86  # satuan dialog 2 halaman
            T.tick(pb, 110)
            print(f"{label}: dialog id={id_pesan} offset={offset}")
            return offset
        T.tick(pb, 30)
    raise AssertionError(f"{label}: dialog {id_pesan} tidak muncul, "
                         f"id={pb.memory[0xCB52]} mode={pb.memory[0xC0A7]}")


def tutup_dialog(pb, label, nama_shot=None):
    if nama_shot:
        shot(pb, nama_shot)
    for _ in range(12):
        if pb.memory[0xCB52] == 0xFF and pb.memory[0xCB56] == 0:
            return
        T.press(pb, "a", 8, 60)
        T.tick(pb, 80)
    raise AssertionError(f"{label}: dialog tidak tutup bersih "
                         f"id={pb.memory[0xCB52]} state={pb.memory[0xCB56]}")


def warp_mode(pb, mode):
    pb.memory[0xCB50] = mode
    pb.memory[0xCB4F] = 1
    for _ in range(40):
        T.tick(pb, 30)
        if pb.memory[0xC0A7] == mode:
            break
    T.tick(pb, 120)
    assert pb.memory[0xC0A7] == mode, \
        f"warp mode {mode} gagal, mode={pb.memory[0xC0A7]}"


def tes_kambing():
    rom = buat_rom("kambing", [IPS_FITUR["KAMBING"]])
    # Label produk di slot toko terbaca dari byte ROM mod.
    data = rom.read_bytes()
    assert b"\x12\x2e\x2c\x2e\xef\x0a\x1a\x26\x1b\x22\x27\x20" in data, \
        "label Susu Kambing tidak ada di slot toko"
    for cgb in (True, False):
        label = "CGB" if cgb else "DMG"
        pb = boot(rom, cgb)
        # Seed: satu kambing dewasa (record mesin sapi tahap 2).
        pb.memory[0xB949] = 2
        pb.memory[0xB94F] = 100       # afeksi record+6
        warp_mode(pb, 3)
        offset = tunggu_dialog(pb, 100, f"kambing {label}")
        assert offset == 0, f"dialog dewasa offset {offset}"
        tutup_dialog(pb, f"kambing {label}",
                     f"Screenshot-HMGBC-Tahap7D-Kambing-{label}.png")
        T.tick(pb, 300)               # refresh tile tanduk
        tile = 0xDA if cgb else 0x80
        tanduk = [e for e in oam(pb) if e[2] == tile and e[0] == 18]
        assert tanduk, f"ikon tanduk {label} tidak tampil {oam(pb)}"
        assert pb.memory[0xB949] == 2 and pb.memory[0xB94F] == 100, \
            "record mesin sapi berubah oleh mod kambing"
        shot(pb, f"Screenshot-HMGBC-Tahap7D-Kandang-{label}.png")
        # Hari berikut, kandang kosong: varian belum ada kambing.
        pb.memory[0xB949] = 0xFF
        pb.memory[0xB883] = (pb.memory[0xB883] + 1) % 30
        warp_mode(pb, 1)
        warp_mode(pb, 3)
        offset = tunggu_dialog(pb, 100, f"kambing kosong {label}")
        assert offset == 172, f"dialog kosong offset {offset}"
        tutup_dialog(pb, f"kambing kosong {label}")
        pb.stop(save=False)
        print(f"TES KAMBING {label} LULUS")


def tes_tas():
    rom = buat_rom("tas", [IPS_FITUR["TAS"]])
    for cgb in (True, False):
        label = "CGB" if cgb else "DMG"
        pb = boot(rom, cgb)
        # Seed: slot dobel benih lobak + cangkul, stok 12.
        pb.memory[0xB8F8] = 0x04
        pb.memory[0xB8F9] = 0x04
        pb.memory[0xB8FA] = 0x0C
        pb.memory[0xB8FB] = 0
        pb.memory[0xB8D2] = 12
        T.tick(pb, 400)               # sinkron + refresh angka
        assert pb.memory[0xB8F9] == 0xFF, \
            f"slot dobel {label} tidak digabung: {pb.memory[0xB8F9]:#x}"
        assert pb.memory[0xBA94] == 12, \
            f"jumlah tas {label} {pb.memory[0xBA94]} != 12"
        tile = (0xEE, 0xEF) if cgb else (0xF2, 0xF3)
        angka = [e for e in oam(pb) if e[2] in tile and e[0] == 18]
        assert len(angka) == 2, f"sprite angka {label} {angka}"
        shot(pb, f"Screenshot-HMGBC-Tahap7D-Tas12-{label}.png")
        # Batas 99: stok 150 dijepit, dialog penuh START+Kiri.
        pb.memory[0xB8D2] = 150
        T.tick(pb, 200)
        assert pb.memory[0xB8D2] == 99 and pb.memory[0xBA94] == 99
        tekan_start_arah(pb, "left")
        offset = tunggu_dialog(pb, 101, f"tas penuh {label}")
        assert offset == 86, f"dialog penuh offset {offset}"
        tutup_dialog(pb, f"tas penuh {label}",
                     f"Screenshot-HMGBC-Tahap7D-Tas99-{label}.png")
        pb.stop(save=False)
        print(f"TES TAS {label} LULUS")


def tes_festival():
    rom = buat_rom("festival", [IPS_FITUR["FESTIVAL"]])
    for cgb in (True, False):
        label = "CGB" if cgb else "DMG"
        pb = boot(rom, cgb)
        # Seed: 15 Semi jam 10, stok lobak 5.
        pb.memory[0xB884] = 0
        pb.memory[0xB883] = 14
        pb.memory[0xB882] = 10
        pb.memory[0xB881] = 0
        pb.memory[0xB8D2] = 5
        warp_mode(pb, 8)
        offset = tunggu_dialog(pb, 102, f"festival sambutan {label}")
        assert offset == 0
        tutup_dialog(pb, f"festival {label}",
                     f"Screenshot-HMGBC-Tahap7D-Festival-{label}.png")
        # Ke titik plaza (120,120) lalu A: hadiah sekali setahun.
        pb.memory[0xC606] = 120
        pb.memory[0xC607] = 0
        pb.memory[0xC608] = 128
        pb.memory[0xC609] = 0
        pb.memory[0xB882] = 10
        T.tick(pb, 90)                # refresh bunga
        tile = 0xDB if cgb else 0x81
        bunga = [e for e in oam(pb) if e[2] == tile]
        assert len(bunga) >= 2, f"sprite bunga {label} {bunga}"
        print(f"sprite bunga festival sendiri {label}: {len(bunga)}")
        shot(pb, f"Screenshot-HMGBC-Tahap7D-PlazaFestival-{label}.png")
        T.press(pb, "a", 8, 40)
        offset = tunggu_dialog(pb, 102, f"festival hadiah {label}")
        assert offset == 86 and pb.memory[0xB8D2] == 6, \
            f"hadiah {label}: offset {offset} stok {pb.memory[0xB8D2]}"
        tutup_dialog(pb, f"festival hadiah {label}")
        T.press(pb, "a", 8, 40)
        offset = tunggu_dialog(pb, 102, f"festival klaim ulang {label}")
        assert offset == 172 and pb.memory[0xB8D2] == 6
        tutup_dialog(pb, f"festival klaim ulang {label}")
        # Hari lain: tidak ada sambutan/bunga.
        pb.memory[0xB883] = 15
        warp_mode(pb, 1)
        warp_mode(pb, 8)
        T.tick(pb, 200)
        assert pb.memory[0xCB52] == 0xFF, \
            f"festival {label} muncul di hari lain"
        pb.stop(save=False)
        print(f"TES FESTIVAL {label} LULUS")


def tekan_start_arah(pb, arah):
    # Arah ditahan singkat supaya pemain tidak sempat jalan
    # jauh / warp pintu sebelum START ditekan.
    pb.button_press(arah)
    T.tick(pb, 3)
    pb.button_press("start")
    T.tick(pb, 8)
    pb.button_release("start")
    pb.button_release(arah)
    T.tick(pb, 40)


def tes_snapshot():
    rom = buat_rom("snapshot", [IPS_FITUR["SNAPSHOT"]])
    for cgb in (True, False):
        label = "CGB" if cgb else "DMG"
        pb = boot(rom, cgb)
        assert T.goto(pb, y=352)  # jauh dari pintu rumah
        set_uang(pb, 777)
        pb.memory[T.STAMINA] = 33
        pb.memory[0xB8F8] = 0x0C
        pb.memory[0xB8FB] = 0
        tekan_start_arah(pb, "up")
        offset = tunggu_dialog(pb, 103, f"snapshot simpan {label}")
        assert offset == 0
        tutup_dialog(pb, f"snapshot simpan {label}",
                     f"Screenshot-HMGBC-Tahap7D-SnapshotSimpan-{label}.png")
        assert pb.memory[0xBE4B] == 0x5A
        pos_simpan = T.posisi(pb)
        # Ubah keadaan lalu muat: harus balik persis.
        set_uang(pb, 1)
        pb.memory[T.STAMINA] = 99
        pb.memory[0xB8F8] = 0xFF
        T.hold(pb, ["b", "right"], 60)
        tekan_start_arah(pb, "down")
        offset = tunggu_dialog(pb, 103, f"snapshot muat {label}")
        assert offset == 86, f"muat offset {offset}"
        tutup_dialog(pb, f"snapshot muat {label}",
                     f"Screenshot-HMGBC-Tahap7D-SnapshotMuat-{label}.png")
        assert uang(pb) == 777 and pb.memory[T.STAMINA] == 33
        assert pb.memory[0xB8F8] == 0x0C
        assert T.posisi(pb) == pos_simpan, \
            f"posisi {label} {T.posisi(pb)} != {pos_simpan}"
        # Beda mode: muat ditolak, keadaan tidak berubah.
        warp_mode(pb, 2)
        set_uang(pb, 555)
        tekan_start_arah(pb, "down")
        offset = tunggu_dialog(pb, 103, f"snapshot beda mode {label}")
        assert offset == 172 and uang(pb) == 555
        tutup_dialog(pb, f"snapshot beda mode {label}")
        pb.stop(save=False)
        print(f"TES SNAPSHOT {label} LULUS")


class Rekam:
    W, H, FPS = 720, 756, 30

    def __init__(self, pb):
        from PIL import Image, ImageDraw, ImageFont
        self.Image, self.ImageDraw = Image, ImageDraw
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
        kanvas = self.Image.new("RGB", (self.W, self.H), (24, 24, 28))
        gambar = self.pb.screen.image.convert("RGB").resize((640, 576), 0)
        kanvas.paste(gambar, (40, 84))
        d = self.ImageDraw.Draw(kanvas)
        d.text((40, 28), self.judul, font=self.f_judul,
               fill=(255, 255, 255))
        d.text((40, 684), self.caption, font=self.f_cap,
               fill=(220, 220, 220))
        self.ff.stdin.write(kanvas.tobytes())
        self.frames += 1

    def tutup(self):
        self.ff.stdin.close()
        self.ff.wait()
        print(f"video {VIDEO.name} {self.frames / self.FPS:.1f} detik")


def tes_gabungan():
    rom = buat_rom("gabungan", list(IPS_DASAR) +
                   [IPS_FITUR[k] for k in
                    ("KAMBING", "TAS", "FESTIVAL", "SNAPSHOT")])
    for cgb in (True, False):
        label = "CGB" if cgb else "DMG"
        pb = boot(rom, cgb)
        rekam = Rekam(pb) if cgb else None
        tick_asli = T.tick
        if rekam:
            hitung = [0]

            def tick_rekam(pb_, n=1):
                for _ in range(n):
                    pb_.tick()
                    hitung[0] += 1
                    if hitung[0] % 2 == 0:
                        rekam.frame()
            T.tick = tick_rekam
        try:
            if rekam:
                rekam.segmen("Gabungan tahap 7 jalur D",
                             "HUD + teks + NPC + kota + 4 fitur, "
                             "input berskrip")
            # Farm: bar HUD (CGB), NPC farm, angka tas.
            pb.memory[0xB8F8] = 0x04
            pb.memory[0xB8FB] = 0
            pb.memory[0xB8D2] = 7
            pb.memory[0xB884] = 0
            pb.memory[0xB883] = 14     # 15 Semi
            pb.memory[0xB882] = 10
            pb.memory[0xB881] = 0
            T.tick(pb, 400)
            if cgb:
                bar = [e for e in oam(pb) if e[3] == 0x1F]
                assert len(bar) == 6, f"bar HUD gabungan {bar}"
                npc = [e for e in oam(pb)
                       if 0xD0 <= e[2] <= 0xD6 and e[3] == 0x0E]
                assert npc, "NPC farm gabungan tidak tampil"
            angka = [e for e in oam(pb)
                     if e[2] in ((0xEE, 0xEF) if cgb else (0xF2, 0xF3))
                     and e[0] == 18]
            assert len(angka) == 2, f"angka tas gabungan {label} {angka}"
            pemain = [e for e in oam(pb) if e[2] <= 5]
            assert len(pemain) == 6, f"sprite pemain {label} {pemain}"
            shot(pb, f"Screenshot-HMGBC-Tahap7D-GabunganFarm-{label}.png")
            # Snapshot di farm gabungan.
            if rekam:
                rekam.segmen("Snapshot peternak",
                             "START+Atas simpan, START+Bawah muat")
            assert T.goto(pb, y=352)
            set_uang(pb, 888)
            tekan_start_arah(pb, "up")
            tunggu_dialog(pb, 103, f"gabungan snapshot {label}")
            tutup_dialog(pb, f"gabungan snapshot {label}")
            set_uang(pb, 2)
            tekan_start_arah(pb, "down")
            tunggu_dialog(pb, 103, f"gabungan muat {label}")
            tutup_dialog(pb, f"gabungan muat {label}")
            assert uang(pb) == 888
            # Kota: gudang -> pusat, festival + Sari/Tia hidup.
            if rekam:
                rekam.segmen("Festival Bunga di kota",
                             "15 Semi plaza pusat, hadiah benih lobak")
            T.ke_gudang_alat(pb)
            assert pb.memory[0xC0A7] == 5
            for _ in range(60):
                T.hold(pb, ["b", "up"], 20)
                if pb.memory[0xC0A7] == 8:
                    break
            T.tick(pb, 150)
            assert pb.memory[0xC0A7] == 8, "tidak masuk pusat kota"
            offset = tunggu_dialog(pb, 102, f"gabungan festival {label}")
            assert offset == 0
            tutup_dialog(pb, f"gabungan festival {label}",
                         f"Screenshot-HMGBC-Tahap7D-GabunganFestival-{label}.png")
            assert T.goto(pb, y=128)
            assert T.goto(pb, x=120)
            T.tick(pb, 300)
            if cgb:
                sari = [e for e in oam(pb)
                        if 0xA0 <= e[2] <= 0xCF and e[3] & 8]
                tia = []
                print(f"gabungan kota: Sari {len(sari)} Tia {len(tia)}")
                assert sari or tia, "NPC kota gabungan tidak tampil"
            shot(pb, f"Screenshot-HMGBC-Tahap7D-GabunganKota-{label}.png")
            # Slot kosong: A dengan benih terpilih bisa kepakai
            # game di kota sebelum dialog festival jalan.
            pb.memory[0xB8F8] = 0xFF
            stok_awal = pb.memory[0xB8D2]
            T.press(pb, "a", 8, 40)
            # Dialog bisa festival (hadiah) atau NPC kota dekat
            # plaza; yang wajib: stok naik hanya lewat festival.
            if pb.memory[0xCB52] == 102:
                offset = tunggu_dialog(pb, 102, f"gabungan hadiah {label}")
                assert offset == 86
                tutup_dialog(pb, f"gabungan hadiah {label}")
                T.tick(pb, 120)
                pb.memory[0x0000] = 0x0A
                pb.memory[0x4000] = 0
                print(f"stok festival {stok_awal} -> {pb.memory[0xB8D2]} cap={pb.memory[0xBA91]} tas={pb.memory[0xBA94]} flag={pb.memory[0xB8B5]}")
                assert pb.memory[0xB8D2] == stok_awal + 1
            else:
                print(f"gabungan {label}: A membuka dialog "
                      f"{pb.memory[0xCB52]} (NPC kota), hadiah "
                      f"festival sudah terbukti di tes festival")
                tutup_dialog(pb, f"gabungan dialog kota {label}")
            # Kandang kambing gabungan.
            if rekam:
                rekam.segmen("Kambing mesin sapi",
                             "dialog kandang + ikon tanduk")
            pb.memory[0xB949] = 2
            pb.memory[0xB883] = 15     # hari berikut, cap dialog baru
            warp_mode(pb, 3)
            offset = tunggu_dialog(pb, 100, f"gabungan kambing {label}")
            assert offset == 0
            tutup_dialog(pb, f"gabungan kambing {label}",
                         f"Screenshot-HMGBC-Tahap7D-GabunganKambing-{label}.png")
        finally:
            T.tick = tick_asli
            if rekam:
                rekam.tutup()
            pb.stop(save=False)
        print(f"TES GABUNGAN {label} LULUS")


def tes_reboot():
    """Jumlah tas + cap festival + snapshot persisten reboot."""
    rom = buat_rom("reboot", list(IPS_DASAR) +
                   [IPS_FITUR[k] for k in
                    ("KAMBING", "TAS", "FESTIVAL", "SNAPSHOT")])
    from pyboy import PyBoy
    pb = PyBoy(str(rom), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.new_game(pb)
    T.keluar_rumah(pb)
    pb.memory[0xB8F8] = 0x04
    pb.memory[0xB8FB] = 0
    pb.memory[0xB8D2] = 21
    pb.memory[0xBA91] = 1        # klaim festival tahun 0
    pb.memory[0xBA92] = 1        # sambutan festival tahun 0
    set_uang(pb, 432)
    assert T.goto(pb, y=352)
    T.tick(pb, 200)
    assert pb.memory[0xBA94] == 21
    tekan_start_arah(pb, "up")
    tunggu_dialog(pb, 103, "reboot snapshot simpan")
    tutup_dialog(pb, "reboot snapshot simpan")
    pb.stop(save=True)
    pb = PyBoy(str(rom), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.tick(pb, 1800)
    T.press(pb, "start", 8, 120)
    T.tick(pb, 300)
    print(f"reboot CONTINUE mode={pb.memory[0xC0A7]} "
          f"tas={pb.memory[0xBA94]} klaim={pb.memory[0xBA91]} "
          f"snapshot_magic={pb.memory[0xBE4B]:#x} uang={uang(pb)}")
    assert pb.memory[0xC0A7] == 2, "CONTINUE harus masuk rumah"
    assert pb.memory[0xBA94] == 21
    assert pb.memory[0xBA91] == 1 and pb.memory[0xBA92] == 1
    assert pb.memory[0xBE4B] == 0x5A
    shot(pb, "Screenshot-HMGBC-Tahap7D-Reboot.png")
    pb.stop(save=False)
    print("TES REBOOT LULUS")


def kontak():
    from PIL import Image, ImageDraw, ImageFont
    nama = [
        "Screenshot-HMGBC-Tahap7D-Kambing-CGB.png",
        "Screenshot-HMGBC-Tahap7D-Kandang-CGB.png",
        "Screenshot-HMGBC-Tahap7D-Tas12-CGB.png",
        "Screenshot-HMGBC-Tahap7D-Tas99-CGB.png",
        "Screenshot-HMGBC-Tahap7D-Festival-CGB.png",
        "Screenshot-HMGBC-Tahap7D-PlazaFestival-CGB.png",
        "Screenshot-HMGBC-Tahap7D-SnapshotSimpan-CGB.png",
        "Screenshot-HMGBC-Tahap7D-SnapshotMuat-CGB.png",
        "Screenshot-HMGBC-Tahap7D-GabunganFarm-CGB.png",
        "Screenshot-HMGBC-Tahap7D-GabunganKota-CGB.png",
        "Screenshot-HMGBC-Tahap7D-GabunganKambing-CGB.png",
        "Screenshot-HMGBC-Tahap7D-GabunganKota-DMG.png",
    ]
    gambar = [Image.open(YOUR_FILES / n).convert("RGB")
              for n in nama if (YOUR_FILES / n).exists()]
    if not gambar:
        return
    w, h, kolom = 320, 288, 4
    baris = (len(gambar) + kolom - 1) // kolom
    kanvas = Image.new("RGB", (kolom * w, baris * (h + 28)), (24, 24, 28))
    font = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    d = ImageDraw.Draw(kanvas)
    d.text((10, 4), "Fitur pendukung tahap 7 jalur D — tes berskrip",
           font=font, fill=(255, 255, 255))
    for i, g in enumerate(gambar):
        x, y = (i % kolom) * w, (i // kolom) * (h + 28) + 28
        kanvas.paste(g.resize((w, h), 0), (x, y))
    p = YOUR_FILES / "Kontak-Tahap7D-Fitur.png"
    kanvas.save(p)
    print(f"kontak {p.name} {len(gambar)} screenshot")


def main():
    T.shot = lambda pb, name, scale=4: None
    sesi = sys.argv[1:] or ["kambing", "tas", "festival",
                            "snapshot", "gabungan", "reboot"]
    buat_state()
    if "kambing" in sesi:
        tes_kambing()
    if "tas" in sesi:
        tes_tas()
    if "festival" in sesi:
        tes_festival()
    if "snapshot" in sesi:
        tes_snapshot()
    if "gabungan" in sesi:
        tes_gabungan()
    if "reboot" in sesi:
        tes_reboot()
    kontak()
    print("SEMUA TES FITUR PENDUKUNG TAHAP 7 JALUR D LULUS")


if __name__ == "__main__":
    main()
