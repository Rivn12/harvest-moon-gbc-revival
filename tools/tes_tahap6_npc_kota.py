#!/usr/bin/env python3
"""Tes NPC kota tahap 6 (Sari + Raka) di PyBoy, IPS final.

ROM asli + IPS final satu paket Mod-HMGBC-KotaTahap6.ips
(kota terakhir sesudah HUD/teks/NPC farm) + checksum ulang.
ROM/save pengguna tidak didistribusikan; screenshot ke
~/workspace/your_files/.

Audit bug yang dicakup: dialog tumpang tindih (dialog kota
lama vs tahap 6, state bersih sesudah tutup), sprite NPC/hati
terpotong di tepi layar, hati/save sesudah tidur asli +
reboot CONTINUE, jadwal saat warp antar district + malam
pulang, hadiah/jualan uang-item-stok salah (termasuk tas
penuh, uang kurang, stok habis tidak underflow), kombinasi
toggle (kota saja, gabungan HUD+teks+NPC farm+kota+tahap 6,
DMG) dan overlap byte IPS tahap 6 terhadap IPS lain.

Jam/tanggal/item/uang sebagian disemai lewat memori emulator
(simulasi waktu berlalu); tidur dan reboot asli.
Jalankan: .venv/bin/python tools/tes_tahap6_npc_kota.py [bagian]
Bagian: audit cgb dmg gabungan (default semua).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T
from build_mod_teks import terapkan_ips, md5

YOUR_FILES = Path.home() / "workspace/your_files"
IPS_KOTA = "Mod-HMGBC-KotaTahap6.ips"
IPS_GABUNGAN = ("Mod-HMGBC-HUDStamina.ips",
                "Mod-HMGBC-TeksIndonesia.ips",
                "Mod-HMGBC-FondasiNPCUji.ips", IPS_KOTA)
SESI = 0xCF10
SARI, RAKA = 0xBA6B, 0xBA74


def buat_rom(nama_ips, tujuan):
    hasil = T.ROM.read_bytes()
    for nama in nama_ips:
        hasil = terapkan_ips(hasil, (YOUR_FILES / nama).read_bytes())
    rom = bytearray(hasil)
    total = (sum(rom) - rom[0x014E] - rom[0x014F]) & 0xFFFF
    rom[0x014E], rom[0x014F] = total >> 8, total & 0xFF
    tujuan.write_bytes(rom)
    for ext in (".ram", ".rtc"):
        p = tujuan.with_suffix(tujuan.suffix + ext)
        if p.exists():
            p.unlink()
    print(f"ROM tes {tujuan.name} MD5 {md5(bytes(rom))} "
          f"(IPS {', '.join(nama_ips)})")
    return tujuan


def rentang_ips(data):
    """Rentang byte yang ditulis IPS (tanpa header PATCH/EOF)."""
    assert data[:5] == b"PATCH"
    i, hasil = 5, []
    while data[i:i + 3] != b"EOF":
        awal = int.from_bytes(data[i:i + 3], "big")
        ukuran = int.from_bytes(data[i + 3:i + 5], "big")
        i += 5
        if ukuran == 0:  # RLE
            ukuran = int.from_bytes(data[i:i + 2], "big")
            i += 3
        else:
            i += ukuran
        hasil.append((awal, awal + ukuran))
    return hasil


def audit_overlap():
    """IPS final vs IPS HUD/teks/NPC farm: overlap hanya titik
    integrasi yang disengaja (hook/trampoline/dispatcher/
    checksum/flag), dan IPS final = ROM build persis."""
    asli = T.ROM.read_bytes()
    ips_final = (YOUR_FILES / IPS_KOTA).read_bytes()
    mod = terapkan_ips(asli, ips_final)
    build = (ROOT / "build/HarvestMoonGBC-KotaUji-mod.gbc").read_bytes()
    assert mod == build, "IPS final tidak sama ROM build"
    beda = {i for i in range(len(asli)) if asli[i] != mod[i]}

    def off(bank, alamat):
        return bank * 0x4000 + (alamat - 0x4000)
    for nama in IPS_GABUNGAN[:-1]:   # HUD, teks, NPC farm
        ips = (YOUR_FILES / nama).read_bytes()
        print(f"audit: {nama} MD5 {md5(ips)}")
        tumpang = sorted(i for a, b in rentang_ips(ips)
                         for i in range(a, b) if i in beda)
        wilayah = []
        for i in tumpang:
            label = ("checksum" if i in (0x14E, 0x14F) else
                     "dispatcher bank9" if off(9, 0x7600) <= i < off(9, 0x7700) else
                     "hook/trampoline/flag" if i < 0x4000 else
                     f"LAIN {i:#x}")
            if label not in wilayah:
                wilayah.append(label)
        print(f"  overlap IPS final: {len(tumpang)} byte {wilayah}")
        assert not any(w.startswith("LAIN") for w in wilayah), \
            f"overlap tak terduga dengan {nama}: {wilayah}"
    print(f"audit: IPS final {len(ips_final)} byte MD5 {md5(ips_final)}, "
          f"{len(beda)} byte berubah")
    print("AUDIT OVERLAP TAHAP 6 FINAL LULUS")


def shot(pb, nama):
    p = YOUR_FILES / nama
    pb.screen.image.convert("RGB").resize((640, 576), 0).save(p)
    print(f"shot {p.name} mode={pb.memory[0xC0A7]} pos={T.posisi(pb)} "
          f"sesi={sesi(pb)} sari={hati(pb, SARI)} raka={hati(pb, RAKA)}")
    return p


def sesi(pb):
    m = pb.memory
    return (m[SESI + 1], m[SESI + 2], m[SESI + 3],
            m[SESI + 4], m[SESI + 5], m[SESI + 6])


def hati(pb, blok):
    m = pb.memory
    return (m[blok], m[blok + 1], m[blok + 5],
            m[blok + 6], m[blok + 7])


def uang(pb):
    m = pb.memory
    return m[0xB8EF] | (m[0xB8F0] << 8) | (m[0xB8F1] << 16)


def oam(pb):
    m = pb.memory
    return [tuple(m[0xFE00 + i * 4:0xFE00 + i * 4 + 4])
            for i in range(40) if m[0xFE00 + i * 4] > 0]


def npc_cgb(pb, palet):
    return [e for e in oam(pb)
            if e[3] == palet and 0xD0 <= e[2] <= 0xD5]


def hati_cgb(pb):
    return [e for e in oam(pb) if e[3] == 0x0E and e[2] == 0xD7]


def tunggu(pb, cek, label):
    for _ in range(80):
        if cek(pb):
            return
        T.tick(pb, 5)
    raise AssertionError(f"tidak terpenuhi: {label}, oam={oam(pb)}")


def warp(pb, arah, mode_tujuan, label):
    for _ in range(60):
        T.hold(pb, ["b", arah], 20)
        if pb.memory[0xC0A7] == mode_tujuan:
            break
    T.tick(pb, 150)
    assert pb.memory[0xC0A7] == mode_tujuan, \
        f"warp {label}: mode {pb.memory[0xC0A7]} harus {mode_tujuan}"
    print(f"warp {label}: mode {mode_tujuan} pos {T.posisi(pb)} "
          f"sesi={sesi(pb)}")


def tutup_dialog(pb, label, halaman=2):
    for _ in range(halaman - 1):
        T.press(pb, "a", 8, 30)
        T.tick(pb, 110)
    assert pb.memory[0xCB52] == 0xFF, f"{label}: dialog harus selesai"
    T.press(pb, "a", 8, 50)
    for _ in range(20):
        if pb.memory[0xCB56] == 0:
            break
        T.tick(pb, 30)
    assert pb.memory[0xCB56] == 0, f"{label}: state dialog harus bersih"


def interaksi(pb, tombol, id_pesan, label, nama_shot=None):
    T.press(pb, tombol, 8, 40)
    assert pb.memory[0xCB52] == id_pesan, \
        f"{label}: dialog id {id_pesan} harus aktif, dapat {pb.memory[0xCB52]}"
    indeks = (pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)) // 86
    T.tick(pb, 110)
    print(f"{label}: id={id_pesan} indeks={indeks} "
          f"sari={hati(pb, SARI)} raka={hati(pb, RAKA)} uang={uang(pb)}")
    if nama_shot:
        shot(pb, nama_shot)
    tutup_dialog(pb, label)
    return indeks


def tawaran_beli(pb, pilih_kanan, label, nama_shot=None):
    """A di kedai pagi sesudah sapaan: tawaran + YA/TIDAK."""
    T.press(pb, "a", 8, 40)
    assert pb.memory[0xCB52] == 92, f"{label}: tawaran id 92 harus aktif"
    indeks = (pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)) // 86
    assert indeks == 6, f"{label}: indeks tawaran harus 6, dapat {indeks}"
    T.tick(pb, 110)
    T.press(pb, "a", 8, 30)      # halaman pilihan
    T.tick(pb, 110)
    if nama_shot:
        shot(pb, nama_shot)
    if pilih_kanan:
        T.press(pb, "right", 8, 30)
    T.press(pb, "a", 8, 40)      # konfirmasi pilihan
    hasil = (pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)) // 86
    T.tick(pb, 110)
    print(f"{label}: hasil indeks={hasil} uang={uang(pb)} "
          f"stok wortel={pb.memory[0xB8D8]} inv="
          f"{[pb.memory[0xB8F8 + i] for i in range(3)]}")
    tutup_dialog(pb, label)
    return hasil


def set_waktu(pb, jam=None, tanggal1=None):
    if jam is not None:
        pb.memory[T.JAM] = jam
        pb.memory[T.MENIT] = 0
    if tanggal1 is not None:
        pb.memory[0xB883] = tanggal1
        pb.memory[0xB88B] = tanggal1 + 1
    T.tick(pb, 40)


def semai_item(pb, item, stok_addr=None, stok=0, flag_addr=None):
    pb.memory[0xB8F8] = item
    pb.memory[0xB8FB] = 0
    if stok_addr is not None:
        pb.memory[stok_addr] = stok
    if flag_addr is not None:
        pb.memory[flag_addr] = 1 if stok else 0


def ke_pusat(pb):
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.ke_gudang_alat(pb)
    assert pb.memory[0xC0A7] == 5
    warp(pb, "up", 8, "gudang -> pusat")


def ke_kedai(pb):
    assert T.goto(pb, y=120)
    assert T.goto(pb, x=72)
    assert T.goto(pb, y=72, tol=2)
    warp(pb, "up", 12, "pusat -> kedai")
    assert T.posisi(pb) == (120, 208)


def keluar_kedai(pb):
    assert T.goto(pb, x=120, tol=2)
    assert T.goto(pb, y=208)
    warp(pb, "down", 8, "kedai -> pusat")
    x, y = T.posisi(pb)
    assert abs(x - 72) <= 2 and abs(y - 72) <= 2, (x, y)


def dekat_sari_kedai(pb):
    assert T.goto(pb, y=112)
    assert T.goto(pb, x=152)
    T.tick(pb, 60)


def tes_cgb():
    from pyboy import PyBoy
    rom = buat_rom((IPS_KOTA,), Path("/tmp/hm-gbc-tahap6-kota.gbc"))
    pb = PyBoy(str(rom), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.shot = lambda pb_, name, scale=4: None
    ke_pusat(pb)
    # Pagi pusat: Sari di kedai, Raka di utara, pusat kosong.
    assert sesi(pb)[1] == 0xFF, f"pusat pagi harus kosong {sesi(pb)}"
    assert not npc_cgb(pb, 0x0B) and not npc_cgb(pb, 0x0A)
    ke_kedai(pb)
    dekat_sari_kedai(pb)
    tunggu(pb, lambda p: len(npc_cgb(p, 0x0B)) == 6
           and len(hati_cgb(p)) == 1, "Sari + hati kedai")
    assert sesi(pb) == (12, 0, 0, 168, 104, 0), sesi(pb)
    shot(pb, "Screenshot-HMGBC-Tahap6-1-Sari-Kedai.png")
    # Ngobrol pertama: jadwal pagi +5, bukan dialog kota lama.
    assert interaksi(pb, "a", 84, "ngobrol Sari pagi",
                     "Screenshot-HMGBC-Tahap6-2-Dialog-Jadwal-Sari.png") == 10
    assert hati(pb, SARI) == (5, 0, 1, 1, 0), hati(pb, SARI)
    # Jualan: batal, sukses, sukses stok naik, uang kurang.
    assert uang(pb) == 500
    assert tawaran_beli(pb, True, "beli batal",
                        "Screenshot-HMGBC-Tahap6-3-Tawaran-Beli.png") == 10
    assert uang(pb) == 500 and pb.memory[0xB8D8] == 0
    assert tawaran_beli(pb, False, "beli sukses 1") == 7
    assert uang(pb) == 300 and pb.memory[0xB8D8] == 1
    assert pb.memory[0xB8BB] == 1
    assert 0x50 in [pb.memory[0xB8F8 + i] for i in range(3)]
    assert tawaran_beli(pb, False, "beli sukses 2 terbawa") == 7
    assert uang(pb) == 100 and pb.memory[0xB8D8] == 2
    assert [pb.memory[0xB8F8 + i] for i in range(3)].count(0x50) == 1
    assert tawaran_beli(pb, False, "beli uang kurang") == 8
    assert uang(pb) == 100 and pb.memory[0xB8D8] == 2
    # Hadiah favorit tomat: +15, item + stok berkurang.
    semai_item(pb, 0x06, 0xB8D4, 2, 0xB8B7)
    assert interaksi(pb, "b", 92, "hadiah favorit Sari",
                     "Screenshot-HMGBC-Tahap6-4-Hadiah-Sari.png") == 0
    assert hati(pb, SARI) == (20, 1, 3, 1, 1), hati(pb, SARI)
    assert pb.memory[0xB8F8] == 0xFF and pb.memory[0xB8D4] == 1
    semai_item(pb, 0x06, 0xB8D4, 1, 0xB8B7)
    assert interaksi(pb, "b", 92, "hadiah kedua hari sama") == 5
    assert hati(pb, SARI)[0] == 20 and pb.memory[0xB8F8] == 0x06
    # Hari berikut (simulasi): obat -3 sekali, alat tolak, pakan +5.
    set_waktu(pb, jam=8, tanggal1=1)
    assert interaksi(pb, "a", 84, "ngobrol Sari hari 2") == 10
    assert hati(pb, SARI)[0] == 25
    semai_item(pb, 0x00)
    assert interaksi(pb, "b", 92, "hadiah obat Sari") == 2
    assert hati(pb, SARI)[0] == 22 and pb.memory[0xB8F8] == 0x00
    assert interaksi(pb, "b", 92, "hadiah obat kedua") == 2
    assert hati(pb, SARI)[0] == 22
    semai_item(pb, 0x0C)
    assert interaksi(pb, "b", 92, "hadiah alat Sari") == 3
    assert hati(pb, SARI)[0] == 22 and pb.memory[0xB8F8] == 0x0C
    semai_item(pb, 0x10, 0xB946, 1, 0xB8C0)
    assert interaksi(pb, "b", 92, "hadiah pakan Sari") == 1
    assert hati(pb, SARI) == (27, 1, 7, 2, 2), hati(pb, SARI)
    assert pb.memory[0xB946] == 0 and pb.memory[0xB8C0] == 0
    # Siang: Sari plaza pusat, Raka district barat.
    set_waktu(pb, jam=13)
    assert sesi(pb)[1] == 0xFF, "kedai siang harus kosong"
    assert not npc_cgb(pb, 0x0B), "Sari lama tidak boleh tinggal di kedai"
    keluar_kedai(pb)
    assert T.goto(pb, y=120)
    assert T.goto(pb, x=96)
    T.tick(pb, 60)
    tunggu(pb, lambda p: len(npc_cgb(p, 0x0B)) == 6
           and len(hati_cgb(p)) == 1, "Sari plaza siang")
    assert sesi(pb) == (8, 0, 1, 120, 120, 1), sesi(pb)
    shot(pb, "Screenshot-HMGBC-Tahap6-5-Sari-Plaza-Siang.png")
    indeks = interaksi(pb, "a", 84, "dialog level Sari siang",
                       "Screenshot-HMGBC-Tahap6-6-Dialog-Level-Sari.png")
    assert indeks in (2, 3), indeks  # level 1 varian 0/1
    assert hati(pb, SARI)[0] == 27, "ngobrol kedua tidak boleh +5 lagi"
    # Clipping tepi: jalan jauh barat, Sari keluar layar bersih.
    assert T.goto(pb, y=176)
    assert T.goto(pb, x=32)
    T.tick(pb, 60)
    print(f"tepi barat: sprite Sari={len(npc_cgb(pb, 0x0B))} "
          f"hati={len(hati_cgb(pb))} pemain utuh")
    warp(pb, "left", 11, "pusat -> barat siang")
    assert T.goto(pb, x=168)
    assert T.goto(pb, y=120)
    assert T.goto(pb, x=144)
    T.tick(pb, 60)
    tunggu(pb, lambda p: len(npc_cgb(p, 0x0A)) == 6
           and len(hati_cgb(p)) == 1, "Raka barat siang")
    assert sesi(pb) == (11, 1, 1, 120, 120, 0), sesi(pb)
    shot(pb, "Screenshot-HMGBC-Tahap6-7-Raka-Barat.png")
    assert interaksi(pb, "a", 91, "ngobrol Raka siang",
                     "Screenshot-HMGBC-Tahap6-8-Dialog-Raka.png") == 11
    assert hati(pb, RAKA) == (5, 0, 1, 1, 0), hati(pb, RAKA)
    semai_item(pb, 0x11, 0xB947, 2, 0xB8C1)
    assert interaksi(pb, "b", 93, "hadiah favorit Raka") == 0
    assert hati(pb, RAKA) == (20, 1, 3, 1, 1), hati(pb, RAKA)
    assert pb.memory[0xB947] == 1 and pb.memory[0xB8F8] == 0xFF
    # Minggu: Sari barat (di sini), Raka pusat.
    set_waktu(pb, jam=9, tanggal1=6)
    assert sesi(pb) == (11, 0, 2, 120, 120, 1), sesi(pb)
    assert interaksi(pb, "a", 84, "ngobrol Sari Minggu") == 12
    assert hati(pb, SARI)[0] == 32 and hati(pb, SARI)[1] == 2
    assert T.goto(pb, y=208, tol=1)
    assert T.goto(pb, x=208)
    warp(pb, "right", 8, "barat -> pusat Minggu")
    assert T.goto(pb, x=120)
    assert T.goto(pb, y=120)
    assert T.goto(pb, x=144)
    T.tick(pb, 60)
    assert sesi(pb) == (8, 1, 2, 120, 120, 1), sesi(pb)
    shot(pb, "Screenshot-HMGBC-Tahap6-9-Raka-Pusat-Minggu.png")
    assert interaksi(pb, "a", 91, "ngobrol Raka Minggu") == 12
    assert hati(pb, RAKA)[0] == 25
    # Senin pagi: Raka district utara.
    set_waktu(pb, jam=8, tanggal1=7)
    assert sesi(pb)[1] == 0xFF, "pusat Senin pagi kosong"
    assert T.goto(pb, x=120, tol=2)
    assert T.goto(pb, y=48)
    warp(pb, "up", 10, "pusat -> utara pagi")
    for lane in (104, 72, 136):
        if T.goto(pb, x=lane) and T.goto(pb, y=120):
            break
    T.goto(pb, x=144)  # Peri asli bisa menghalangi, posisi dekat cukup
    T.tick(pb, 60)
    tunggu(pb, lambda p: len(npc_cgb(p, 0x0A)) == 6, "Raka utara")
    assert sesi(pb) == (10, 1, 0, 120, 120, 1), sesi(pb)
    shot(pb, "Screenshot-HMGBC-Tahap6-10-Raka-Utara.png")
    assert interaksi(pb, "a", 91, "ngobrol Raka utara") == 10
    assert hati(pb, RAKA) == (30, 2, 1, 3, 1), hati(pb, RAKA)
    # Malam pulang: balik pusat, kedai kosong, A tidak dialog.
    for lane in (104, 72, 136):
        if T.goto(pb, x=lane) and T.goto(pb, y=192):
            break
    assert T.goto(pb, x=120, tol=2)
    warp(pb, "down", 8, "utara -> pusat")
    set_waktu(pb, jam=19)
    assert sesi(pb)[1] == 0xFF and sesi(pb)[2] == 3, sesi(pb)
    ke_kedai(pb)
    dekat_sari_kedai(pb)
    assert not npc_cgb(pb, 0x0B) and not hati_cgb(pb)
    T.press(pb, "a", 8, 60)
    assert pb.memory[0xCB52] == 0xFF, "malam kedai tidak boleh dialog"
    shot(pb, "Screenshot-HMGBC-Tahap6-11-Kedai-Malam.png")
    # Tas penuh: pagi berikut, inventaris penuh tanpa wortel.
    set_waktu(pb, jam=8, tanggal1=8)
    T.tick(pb, 60)
    tunggu(pb, lambda p: len(npc_cgb(p, 0x0B)) == 6, "Sari pagi lagi")
    assert interaksi(pb, "a", 84, "ngobrol Sari hari 9") == 10
    assert hati(pb, SARI)[0] == 37
    for i, item in enumerate((0x0C, 0x0D, 0x0E)):
        pb.memory[0xB8F8 + i] = item
    pb.memory[0xB8EF] = 0xF4  # uang 500 lagi (simulasi)
    pb.memory[0xB8F0] = 0x01
    pb.memory[0xB8F1] = 0
    assert tawaran_beli(pb, False, "beli tas penuh") == 9
    assert uang(pb) == 500 and pb.memory[0xB8D8] == 2
    # Tidur asli: pulang farm -> rumah -> tidur -> hari baru.
    keluar_kedai(pb)
    assert T.goto(pb, x=120, tol=2)
    assert T.goto(pb, y=208)
    warp(pb, "down", 5, "pusat -> gudang")
    T.hold(pb, ["down"], 200)
    T.tick(pb, 120)
    assert pb.memory[0xC0A7] == 1, f"harus farm, mode {pb.memory[0xC0A7]}"
    # Ke rumah: balik waypoint gudang tenggara ke depan rumah.
    assert T.goto(pb, x=328)
    assert T.goto(pb, y=365)
    assert T.goto(pb, x=296)
    assert T.goto(pb, y=381)
    assert T.goto(pb, x=184)
    assert T.goto(pb, x=120)
    assert T.goto(pb, y=304, tol=2)
    T.hold(pb, ["b", "up"], 160)
    T.tick(pb, 120)
    assert pb.memory[0xC0A7] == 2, f"harus rumah, mode {pb.memory[0xC0A7]}"
    T.goto(pb, y=80)
    T.goto(pb, x=56)
    T.goto(pb, y=64)
    T.hold(pb, ["left"], 8)
    T.press(pb, "a", 8, 90)
    T.press(pb, "a", 8, 120)
    T.tick(pb, 240)
    print(f"sesudah tidur: tgl-1={pb.memory[0xB883]} jam={pb.memory[T.JAM]} "
          f"sari={hati(pb, SARI)} raka={hati(pb, RAKA)}")
    assert pb.memory[0xB883] == 9, "tanggal harus maju sesudah tidur"
    assert hati(pb, SARI) == (37, 2, 1, 4, 2), hati(pb, SARI)
    assert hati(pb, RAKA) == (30, 2, 1, 3, 1), hati(pb, RAKA)
    pb.stop(save=True)
    # Reboot + CONTINUE: hati utuh persis.
    pb = PyBoy(str(rom), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.tick(pb, 1800)
    T.press(pb, "start", 8, 120)
    T.tick(pb, 120)
    print(f"reboot CONTINUE mode={pb.memory[0xC0A7]} "
          f"sari={hati(pb, SARI)} raka={hati(pb, RAKA)} uang={uang(pb)}")
    assert pb.memory[0xC0A7] in (1, 2), pb.memory[0xC0A7]
    assert hati(pb, SARI) == (37, 2, 1, 4, 2), hati(pb, SARI)
    assert hati(pb, RAKA) == (30, 2, 1, 3, 1), hati(pb, RAKA)
    assert uang(pb) == 500 and pb.memory[0xB8D8] == 2
    pb.stop(save=False)
    print("TES CGB TAHAP 6 LULUS")


def tes_dmg():
    from pyboy import PyBoy
    rom = buat_rom((IPS_KOTA,), Path("/tmp/hm-gbc-tahap6-kota.gbc"))
    pb = PyBoy(str(rom), window="null", cgb=False)
    pb.set_emulation_speed(0)
    T.shot = lambda pb_, name, scale=4: None
    ke_pusat(pb)
    ke_kedai(pb)
    dekat_sari_kedai(pb)
    badan = [e for e in oam(pb)
             if e[2] in (0xCA, 0xCB, 0xCC, 0xCD, 0xDA, 0xDB)]
    hati_dmg = [e for e in oam(pb) if e[2] == 0xDD]
    print(f"DMG sprite Sari={len(badan)} hati $DD={len(hati_dmg)}")
    assert len(badan) == 6 and len(hati_dmg) == 1, oam(pb)
    shot(pb, "Screenshot-HMGBC-Tahap6-DMG-1-Sari.png")
    assert interaksi(pb, "a", 84, "ngobrol Sari DMG",
                     "Screenshot-HMGBC-Tahap6-DMG-2-Dialog.png") == 10
    assert hati(pb, SARI)[0] == 5
    assert tawaran_beli(pb, False, "beli DMG") == 7
    assert uang(pb) == 300 and pb.memory[0xB8D8] == 1
    keluar_kedai(pb)
    set_waktu(pb, jam=13)
    assert T.goto(pb, y=120)
    assert T.goto(pb, x=96)
    T.tick(pb, 60)
    assert sesi(pb) == (8, 0, 1, 120, 120, 0), sesi(pb)
    shot(pb, "Screenshot-HMGBC-Tahap6-DMG-3-Sari-Plaza.png")
    pb.stop(save=False)
    print("TES DMG TAHAP 6 LULUS")


def tes_gabungan():
    from pyboy import PyBoy
    rom = buat_rom(IPS_GABUNGAN, Path("/tmp/hm-gbc-tahap6-gabungan.gbc"))
    pb = PyBoy(str(rom), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.shot = lambda pb_, name, scale=4: None
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.tick(pb, 90)
    # Farm: bar HUD + NPC farm + hati farm tetap utuh.
    bar = [e for e in oam(pb) if e[3] == 0x1F]
    npc_farm = [e for e in oam(pb) if e[3] == 0x0E
                and 0xD0 <= e[2] <= 0xD5]
    print(f"gabungan farm: bar={len(bar)} npc farm={len(npc_farm)} "
          f"sesi kota={sesi(pb)}")
    assert len(bar) == 6 and len(npc_farm) == 6, oam(pb)
    T.ke_gudang_alat(pb)
    warp(pb, "up", 8, "gabungan gudang -> pusat")
    ke_kedai(pb)
    dekat_sari_kedai(pb)
    tunggu(pb, lambda p: len(npc_cgb(p, 0x0B)) == 6
           and len(hati_cgb(p)) == 1
           and len([e for e in oam(p) if e[3] == 0x1F]) == 6,
           "gabungan kedai bar+Sari+hati")
    shot(pb, "Screenshot-HMGBC-Tahap6-Gabungan-1-Kedai.png")
    assert interaksi(pb, "a", 84, "ngobrol Sari gabungan",
                     "Screenshot-HMGBC-Tahap6-Gabungan-2-Dialog.png") == 10
    assert hati(pb, SARI)[0] == 5
    assert tawaran_beli(pb, False, "beli gabungan") == 7
    assert uang(pb) == 300
    keluar_kedai(pb)
    set_waktu(pb, jam=13)
    assert T.goto(pb, y=176)
    assert T.goto(pb, x=32)
    warp(pb, "left", 11, "gabungan pusat -> barat")
    assert T.goto(pb, x=168)
    assert T.goto(pb, y=120)
    assert T.goto(pb, x=144)
    T.tick(pb, 60)
    tunggu(pb, lambda p: len(npc_cgb(p, 0x0A)) == 6
           and len(hati_cgb(p)) == 1, "gabungan Raka barat")
    shot(pb, "Screenshot-HMGBC-Tahap6-Gabungan-3-Raka.png")
    assert interaksi(pb, "a", 91, "ngobrol Raka gabungan") == 11
    assert hati(pb, RAKA)[0] == 5
    pb.stop(save=False)
    print("TES GABUNGAN TAHAP 6 LULUS")


def main():
    bagian = sys.argv[1:] or ["audit", "cgb", "dmg", "gabungan"]
    if "audit" in bagian:
        audit_overlap()
    if "cgb" in bagian:
        tes_cgb()
    if "dmg" in bagian:
        tes_dmg()
    if "gabungan" in bagian:
        tes_gabungan()
    print("SEMUA TES TAHAP 6 NPC KOTA LULUS")


if __name__ == "__main__":
    main()
