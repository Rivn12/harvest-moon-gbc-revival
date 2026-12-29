#!/usr/bin/env python3
"""Tes emulator nikah + anak Harvest Moon GBC tahap 7 jalur B.

Rute utama gabungan 5 IPS (HUD + teks Indonesia + NPC farm +
kota tahap 6 + nikah terakhir) CGB: dialog farm, lamaran
ditolak hati kurang, lamaran dibatalkan TIDAK, lamaran
diterima + upacara, pasangan di rumah pagi/siang/malam,
ngobrol +5 dan hadiah favorit +15 sesudah nikah, tidur
bersama, hamil, anak lahir + dialog anak, anak besar,
simpan/reboot CONTINUE, kota tahap 6 tetap jalan. Lalu DMG
(lamaran + pasangan/anak tile DMG + keluar rumah bersih),
audit overlap IPS, video berskrip, kontak screenshot.

Seed memori dinyatakan di kode (simulasi hati tinggi, slot
kosong, item hadiah, jam, hitungan hari keluarga); lamaran,
dialog, warp, tidur, dan reboot lewat tombol asli.
ROM/save pengguna tidak didistribusikan.
Jalankan: .venv/bin/python tools/tes_nikah.py [bagian]
Bagian: utama dmg audit video kontak
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T
import tes_tahap5_kota as T5
from build_mod_teks import terapkan_ips, md5

YOUR_FILES = Path.home() / "workspace/your_files"
GABUNGAN_ROM = Path("/tmp/hm-gbc-nikah-gabungan.gbc")
IPS_GABUNGAN = ("Mod-HMGBC-HUDStamina.ips",
                "Mod-HMGBC-TeksIndonesia.ips",
                "Mod-HMGBC-FondasiNPCUji.ips",
                "Mod-HMGBC-KotaTahap7.ips",
                "Mod-HMGBC-Nikah.ips")
shot, warp, oam = T5.shot, T5.warp, T5.oam

HATI_POIN, HATI_LEVEL, HATI_FLAG = 0xBA60, 0xBA61, 0xBA65
KEL = 0xBA80  # status, magic, tgl/musim/tahun nikah, hari nikah,
              # hamil, hari hamil, anak, umur, cap x3, umumkan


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
    print(f"ROM gabungan nikah lokal MD5 {md5(bytes(rom))}")
    return GABUNGAN_ROM


def keluarga(pb):
    return tuple(pb.memory[KEL:KEL + 14])


def sesi(pb):
    return tuple(pb.memory[0xCFE0:0xCFE0 + 16])


def satuan_dialog(pb):
    return (pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)) // 86


def tutup_dialog(pb, label, maks=10):
    for _ in range(maks):
        if pb.memory[0xCB52] == 0xFF and pb.memory[0xCB56] == 0:
            return
        T.press(pb, "a", 8, 60)
        T.tick(pb, 60)
    raise AssertionError(f"{label}: dialog tidak tutup bersih "
                         f"id={pb.memory[0xCB52]} state={pb.memory[0xCB56]}")


def buka_dialog(pb, tombol, id_pesan, satuan, label, nama_shot=None):
    T.press(pb, tombol, 8, 40)
    assert pb.memory[0xCB52] == id_pesan, \
        (f"{label}: dialog id {id_pesan} harus aktif, "
         f"dapat {pb.memory[0xCB52]} pos={T.posisi(pb)} "
         f"mode={pb.memory[0xC0A7]} sesi={sesi(pb)}")
    assert satuan_dialog(pb) == satuan, \
        f"{label}: satuan {satuan}, dapat {satuan_dialog(pb)}"
    T.tick(pb, 110)
    if nama_shot:
        shot(pb, nama_shot)
    print(f"{label}: dialog id {id_pesan} satuan {satuan} ok")


def lamaran(pb, pilih_kanan, satuan_hasil, label, nama_shot=None):
    """B slot kosong dekat NPC farm -> pilihan YA/TIDAK -> hasil."""
    buka_dialog(pb, "b", 104, 0, f"{label} buka lamaran",
                nama_shot)
    T.press(pb, "a", 8, 40)          # halaman pilihan
    T.tick(pb, 110)
    if nama_shot:
        shot(pb, nama_shot.replace(".png", "-Pilihan.png"))
    if pilih_kanan:
        T.press(pb, "right", 8, 40)
    T.press(pb, "a", 8, 60)          # YA / TIDAK
    assert pb.memory[0xCB52] == 104, f"{label}: dialog hasil hilang"
    assert satuan_dialog(pb) == satuan_hasil, \
        f"{label}: satuan hasil {satuan_hasil}, dapat {satuan_dialog(pb)}"
    T.tick(pb, 110)
    if nama_shot:
        shot(pb, nama_shot.replace(".png", "-Hasil.png"))
    print(f"{label}: hasil satuan {satuan_hasil} keluarga={keluarga(pb)}")


def ke_npc_farm(pb):
    assert T.goto(pb, y=336) and T.goto(pb, x=152) \
        and T.goto(pb, y=320), f"ke NPC farm mentok {T.posisi(pb)}"
    T.tick(pb, 60)


def masuk_rumah(pb, label="masuk rumah"):
    for _ in range(6):               # pet pengikut bisa menghalangi
        if T.goto(pb, y=336, tol=2) and T.goto(pb, x=120, tol=2):
            break
        T.tick(pb, 120)
    assert abs(T.posisi(pb)[0] - 120) <= 2, \
        f"{label} kolom pintu {T.posisi(pb)}"
    warp(pb, "up", 2, label)
    T.tick(pb, 240)                  # refresh tile keluarga selesai


def tidur(pb, label):
    tanggal = pb.memory[0xB883]
    if not T.goto(pb, x=104, tol=2):
        T.hold(pb, ["down"], 60)
    assert T.goto(pb, y=112, tol=2), f"{label} ke kasur {T.posisi(pb)}"
    for _ in range(6):               # pet bisa menghalangi sesaat
        if T.goto(pb, x=56, tol=2):
            break
        T.tick(pb, 120)
    assert abs(T.posisi(pb)[0] - 56) <= 2, \
        f"{label} kolom kasur {T.posisi(pb)}"
    assert T.goto(pb, y=64, tol=2), f"{label} sisi kasur {T.posisi(pb)}"
    T.hold(pb, ["left"], 8)
    T.press(pb, "a", 8, 90)
    T.press(pb, "a", 8, 120)
    T.tick(pb, 300)
    assert pb.memory[0xC0A7] == 2, f"{label}: harus bangun di rumah"
    assert pb.memory[0xB883] != tanggal, f"{label}: tanggal harus maju"
    T.tick(pb, 240)
    print(f"{label}: bangun tanggal-1={pb.memory[0xB883]} "
          f"jam={pb.memory[T.JAM]} keluarga={keluarga(pb)}")


def dekat(pb, x, y, label):
    if not T.goto(pb, x=104, tol=2):
        T.hold(pb, ["down"], 60)
    assert T.goto(pb, y=y, tol=2), f"{label} y mentok {T.posisi(pb)}"
    # NPC solid: berhenti di tepi badan sudah cukup dekat dialog.
    T.goto(pb, x=x, tol=8)
    T.tick(pb, 30)


def pasangan_cgb(pb):
    return [s for s in oam(pb) if 0xD0 <= s[2] <= 0xD5 and s[3] == 0x0E]


def hati_cgb(pb):
    return [s for s in oam(pb) if s[2] == 0xD8 and s[3] == 0x0E]


def anak_cgb(pb):
    return [s for s in oam(pb) if s[2] in (0xD9, 0xDA, 0xDC, 0xDD, 0xDE, 0xDF) and s[3] & 0x0F == 0x0E]


def pemain(pb):
    return [s for s in oam(pb) if s[2] <= 5]


def tes_utama():
    from pyboy import PyBoy
    rom = buat_gabungan()
    pb = PyBoy(str(rom), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.shot = lambda pb_, name, scale=4: None
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.tick(pb, 90)
    ke_npc_farm(pb)
    # Dialog farm gabungan tetap utuh: jadwal lalu level.
    buka_dialog(pb, "a", 11, 18, "ngobrol jadwal farm")
    tutup_dialog(pb, "jadwal farm")
    assert pb.memory[HATI_POIN] == 5
    T.press(pb, "a", 8, 40)
    assert pb.memory[0xCB52] == 11 and satuan_dialog(pb) in (0, 1), \
        "dialog level farm gabungan rusak"
    tutup_dialog(pb, "level farm")
    # Slot kosong terpilih (simulasi pemain memilih slot kosong).
    pb.memory[0xB8FB] = 2
    pb.memory[0xB8FA] = 0xFF
    # Lamaran ditolak: hati 5 < 90.
    lamaran(pb, False, 2, "lamaran hati kurang",
            "Screenshot-HMGBC-Nikah-1-Lamaran-Ditolak.png")
    tutup_dialog(pb, "ditolak")
    assert keluarga(pb)[0] == 0 and pb.memory[HATI_POIN] == 5
    # Lamaran dibatalkan TIDAK walau hati cukup (seed 95).
    pb.memory[HATI_POIN] = 95
    pb.memory[HATI_LEVEL] = 4
    lamaran(pb, True, 1, "lamaran batal")
    tutup_dialog(pb, "batal")
    assert keluarga(pb)[0] == 0 and pb.memory[HATI_POIN] == 95
    # Lamaran diterima + upacara 4 halaman.
    tanggal = pb.memory[0xB883]
    lamaran(pb, False, 3, "lamaran diterima",
            "Screenshot-HMGBC-Nikah-2-Upacara.png")
    assert keluarga(pb)[0] == 1 and keluarga(pb)[2] == tanggal
    assert pb.memory[HATI_POIN] == 100
    tutup_dialog(pb, "upacara", maks=8)
    T.tick(pb, 90)
    assert pb.memory[0xCEF9] == 0, "NPC farm harus pindah sesudah nikah"
    assert len(pasangan_cgb(pb)) == 0, "NPC farm masih tampil di farm"
    shot(pb, "Screenshot-HMGBC-Nikah-3-Farm-Sesudah-Nikah.png")
    # Pasangan di rumah pagi + ngobrol +5 + hadiah favorit +15.
    pb.memory[T.JAM] = 8
    masuk_rumah(pb)
    print(f"sesi rumah pagi {sesi(pb)} pasangan={len(pasangan_cgb(pb))} "
          f"hati={len(hati_cgb(pb))} pemain={len(pemain(pb))}")
    assert sesi(pb)[2:5] == (1, 104, 88), sesi(pb)
    assert len(pasangan_cgb(pb)) == 6 and len(hati_cgb(pb)) == 1
    assert len(pemain(pb)) == 6
    shot(pb, "Screenshot-HMGBC-Nikah-4-Rumah-Pagi.png")
    pb.memory[HATI_POIN] = 90        # seed turun buat buktiin +5
    dekat(pb, 88, 88, "dekat pasangan pagi")
    buka_dialog(pb, "a", 104, 5, "ngobrol pasangan pagi",
                "Screenshot-HMGBC-Nikah-5-Dialog-Pasangan.png")
    tutup_dialog(pb, "pasangan pagi")
    assert pb.memory[HATI_POIN] == 95, pb.memory[HATI_POIN]
    pb.memory[0xB8F8] = 0x50         # seed benih wortel favorit
    pb.memory[0xB8FB] = 0
    buka_dialog(pb, "b", 105, 1, "hadiah favorit pasangan")
    tutup_dialog(pb, "hadiah favorit")
    assert pb.memory[0xB8F8] == 0xFF and pb.memory[HATI_POIN] == 100
    buka_dialog(pb, "b", 105, 3, "hadiah kedua ditolak")
    tutup_dialog(pb, "hadiah kedua")
    # Siang + malam posisi pasangan jalan kaki, dialog varian.
    T.hold(pb, ["left"], 60)
    T.hold(pb, ["down"], 150)
    print(f"minggir jalur pasangan pemain={T.posisi(pb)}")
    pb.memory[T.JAM] = 13
    for _ in range(40):
        T.tick(pb, 30)
        if sesi(pb)[2:5] == (1, 104, 128):
            break
    print(f"pasangan siang sesi={sesi(pb)} pemain={T.posisi(pb)}")
    assert sesi(pb)[2:5] == (1, 104, 128), sesi(pb)
    dekat(pb, 88, 128, "solid pasangan siang")
    shot(pb, "Screenshot-HMGBC-Nikah-6-Rumah-Siang.png")
    buka_dialog(pb, "a", 105, 0, "ngobrol pasangan siang")
    tutup_dialog(pb, "pasangan siang")
    T.hold(pb, ["up"], 90)
    T.hold(pb, ["right"], 60)
    print(f"minggir malam pemain={T.posisi(pb)}")
    pb.memory[T.JAM] = 20
    for _ in range(40):
        T.tick(pb, 30)
        if sesi(pb)[2:5] == (1, 72, 72):
            break
    assert sesi(pb)[2:5] == (1, 72, 72), sesi(pb)
    shot(pb, "Screenshot-HMGBC-Nikah-7-Rumah-Malam.png")
    # Tidur bersama aman: bangun hari berikut, status utuh.
    tidur(pb, "tidur bersama")
    assert keluarga(pb)[0] == 1 and keluarga(pb)[5] == 1, keluarga(pb)
    for _ in range(40):
        T.tick(pb, 30)
        if sesi(pb)[2:5] == (1, 104, 88):
            break
    assert sesi(pb)[2:5] == (1, 104, 88), sesi(pb)
    shot(pb, "Screenshot-HMGBC-Nikah-8-Pagi-Hari2.png")
    # Hari nikah ke-2: hamil + pengumuman saat ngobrol.
    tidur(pb, "tidur hari nikah 2")
    assert keluarga(pb)[6] == 1 and keluarga(pb)[13] & 1, keluarga(pb)
    dekat(pb, 88, 88, "dekat pasangan hamil")
    buka_dialog(pb, "a", 105, 4, "umumkan hamil",
                "Screenshot-HMGBC-Nikah-9-Hamil.png")
    tutup_dialog(pb, "hamil")
    # Hamil hari ke-3 (seed hitungan) -> anak lahir.
    pb.memory[KEL + 7] = 2
    tidur(pb, "tidur kelahiran")
    assert keluarga(pb)[8] == 1 and keluarga(pb)[13] & 2, keluarga(pb)
    dekat(pb, 88, 88, "dekat pasangan lahir")
    buka_dialog(pb, "a", 105, 5, "umumkan lahir",
                "Screenshot-HMGBC-Nikah-10-Lahir.png")
    tutup_dialog(pb, "lahir")
    assert sesi(pb)[5:8] == (1, 104, 112), sesi(pb)
    assert len(anak_cgb(pb)) == 4, anak_cgb(pb)
    shot(pb, "Screenshot-HMGBC-Nikah-11-Anak-Bayi.png")
    dekat(pb, 88, 112, "dekat anak bayi")
    buka_dialog(pb, "a", 105, 6, "ngobrol anak bayi")
    tutup_dialog(pb, "anak bayi")
    # Anak besar umur 7 (seed umur 6 lalu tidur asli).
    pb.memory[KEL + 9] = 6
    tidur(pb, "tidur anak besar")
    assert keluarga(pb)[8] == 2, keluarga(pb)
    pb.memory[T.JAM] = 13
    T.tick(pb, 300)
    assert sesi(pb)[5] == 1, sesi(pb)
    shot(pb, "Screenshot-HMGBC-Nikah-12-Anak-Besar.png")
    # SELECT status di rumah bersih, keluarga tetap tampil.
    T.press(pb, "select", 8, 120)
    T.tick(pb, 120)
    shot(pb, "Screenshot-HMGBC-Nikah-12b-Select-Rumah.png")
    T.press(pb, "select", 8, 120)
    T.tick(pb, 240)
    print(f"select rumah pasangan={pasangan_cgb(pb)} anak={anak_cgb(pb)} sesi={sesi(pb)}")
    assert len(pasangan_cgb(pb)) == 6 and len(anak_cgb(pb)) >= 4
    assert len(pemain(pb)) == 6
    # Simpan + reboot CONTINUE: keluarga utuh persis.
    sebelum = keluarga(pb)
    poin = pb.memory[HATI_POIN]
    pb.stop(save=True)
    pb = PyBoy(str(rom), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.tick(pb, 1800)
    T.press(pb, "start", 8, 120)
    T.tick(pb, 240)
    print(f"reboot CONTINUE mode={pb.memory[0xC0A7]} "
          f"keluarga={keluarga(pb)} sesi={sesi(pb)}")
    assert pb.memory[0xC0A7] == 2
    assert keluarga(pb) == sebelum, (keluarga(pb), sebelum)
    assert pb.memory[HATI_POIN] == poin
    assert sesi(pb)[2] == 1 and sesi(pb)[5] == 1, sesi(pb)
    shot(pb, "Screenshot-HMGBC-Nikah-13-Reboot.png")
    # Kota tetap jalan sesudah nikah: pusat siang Sari.
    T.hold(pb, ["left"], 60)
    T.hold(pb, ["down"], 90)
    T.goto(pb, x=88, tol=2)
    T.hold(pb, ["down"], 240)
    print(f"keluar rumah mode={pb.memory[0xC0A7]} pos={T.posisi(pb)} sesi={sesi(pb)}")
    assert pb.memory[0xC0A7] == 1, "keluar rumah sesudah reboot"
    T.tick(pb, 90)
    T.ke_gudang_alat(pb)
    warp(pb, "up", 8, "gudang -> pusat sesudah nikah")
    pb.memory[T.JAM] = 13
    assert T.goto(pb, y=128) and T.goto(pb, x=104)
    T.tick(pb, 90)
    sari = [s for s in oam(pb) if 0xA0 <= s[2] <= 0xCF and s[3] & 8]
    print(f"pusat sesudah nikah: NPC kota={len(sari)} pemain={len(pemain(pb))}")
    assert len(sari) >= 6 and len(pemain(pb)) == 6
    shot(pb, "Screenshot-HMGBC-Nikah-14-Kota-Sesudah-Nikah.png")
    # Dialog Sari diuji lengkap di tes_tahap7_kota; di sini cukup
    # buktikan kota + NPC jalan tetap hidup sesudah nikah/reboot.
    pb.stop(save=False)
    print("TES UTAMA NIKAH LULUS")


def tes_dmg():
    from pyboy import PyBoy
    rom = buat_gabungan()
    pb = PyBoy(str(rom), window="null", cgb=False)
    pb.set_emulation_speed(0)
    T.shot = lambda pb_, name, scale=4: None
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.tick(pb, 90)
    ke_npc_farm(pb)
    pb.memory[HATI_POIN] = 95        # seed hati cukup
    pb.memory[HATI_LEVEL] = 4
    pb.memory[0xB8FB] = 2
    pb.memory[0xB8FA] = 0xFF
    lamaran(pb, False, 3, "lamaran DMG",
            "Screenshot-HMGBC-Nikah-DMG-1-Upacara.png")
    tutup_dialog(pb, "upacara DMG", maks=8)
    masuk_rumah(pb, "masuk rumah DMG")
    pb.memory[T.JAM] = 8
    T.tick(pb, 90)
    pasangan = [s for s in oam(pb) if 0x80 <= s[2] <= 0x85]
    hati = [s for s in oam(pb) if s[2] == 0x88]
    print(f"DMG rumah: pasangan={len(pasangan)} hati={len(hati)} "
          f"pemain={len(pemain(pb))} sesi={sesi(pb)}")
    assert len(pasangan) == 6 and len(hati) == 1 and len(pemain(pb)) == 6
    shot(pb, "Screenshot-HMGBC-Nikah-DMG-2-Rumah.png")
    dekat(pb, 88, 88, "dekat pasangan DMG")
    buka_dialog(pb, "a", 104, 5, "ngobrol pasangan DMG",
                "Screenshot-HMGBC-Nikah-DMG-3-Dialog.png")
    tutup_dialog(pb, "pasangan DMG")
    # Anak DMG (seed status anak lahir) + dialog anak.
    pb.memory[KEL + 8] = 1
    T.tick(pb, 240)
    anak = [s for s in oam(pb) if 0x89 <= s[2] <= 0x8E]
    assert len(anak) == 4, anak
    shot(pb, "Screenshot-HMGBC-Nikah-DMG-4-Anak.png")
    dekat(pb, 88, 112, "dekat anak DMG")
    buka_dialog(pb, "a", 105, 6, "ngobrol anak DMG")
    tutup_dialog(pb, "anak DMG")
    # Keluar rumah: farm DMG bersih, tile keluarga tidak merusak.
    assert T.goto(pb, x=88, tol=2)
    T.hold(pb, ["down"], 240)
    assert pb.memory[0xC0A7] == 1, "keluar rumah DMG"
    T.tick(pb, 120)
    shot(pb, "Screenshot-HMGBC-Nikah-DMG-5-Farm.png")
    assert len(pemain(pb)) == 6
    pb.stop(save=False)
    print("TES DMG NIKAH LULUS")


def rentang_ips(data):
    hasil, i = [], 5
    while i < len(data) - 3:
        awal = int.from_bytes(data[i:i + 3], "big")
        ukuran = int.from_bytes(data[i + 3:i + 5], "big")
        i += 5
        if ukuran == 0:
            ukuran = int.from_bytes(data[i:i + 2], "big")
            i += 3
        else:
            i += ukuran
        hasil.append((awal, awal + ukuran))
    return hasil


def tes_audit():
    """Overlap IPS nikah vs mod lain hanya wilayah superset
    yang memang diganti dispatcher v4 bersama (identik semua IPS)."""
    nikah = rentang_ips((YOUR_FILES / "Mod-HMGBC-Nikah.ips").read_bytes())
    izin = [(0x00E4, 0x00F6), (0x0529, 0x052C), (0x04F6, 0x04F9),
            (0x3FE6, 0x3FF3), (9 * 0x4000 + 0x3EBB, 10 * 0x4000),
            (0x014E, 0x0150)]
    for nama in IPS_GABUNGAN[:-1]:
        lain = rentang_ips((YOUR_FILES / nama).read_bytes())
        tumpang = [(a, b) for a in nikah for b in lain
                   if a[0] < b[1] and b[0] < a[1]]
        luar = [(a, b) for a, b in tumpang
                if not any(a[0] >= x and a[1] <= y or
                           max(a[0], b[0]) >= x and min(a[1], b[1]) <= y
                           for x, y in izin)]
        print(f"overlap nikah vs {nama}: {len(tumpang)} record, "
              f"di luar izin {len(luar)}")
        assert not luar, (nama, luar)
    print("TES AUDIT OVERLAP NIKAH LULUS")


def tes_video():
    from pyboy import PyBoy
    rom = buat_gabungan()
    T5.VIDEO = YOUR_FILES / "Video-Tes-HMGBC-Nikah.mp4"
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
        ke_npc_farm(pb)
        pb.memory[HATI_POIN] = 95    # seed hati cukup buat video
        pb.memory[HATI_LEVEL] = 4
        pb.memory[0xB8FB] = 2
        pb.memory[0xB8FA] = 0xFF
        rekam.segmen("Nikah + anak (input berskrip)",
                     "Lamaran: slot kosong, tombol B, pilih YA.")
        aktif[0] = True
        lamaran(pb, False, 3, "video lamaran")
        tutup_dialog(pb, "video upacara", maks=8)
        rekam.segmen("Pasangan tinggal di rumah",
                     "Pagi dekat perapian, ngobrol + hadiah.")
        aktif[0] = False             # perjalanan tidak direkam
        masuk_rumah(pb, "video masuk rumah")
        pb.memory[T.JAM] = 8
        T.tick(pb, 90)
        dekat(pb, 88, 88, "video dekat pasangan")
        aktif[0] = True
        buka_dialog(pb, "a", 104, 5, "video ngobrol pasangan")
        tutup_dialog(pb, "video pasangan")
        rekam.segmen("Anak di rumah",
                     "Status anak disemai buat video singkat.")
        pb.memory[KEL + 8] = 1
        T.tick(pb, 240)
        aktif[0] = False
        dekat(pb, 88, 112, "video dekat anak")
        aktif[0] = True
        buka_dialog(pb, "a", 105, 6, "video ngobrol anak")
        tutup_dialog(pb, "video anak")
        T.tick(pb, 120)
    finally:
        T.tick = tick_asli
        rekam.tutup()
        pb.stop(save=False)
    print("TES VIDEO NIKAH LULUS")


def kontak():
    from PIL import Image, ImageDraw, ImageFont
    nama = [
        "Screenshot-HMGBC-Nikah-1-Lamaran-Ditolak-Pilihan.png",
        "Screenshot-HMGBC-Nikah-1-Lamaran-Ditolak-Hasil.png",
        "Screenshot-HMGBC-Nikah-2-Upacara-Hasil.png",
        "Screenshot-HMGBC-Nikah-4-Rumah-Pagi.png",
        "Screenshot-HMGBC-Nikah-5-Dialog-Pasangan.png",
        "Screenshot-HMGBC-Nikah-6-Rumah-Siang.png",
        "Screenshot-HMGBC-Nikah-7-Rumah-Malam.png",
        "Screenshot-HMGBC-Nikah-9-Hamil.png",
        "Screenshot-HMGBC-Nikah-11-Anak-Bayi.png",
        "Screenshot-HMGBC-Nikah-12-Anak-Besar.png",
        "Screenshot-HMGBC-Nikah-13-Reboot.png",
        "Screenshot-HMGBC-Nikah-14-Kota-Sesudah-Nikah.png",
        "Screenshot-HMGBC-Nikah-DMG-2-Rumah.png",
        "Screenshot-HMGBC-Nikah-DMG-4-Anak.png",
    ]
    gambar = [(n, Image.open(YOUR_FILES / n).convert("RGB"))
              for n in nama if (YOUR_FILES / n).exists()]
    assert len(gambar) >= 10, f"screenshot kontak kurang: {len(gambar)}"
    w, h, kolom = 320, 288, 4
    baris = (len(gambar) + kolom - 1) // kolom
    kanvas = Image.new("RGB", (kolom * w, baris * (h + 28)), (24, 24, 28))
    font = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    d = ImageDraw.Draw(kanvas)
    d.text((10, 4), "Nikah + anak — tes emulator berskrip",
           font=font, fill=(255, 255, 255))
    for i, (n, g) in enumerate(gambar):
        x, y = (i % kolom) * w, (i // kolom) * (h + 28) + 28
        kanvas.paste(g.resize((w, h), 0), (x, y))
    p = YOUR_FILES / "Kontak-Nikah.png"
    kanvas.save(p)
    print(f"kontak {p.name} {len(gambar)} screenshot")


def main():
    bagian = sys.argv[1:] or ["utama", "dmg", "audit", "video", "kontak"]
    if "utama" in bagian:
        tes_utama()
    if "dmg" in bagian:
        tes_dmg()
    if "audit" in bagian:
        tes_audit()
    if "video" in bagian:
        tes_video()
    if "kontak" in bagian:
        kontak()
    print("SEMUA TES NIKAH LULUS")


if __name__ == "__main__":
    main()
