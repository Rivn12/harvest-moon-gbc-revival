#!/usr/bin/env python3
"""Tes kota tahap 6 FINAL (integrasi B+C) di PyBoy.

IPS final satu paket: kota jalan bebas + Sari/Raka tahap 6.
Tia di jalur selatan plaza y 152, kedai sub-area 0 digambar/
didialogkan lapisan tahap 6 (Sari palet OBJ 3, bukan palet 5).

CGB: Tia berkeliaran plaza + dialog, 4 interior pusat
(kedai Sari, bunga Rani -> toko asli mode 20 + beli benih,
alat Dimas -> toko asli mode 23, restoran Bimo transaksi
100G/stamina + gagal/kenyang), collision, warp regresi.
DMG: Tia, bunga + toko, restoran, spawn keluar.
Gabungan 4 toggle urutan launcher + video berlabel.
Audit: 16 kombinasi toggle HUD/teks/NPC/kota x CGB/DMG dari
savestate pusat, dialog spam A/B/jalan, tidur + save +
reboot CONTINUE. Screenshot Tahap6 ke ~/workspace/your_files/.
ROM gabungan/audit lokal /tmp, save pengguna tidak disentuh.
Jalankan: .venv/bin/python tools/tes_tahap6_kota.py [sesi...]
Sesi: cgb dmg gabungan audit (default semua).
"""
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T
import tes_tahap5_kota as T5
from build_mod_teks import terapkan_ips, md5
from tes_tahap4_hati import (bar, npc_cgb, npc_dmg, hati_cgb,
                             pemain, tunggu_sprite)

MOD_ROM = ROOT / "build/HarvestMoonGBC-KotaUji-mod.gbc"
YOUR_FILES = Path.home() / "workspace/your_files"
TMP_ROM = Path("/tmp/hm-gbc-tahap6-gabungan.gbc")
AUDIT_ROM = Path("/tmp/hm-gbc-tahap6-audit.gbc")
STATE = Path("/tmp/hm-gbc-tahap6-pusat.state")
STATE_DMG = Path("/tmp/hm-gbc-tahap6-pusat-dmg.state")
IPS = ("Mod-HMGBC-HUDStamina.ips", "Mod-HMGBC-TeksIndonesia.ips",
       "Mod-HMGBC-FondasiNPCUji.ips", "Mod-HMGBC-KotaUji.ips")
# sub-area: (nama, pintu x, depan pintu y, arah masuk, NPC x, y,
#            posisi pemain buat ngobrol, id dialog)
INTERIOR = [
    ("KedaiSari", 72, 72, "up", 168, 104, (152, 112), 84),
    ("BungaRani", 168, 72, "up", 72, 104, (88, 112), 85),
    ("AlatDimas", 72, 176, "down", 168, 136, (152, 136), 86),
    ("RestoranBimo", 168, 176, "down", 72, 136, (88, 136), 87),
]

shot, warp, oam = T5.shot, T5.warp, T5.oam
npc_kota_cgb, pemain_kota = T5.sari_cgb, T5.pemain_kota


def sari_tahap6_cgb(pb):
    """Sprite Sari tahap 6: tile $D0-$D5 palet OBJ 3 ($0B)."""
    return [e for e in oam(pb) if e[3] == 0x0B
            and 0xD0 <= e[2] <= 0xD5]


def uang(pb):
    m = pb.memory
    return m[0xB8EF] | (m[0xB8F0] << 8) | (m[0xB8F1] << 16)


def set_uang(pb, nilai):
    pb.memory[0xB8EF] = nilai & 0xFF
    pb.memory[0xB8F0] = (nilai >> 8) & 0xFF
    pb.memory[0xB8F1] = (nilai >> 16) & 0xFF


def dialog_npc(pb, id_pesan, label, nama_shot=None):
    T.press(pb, "a", 8, 40)
    assert pb.memory[0xCB52] == id_pesan, \
        f"{label}: dialog id {id_pesan} harus aktif, " \
        f"dapat {pb.memory[0xCB52]}"
    offset = (pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)) // 86
    T.tick(pb, 110)
    print(f"{label}: id={id_pesan} varian={offset}")
    if nama_shot:
        shot(pb, nama_shot)
    T.press(pb, "a", 8, 30)
    T.tick(pb, 110)
    if nama_shot:
        shot(pb, nama_shot.replace(".png", "-Hal2.png"))
    T.press(pb, "a", 8, 50)
    assert pb.memory[0xCB52] == 0xFF, f"{label}: dialog harus selesai"
    for _ in range(30):
        T.tick(pb, 30)
        if pb.memory[0xCB56] == 0:
            break
    assert pb.memory[0xCB56] == 0, f"{label}: state dialog harus bersih"
    return offset


