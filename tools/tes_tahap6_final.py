#!/usr/bin/env python3
"""Tes integrator final kota tahap 6 (gabungan jalur A+B+C).

Fokus yang belum dicakup tes jalur B/C sendiri:
1. Bug shipping asli Exit kota jam 16.00 sudah diperbaiki:
   akumulator seed 123, Exit node kota -> farm jam 17,
   koleksi sekali B8FC=123 + dialog farm, lalu tidur
   membayarnya (uang +123). CGB + DMG, plus pembanding
   ROM asli yang masih kehilangan shipping (B8FC=0).
2. Plaza bertiga: Sari siang (120,120) + Tia jalur selatan
   y 152 hidup bersamaan, dialog prioritas tahap 6 di zona
   tumpang tindih; Raka Minggu plaza + Tia sama.
3. Interior pagi: Sari hanya di kedai sub-area 0, tidak ikut
   tampil di interior Rani/Dimas/Bimo (cek sub-area jadwal).
4. Dialog level NPC farm di gabungan 4 toggle tidak lagi
   tertimpa dialog kota (dialog kota pindah bank 11):
   ngobrol kedua hari sama membuka dialog level satuan 0.
5. Video tes kota final gabungan + kontak screenshot final.

Seed jam/tanggal/uang/shipping dinyatakan di kode (simulasi
waktu berlalu); warp/dialog/transaksi/tidur lewat tombol.
ROM/save pengguna tidak didistribusikan.
Jalankan: .venv/bin/python tools/tes_tahap6_final.py [bagian]
Bagian: shipping plaza interior dialogfarm video kontak
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T
import tes_tahap5_kota as T5
import tes_tahap6_kota as B
import tes_tahap6_npc_kota as C
from build_mod_teks import terapkan_ips, md5

YOUR_FILES = Path.home() / "workspace/your_files"
MOD_ROM = ROOT / "build/HarvestMoonGBC-KotaUji-mod.gbc"
GABUNGAN_ROM = Path("/tmp/hm-gbc-tahap6-final-gabungan.gbc")
IPS_GABUNGAN = ("Mod-HMGBC-HUDStamina.ips",
                "Mod-HMGBC-TeksIndonesia.ips",
                "Mod-HMGBC-FondasiNPCUji.ips",
                "Mod-HMGBC-KotaTahap6.ips")

shot, warp, oam = T5.shot, T5.warp, T5.oam


def uang(pb):
    m = pb.memory
    return m[0xB8EF] | (m[0xB8F0] << 8) | (m[0xB8F1] << 16)


def set_uang(pb, nilai):
    pb.memory[0xB8EF] = nilai & 0xFF
    pb.memory[0xB8F0] = (nilai >> 8) & 0xFF
    pb.memory[0xB8F1] = (nilai >> 16) & 0xFF


def buat_gabungan():
    hasil = T.ROM.read_bytes()
    for nama in IPS_GABUNGAN:
        hasil = terapkan_ips(hasil, (YOUR_FILES / nama).read_bytes())
    rom = bytearray(hasil)
    total = (sum(rom) - rom[0x014E] - rom[0x014F]) & 0xFFFF
    rom[0x014E], rom[0x014F] = total >> 8, total & 0xFF
    GABUNGAN_ROM.write_bytes(rom)
    for ext in (".ram", ".rtc"):
        p = GABUNGAN_ROM.with_suffix(GABUNGAN_ROM.suffix + ext)
        if p.exists():
            p.unlink()
    print(f"ROM gabungan final lokal MD5 {md5(bytes(rom))}")
    return GABUNGAN_ROM


def tutup_dialog_umum(pb, label):
    for _ in range(12):
        if pb.memory[0xCB52] == 0xFF and pb.memory[0xCB56] == 0:
            return
        T.press(pb, "a", 8, 60)
        T.tick(pb, 60)
    raise AssertionError(f"{label}: dialog tidak tutup bersih "
                         f"id={pb.memory[0xCB52]} state={pb.memory[0xCB56]}")


def tes_shipping_satu(rom, cgb, label, harap_terkoleksi):
    """Exit kota node jam 16 -> farm jam 17 -> koleksi shipping."""
    from pyboy import PyBoy
    pb = PyBoy(str(rom), window="null", cgb=cgb)
    pb.set_emulation_speed(0)
    T.shot = lambda pb_, name, scale=4: None
    T.new_game(pb)
    T.keluar_rumah(pb)
    # Seed: jam 16.00, uang 500, akumulator shipping 123.
    pb.memory[T.JAM] = 16
    pb.memory[T.MENIT] = 0
    set_uang(pb, 500)
    pb.memory[0xB93D] = 123
    pb.memory[0xB93E] = 0
    pb.memory[0xB8FC] = 0
    pb.memory[0xB8FD] = 0
    assert T.goto(pb, y=400)
    for _ in range(40):
        T.hold(pb, ["b", "left"], 30)
        if pb.memory[0xC0A7] == 19:
            break
    T.tick(pb, 150)
    assert pb.memory[0xC0A7] == 19, f"{label}: harus kota node mode 19"
    assert pb.memory[0xCD2A] == 0, f"{label}: node awal harus Exit"
    # Seed menit tepat 0: event farm jam 17 hanya jalan bila
    # B881=0 dan B880=0 (01:7878), sama seperti tes jalur A.
    pb.memory[T.MENIT] = 0
    pb.memory[0xB880] = 0
    T.press(pb, "a", 8, 150)          # Exit kota jam 16.00
    T.tick(pb, 300)
    m = pb.memory
    print(f"{label}: sesudah Exit mode={m[0xC0A7]} jam={m[T.JAM]} "
          f"akumulator={m[0xB93D] | (m[0xB93E] << 8)} "
          f"terkoleksi={m[0xB8FC] | (m[0xB8FD] << 8)} "
          f"dialog={m[0xCB52]} uang={uang(pb)}")
    assert m[0xC0A7] == 1, f"{label}: Exit harus mendarat farm"
    assert m[T.JAM] == 17, f"{label}: jam harus maju ke 17"
    if harap_terkoleksi:
        assert (m[0xB8FC] | (m[0xB8FD] << 8)) == 123, \
            f"{label}: shipping 123 harus terkoleksi sekali"
        assert (m[0xB93D] | (m[0xB93E] << 8)) == 0
        assert m[0xCB52] == 0x1F, \
            f"{label}: dialog koleksi shipping harus tampil"
        shot(pb, f"Screenshot-HMGBC-Tahap6-Final-Shipping-"
                 f"{'CGB' if cgb else 'DMG'}.png")
        tutup_dialog_umum(pb, label)
        # Tidur membayar shipping terkoleksi: uang 500 -> 623.
        assert T.goto(pb, x=120, tol=2)
        T.hold(pb, ["b", "up"], 120)
        T.tick(pb, 30)
        assert pb.memory[0xC0A7] == 2, f"{label}: harus masuk rumah"
        T.goto(pb, y=80)
        T.goto(pb, x=56)
        T.goto(pb, y=64)
        T.hold(pb, ["left"], 8)
        T.press(pb, "a", 8, 90)
        T.press(pb, "a", 8, 120)
        T.tick(pb, 300)
        print(f"{label}: sesudah tidur uang={uang(pb)} "
              f"tanggal={pb.memory[T.TANGGAL]}")
        assert uang(pb) == 623, \
            f"{label}: shipping harus dibayar saat tidur (500+123)"
    else:
        # Pembanding ROM asli: bug lama, shipping hilang.
        assert (m[0xB8FC] | (m[0xB8FD] << 8)) == 0, \
            f"{label}: ROM asli harus menunjukkan bug lama"
        assert m[0xCB52] == 0x20, \
            f"{label}: dialog 'tidak ada shipping' di ROM asli"
    pb.stop(save=False)
    print(f"TES SHIPPING {label} LULUS")


def tes_shipping():
    tes_shipping_satu(MOD_ROM, True, "final CGB", True)
    tes_shipping_satu(MOD_ROM, False, "final DMG", True)
    tes_shipping_satu(T.ROM, True, "asli CGB pembanding", False)


def ke_pusat(pb):
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.ke_gudang_alat(pb)
    warp(pb, "up", 8, "gudang -> pusat")


def tes_plaza():
    from pyboy import PyBoy
    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.shot = lambda pb_, name, scale=4: None
    ke_pusat(pb)
    # Siang hari kerja: Sari plaza (120,120) + Tia y 152.
    C.set_waktu(pb, jam=13)
    assert T.goto(pb, y=128) and T.goto(pb, x=104)
    T.tick(pb, 90)
    assert C.sesi(pb) == (8, 0, 1, 120, 120, 0), C.sesi(pb)
    sari = C.npc_cgb(pb, 0x0B)
    tia = B.npc_kota_cgb(pb)
    hati = C.hati_cgb(pb)
    print(f"plaza siang: Sari={len(sari)} Tia={len(tia)} "
          f"hati={len(hati)} Tia x={pb.memory[0xCEFC]}")
    assert len(sari) == 6 and len(tia) == 6 and len(hati) == 1, \
        "Sari + Tia + hati harus hidup bersamaan di plaza"
    shot(pb, "Screenshot-HMGBC-Tahap6-Final-Plaza-Sari-Tia.png")
    # Dialog di zona tumpang tindih: tahap 6 menang (id 84),
    # bukan dialog Tia id 90, dan tidak tumpang tindih.
    assert C.interaksi(pb, "a", 84, "ngobrol Sari plaza siang",
                       "Screenshot-HMGBC-Tahap6-Final-Dialog-Sari-Plaza.png") == 11
    # Minggu: Raka plaza + Tia tetap berkeliaran.
    C.set_waktu(pb, jam=10, tanggal1=6)   # tanggal 7 = Minggu
    T.tick(pb, 90)
    assert C.sesi(pb)[1] == 1 and C.sesi(pb)[2] == 2, C.sesi(pb)
    raka = C.npc_cgb(pb, 0x0A)
    tia = B.npc_kota_cgb(pb)
    print(f"plaza Minggu: Raka={len(raka)} Tia={len(tia)}")
    assert len(raka) == 6 and len(tia) == 6
    shot(pb, "Screenshot-HMGBC-Tahap6-Final-Plaza-Raka-Tia.png")
    assert C.interaksi(pb, "a", 91, "ngobrol Raka plaza Minggu") == 12
    pb.stop(save=False)
    print("TES PLAZA BERTIGA LULUS")


def tes_interior_pagi():
    """Pagi: Sari hanya di kedai, interior lain bersih Sari."""
    from pyboy import PyBoy
    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.shot = lambda pb_, name, scale=4: None
    ke_pusat(pb)
    pb.memory[T.JAM] = 9
    pb.memory[T.MENIT] = 0
    for sub in (1, 2, 3):
        B.masuk_interior(pb, sub, "pagi")
        B.ke_npc_interior(pb, sub)
        T.tick(pb, 90)
        sari = C.npc_cgb(pb, 0x0B)
        penghuni = B.npc_kota_cgb(pb)
        print(f"interior pagi sub={sub}: Sari={len(sari)} "
              f"penghuni={len(penghuni)} sesi={C.sesi(pb)}")
        assert len(sari) == 0, f"Sari ikut tampil di interior {sub}"
        assert len(penghuni) == 6, f"penghuni interior {sub} hilang"
        assert C.sesi(pb)[1] == 0xFF, C.sesi(pb)
        B.keluar_interior(pb, sub, "pagi")
    # Kedai pagi: Sari ada, tidak dobel.
    B.masuk_interior(pb, 0, "pagi")
    B.ke_npc_interior(pb, 0)
    T.tick(pb, 90)
    assert len(C.npc_cgb(pb, 0x0B)) == 6
    assert len(B.npc_kota_cgb(pb)) == 0, "Sari dobel di kedai"
    shot(pb, "Screenshot-HMGBC-Tahap6-Final-Kedai-Pagi.png")
    pb.stop(save=False)
    print("TES INTERIOR PAGI LULUS")


def tes_dialog_farm():
    """Gabungan: dialog level NPC farm utuh (tidak tertimpa kota)."""
    from pyboy import PyBoy
    rom = buat_gabungan()
    pb = PyBoy(str(rom), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.shot = lambda pb_, name, scale=4: None
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.tick(pb, 90)
    assert T.goto(pb, y=336) and T.goto(pb, x=152) and T.goto(pb, y=320)
    # Ngobrol pertama: dialog jadwal pagi id 11.
    T.press(pb, "a", 8, 40)
    assert pb.memory[0xCB52] == 11, pb.memory[0xCB52]
    tutup_dialog_umum(pb, "dialog jadwal farm")
    # Ngobrol kedua hari sama: dialog level satuan 0/1.
    T.press(pb, "a", 8, 40)
    assert pb.memory[0xCB52] == 11, pb.memory[0xCB52]
    indeks = (pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)) // 86
    print(f"dialog level farm gabungan: indeks={indeks}")
    assert indeks in (0, 1), f"indeks dialog level {indeks}"
    T.tick(pb, 110)
    shot(pb, "Screenshot-HMGBC-Tahap6-Final-Dialog-Level-Farm.png")
    tutup_dialog_umum(pb, "dialog level farm")
    pb.stop(save=False)
    print("TES DIALOG FARM GABUNGAN LULUS")


def tes_video():
    """Video kota final gabungan: farm -> pusat siang -> kedai
    pagi (jam disemai) -> Raka barat. Input berskrip."""
    from pyboy import PyBoy
    rom = buat_gabungan()
    T5.VIDEO = YOUR_FILES / "Video-Tes-HMGBC-Tahap6-Final.mp4"
    pb = PyBoy(str(rom), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.shot = lambda pb_, name, scale=4: None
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
        T.ke_gudang_alat(pb)
        warp(pb, "up", 8, "video gudang -> pusat")
        rekam.segmen("Kota tahap 6 final (input berskrip)",
                     "Siang: Sari di plaza, Tia jalan di jalur selatan.")
        aktif[0] = True
        C.set_waktu(pb, jam=13)
        assert T.goto(pb, y=128) and T.goto(pb, x=104)
        T.tick(pb, 240)
        C.interaksi(pb, "a", 84, "video ngobrol Sari plaza")
        rekam.segmen("Kedai Sari pagi (jam disemai buat tes)",
                     "Ngobrol lagi buat tawaran benih wortel 200G.")
        C.set_waktu(pb, jam=9, tanggal1=0)
        B.masuk_interior(pb, 0, "video")
        B.ke_npc_interior(pb, 0)
        T.tick(pb, 120)
        # Sari sudah disapa di plaza hari ini, jadi di kedai
        # pagi langsung tawaran beli (id 92 grup B).
        set_uang(pb, 500)
        assert C.tawaran_beli(pb, False, "video beli wortel") == 7
        assert uang(pb) == 300
        B.keluar_interior(pb, 0, "video")
        rekam.segmen("Raka di district barat siang",
                     "NPC kota kedua: hati, jadwal, hadiah.")
        C.set_waktu(pb, jam=13)
        assert T.goto(pb, y=176) and T.goto(pb, x=32)
        warp(pb, "left", 11, "video pusat -> barat")
        assert T.goto(pb, x=168) and T.goto(pb, y=120)
        assert T.goto(pb, x=144)
        T.tick(pb, 180)
        C.interaksi(pb, "a", 91, "video ngobrol Raka")
        T.tick(pb, 120)
    finally:
        T.tick = tick_asli
        rekam.tutup()
        pb.stop(save=False)
    print("TES VIDEO FINAL LULUS")


def kontak():
    from PIL import Image, ImageDraw, ImageFont
    nama = [
        "Screenshot-HMGBC-Tahap6-Final-Plaza-Sari-Tia.png",
        "Screenshot-HMGBC-Tahap6-Final-Plaza-Raka-Tia.png",
        "Screenshot-HMGBC-Tahap6-Final-Kedai-Pagi.png",
        "Screenshot-HMGBC-Tahap6-Final-Dialog-Sari-Plaza.png",
        "Screenshot-HMGBC-Tahap6-Final-Dialog-Level-Farm.png",
        "Screenshot-HMGBC-Tahap6-Final-Shipping-CGB.png",
        "Screenshot-HMGBC-Tahap6-8-Dialog-Rani.png",
        "Screenshot-HMGBC-Tahap6-15-Dialog-Bimo.png",
        "Screenshot-HMGBC-Tahap6-3-Tawaran-Beli.png",
        "Screenshot-HMGBC-Tahap6-Gabungan-3-Pusat-Tia.png",
        "Screenshot-HMGBC-Tahap6-DMG-1-Sari.png",
        "Screenshot-HMGBC-Tahap6-01-Kota-Node0-Exit.png",
    ]
    gambar = [(n, Image.open(YOUR_FILES / n).convert("RGB"))
              for n in nama if (YOUR_FILES / n).exists()]
    assert len(gambar) >= 8, f"screenshot kontak kurang: {len(gambar)}"
    w, h, kolom = 320, 288, 4
    baris = (len(gambar) + kolom - 1) // kolom
    kanvas = Image.new("RGB", (kolom * w, baris * (h + 28)), (24, 24, 28))
    font = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    d = ImageDraw.Draw(kanvas)
    d.text((10, 4), "Kota tahap 6 final — tes emulator berskrip",
           font=font, fill=(255, 255, 255))
    for i, (n, g) in enumerate(gambar):
        x, y = (i % kolom) * w, (i // kolom) * (h + 28) + 28
        kanvas.paste(g.resize((w, h), 0), (x, y))
    p = YOUR_FILES / "Kontak-Tahap6-Final.png"
    kanvas.save(p)
    print(f"kontak {p.name} {len(gambar)} screenshot")


def main():
    assert MOD_ROM.exists(), "jalankan tools/build_patch_kota_uji.py dulu"
    bagian = sys.argv[1:] or ["shipping", "plaza", "interior",
                              "dialogfarm", "video", "kontak"]
    if "shipping" in bagian:
        tes_shipping()
    if "plaza" in bagian:
        tes_plaza()
    if "interior" in bagian:
        tes_interior_pagi()
    if "dialogfarm" in bagian:
        tes_dialog_farm()
    if "video" in bagian:
        tes_video()
    if "kontak" in bagian:
        kontak()
    print("SEMUA TES INTEGRATOR FINAL TAHAP 6 LULUS")


if __name__ == "__main__":
    main()