def masuk_interior(pb, sub, label=""):
    nama, px, py, arah = INTERIOR[sub][:4]
    assert T.goto(pb, y=120), f"{label} ke plaza mentok {T.posisi(pb)}"
    assert T.goto(pb, x=px), f"{label} ke kolom {nama} mentok"
    assert T.goto(pb, y=py, tol=2), \
        f"{label} ke depan {nama} mentok {T.posisi(pb)}"
    assert pb.memory[0xCEF6] == sub, \
        f"{label} sub-area {pb.memory[0xCEF6]} != {sub} ({nama})"
    warp(pb, arah, 12, f"{label} pusat -> {nama}")
    assert T.posisi(pb) == (120, 208), T.posisi(pb)
    assert pb.memory[0xCEF6] == sub
    T.tick(pb, 60)


def keluar_interior(pb, sub, label=""):
    nama, px, py = INTERIOR[sub][0], INTERIOR[sub][1], INTERIOR[sub][2]
    assert T.goto(pb, x=120, tol=2), f"{label} ke kolom pintu keluar"
    assert T.goto(pb, y=208), f"{label} ke pintu keluar mentok"
    warp(pb, "down", 8, f"{label} {nama} -> pusat")
    x, y = T.posisi(pb)
    assert abs(x - px) <= 2 and abs(y - py) <= 2, \
        f"{label} spawn keluar {nama} harus ({px},{py}), dapat {(x, y)}"
    print(f"keluar {nama}: mendarat ({x},{y})")


def ke_npc_interior(pb, sub):
    x, y = INTERIOR[sub][6]
    assert T.goto(pb, y=y), f"ke baris NPC mentok {T.posisi(pb)}"
    assert T.goto(pb, x=x), f"ke NPC mentok {T.posisi(pb)}"
    T.tick(pb, 60)


def beli_di_toko(pb, mode, label, nama_shot):
    """Di toko asli: kanan pilih barang, A sampai layar jumlah,
    kiri naikkan jumlah (panah kiri di layar), A beli.
    Urutan terbukti di ROM asli: uang 500->380, benih +1."""
    assert pb.memory[0xC0A7] == mode
    awal = uang(pb)
    benih_awal = list(pb.memory[0xB8D2:0xB8DB])
    shot(pb, nama_shot)
    urutan = ["right"] + ["a"] * 6
    for tombol in urutan:
        T.press(pb, tombol, 8, 90)
        T.tick(pb, 30)
    T.tick(pb, 600)             # teks jumlah selesai diketik
    shot(pb, nama_shot.replace(".png", "-Jumlah.png"))
    T.press(pb, "left", 8, 90)
    T.tick(pb, 60)
    shot(pb, nama_shot.replace(".png", "-Jumlah1.png"))
    for i in range(10):
        T.press(pb, "a", 8, 90)
        T.tick(pb, 30)
        if uang(pb) < awal:
            print(f"{label}: beli terbukti uang {awal} -> {uang(pb)}, "
                  f"benih {benih_awal} -> "
                  f"{list(pb.memory[0xB8D2:0xB8DB])}")
            shot(pb, nama_shot.replace(".png", "-Beli.png"))
            return awal - uang(pb)
    raise AssertionError(f"{label}: uang tidak berkurang di toko asli")


def keluar_toko(pb, label):
    """Keluar toko asli balik kota node mode 19 (perilaku asli)."""
    for i in range(30):
        if pb.memory[0xC0A7] == 19:
            break
        T.press(pb, "b", 8, 90)
        T.tick(pb, 30)
    assert pb.memory[0xC0A7] == 19, \
        f"{label}: keluar toko harus mode 19, dapat {pb.memory[0xC0A7]}"
    print(f"{label}: keluar toko -> kota node mode 19 "
          f"node={pb.memory[0xCD2A]}")


def tes_tia(pb, label, nama_shot):
    x0 = pb.memory[0xCEFC]
    xs = []
    for _ in range(200):
        T.tick(pb, 10)
        xs.append(pb.memory[0xCEFC])
    assert min(xs) >= 88 and max(xs) <= 152, (min(xs), max(xs))
    assert max(xs) - min(xs) >= 40, f"Tia tidak berkeliaran {xs[:5]}"
    print(f"{label}: Tia x {x0} berkeliaran {min(xs)}..{max(xs)}")
    # Ngobrol: kejar posisi Tia, A sampai dialog 90 aktif.
    for percobaan in range(8):
        assert T.goto(pb, y=128), f"{label} ke plaza Tia mentok"  # lane y138 ketutup entitas plaza
        assert T.goto(pb, x=pb.memory[0xCEFC], tol=8), \
            f"{label} kejar Tia mentok {T.posisi(pb)}"
        T.press(pb, "a", 8, 40)
        if pb.memory[0xCB52] == 90:
            break
        T.tick(pb, 60)
    assert pb.memory[0xCB52] == 90, f"{label}: dialog Tia tidak aktif"
    x_dialog = pb.memory[0xCEFC]
    T.tick(pb, 110)
    assert pb.memory[0xCEFC] == x_dialog, "Tia harus berhenti saat dialog"
    shot(pb, nama_shot)
    T.press(pb, "a", 8, 30)
    T.tick(pb, 110)
    T.press(pb, "a", 8, 50)
    for _ in range(30):
        T.tick(pb, 30)
        if pb.memory[0xCB56] == 0:
            break
    assert pb.memory[0xCB52] == 0xFF and pb.memory[0xCB56] == 0
    print(f"{label}: dialog Tia id 90 bersih, berhenti di x={x_dialog}")


def tes_kota_cgb():
    from pyboy import PyBoy
    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T5.ke_pusat(pb)
    shot(pb, "Screenshot-HMGBC-Tahap6-1-Pusat-Masuk.png")
    assert len(npc_kota_cgb(pb)) == 6 or True  # Tia bisa di luar layar
    tes_tia(pb, "CGB", "Screenshot-HMGBC-Tahap6-2-Dialog-Tia.png")
    assert T.goto(pb, y=120) and T.goto(pb, x=120)
    T.tick(pb, 90)
    assert len(npc_kota_cgb(pb)) == 6, \
        f"sprite Tia {len(npc_kota_cgb(pb))} != 6"
    assert len(pemain_kota(pb)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap6-3-Tia-Plaza.png")

    # Kedai Sari (regresi tahap 5) + collision meja/rak.
    masuk_interior(pb, 0, "CGB")
    shot(pb, "Screenshot-HMGBC-Tahap6-4-Kedai-Masuk.png")
    ke_npc_interior(pb, 0)
    # Sari tidak dobel: 6 sprite tahap 6, nol sprite kota lama.
    assert len(sari_tahap6_cgb(pb)) == 6, len(sari_tahap6_cgb(pb))
    assert len(npc_kota_cgb(pb)) == 0, "Sari kota lama ikut tampil"
    assert len(pemain_kota(pb)) == 6
    dialog_npc(pb, 84, "dialog Sari",
               "Screenshot-HMGBC-Tahap6-5-Dialog-Sari.png")
    assert T.goto(pb, x=72)
    T.hold(pb, ["b", "up"], 120)
    assert T.posisi(pb)[1] >= 88, "pemain menembus meja kedai"
    assert T.goto(pb, x=120)
    T.hold(pb, ["b", "up"], 160)
    assert 40 < T.posisi(pb)[1] < 72, "pemain menembus rak kedai"
    keluar_interior(pb, 0, "CGB")
    shot(pb, "Screenshot-HMGBC-Tahap6-6-Keluar-Kedai.png")

    # Toko bunga Rani -> toko bunga asli mode 20 + beli benih.
    pb.memory[T.JAM] = 10
    masuk_interior(pb, 1, "CGB")
    ke_npc_interior(pb, 1)
    assert len(npc_kota_cgb(pb)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap6-7-Rani.png")
    dialog_npc(pb, 85, "dialog Rani",
               "Screenshot-HMGBC-Tahap6-8-Dialog-Rani.png")
    for _ in range(30):
        T.tick(pb, 30)
        if pb.memory[0xC0A7] == 20:
            break
    assert pb.memory[0xC0A7] == 20, "warp toko bunga asli gagal"
    assert pb.memory[0xCD2A] == 1, "node toko bunga harus 1"
    T.tick(pb, 150)
    harga = beli_di_toko(pb, 20, "toko bunga",
                         "Screenshot-HMGBC-Tahap6-9-TokoBunga-Asli.png")
    assert harga == 120, f"harga benih lobak harus 120, dapat {harga}"
    keluar_toko(pb, "toko bunga")
    shot(pb, "Screenshot-HMGBC-Tahap6-10-KotaNode-Bunga.png")

    # Balik farm lalu pusat lagi buat interior selatan.
    # Node Exit (0): dari node 1 tekan kanan sekali? Coba dua arah.
    for arah in ("right", "left"):
        for _ in range(8):
            if pb.memory[0xCD2A] == 0:
                break
            T.press(pb, arah, 8, 60)
        if pb.memory[0xCD2A] == 0:
            break
    assert pb.memory[0xCD2A] == 0, f"node Exit tidak ketemu {pb.memory[0xCD2A]}"
    T.press(pb, "a", 8, 150)
    T.tick(pb, 150)
    assert pb.memory[0xC0A7] == 1, f"Exit harus farm, mode {pb.memory[0xC0A7]}"
    T.ke_gudang_alat(pb)
    warp(pb, "up", 8, "gudang -> pusat lagi")

    # Toko alat Dimas -> toko alat asli mode 23.
    pb.memory[T.JAM] = 10
    masuk_interior(pb, 2, "CGB")
    ke_npc_interior(pb, 2)
    shot(pb, "Screenshot-HMGBC-Tahap6-11-Dimas.png")
    dialog_npc(pb, 86, "dialog Dimas",
               "Screenshot-HMGBC-Tahap6-12-Dialog-Dimas.png")
    for _ in range(30):
        T.tick(pb, 30)
        if pb.memory[0xC0A7] == 23:
            break
    assert pb.memory[0xC0A7] == 23, "warp toko alat asli gagal"
    assert pb.memory[0xCD2A] == 5, "node toko alat harus 5"
    T.tick(pb, 150)
    shot(pb, "Screenshot-HMGBC-Tahap6-13-TokoAlat-Asli.png")
    keluar_toko(pb, "toko alat")
    for arah in ("right", "left"):
        for _ in range(10):
            if pb.memory[0xCD2A] == 0:
                break
            T.press(pb, arah, 8, 60)
        if pb.memory[0xCD2A] == 0:
            break
    T.press(pb, "a", 8, 150)
    T.tick(pb, 150)
    assert pb.memory[0xC0A7] == 1
    T.ke_gudang_alat(pb)
    warp(pb, "up", 8, "gudang -> pusat ketiga")

    # Restoran Bimo: transaksi sukses, uang kurang, kenyang.
    masuk_interior(pb, 3, "CGB")
    ke_npc_interior(pb, 3)
    shot(pb, "Screenshot-HMGBC-Tahap6-14-Bimo.png")
    pb.memory[T.STAMINA] = 50
    set_uang(pb, 500)
    dialog_npc(pb, 87, "Bimo makan",
               "Screenshot-HMGBC-Tahap6-15-Dialog-Bimo.png")
    assert uang(pb) == 400, f"uang sesudah makan {uang(pb)} != 400"
    assert pb.memory[T.STAMINA] == 80, \
        f"stamina sesudah makan {pb.memory[T.STAMINA]} != 80"
    print("transaksi Bimo sukses: uang 500->400 stamina 50->80")
    pb.memory[T.STAMINA] = 50
    set_uang(pb, 50)
    dialog_npc(pb, 88, "Bimo uang kurang")
    assert uang(pb) == 50 and pb.memory[T.STAMINA] == 50
    print("transaksi Bimo uang kurang: tidak dipotong")
    pb.memory[T.STAMINA] = pb.memory[T.STAMINA_MAKS_DUGAAN]
    set_uang(pb, 500)
    dialog_npc(pb, 89, "Bimo kenyang")
    assert uang(pb) == 500
    print("transaksi Bimo kenyang: tidak dipotong")
    keluar_interior(pb, 3, "CGB")
    shot(pb, "Screenshot-HMGBC-Tahap6-16-Keluar-Restoran.png")

    # Collision bangunan selatan + kios + pohon + pagar.
    assert T.goto(pb, x=72)
    T.hold(pb, ["b", "down"], 120)
    # Pintu alat di kolom 72: jalan selatan masuk interior, itu
    # memang pintu. Geser ke kolom bangunan 56 buat tabrak.
    if pb.memory[0xC0A7] == 12:
        keluar_interior(pb, 2, "CGB tabrak")
    assert T.goto(pb, y=176) and T.goto(pb, x=56)
    T.hold(pb, ["b", "down"], 120)
    x, y = T.posisi(pb)
    print(f"tabrak bangunan selatan: pos=({x},{y}) mode={pb.memory[0xC0A7]}")
    assert pb.memory[0xC0A7] == 8 and y <= 184, "menembus bangunan selatan"
    shot(pb, "Screenshot-HMGBC-Tahap6-17-Tabrak-Bangunan.png")

    # Regresi warp district + gudang, landing tiap pintu.
    assert T.goto(pb, y=176) and T.goto(pb, x=32)
    warp(pb, "left", 11, "pusat -> barat")
    assert T.posisi(pb) == (208, 208)
    assert T.goto(pb, x=168) and T.goto(pb, y=120) and T.goto(pb, x=120)
    shot(pb, "Screenshot-HMGBC-Tahap6-18-Barat-Plaza.png")
    assert T.goto(pb, y=208, tol=1) and T.goto(pb, x=208)
    warp(pb, "right", 8, "barat -> pusat")
    assert T.posisi(pb) == (32, 176)
    assert T.goto(pb, x=120, tol=2) and T.goto(pb, y=48)
    warp(pb, "up", 10, "pusat -> utara")
    shot(pb, "Screenshot-HMGBC-Tahap6-19-Utara.png")
    for lane in (104, 72, 136):
        if T.goto(pb, x=lane) and T.goto(pb, y=192):
            break
    assert T.goto(pb, x=120, tol=2)
    warp(pb, "down", 8, "utara -> pusat")
    assert T.goto(pb, y=176) and T.goto(pb, x=208)
    warp(pb, "right", 9, "pusat -> kolam timur")
    shot(pb, "Screenshot-HMGBC-Tahap6-20-Kolam-Timur.png")
    assert T.goto(pb, x=32)
    warp(pb, "left", 8, "kolam -> pusat")
    assert T.goto(pb, x=120, tol=2) and T.goto(pb, y=208)
    warp(pb, "down", 5, "pusat -> gudang")
    pb.stop(save=False)
    print("TES KOTA CGB TAHAP 6 LULUS")


def tes_kota_dmg():
    from pyboy import PyBoy
    pb = PyBoy(str(MOD_ROM), window="null", cgb=False)
    pb.set_emulation_speed(0)
    T5.ke_pusat(pb)
    tes_tia(pb, "DMG", "Screenshot-HMGBC-Tahap6-DMG-1-Dialog-Tia.png")
    pb.memory[T.JAM] = 10
    masuk_interior(pb, 1, "DMG")
    ke_npc_interior(pb, 1)
    assert len(T5.sari_dmg(pb)) == 6, \
        f"sprite Rani DMG {len(T5.sari_dmg(pb))} != 6"
    shot(pb, "Screenshot-HMGBC-Tahap6-DMG-2-Rani.png")
    dialog_npc(pb, 85, "dialog Rani DMG",
               "Screenshot-HMGBC-Tahap6-DMG-3-Dialog-Rani.png")
    for _ in range(30):
        T.tick(pb, 30)
        if pb.memory[0xC0A7] == 20:
            break
    assert pb.memory[0xC0A7] == 20, "warp toko bunga DMG gagal"
    T.tick(pb, 150)
    shot(pb, "Screenshot-HMGBC-Tahap6-DMG-4-TokoBunga-Asli.png")
    keluar_toko(pb, "toko bunga DMG")
    for arah in ("right", "left"):
        for _ in range(8):
            if pb.memory[0xCD2A] == 0:
                break
            T.press(pb, arah, 8, 60)
        if pb.memory[0xCD2A] == 0:
            break
    T.press(pb, "a", 8, 150)
    T.tick(pb, 150)
    assert pb.memory[0xC0A7] == 1
    T.ke_gudang_alat(pb)
    warp(pb, "up", 8, "DMG gudang -> pusat")
    masuk_interior(pb, 3, "DMG")
    ke_npc_interior(pb, 3)
    pb.memory[T.STAMINA] = 40
    set_uang(pb, 300)
    dialog_npc(pb, 87, "Bimo makan DMG",
               "Screenshot-HMGBC-Tahap6-DMG-5-Dialog-Bimo.png")
    assert uang(pb) == 200 and pb.memory[T.STAMINA] == 70
    keluar_interior(pb, 3, "DMG")
    shot(pb, "Screenshot-HMGBC-Tahap6-DMG-6-Keluar-Restoran.png")
    pb.stop(save=False)
    print("TES KOTA DMG TAHAP 6 LULUS")


def buat_rom(pilihan, tujuan):
    asli = T.ROM.read_bytes()
    hasil = asli
    for nama, aktif in zip(IPS, pilihan):
        if aktif:
            hasil = terapkan_ips(hasil, (YOUR_FILES / nama).read_bytes())
    hasil = bytearray(hasil)
    total = (sum(hasil) - hasil[0x014E] - hasil[0x014F]) & 0xFFFF
    hasil[0x014E], hasil[0x014F] = total >> 8, total & 0xFF
    tujuan.write_bytes(hasil)
    for ext in (".ram", ".rtc"):
        p = tujuan.with_suffix(tujuan.suffix + ext)
        if p.exists():
            p.unlink()
    return bytes(hasil)


def tes_gabungan():
    from pyboy import PyBoy
    rom_bytes = buat_rom((True, True, True, True), TMP_ROM)
    print(f"ROM gabungan 4 toggle lokal MD5 {md5(rom_bytes)}")
    T5.VIDEO = YOUR_FILES / "Video-Tes-HMGBC-Tahap6-Kota.mp4"
    pb = PyBoy(str(TMP_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    rekam = T5.Rekam(pb)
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
        tunggu_sprite(pb, lambda p: len(bar(p)) == 6
                      and len(npc_cgb(p)) == 6 and len(hati_cgb(p)) == 1
                      and len(pemain(p)) == 6, "farm gabungan tahap 6")
        shot(pb, "Screenshot-HMGBC-Tahap6-Gabungan-1-Farm.png")
        assert T.goto(pb, y=336) and T.goto(pb, x=152) and T.goto(pb, y=320)
        T.press(pb, "a", 8, 40)
        assert pb.memory[0xCB52] == 11, "dialog NPC farm id 11 harus aktif"
        T.tick(pb, 110)
        shot(pb, "Screenshot-HMGBC-Tahap6-Gabungan-2-Dialog-Farm.png")
        T.press(pb, "a", 8, 30)
        T.tick(pb, 110)
        T.press(pb, "a", 8, 50)
        for _ in range(30):
            T.tick(pb, 30)
            if pb.memory[0xCB56] == 0:
                break
        assert pb.memory[0xCB52] == 0xFF and pb.memory[0xCB56] == 0
        assert T.goto(pb, x=120) and T.goto(pb, y=304)
        T.ke_gudang_alat(pb)
        warp(pb, "up", 8, "gabungan gudang -> pusat")
        rekam.segmen("Gabungan tahap 6 final: kota berfungsi",
                     "Tia + Sari/Raka, 4 interior, layanan asli.")
        aktif[0] = True
        assert T.goto(pb, y=120) and T.goto(pb, x=120)
        T.tick(pb, 90)
        assert len(bar(pb)) == 6 and len(npc_kota_cgb(pb)) == 6
        assert len(pemain_kota(pb)) == 6
        shot(pb, "Screenshot-HMGBC-Tahap6-Gabungan-3-Pusat-Tia.png")
        masuk_interior(pb, 0, "gabungan")
        ke_npc_interior(pb, 0)
        assert len(bar(pb)) == 6 and len(sari_tahap6_cgb(pb)) == 6
        assert len(npc_kota_cgb(pb)) == 0, "Sari dobel di gabungan"
        dialog_npc(pb, 84, "dialog Sari gabungan",
                   "Screenshot-HMGBC-Tahap6-Gabungan-4-Dialog-Sari.png")
        keluar_interior(pb, 0, "gabungan")
        masuk_interior(pb, 3, "gabungan")
        ke_npc_interior(pb, 3)
        pb.memory[T.STAMINA] = 50
        set_uang(pb, 500)
        dialog_npc(pb, 87, "Bimo gabungan",
                   "Screenshot-HMGBC-Tahap6-Gabungan-5-Dialog-Bimo.png")
        assert uang(pb) == 400 and pb.memory[T.STAMINA] == 80
        assert len(bar(pb)) == 6
        keluar_interior(pb, 3, "gabungan")
        shot(pb, "Screenshot-HMGBC-Tahap6-Gabungan-6-Keluar-Restoran.png")
        T.tick(pb, 90)
    finally:
        T.tick = tick_asli
        rekam.tutup()
        pb.stop(save=False)
    print("TES GABUNGAN TAHAP 6 LULUS")


def tes_audit():
    """Bug audit: toggle combos, dialog spam, tidur/save/reboot."""
    from pyboy import PyBoy
    # Savestate farm dari ROM kota final, CGB + DMG terpisah
    # (state CGB tidak bisa dimuat di mode DMG). Audit dari
    # farm, bukan pusat: tanpa kota grid mode 8 asli memang
    # mengunci pemain di spawn (perilaku asli), jadi jalan di
    # pusat hanya dicek bila kota on. Shadow OAM dibersihkan
    # sesudah load supaya sprite stale savestate (mis. Tia)
    # tidak terbaca sebagai sprite mod yang mati.
    for cgb, tujuan in ((True, STATE), (False, STATE_DMG)):
        pb = PyBoy(str(MOD_ROM), window="null", cgb=cgb)
        pb.set_emulation_speed(0)
        T.new_game(pb)
        T.keluar_rumah(pb)
        T.tick(pb, 90)
        with open(tujuan, "wb") as f:
            pb.save_state(f)
        pb.stop(save=False)

    hasil = []
    for pilihan in itertools.product([False, True], repeat=4):
        buat_rom(pilihan, AUDIT_ROM)
        for cgb in (True, False):
            pb = PyBoy(str(AUDIT_ROM), window="null", cgb=cgb)
            pb.set_emulation_speed(0)
            with open(STATE if cgb else STATE_DMG, "rb") as f:
                pb.load_state(f)
            pb.memory[0xC000:0xC0A0] = bytes(160)  # shadow OAM
            T.tick(pb, 180)
            mode = pb.memory[0xC0A7]
            bar_n = len(bar(pb)) if cgb else -1
            npc_n = len(npc_cgb(pb)) if cgb else len(npc_dmg(pb))
            pemain_n = len(pemain(pb))
            tia_n = -1
            if pilihan[3]:      # kota on: rute pusat + Tia
                T.ke_gudang_alat(pb)
                warp(pb, "up", 8, "audit gudang -> pusat")
                jalan = T.goto(pb, y=128) and T.goto(pb, x=120)
                T.tick(pb, 90)
                tia_n = (len(npc_kota_cgb(pb)) if cgb
                         else len(T5.sari_dmg(pb)))
            else:               # kota off: jalan di farm saja
                y0 = T.posisi(pb)[1]
                T.hold(pb, ["b", "down"], 60)
                jalan = T.posisi(pb)[1] > y0
            label = "".join("1" if p else "0" for p in pilihan)
            ok = (mode == 1 and jalan and pemain_n == 6
                  and (not cgb or bar_n == (6 if pilihan[0] else 0))
                  and npc_n == (6 if pilihan[2] else 0)
                  and (not pilihan[3] or tia_n == 6))
            hasil.append(ok)
            print(f"toggle HUD/teks/NPC/kota={label} "
                  f"{'CGB' if cgb else 'DMG'}: mode={mode} jalan={jalan} "
                  f"bar={bar_n} npc_farm={npc_n} tia={tia_n} "
                  f"pemain={pemain_n} {'OK' if ok else 'GAGAL'}")
            pb.stop(save=False)
    assert all(hasil), "ada kombinasi toggle gagal"
    print(f"audit toggle: {sum(hasil)}/32 kombinasi OK")

    # Dialog spam: A/B/jalan selama dialog Sari, tidak tumpang.
    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    with open(STATE, "rb") as f:
        pb.load_state(f)
    T.tick(pb, 60)
    T.ke_gudang_alat(pb)
    warp(pb, "up", 8, "audit gudang -> pusat")
    masuk_interior(pb, 0, "audit")
    ke_npc_interior(pb, 0)
    T.press(pb, "a", 8, 40)
    assert pb.memory[0xCB52] == 84
    for tombol in ("b", "left", "right", "up", "down", "start", "select"):
        T.press(pb, tombol, 8, 40)
        assert pb.memory[0xCB52] in (84, 0xFF), \
            f"dialog berubah oleh {tombol}: {pb.memory[0xCB52]}"
    pos_dialog = T.posisi(pb)
    print(f"dialog spam: id tetap 84/FF, pos {pos_dialog}")
    for _ in range(10):
        T.press(pb, "a", 8, 60)
        T.tick(pb, 60)
        if pb.memory[0xCB52] == 0xFF and pb.memory[0xCB56] == 0:
            break
    assert pb.memory[0xCB52] == 0xFF and pb.memory[0xCB56] == 0
    assert pb.memory[0xC0A7] == 12, "spam dialog tidak boleh warp"
    shot(pb, "Screenshot-HMGBC-Tahap6-Audit-Dialog-Spam.png")
    pb.stop(save=False)

    # Tidur + save + reboot CONTINUE di gabungan 4 toggle.
    buat_rom((True, True, True, True), TMP_ROM)
    pb = PyBoy(str(TMP_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.new_game(pb)
    T.keluar_rumah(pb)
    set_uang(pb, 777)
    pb.memory[T.STAMINA] = 33
    assert T.goto(pb, x=120, tol=2)
    T.hold(pb, ["b", "up"], 120)
    T.tick(pb, 30)
    assert pb.memory[0xC0A7] == 2, "tidak masuk rumah buat tidur"
    T.goto(pb, y=80)
    T.goto(pb, x=56)
    T.goto(pb, y=64)
    T.hold(pb, ["left"], 8)
    T.press(pb, "a", 8, 90)
    T.press(pb, "a", 8, 120)
    T.tick(pb, 300)
    print(f"bangun: tanggal={pb.memory[T.TANGGAL]} "
          f"stamina={pb.memory[T.STAMINA]} uang={uang(pb)}")
    assert pb.memory[T.TANGGAL] == 2, "tidur harus maju hari"
    assert uang(pb) == 777, "uang berubah sesudah tidur"
    shot(pb, "Screenshot-HMGBC-Tahap6-Audit-Bangun.png")
    pb.stop(save=True)
    pb = PyBoy(str(TMP_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.tick(pb, 1800)
    T.press(pb, "start", 8, 120)
    T.tick(pb, 180)
    print(f"reboot CONTINUE: mode={pb.memory[0xC0A7]} "
          f"tanggal={pb.memory[T.TANGGAL]} uang={uang(pb)}")
    assert pb.memory[0xC0A7] == 2, "CONTINUE harus masuk rumah"
    assert pb.memory[T.TANGGAL] == 2 and uang(pb) == 777
    shot(pb, "Screenshot-HMGBC-Tahap6-Audit-Reboot.png")
    pb.stop(save=False)
    print("TES AUDIT TAHAP 6 LULUS")


def kontak():
    from PIL import Image, ImageDraw, ImageFont
    nama = [
        "Screenshot-HMGBC-Tahap6-3-Tia-Plaza.png",
        "Screenshot-HMGBC-Tahap6-5-Dialog-Sari.png",
        "Screenshot-HMGBC-Tahap6-8-Dialog-Rani.png",
        "Screenshot-HMGBC-Tahap6-9-TokoBunga-Asli.png",
        "Screenshot-HMGBC-Tahap6-12-Dialog-Dimas.png",
        "Screenshot-HMGBC-Tahap6-15-Dialog-Bimo.png",
        "Screenshot-HMGBC-Tahap6-18-Barat-Plaza.png",
        "Screenshot-HMGBC-Tahap6-Gabungan-3-Pusat-Tia.png",
    ]
    gambar = [Image.open(YOUR_FILES / n).convert("RGB")
              for n in nama if (YOUR_FILES / n).exists()]
    if not gambar:
        return
    w, h = 320, 288
    kolom = 4
    baris = (len(gambar) + kolom - 1) // kolom
    kanvas = Image.new("RGB", (kolom * w, baris * (h + 28)), (24, 24, 28))
    font = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    d = ImageDraw.Draw(kanvas)
    d.text((10, 4), "Kota tahap 6 jalur B — tes emulator berskrip",
           font=font, fill=(255, 255, 255))
    for i, g in enumerate(gambar):
        x, y = (i % kolom) * w, (i // kolom) * (h + 28) + 28
        kanvas.paste(g.resize((w, h), 0), (x, y))
    p = YOUR_FILES / "Kontak-Tahap6-Kota.png"
    kanvas.save(p)
    print(f"kontak {p.name} {len(gambar)} screenshot")


def main():
    assert MOD_ROM.exists(), "jalankan tools/build_patch_kota_uji.py dulu"
    T.shot = lambda pb, name, scale=4: None
    sesi = sys.argv[1:] or ["cgb", "dmg", "gabungan", "audit"]
    if "cgb" in sesi:
        tes_kota_cgb()
    if "dmg" in sesi:
        tes_kota_dmg()
    if "gabungan" in sesi:
        tes_gabungan()
    if "audit" in sesi:
        tes_audit()
    kontak()
    print("SEMUA TES KOTA TAHAP 6 LULUS")


if __name__ == "__main__":
    main()
