#!/usr/bin/env python3
"""Tes kota tahap 7 KOTA TUNTAS di PyBoy (input berskrip).

CGB pusat/district/jadwal: 8 interior khas, NPC solid +
animasi jalan/arah, dialog tiap NPC berulang dan dari sisi
yang terjangkau, semua toko/jasa asli mode 20-26 + kedai
Sari + kios Raka, pintu/landing district, collision prop
dan counter saat penjaga libur, jadwal pagi/siang/malam/
Minggu. DMG, gabungan 4 toggle + video, audit 32 kombinasi
toggle CGB/DMG, dialog spam, tidur/simpan/reboot.

Seed khusus tes dinyatakan jujur: jam/tanggal, uang, stamina,
flag organ, dan pembatalan WARP_TOKO saat dialog sisi
penjaga (supaya tidak warp toko berulang; dialog sisi
selatan terakhir selalu membiarkan warp asli jalan).
Transaksi, warp, dialog, tidur dijalankan game lewat tombol.
ROM gabungan/audit lokal /tmp; ROM/save pengguna tidak
didistribusikan. Screenshot/video ke ~/workspace/your_files/.
Jalankan: .venv/bin/python tools/tes_tahap7_kota.py [sesi...]
Sesi: jalan pusat district jadwal dmg gabungan audit kontak.
"""
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T
import tes_tahap5_kota as T5
from build_mod_teks import terapkan_ips, md5
from tes_tahap4_hati import bar, npc_cgb, npc_dmg, hati_cgb, pemain, tunggu_sprite

MOD_ROM = ROOT / "build/HarvestMoonGBC-KotaUji-mod.gbc"
YOUR_FILES = Path.home() / "workspace/your_files"
TMP_ROM = Path("/tmp/hm-gbc-tahap7-gabungan.gbc")
AUDIT_ROM = Path("/tmp/hm-gbc-tahap7-audit.gbc")
STATE = Path("/tmp/hm-gbc-tahap7-farm.state")
STATE_DMG = Path("/tmp/hm-gbc-tahap7-farm-dmg.state")
IPS = ("Mod-HMGBC-HUDStamina.ips", "Mod-HMGBC-TeksIndonesia.ips",
       "Mod-HMGBC-FondasiNPCUji.ips", "Mod-HMGBC-KotaUji.ips")
shot, warp, oam = T5.shot, T5.warp, T5.oam

# sub: nama, mode asal, pintu x/y, arah masuk, ngobrol x/y,
# NPC x/y, dialog, service, node, idx entity (-1 Sari)
SUB = [
    ("KedaiSari", 8, 72, 72, "up", 120, 104, 120, 72, 84, 0, 0, -1),
    ("BungaRani", 8, 168, 72, "up", 72, 104, 72, 72, 85, 20, 1, 0),
    ("AlatDimas", 8, 72, 176, "down", 168, 104, 168, 72, 86, 23, 5, 1),
    ("RestoranBimo", 8, 168, 176, "down", 120, 104, 120, 72, 87, 24, 6, 2),
    ("BarJusLala", 10, 72, 72, "up", 160, 104, 168, 72, 94, 21, 2, 4),
    ("KayuBeni", 10, 168, 72, "up", 72, 104, 72, 72, 95, 22, 3, 5),
    ("HewanDarto", 11, 72, 72, "up", 120, 104, 120, 72, 96, 25, 7, 6),
    ("GerejaNadia", 11, 168, 72, "up", 120, 88, 120, 56, 97, 26, 4, 7),
]
SARI, RAKA = 0xBA6B, 0xBA74


def uang(pb):
    m = pb.memory
    return m[0xB8EF] | (m[0xB8F0] << 8) | (m[0xB8F1] << 16)


def set_uang(pb, nilai):
    pb.memory[0xB8EF] = nilai & 0xFF
    pb.memory[0xB8F0] = (nilai >> 8) & 0xFF
    pb.memory[0xB8F1] = (nilai >> 16) & 0xFF


def set_waktu(pb, jam, tanggal1=0):
    pb.memory[0x0000] = 0x0A
    pb.memory[0x4000] = 0
    pb.memory[0xB880] = 0
    pb.memory[T.MENIT] = 0
    pb.memory[T.JAM] = jam
    pb.memory[0xB883] = tanggal1
    pb.memory[0xB88B] = tanggal1 + 1
    pb.memory[0xB884] = 0
    pb.memory[0xB885] = 0
    T.tick(pb, 60)


def hadir(pb):
    # Entri hadir mesin jalan: 3 x 12 byte di $CF66
    # (idx,x,y,arah,gerak,dialog,service,palet,slot,fase,post,kind).
    # Byte jumlah $CFBE bisa ditimpa logika game di antara
    # VBlank/append; sampel beberapa frame sebelum menyatakan
    # kosong, dan saring entri basi.
    m = pb.memory
    for _ in range(10):
        n = m[0xCFBE]
        if 1 <= n <= 3:
            entri = [tuple(m[0xCF66 + i * 12:0xCF72 + i * 12])
                     for i in range(n)]
            entri = [e for e in entri
                     if e[0] < 10 and 1 <= e[11] <= 3 and e[8] < 3]
            if entri:
                return entri
        T.tick(pb, 3)
    return []


def entity(pb, idx):
    # Byte jumlah hadir bisa ditimpa logika game di antara
    # VBlank/append; tunggu frame berikutnya yang membangunnya.
    for _ in range(40):
        for e in hadir(pb):
            if e[0] == idx:
                return e
        T.tick(pb, 5)
    return None


def sesi(pb):
    # Sesi dibangun ulang VBlank/append; byte jumlah hadir bisa
    # ditimpa game sesaat, sampel beberapa frame.
    m = pb.memory
    hasil = (m[0xCF11], m[0xCF12], m[0xCF13], m[0xCF14], m[0xCF15])
    for _ in range(20):
        if hasil[1] != 0xFF:
            break
        T.tick(pb, 3)
        hasil = (m[0xCF11], m[0xCF12], m[0xCF13], m[0xCF14], m[0xCF15])
    return hasil


def hati(pb, blok):
    m = pb.memory
    return (m[blok], m[blok + 1], m[blok + 5], m[blok + 6], m[blok + 7])


def jalan(pb, x=None, y=None, tol=3, label=""):
    for percobaan in range(8):
        if T.goto(pb, x=x, y=y, tol=tol, maks=140):
            return True
        T.tick(pb, 150)
        px, py = T.posisi(pb)
        if x is not None:
            T.goto(pb, y=py + (16 if percobaan % 2 == 0 else -16),
                   tol=3, maks=50)
        else:
            T.goto(pb, x=px + (16 if percobaan % 2 == 0 else -16),
                   tol=3, maks=50)
        T.tick(pb, 60)
    raise AssertionError(f"jalan {label} mentok target=({x},{y}) pos={T.posisi(pb)}")


def sprite_entity(pb, idx):
    # Tile slot dinamis CGB $A0 + slot*16 .. +15, VRAM bank 1.
    for _ in range(40):
        e = entity(pb, idx)
        if e:
            lo = 0xA0 + e[8] * 16
            hasil = [o for o in oam(pb)
                     if lo <= o[2] <= lo + 15 and o[3] & 8]
            if len(hasil) == 6:
                return hasil
        T.tick(pb, 10)
    return hasil if e else []


def sprite_sari_raka(pb, npc):
    return sprite_entity(pb, 8 + npc)


TILE_SLOT_DMG = (
    (0xCA, 0xCB, 0xCC, 0xCD, 0xDA, 0xDB, 0xCE, 0xCF),
    (0xB8, 0xB9, 0xBA, 0xBD, 0xBE, 0xBF, 0xC8, 0xC9),
    (0xD8, 0xD9, 0xDE, 0xF0, 0xF1, 0x08, 0x09, 0x15),
)


def sprite_dmg(pb, idx=None):
    if idx is None:
        tile = {t for slot in TILE_SLOT_DMG for t in slot}
        return [e for e in oam(pb) if e[2] in tile]
    for _ in range(60):
        e = entity(pb, idx)
        if e:
            hasil = [o for o in oam(pb)
                     if o[2] in TILE_SLOT_DMG[e[8]]]
            if len(hasil) == 6:
                return hasil
        T.tick(pb, 10)
    return hasil if e else []


def grid_sel(pb, kolom, baris):
    alamat = 0xD800 + (baris * 17 + kolom) * 2
    return pb.memory[alamat], pb.memory[alamat + 1]


def tutup_dialog(pb, label):
    for _ in range(12):
        if pb.memory[0xCB52] == 0xFF and pb.memory[0xCB56] == 0:
            return
        T.press(pb, "a", 8, 45)
        T.tick(pb, 80)
    assert pb.memory[0xCB52] == 0xFF and pb.memory[0xCB56] == 0, \
        f"{label}: dialog tidak bersih id={pb.memory[0xCB52]} aktif={pb.memory[0xCB56]}"


def dialog(pb, id_pesan, label, nama_shot=None, batal_warp=False):
    for _ in range(3):
        T.press(pb, "a", 8, 40)
        if pb.memory[0xCB52] == id_pesan:
            break
        T.tick(pb, 60)
    assert pb.memory[0xCB52] == id_pesan, \
        f"{label}: dialog {id_pesan} harus aktif, dapat {pb.memory[0xCB52]} pos={T.posisi(pb)} hadir={hadir(pb)} sesi={sesi(pb)} dekat6={pb.memory[0xCF1B]} jarak6={pb.memory[0xCF1C]} hadirmode={pb.memory[0xCFC2]} mode={pb.memory[0xC0A7]}"
    indeks = (pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)) // 86
    if batal_warp:
        pb.memory[0xCEFB] = 0
    T.tick(pb, 110)
    print(f"{label}: dialog id={id_pesan} indeks={indeks} pos={T.posisi(pb)}")
    if nama_shot:
        shot(pb, nama_shot)
    T.press(pb, "a", 8, 30)
    T.tick(pb, 110)
    if nama_shot:
        shot(pb, nama_shot.replace(".png", "-Hal2.png"))
    if batal_warp:
        pb.memory[0xCEFB] = 0
    T.press(pb, "a", 8, 50)
    for _ in range(30):
        if pb.memory[0xCB52] == 0xFF and pb.memory[0xCB56] == 0:
            break
        T.tick(pb, 30)
    assert pb.memory[0xCB52] == 0xFF and pb.memory[0xCB56] == 0, \
        f"{label}: dialog tidak selesai"
    return indeks


def tawaran_sari(pb, pilih_kanan, label, nama_shot=None):
    T.press(pb, "a", 8, 40)
    assert pb.memory[0xCB52] == 92, f"{label}: tawaran Sari id92, dapat {pb.memory[0xCB52]}"
    indeks = (pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)) // 86
    assert indeks == 6, (label, indeks)
    T.tick(pb, 110)
    T.press(pb, "a", 8, 30)
    T.tick(pb, 110)
    if nama_shot:
        shot(pb, nama_shot)
    if pilih_kanan:
        T.press(pb, "right", 8, 30)
    T.press(pb, "a", 8, 40)
    hasil = (pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)) // 86
    T.tick(pb, 110)
    print(f"{label}: hasil={hasil} uang={uang(pb)} stok wortel={pb.memory[0xB8D8]}")
    tutup_dialog(pb, label)
    return hasil


def masuk_interior(pb, sub, label=""):
    nama, asal, px, py, arah = SUB[sub][:5]
    assert pb.memory[0xC0A7] == asal, f"{label} {nama}: mode asal {pb.memory[0xC0A7]} != {asal}"
    if asal == 11 and T.posisi(pb)[0] > 192:
        jalan(pb, x=168, label=f"{label} {nama} menjauhi pintu timur")
    if arah == "up" and T.posisi(pb)[1] < 88:
        jalan(pb, x=184 if px > 120 else 56, tol=8,
              label=f"{label} {nama} lane utara")
        jalan(pb, y=py, tol=2, label=f"{label} {nama} baris pintu")
        jalan(pb, x=px, label=f"{label} {nama} kolom")
        warp(pb, arah, 12, f"{label} mode{asal} -> {nama}")
        assert T.posisi(pb) == (120, 208), T.posisi(pb)
        assert pb.memory[0xCEF6] == sub
        T.tick(pb, 90)
        return
    if T.posisi(pb)[1] < 176:
        jalan(pb, x=72, tol=8, label=f"{label} {nama} kolom bebas")
    jalan(pb, y=176, label=f"{label} {nama} jalan")
    if arah == "up" and px > 120:
        # Lane timur bangunan menghindari NPC rute di depan pintu.
        jalan(pb, x=184, tol=8, label=f"{label} {nama} lane samping")
        jalan(pb, y=py, tol=2, label=f"{label} {nama} baris pintu")
    jalan(pb, x=px, label=f"{label} {nama} kolom")
    jalan(pb, y=py, tol=2, label=f"{label} {nama} depan pintu")
    assert pb.memory[0xCEF6] == sub, \
        f"{label} {nama}: sub-area {pb.memory[0xCEF6]} != {sub} pos={T.posisi(pb)}"
    warp(pb, arah, 12, f"{label} mode{asal} -> {nama}")
    assert T.posisi(pb) == (120, 208), T.posisi(pb)
    assert pb.memory[0xCEF6] == sub
    T.tick(pb, 90)


def keluar_interior(pb, sub, label=""):
    nama, asal, px, py = SUB[sub][:4]
    lane = {0: 120, 1: 72, 2: 168, 3: 136, 4: 160,
            5: 56, 6: 120, 7: 120}[sub]
    if T.posisi(pb)[1] < 176:
        jalan(pb, x=lane, tol=2, label=f"{label} {nama} lane keluar")
        jalan(pb, y=176, label=f"{label} {nama} selatan keluar")
    jalan(pb, x=120, tol=2, label=f"{label} {nama} kolom keluar")
    jalan(pb, y=208, label=f"{label} {nama} pintu keluar")
    warp(pb, "down", asal, f"{label} {nama} -> mode{asal}")
    x, y = T.posisi(pb)
    assert abs(x - px) <= 2 and abs(y - py) <= 2, \
        f"{label} keluar {nama}: landing ({x},{y}) harus ({px},{py})"
    T.tick(pb, 60)
    print(f"keluar {nama}: landing ({x},{y}) mode {asal}")
    return x, y


def ke_ngobrol(pb, sub):
    x, y = SUB[sub][5], SUB[sub][6]
    # Lane vertikal bebas prop per interior.
    lane = {0: 120, 1: 72, 2: 168, 3: 136, 4: 160,
            5: 56, 6: 120, 7: 120}[sub]
    if T.posisi(pb)[1] < y:
        keluar = {0: 144, 1: 120, 2: 112, 3: 144, 4: 120,
                  5: 152, 6: 144, 7: 144}[sub]
        jalan(pb, x=keluar, label=f"{SUB[sub][0]} keluar belakang counter")
    jalan(pb, y=176, label=f"{SUB[sub][0]} selatan")
    jalan(pb, x=lane, label=f"{SUB[sub][0]} lane ngobrol")
    jalan(pb, y=y, label=f"{SUB[sub][0]} baris ngobrol")
    jalan(pb, x=x, label=f"{SUB[sub][0]} posisi ngobrol")
    T.tick(pb, 60)


def posisi_sisi(pb, sub, sisi):
    """Jalan ke sisi NPC interior; rute mengelilingi counter.

    Sisi barat Rani/Beni dan timur Dimas/Lala tertutup NPC +
    counter, jadi diuji dari diagonal utara sisi itu
    (dx/dy 24px, masih zona dialog) yang memang terjangkau.
    """
    nx, ny = SUB[sub][7], SUB[sub][8]
    target = {"selatan": (nx, ny + 32), "utara": (nx, ny - 24),
              "timur": (nx + 24, ny), "barat": (nx - 24, ny)}[sisi]
    if sub in (1, 5) and sisi == "barat":
        target = (nx - 24, ny - 24)
    if sub in (2, 4) and sisi == "timur":
        target = (nx + 24, ny - 24)
    if sisi == "selatan":
        ke_ngobrol(pb, sub)
        return target
    kolom = {0: 144, 1: 120, 2: 112, 3: 144, 4: 120,
             5: 152, 6: 144, 7: 144}[sub]
    if sisi == "barat" and sub in (0, 3, 6):
        kolom = 88
    if sisi == "barat" and sub == 7:
        kolom = 72
    # Penjaga mondar-mandir: tunggu dekat tengah pos supaya
    # sisi yang diuji masih dalam zona dialog.
    idx = SUB[sub][12] if SUB[sub][12] >= 0 else 8
    if T.posisi(pb)[1] >= SUB[sub][6]:
        jalan(pb, y=160, label=f"{SUB[sub][0]} {sisi} tunggu penjaga")
        for _ in range(200):
            e = entity(pb, idx)
            if e and abs(e[1] - nx) <= 10:
                break
            T.tick(pb, 30)
    px, py = T.posisi(pb)
    belakang_counter = (py < SUB[sub][6]
                        and ((sub in (1, 5) and px < 120)
                             or (sub in (2, 4) and px > 112)))
    if belakang_counter:
        jalan(pb, x=kolom, label=f"{SUB[sub][0]} {sisi} keluar belakang counter")
    else:
        if T.posisi(pb)[1] < 160:
            jalan(pb, x=kolom, label=f"{SUB[sub][0]} {sisi} kolom dulu")
        jalan(pb, y=160, label=f"{SUB[sub][0]} {sisi} baris aman")
        jalan(pb, x=kolom, label=f"{SUB[sub][0]} {sisi} kolom rute")
    jalan(pb, y=target[1], label=f"{SUB[sub][0]} {sisi} baris")
    jalan(pb, x=target[0], label=f"{SUB[sub][0]} {sisi} kolom")
    # Sesuaikan dengan posisi penjaga mondar-mandir sampai
    # benar-benar dalam zona dialog sisi yang diuji.
    for _ in range(12):
        T.tick(pb, 60)
        e = entity(pb, idx)
        px, py = T.posisi(pb)
        if not e:
            continue
        if sisi == "timur" and 8 <= px - e[1] <= 28:
            break
        if sisi == "barat" and -28 <= px - e[1] <= -8:
            break
        if sisi == "utara" and abs(px - e[1]) <= 24:
            break
        if sisi == "timur":
            jalan(pb, x=min(184, e[1] + 24), tol=2,
                  label=f"{SUB[sub][0]} timur sesuaikan penjaga")
        elif sisi == "barat":
            jalan(pb, x=max(56, e[1] - 24), tol=2,
                  label=f"{SUB[sub][0]} barat sesuaikan penjaga")
        elif sisi == "utara":
            jalan(pb, x=e[1], tol=2,
                  label=f"{SUB[sub][0]} utara sesuaikan penjaga")
        T.tick(pb, 30)
    print(f"posisi {SUB[sub][0]} sisi {sisi}: target={target} pos={T.posisi(pb)}")
    return target


def tes_sisi_penjaga(pb, sub, label):
    nama, dialog_id = SUB[sub][0], SUB[sub][9]
    for sisi in ("timur", "barat", "utara"):
        posisi_sisi(pb, sub, sisi)
        dialog(pb, dialog_id, f"{label} {nama} sisi {sisi}", batal_warp=True)
        assert pb.memory[0xC0A7] == 12, f"{nama} sisi {sisi} tidak boleh warp saat dibatalkan"
    posisi_sisi(pb, sub, "selatan")


def keluar_toko(pb, node, label):
    for _ in range(16):
        if pb.memory[0xC0A7] == 19:
            break
        T.press(pb, "b", 8, 170)
    T.tick(pb, 120)
    assert pb.memory[0xC0A7] == 19 and pb.memory[0xCD2A] == node, \
        f"{label}: keluar toko mode={pb.memory[0xC0A7]} node={pb.memory[0xCD2A]} harus 19/{node}"
    print(f"{label}: keluar toko asli -> node {node}")


def balik_pusat_dari_toko(pb, label):
    for arah in ("right", "left"):
        for _ in range(10):
            if pb.memory[0xCD2A] == 0:
                break
            T.press(pb, arah, 8, 60)
        if pb.memory[0xCD2A] == 0:
            break
    assert pb.memory[0xCD2A] == 0, f"{label}: node Exit tidak ketemu"
    T.press(pb, "a", 8, 180)
    T.tick(pb, 150)
    assert pb.memory[0xC0A7] == 1, f"{label}: Exit harus farm mode1, dapat {pb.memory[0xC0A7]}"
    T.ke_gudang_alat(pb)
    warp(pb, "up", 8, f"{label} gudang -> pusat")


def tunggu_toko(pb, mode, label):
    for _ in range(40):
        if pb.memory[0xC0A7] == mode:
            break
        T.tick(pb, 30)
    assert pb.memory[0xC0A7] == mode, f"{label}: warp toko mode {mode} gagal, dapat {pb.memory[0xC0A7]}"
    T.tick(pb, 180)


def beli_fixed(pb, mode, node, label, harga, nama_shot, geser=0):
    tunggu_toko(pb, mode, label)
    assert pb.memory[0xCD2A] == node, f"{label}: node {pb.memory[0xCD2A]} != {node}"
    awal = uang(pb)
    shot(pb, nama_shot)
    T.press(pb, "a", 8, 130)       # sapaan -> menu
    print(f"{label}: menu item={pb.memory[0xCD33]} uang awal={awal}")
    for _ in range(geser):
        T.press(pb, "right", 8, 90)
    for i in range(12):
        T.press(pb, "a", 8, 120)
        T.tick(pb, 40)
        if uang(pb) == awal - harga:
            break
    assert uang(pb) == awal - harga, \
        f"{label}: uang {awal}->{uang(pb)}, harus -{harga}; mode={pb.memory[0xC0A7]} item={pb.memory[0xCD33]}"
    T.tick(pb, 350)
    shot(pb, nama_shot.replace(".png", "-Beli.png"))
    print(f"{label}: transaksi asli terbukti {awal}->{uang(pb)}")
    keluar_toko(pb, node, label)


def beli_bunga(pb, label, nama_shot):
    tunggu_toko(pb, 20, label)
    assert pb.memory[0xCD2A] == 1
    awal, stok = uang(pb), pb.memory[0xB8D2]
    shot(pb, nama_shot)
    T.press(pb, "a", 8, 130)
    for _ in range(5):
        T.press(pb, "a", 8, 110)
    shot(pb, nama_shot.replace(".png", "-Jumlah.png"))
    T.press(pb, "left", 8, 80)     # Left menambah jumlah
    assert pb.memory[0xCD93] == 1, f"jumlah bunga {pb.memory[0xCD93]} != 1"
    T.press(pb, "a", 8, 150)
    for _ in range(8):
        if uang(pb) == awal - 120:
            break
        T.press(pb, "a", 8, 110)
    assert uang(pb) == awal - 120 and pb.memory[0xB8D2] == stok + 1, \
        f"bunga: uang {awal}->{uang(pb)} stok {stok}->{pb.memory[0xB8D2]}"
    T.tick(pb, 350)
    shot(pb, nama_shot.replace(".png", "-Beli.png"))
    print(f"{label}: beli benih asli {awal}->{uang(pb)}, stok {stok}->{pb.memory[0xB8D2]}")
    keluar_toko(pb, 1, label)


def gereja(pb, label, nama_shot):
    tunggu_toko(pb, 26, label)
    assert pb.memory[0xCD2A] == 4
    shot(pb, nama_shot)
    T.press(pb, "a", 8, 140)
    T.press(pb, "a", 8, 140)       # sapaan -> Pray/Fortune
    shot(pb, nama_shot.replace(".png", "-Pilihan.png"))
    stamina = pb.memory[T.STAMINA]
    T.press(pb, "right", 8, 60)    # Fortune Telling
    T.press(pb, "a", 8, 180)
    T.tick(pb, 500)
    shot(pb, nama_shot.replace(".png", "-Ramalan.png"))
    print(f"{label}: ramalan asli stamina {stamina}->{pb.memory[T.STAMINA]}")
    # Organ lewat SELECT (flag disemai tes), nada diganti + dibunyikan.
    T.press(pb, "select", 8, 180)
    shot(pb, nama_shot.replace(".png", "-Organ.png"))
    for _ in range(4):
        T.press(pb, "a", 8, 120)
    T.press(pb, "right", 8, 80)
    T.press(pb, "right", 8, 80)
    T.press(pb, "a", 8, 140)
    shot(pb, nama_shot.replace(".png", "-OrganMain.png"))
    keluar_toko(pb, 4, label)


def ke_district(pb, mode, label=""):
    if mode == 10:
        jalan(pb, y=176, label="pusat jalan utara")
        jalan(pb, x=56, tol=8, label="pusat kolom bebas NPC")
        jalan(pb, y=88, label="pusat plaza utara")
        jalan(pb, x=120, tol=2, label="pusat kolom utara")
        jalan(pb, y=48, label="pusat pintu utara")
        warp(pb, "up", 10, f"{label} pusat -> utara")
        assert T.posisi(pb) == (120, 192), T.posisi(pb)
    else:
        jalan(pb, y=176, label="pusat jalan barat")
        jalan(pb, x=32, label="pusat pintu barat")
        warp(pb, "left", 11, f"{label} pusat -> barat")
        assert T.posisi(pb) == (208, 208), T.posisi(pb)
    T.tick(pb, 90)


def balik_pusat_district(pb, mode, label=""):
    if mode == 10:
        jalan(pb, y=192, label="utara jalan pulang")
        jalan(pb, x=120, tol=2, label="utara pintu pulang")
        warp(pb, "down", 8, f"{label} utara -> pusat")
        assert T.posisi(pb) == (120, 48), T.posisi(pb)
    else:
        jalan(pb, y=208, tol=1, label="barat jalan pulang")
        jalan(pb, x=208, label="barat pintu pulang")
        warp(pb, "right", 8, f"{label} barat -> pusat")
        assert T.posisi(pb) == (32, 176), T.posisi(pb)
    T.tick(pb, 60)


def kejar_target(pb, tx, ty, langkah):
    px, py = T.posisi(pb)
    dx, dy = tx - px, ty - py
    if abs(dx) > abs(dy):
        arah = "right" if dx > 0 else "left"
    else:
        arah = "down" if dy > 0 else "up"
    if langkah % 60 == 59:
        arah = {"right": "down", "left": "up",
                "down": "left", "up": "right"}[arah]
    T.hold(pb, ["b", arah], 4)


def dialog_berkeliaran(pb, idx, id_pesan, label, sisi="selatan",
                      batal_warp=False, nama_shot=None):
    offset = {"selatan": (0, 16), "utara": (0, -16),
              "timur": (14, 0), "barat": (-14, 0)}[sisi]
    for percobaan in range(10):
        for _ in range(120):
            e = entity(pb, idx)
            if e:
                break
            T.tick(pb, 5)
        if e and sisi == "timur" and e[1] > 160:
            T.tick(pb, 600); e = entity(pb, idx)
        if e and sisi == "barat" and e[1] < 80:
            T.tick(pb, 600); e = entity(pb, idx)
        assert e, f"{label}: entity idx{idx} tidak hadir {hadir(pb)}"
        if idx == 0 and sisi == "selatan":
            for _ in range(400):
                e = entity(pb, idx)
                lain = [o for o in hadir(pb) if o[0] != idx]
                if e and e[1] < 88 and all(o[1] > 120 for o in lain):
                    break
                T.tick(pb, 30)
        if idx == 4 and sisi in ("timur", "barat"):
            # Raka rute utara berdekatan; tunggu Lala di selatan
            # dan Raka jauh di timur supaya dialog terdekat Lala.
            for _ in range(400):
                e = entity(pb, idx)
                raka = entity(pb, 9)
                if e and e[2] >= 144 and (not raka or raka[1] >= 140):
                    break
                T.tick(pb, 30)
        if percobaan == 0 and sisi == "utara":
            try:
                jalan(pb, y=176, tol=8, label=f"{label} {sisi} jalan aman")
                jalan(pb, x=72, tol=8, label=f"{label} {sisi} kolom bebas")
                jalan(pb, y=72, tol=8, label=f"{label} {sisi} baris bebas")
            except AssertionError:
                pass
        siap_dialog = False
        for langkah in range(2000):
            e = entity(pb, idx)
            if not e:
                break
            tx = max(40, min(200, e[1] + offset[0]))
            ty = max(40, min(208, e[2] + offset[1]))
            if ty > 176 and tx in (72, 168):
                tx += 16
            px, py = T.posisi(pb)
            dx, dy = px - e[1], py - e[2]
            siap = ((sisi == "timur" and 8 <= dx <= 28 and abs(dy) <= 24)
                    or (sisi == "barat" and -28 <= dx <= -8 and abs(dy) <= 24)
                    or (sisi == "selatan" and 8 <= dy <= 36 and abs(dx) <= 24)
                    or (sisi == "utara" and -36 <= dy <= -8 and abs(dx) <= 24))
            if siap:
                jarak = abs(dx) + abs(dy)
                lain = [abs(px - o[1]) + abs(py - o[2])
                        for o in hadir(pb) if o[0] != idx]
                if lain and min(lain) <= jarak + 8:
                    T.tick(pb, 60)
                    continue
                siap_dialog = True
                break
            kejar_target(pb, tx, ty, langkah)
        if not siap_dialog:
            continue
        T.press(pb, "a", 8, 40)
        if pb.memory[0xCB52] == id_pesan:
            indeks = (pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)) // 86
            if batal_warp:
                pb.memory[0xCEFB] = 0
            T.tick(pb, 110)
            print(f"{label} sisi {sisi}: dialog {id_pesan} indeks={indeks} pos={T.posisi(pb)} entity={entity(pb, idx)}")
            if nama_shot:
                shot(pb, nama_shot)
            T.press(pb, "a", 8, 30)
            T.tick(pb, 110)
            if batal_warp:
                pb.memory[0xCEFB] = 0
            T.press(pb, "a", 8, 50)
            for _ in range(30):
                if pb.memory[0xCB52] == 0xFF and pb.memory[0xCB56] == 0:
                    break
                T.tick(pb, 30)
            assert pb.memory[0xCB56] == 0
            return indeks
        if pb.memory[0xCB52] != 0xFF:
            print(f"{label} {sisi}: dialog lain {pb.memory[0xCB52]} tertutup, coba lagi")
            pb.memory[0xCEFB] = 0
            tutup_dialog(pb, label)
        T.tick(pb, 120)
    raise AssertionError(f"{label}: dialog sisi {sisi} gagal, hadir={hadir(pb)} sesi={sesi(pb)}")


def dialog_sesi(pb, id_pesan, label, sisi="selatan", batal_warp=False):
    offset = {"selatan": (0, 16), "utara": (0, -16),
              "timur": (14, 0), "barat": (-14, 0)}[sisi]
    for percobaan in range(10):
        mode, npc, slot, x, y = sesi(pb)
        assert npc in (0, 1), f"{label}: Sari/Raka tidak hadir {sesi(pb)}"
        for _ in range(80):
            if not any(e[0] < 8 and abs(e[1] - x) < 64
                       and abs(e[2] - y) < 48 for e in hadir(pb)):
                break
            T.tick(pb, 60)
            mode, npc, slot, x, y = sesi(pb)
        try:
            if pb.memory[0xC0A7] == 11 and T.posisi(pb)[0] > 192:
                jalan(pb, x=168, tol=8, label=f"{label} menjauhi pintu timur")
            if sisi == "selatan":
                jalan(pb, y=176, tol=8, label=f"{label} selatan jalan aman")
                jalan(pb, x=72, tol=8, label=f"{label} selatan kolom bebas")
                jalan(pb, y=y + 32, tol=8, label=f"{label} selatan baris")
            elif sisi == "utara":
                jalan(pb, y=176, tol=8, label=f"{label} utara jalan aman")
                jalan(pb, x=72, tol=8, label=f"{label} utara kolom bebas")
                jalan(pb, y=72, tol=8, label=f"{label} utara plaza")
            elif sisi == "timur":
                jalan(pb, y=176, tol=8, label=f"{label} timur jalan aman")
                jalan(pb, x=184, tol=8, label=f"{label} timur kolom bebas")
                jalan(pb, y=72, tol=8, label=f"{label} timur plaza")
            elif sisi == "barat":
                jalan(pb, y=176, tol=8, label=f"{label} barat jalan aman")
                jalan(pb, x=72, tol=8, label=f"{label} barat kolom bebas")
                jalan(pb, y=72, tol=8, label=f"{label} barat plaza")
        except AssertionError:
            pass
        siap_dialog = False
        for langkah in range(2000):
            mode, npc, slot, x, y = sesi(pb)
            if npc not in (0, 1):
                break
            tx = max(40, min(200, x + offset[0]))
            ty = max(40, min(208, y + offset[1]))
            if ty > 176 and tx in (72, 168):
                tx += 16
            px, py = T.posisi(pb)
            dx, dy = px - x, py - y
            siap = ((sisi == "timur" and 8 <= dx <= 28 and abs(dy) <= 24)
                    or (sisi == "barat" and -28 <= dx <= -8 and abs(dy) <= 24)
                    or (sisi == "selatan" and 8 <= dy <= 36 and abs(dx) <= 24)
                    or (sisi == "utara" and -36 <= dy <= -8 and abs(dx) <= 24))
            if siap:
                jarak = abs(dx) + abs(dy)
                lain = [abs(px - o[1]) + abs(py - o[2])
                        for o in hadir(pb) if o[0] < 8]
                if lain and min(lain) <= jarak + 8:
                    T.tick(pb, 60)
                    continue
                siap_dialog = True
                break
            kejar_target(pb, tx, ty, langkah)
        if not siap_dialog:
            continue
        T.press(pb, "a", 8, 40)
        if pb.memory[0xCB52] == id_pesan:
            indeks = (pb.memory[0xCB53] | (pb.memory[0xCB54] << 8)) // 86
            if batal_warp:
                pb.memory[0xCEFB] = 0
            T.tick(pb, 110)
            print(f"{label} sisi {sisi}: dialog {id_pesan} indeks={indeks} sesi={sesi(pb)}")
            T.press(pb, "a", 8, 30)
            T.tick(pb, 110)
            if batal_warp:
                pb.memory[0xCEFB] = 0
            T.press(pb, "a", 8, 50)
            for _ in range(30):
                if pb.memory[0xCB52] == 0xFF and pb.memory[0xCB56] == 0:
                    break
                T.tick(pb, 30)
            return indeks
        print(f"{label} sisi {sisi} coba lagi: pos={T.posisi(pb)} sesi={sesi(pb)} hadir={hadir(pb)} dialog={pb.memory[0xCB52]}")
        if pb.memory[0xCB52] != 0xFF:
            pb.memory[0xCEFB] = 0
            tutup_dialog(pb, label)
        T.tick(pb, 120)
    raise AssertionError(f"{label}: dialog sisi {sisi} gagal sesi={sesi(pb)} hadir={hadir(pb)}")


def state_npc(pb, idx):
    m = pb.memory
    return tuple(m[0xCF20 + idx * 7:0xCF27 + idx * 7])


def seed_jam(pb, jam, menit4=0):
    """Seed jam SRAM (menit satuan 4 menit) tanpa pindah area.

    Dipakai memicu jendela transisi jadwal; NPC tetap harus
    jalan kaki menyusuri rute programnya, bukan teleport.
    """
    pb.memory[0x0000] = 0x0A
    pb.memory[0x4000] = 0
    pb.memory[T.MENIT] = menit4
    pb.memory[T.JAM] = jam
    T.tick(pb, 30)


def tunggu_entity(pb, idx, syarat, label, maks=400):
    for i in range(maks):
        e = entity(pb, idx)
        if e and syarat(e):
            return e
        if i % 50 == 49:
            slot = (tuple(pb.memory[0xCF8A + e[8] * 8:0xCF92 + e[8] * 8])
                    if e else None)
            print(f"tunggu {label} {i + 1}: entity={e} slot={slot} "
                  f"jam={pb.memory[T.JAM]}:{pb.memory[T.MENIT] * 4:02d} "
                  f"pemain={T.posisi(pb)}")
        T.tick(pb, 30)
    e = entity(pb, idx)
    slot = (tuple(pb.memory[0xCF8A + e[8] * 8:0xCF92 + e[8] * 8])
            if e else None)
    raise AssertionError(f"{label}: entity idx{idx}={e} "
                         f"state={state_npc(pb, idx)} slot={slot} "
                         f"pemain={T.posisi(pb)} hadir={hadir(pb)}")


def tes_jalan():
    """NPC jalan 4 arah seperti pemain + transisi jadwal kaki.

    Video direkam dari sesi ini. Seed jam hanya memicu jendela
    transisi saat pemain tetap di area yang sama; NPC wajib
    menyusuri rute program (kind 3) sampai pos (post=1).
    """
    from pyboy import PyBoy
    T5.VIDEO = YOUR_FILES / "Video-Tes-HMGBC-Tahap7-NPC-Jalan-4Arah.mp4"
    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    rekam = T5.Rekam(pb)
    aktif, hitung = [False], [0]
    tick_asli = T.tick

    def tick_rekam(pb_, n=1):
        for _ in range(n):
            pb_.tick(); hitung[0] += 1
            if aktif[0] and hitung[0] % 2 == 0:
                rekam.frame()
    T.tick = tick_rekam
    try:
        T5.ke_pusat(pb)
        set_waktu(pb, 10, 0)
        rekam.segmen("NPC jalan 4 arah", "Tia rute persegi: kanan, bawah, kiri, atas, kaki bergantian.")
        aktif[0] = True
        jalan(pb, y=192, label="jalan selatan rute Tia")
        jalan(pb, x=120, label="jalan tengah")
        arah, fase, shot_arah = set(), set(), set()
        nama_arah = {0: "Bawah", 1: "Kiri", 2: "Kanan", 3: "Atas"}
        for _ in range(900):
            T.tick(pb, 10)
            e = entity(pb, 3)
            assert e, "Tia hilang saat rute persegi"
            arah.add(e[3]); fase.add(e[9])
            if e[3] not in shot_arah and len(sprite_entity(pb, 3)) == 6:
                shot_arah.add(e[3])
                shot(pb, f"Screenshot-HMGBC-Tahap7-Jalan-Tia-{nama_arah[e[3]]}.png")
            if arah == {0, 1, 2, 3} and len(fase) >= 3:
                break
        assert arah == {0, 1, 2, 3} and len(fase) >= 3, (arah, fase)
        print(f"Tia jalan 4 arah terbukti arah={sorted(arah)} fase={sorted(fase)}")

        # Penjaga mondar-mandir + menoleh ke pemain.
        rekam.segmen("Penjaga mondar-mandir", "Rani di belakang counter, menoleh saat pemain dekat.")
        masuk_interior(pb, 1, "jalan")
        xs, arah_rani = [], set()
        jalan(pb, y=176, label="bunga selatan jauh")
        for _ in range(240):
            T.tick(pb, 10)
            e = entity(pb, 0)
            assert e and 56 <= e[1] <= 88 and e[2] == 72, e
            xs.append(e[1]); arah_rani.add(e[3])
            if max(xs) - min(xs) >= 24 and {1, 2} <= arah_rani:
                break
        assert max(xs) - min(xs) >= 24 and {1, 2} <= arah_rani, (xs, arah_rani)
        ke_ngobrol(pb, 1)
        T.tick(pb, 180)
        e = entity(pb, 0)
        assert e[3] == 0, f"Rani harus menoleh bawah ke pemain: {e}"
        shot(pb, "Screenshot-HMGBC-Tahap7-Jalan-Rani-Menoleh.png")
        dialog(pb, 85, "Rani menoleh dialog", batal_warp=True)
        keluar_interior(pb, 1, "jalan")

        # Transisi Sari kedai -> plaza siang, jalan kaki.
        rekam.segmen("Transisi jadwal jalan kaki", "Sari keluar kedai menyusuri rute ke plaza siang.")
        set_waktu(pb, 11, 0); seed_jam(pb, 11, 14)
        masuk_interior(pb, 0, "transisi Sari")
        assert entity(pb, 8)[11] == 2, entity(pb, 8)
        seed_jam(pb, 12, 0)
        e = tunggu_entity(pb, 8, lambda e: e[11] == 3,
                          "Sari program keluar kedai", maks=60)
        print(f"Sari transisi mulai kind=3 pos={e[1:3]} state={state_npc(pb, 8)}")
        keluar_interior(pb, 0, "transisi Sari")
        # Minggir di antara jalur Sari (x72) dan Raka (x120).
        T.hold(pb, ["b", "right"], 90)
        T.tick(pb, 30)
        e = tunggu_entity(pb, 8, lambda e: e[10] == 1 and e[11] == 1,
                          "Sari sampai rute plaza", maks=300)
        assert 88 <= e[1] <= 152 and 104 <= e[2] <= 120, e
        shot(pb, "Screenshot-HMGBC-Tahap7-Jalan-Sari-Transisi.png")
        print(f"Sari transisi tuntas pos={e[1:3]} post={e[10]}")

        # Transisi Raka utara -> pusat -> barat siang.
        rekam.segmen("Raka pindah district", "Utara ke pusat lalu barat, pemain mengikuti segmen.")
        set_waktu(pb, 11, 0); seed_jam(pb, 11, 14)
        jalan(pb, x=56, tol=8, label="transisi Raka lane barat")
        jalan(pb, y=88, label="transisi Raka plaza utara")
        jalan(pb, x=120, tol=2, label="transisi Raka kolom utara")
        jalan(pb, y=48, label="transisi Raka pintu utara")
        warp(pb, "up", 10, "transisi Raka pusat -> utara")
        assert T.posisi(pb) == (120, 192), T.posisi(pb)
        T.tick(pb, 90)
        assert entity(pb, 9)[11] == 1, entity(pb, 9)
        seed_jam(pb, 12, 0)
        e = tunggu_entity(pb, 9, lambda e: e[11] == 3,
                          "Raka program pindah", maks=60)
        print(f"Raka transisi mulai pos={e[1:3]} state={state_npc(pb, 9)}")
        balik_pusat_district(pb, 10, "transisi Raka")
        # Minggir dari spawn segmen Raka (120,48) supaya tidak
        # deadlock berhadapan di jalur selatan Raka.
        T.hold(pb, ["b", "right"], 75)
        T.tick(pb, 30)
        e = tunggu_entity(pb, 9, lambda e: e[11] == 3,
                          "Raka segmen pusat", maks=200)
        print(f"Raka segmen pusat pos={e[1:3]}")
        jalan(pb, x=56, tol=8, label="transisi Raka lane barat pusat")
        jalan(pb, y=176, label="transisi Raka selatan pusat")
        jalan(pb, x=32, label="transisi Raka pintu barat")
        warp(pb, "left", 11, "transisi Raka pusat -> barat")
        assert T.posisi(pb) == (208, 208), T.posisi(pb)
        T.tick(pb, 90)
        jalan(pb, x=120, label="transisi Raka minggir barat")
        jalan(pb, y=208, label="transisi Raka selatan barat")
        e = tunggu_entity(pb, 9, lambda e: e[10] == 1 and e[11] == 1,
                          "Raka sampai rute barat", maks=400)
        assert 72 <= e[1] <= 168 and 88 <= e[2] <= 104, e
        shot(pb, "Screenshot-HMGBC-Tahap7-Jalan-Raka-Barat.png")
        print(f"Raka transisi tuntas pos={e[1:3]} post={e[10]}")
        balik_pusat_district(pb, 11, "transisi Raka selesai")

        # Transisi Lala plaza utara -> bar jus sore.
        rekam.segmen("Lala masuk bar jus", "Dari rute plaza jalan ke pintu bar lalu pos penjaga.")
        set_waktu(pb, 17, 0); seed_jam(pb, 17, 7)
        ke_district(pb, 10, "transisi Lala")
        assert entity(pb, 4)[11] == 1, entity(pb, 4)
        seed_jam(pb, 17, 8)
        e = tunggu_entity(pb, 4, lambda e: e[11] == 3,
                          "Lala program ke bar", maks=60)
        print(f"Lala transisi mulai pos={e[1:3]} state={state_npc(pb, 4)}")
        # Tunggu Lala jalan masuk pintu bar (segmen interior),
        # baru pemain menyusul masuk.
        for _ in range(200):
            if not entity(pb, 4):
                break
            T.tick(pb, 30)
        assert not entity(pb, 4), f"Lala belum masuk bar {entity(pb, 4)}"
        masuk_interior(pb, 4, "transisi Lala")
        jalan(pb, x=168, label="transisi Lala minggir interior")
        jalan(pb, y=176, label="transisi Lala selatan interior")
        e = tunggu_entity(pb, 4, lambda e: e[10] == 1 and e[11] == 2,
                          "Lala sampai pos bar", maks=400)
        assert 152 <= e[1] <= 184 and e[2] == 72, e
        shot(pb, "Screenshot-HMGBC-Tahap7-Jalan-Lala-Bar.png")
        print(f"Lala transisi tuntas pos={e[1:3]} post={e[10]}")
        keluar_interior(pb, 4, "transisi Lala")
        balik_pusat_district(pb, 10, "transisi Lala selesai")
        T.tick(pb, 120)
    finally:
        T.tick = tick_asli
        rekam.tutup()
        pb.stop(save=False)
    print("TES JALAN 4 ARAH TAHAP 7 LULUS")



def tes_pusat():
    from pyboy import PyBoy
    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T5.ke_pusat(pb)
    set_waktu(pb, 10, 0)
    shot(pb, "Screenshot-HMGBC-Tahap7-01-Pusat-Masuk.png")
    # Tia: jalur, arah, kaki alt, flip, solid, dialog semua sisi.
    xs, ys, arah, fase, flip = [], [], set(), set(), set()
    for _ in range(700):
        T.tick(pb, 10)
        e = entity(pb, 3)
        assert e and 72 <= e[1] <= 168 and 152 <= e[2] <= 168, \
            f"Tia keluar rute persegi {e}"
        xs.append(e[1]); ys.append(e[2]); arah.add(e[3]); fase.add(e[9])
        for s in oam(pb):
            if 0xA0 <= s[2] <= 0xCF and s[3] & 8:
                flip.add(bool(s[3] & 0x20))
        if arah == {0, 1, 2, 3} and len(fase) >= 3:
            break
    assert max(xs) - min(xs) >= 80 and max(ys) - min(ys) >= 12
    assert arah == {0, 1, 2, 3}, arah
    assert len(fase) >= 3 and flip == {False, True}, (fase, flip)
    print(f"Tia rute persegi x {min(xs)}..{max(xs)} y {min(ys)}..{max(ys)}, "
          f"arah {sorted(arah)}, fase {sorted(fase)}, flip {flip}")
    jalan(pb, y=176, label="pusat selatan")
    jalan(pb, x=120, label="pusat tengah")
    T.tick(pb, 90)
    assert len(sprite_entity(pb, 3)) == 6 and len(T5.pemain_kota(pb)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-02-Tia-Plaza.png")
    # Papan kota dari utara kios barat (jauh dari zona Tia).
    jalan(pb, y=96, label="papan baris")
    jalan(pb, x=56, label="papan kolom")
    v0 = dialog(pb, 89, "papan kota 1", "Screenshot-HMGBC-Tahap7-03-Papan-Kota.png")
    v1 = dialog(pb, 89, "papan kota 2")
    assert v0 != v1, (v0, v1)
    for sisi in ("selatan", "utara", "timur", "barat"):
        dialog_berkeliaran(pb, 3, 90, "Tia", sisi,
                           nama_shot="Screenshot-HMGBC-Tahap7-04-Dialog-Tia.png" if sisi == "selatan" else None)
    # Solid Tia: pemain menghalangi depan, Tia berhenti dan
    # pemain tidak bisa menembus; sesudah Tia pergi sel bebas.
    # Minggir dulu dari rute Tia (pemain di sudut rute bisa
    # membekukan Tia), tunggu Tia jalan horizontal.
    jalan(pb, x=120, label="solid Tia tengah")
    jalan(pb, y=192, label="solid Tia minggir")
    jalan(pb, y=48, label="solid Tia pintu utara")
    warp(pb, "up", 10, "solid Tia keluar utara")
    set_waktu(pb, 10, 0)
    warp(pb, "down", 8, "solid Tia masuk pusat lagi")
    T.tick(pb, 240)
    for _ in range(200):
        e = entity(pb, 3)
        if e and e[3] in (1, 2) and 96 <= e[1] <= 144:
            break
        T.tick(pb, 30)
    assert e and e[3] in (1, 2), e
    depan = e[1] + (24 if e[3] == 2 else -24)
    jalan(pb, y=e[2], tol=4, label="solid Tia baris")
    jalan(pb, x=depan, tol=2, label="solid Tia depan")
    T.tick(pb, 120)
    e_awal = entity(pb, 3)
    T.tick(pb, 300)
    e2 = entity(pb, 3)
    assert abs(e2[1] - e_awal[1]) <= 3 and abs(e2[2] - e_awal[2]) <= 3, \
        f"Tia menabrak pemain {e_awal}->{e2}"
    arah_tabrak = "left" if e2[3] == 2 else "right"
    T.hold(pb, ["b", arah_tabrak], 120)
    px, py = T.posisi(pb)
    assert (px > e2[1] if e2[3] == 2 else px < e2[1]), \
        f"pemain menembus Tia pos={px},{py} tia={e2}"
    sel_tia = (e2[1] // 16, e2[2] // 16)
    assert grid_sel(pb, *sel_tia)[1] & 1, f"sel Tia harus solid {grid_sel(pb, *sel_tia)}"
    shot(pb, "Screenshot-HMGBC-Tahap7-05-Tia-Solid.png")
    jalan(pb, x=120, label="solid Tia tengah")
    jalan(pb, y=184, label="solid Tia pergi")
    T.tick(pb, 900)
    assert grid_sel(pb, *sel_tia)[1] & 1 == 0 or entity(pb, 3)[1] // 16 == sel_tia[0], \
        "collision tak terlihat tertinggal di sel lama Tia"
    print(f"solid Tia: berhenti {e2[1:3]}, pemain tertahan x={px}, sel lama pulih")

    # Kedai Sari: interior khas, sisi, jualan batal/sukses/kurang.
    set_waktu(pb, 10, 0)
    masuk_interior(pb, 0, "CGB")
    ke_ngobrol(pb, 0)
    assert sesi(pb)[:2] == (12, 0), sesi(pb)
    e_sari = entity(pb, 8)
    assert e_sari and 104 <= e_sari[1] <= 136 and e_sari[2] == 72, e_sari
    assert len(sprite_sari_raka(pb, 0)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-06-Interior-Kedai.png")
    T.hold(pb, ["b", "up"], 120)
    assert T.posisi(pb)[1] >= 88, f"menembus counter/Sari {T.posisi(pb)}"
    dialog(pb, 84, "Sari pagi", "Screenshot-HMGBC-Tahap7-07-Dialog-Sari.png")
    assert hati(pb, SARI)[0] == 5
    for sisi in ("timur", "barat", "utara"):
        posisi_sisi(pb, 0, sisi)
        assert tawaran_sari(pb, True, f"Sari sisi {sisi} batal") == 10
    posisi_sisi(pb, 0, "selatan")
    set_uang(pb, 500)
    stok = pb.memory[0xB8D8]
    assert tawaran_sari(pb, False, "Sari jual wortel",
                        "Screenshot-HMGBC-Tahap7-08-Sari-Jual-Wortel.png") == 7
    assert uang(pb) == 300 and pb.memory[0xB8D8] == stok + 1
    assert 0x50 in [pb.memory[0xB8F8 + i] for i in range(3)]
    set_uang(pb, 50)
    assert tawaran_sari(pb, False, "Sari uang kurang") == 8
    assert uang(pb) == 50 and pb.memory[0xB8D8] == stok + 1
    keluar_interior(pb, 0, "CGB")
    shot(pb, "Screenshot-HMGBC-Tahap7-09-Keluar-Kedai.png")

    # Toko bunga/alat/restoran pusat + transaksi asli.
    set_waktu(pb, 10, 0); set_uang(pb, 2000)
    masuk_interior(pb, 1, "CGB"); ke_ngobrol(pb, 1)
    e = entity(pb, 0); assert 56 <= e[1] <= 88 and e[2] == 72, e and len(sprite_entity(pb, 0)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-10-Interior-Bunga.png")
    T.hold(pb, ["b", "up"], 120); assert T.posisi(pb)[1] >= 88
    tes_sisi_penjaga(pb, 1, "CGB")
    dialog(pb, 85, "Rani selatan", "Screenshot-HMGBC-Tahap7-11-Dialog-Rani.png")
    beli_bunga(pb, "toko bunga Rani", "Screenshot-HMGBC-Tahap7-12-TokoBunga-Asli.png")
    balik_pusat_dari_toko(pb, "bunga")

    set_waktu(pb, 10, 0); set_uang(pb, 2000)
    pb.memory[0xB8AD] = 0
    masuk_interior(pb, 2, "CGB"); ke_ngobrol(pb, 2)
    e = entity(pb, 1); assert 152 <= e[1] <= 184 and e[2] == 72, e and len(sprite_entity(pb, 1)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-13-Interior-Alat.png")
    T.hold(pb, ["b", "up"], 120); assert T.posisi(pb)[1] >= 88
    tes_sisi_penjaga(pb, 2, "CGB")
    dialog(pb, 86, "Dimas selatan", "Screenshot-HMGBC-Tahap7-14-Dialog-Dimas.png")
    beli_fixed(pb, 23, 5, "toko alat Dimas Brush", 800,
               "Screenshot-HMGBC-Tahap7-15-TokoAlat-Asli.png")
    assert pb.memory[0xB8AD] == 1, "Brush flag B8AD harus 1"
    balik_pusat_dari_toko(pb, "alat")

    set_waktu(pb, 10, 0); set_uang(pb, 2000); pb.memory[T.STAMINA] = 50
    masuk_interior(pb, 3, "CGB"); ke_ngobrol(pb, 3)
    e = entity(pb, 2); assert 104 <= e[1] <= 136 and e[2] == 72, e and len(sprite_entity(pb, 2)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-16-Interior-Restoran.png")
    jalan(pb, x=72, label="restoran kolom counter")
    T.hold(pb, ["b", "up"], 120); assert T.posisi(pb)[1] >= 88
    jalan(pb, x=120, label="restoran balik ngobrol")
    tes_sisi_penjaga(pb, 3, "CGB")
    dialog(pb, 87, "Bimo selatan", "Screenshot-HMGBC-Tahap7-17-Dialog-Bimo.png")
    beli_fixed(pb, 24, 6, "restoran Bimo Cake", 300,
               "Screenshot-HMGBC-Tahap7-18-Restoran-Asli.png")
    assert pb.memory[T.STAMINA] == 75, f"stamina Cake {pb.memory[T.STAMINA]} != 75"
    balik_pusat_dari_toko(pb, "restoran")

    # Pintu district/kolam/gudang regresi + landing.
    set_waktu(pb, 10, 0)
    ke_district(pb, 10, "regresi"); shot(pb, "Screenshot-HMGBC-Tahap7-19-Utara.png")
    balik_pusat_district(pb, 10, "regresi")
    ke_district(pb, 11, "regresi"); shot(pb, "Screenshot-HMGBC-Tahap7-20-Barat.png")
    balik_pusat_district(pb, 11, "regresi")
    jalan(pb, y=176, label="kolam jalan"); jalan(pb, x=208, label="kolam pintu")
    warp(pb, "right", 9, "pusat -> kolam")
    shot(pb, "Screenshot-HMGBC-Tahap7-21-Kolam.png")
    jalan(pb, x=32, label="kolam pulang")
    warp(pb, "left", 8, "kolam -> pusat")
    assert T.posisi(pb) == (208, 176)
    jalan(pb, x=120, tol=2, label="gudang kolom"); jalan(pb, y=208, label="gudang pintu")
    warp(pb, "down", 5, "pusat -> gudang")
    pb.stop(save=False)
    print("TES PUSAT TAHAP 7 LULUS")


def tes_district():
    from pyboy import PyBoy
    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T5.ke_pusat(pb)
    set_waktu(pb, 10, 0)
    # Barat dulu: Darto cow feed, Nadia gereja.
    ke_district(pb, 11, "CGB")
    assert sesi(pb)[1] == 0xFF and not hadir(pb), (sesi(pb), hadir(pb))
    shot(pb, "Screenshot-HMGBC-Tahap7-22-Barat-Plaza.png")
    set_uang(pb, 5000); pb.memory[0xB8C0] = 0
    masuk_interior(pb, 6, "CGB"); ke_ngobrol(pb, 6)
    e = entity(pb, 6); assert 104 <= e[1] <= 136 and e[2] == 72, e and len(sprite_entity(pb, 6)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-23-Interior-Hewan.png")
    T.hold(pb, ["b", "up"], 120); assert T.posisi(pb)[1] >= 88
    tes_sisi_penjaga(pb, 6, "CGB")
    dialog(pb, 96, "Darto selatan", "Screenshot-HMGBC-Tahap7-24-Dialog-Darto.png")
    beli_fixed(pb, 25, 7, "toko hewan Darto Cow Feed", 700,
               "Screenshot-HMGBC-Tahap7-25-TokoHewan-Asli.png", geser=2)
    assert pb.memory[0xB8C0] == 1 and pb.memory[0xB946] == 12
    balik_pusat_dari_toko(pb, "hewan")
    set_waktu(pb, 10, 0); ke_district(pb, 11, "CGB")
    pb.memory[0xB8D1] = 1; pb.memory[T.STAMINA] = 50
    masuk_interior(pb, 7, "CGB"); ke_ngobrol(pb, 7)
    e = entity(pb, 7); assert 104 <= e[1] <= 136 and e[2] == 56, e and len(sprite_entity(pb, 7)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-26-Interior-Gereja.png")
    T.hold(pb, ["b", "up"], 120); assert T.posisi(pb)[1] >= 72
    tes_sisi_penjaga(pb, 7, "CGB")
    dialog(pb, 97, "Nadia selatan", "Screenshot-HMGBC-Tahap7-27-Dialog-Nadia.png")
    gereja(pb, "gereja Nadia", "Screenshot-HMGBC-Tahap7-28-Gereja-Asli.png")
    balik_pusat_dari_toko(pb, "gereja")

    # Utara pagi: Raka y120 + Lala y136, dialog sisi, Raka toko.
    set_waktu(pb, 10, 0); ke_district(pb, 10, "CGB")
    assert sesi(pb)[:2] == (10, 1), sesi(pb)
    e_raka, e_lala = entity(pb, 9), entity(pb, 4)
    assert e_raka and 72 <= e_raka[1] <= 168 and 88 <= e_raka[2] <= 104, e_raka
    assert e_lala and 64 <= e_lala[1] <= 104 and 120 <= e_lala[2] <= 152 \
        and e_lala[6] == 0, e_lala
    shot(pb, "Screenshot-HMGBC-Tahap7-29-Utara-Raka-Lala.png")
    for sisi in ("selatan", "utara", "timur", "barat"):
        dialog_berkeliaran(pb, 4, 94, "Lala siang", sisi,
                           nama_shot="Screenshot-HMGBC-Tahap7-30-Dialog-Lala-Siang.png" if sisi == "selatan" else None)
    assert pb.memory[0xC0A7] == 10, "Lala siang tidak boleh membuka bar jus"
    dialog_sesi(pb, 91, "Raka pagi pertama", "utara", batal_warp=True)
    assert hati(pb, RAKA)[0] == 5
    for sisi in ("timur", "barat", "utara", "selatan"):
        dialog_sesi(pb, 91, "Raka pagi", sisi, batal_warp=True)
    set_uang(pb, 5000); pb.memory[0xB8C1] = 0
    dialog_sesi(pb, 91, "Raka buka toko hewan", "selatan")
    beli_fixed(pb, 25, 7, "kios Raka Chicken Feed", 500,
               "Screenshot-HMGBC-Tahap7-31-Raka-TokoHewan.png", geser=2)
    assert pb.memory[0xB8C1] == 1 and pb.memory[0xB947] == 12
    balik_pusat_dari_toko(pb, "Raka")

    # Tukang kayu Beni.
    set_waktu(pb, 10, 0); ke_district(pb, 10, "CGB")
    set_uang(pb, 5000)
    material = pb.memory[0xB938] | (pb.memory[0xB939] << 8)
    for _ in range(200):
        raka = entity(pb, 9)
        if not raka or raka[1] < 120:
            break
        T.tick(pb, 30)
    masuk_interior(pb, 5, "CGB"); ke_ngobrol(pb, 5)
    e = entity(pb, 5); assert 56 <= e[1] <= 88 and e[2] == 72, e and len(sprite_entity(pb, 5)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-32-Interior-Kayu.png")
    T.hold(pb, ["b", "up"], 120); assert T.posisi(pb)[1] >= 88
    tes_sisi_penjaga(pb, 5, "CGB")
    dialog(pb, 95, "Beni selatan", "Screenshot-HMGBC-Tahap7-33-Dialog-Beni.png")
    beli_fixed(pb, 22, 3, "tukang kayu Beni Material", 500,
               "Screenshot-HMGBC-Tahap7-34-TukangKayu-Asli.png")
    assert (pb.memory[0xB938] | (pb.memory[0xB939] << 8)) == material + 50
    balik_pusat_dari_toko(pb, "kayu")

    # Bar jus malam, termasuk landing keluar district.
    set_waktu(pb, 19, 0); ke_district(pb, 10, "malam")
    assert not hadir(pb) and sesi(pb)[1] == 0xFF, (hadir(pb), sesi(pb))
    set_uang(pb, 5000); pb.memory[T.STAMINA] = 40
    masuk_interior(pb, 4, "malam"); ke_ngobrol(pb, 4)
    e = entity(pb, 4); assert 152 <= e[1] <= 184 and e[2] == 72, e and len(sprite_entity(pb, 4)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-35-Interior-BarJus.png")
    T.hold(pb, ["b", "up"], 120); assert T.posisi(pb)[1] >= 88
    tes_sisi_penjaga(pb, 4, "malam")
    dialog(pb, 94, "Lala malam", "Screenshot-HMGBC-Tahap7-36-Dialog-Lala-Malam.png")
    beli_fixed(pb, 21, 2, "bar jus Lala Orange Juice", 300,
               "Screenshot-HMGBC-Tahap7-37-BarJus-Asli.png")
    assert pb.memory[T.STAMINA] == 90, f"stamina jus {pb.memory[T.STAMINA]} != 90"
    balik_pusat_dari_toko(pb, "jus")
    # Keluar interior district tanpa toko: landing persis.
    set_waktu(pb, 19, 0); ke_district(pb, 10, "landing")
    masuk_interior(pb, 4, "landing"); keluar_interior(pb, 4, "landing")
    shot(pb, "Screenshot-HMGBC-Tahap7-38-Keluar-BarJus.png")
    masuk_interior(pb, 5, "landing malam"); assert not hadir(pb)
    keluar_interior(pb, 5, "landing")
    balik_pusat_district(pb, 10, "landing")
    set_waktu(pb, 10, 0); ke_district(pb, 11, "landing")
    masuk_interior(pb, 6, "landing"); keluar_interior(pb, 6, "landing")
    masuk_interior(pb, 7, "landing"); keluar_interior(pb, 7, "landing")
    shot(pb, "Screenshot-HMGBC-Tahap7-39-Keluar-Gereja.png")
    balik_pusat_district(pb, 11, "landing")
    pb.stop(save=False)
    print("TES DISTRICT TAHAP 7 LULUS")


def tes_jadwal():
    from pyboy import PyBoy
    pb = PyBoy(str(MOD_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T5.ke_pusat(pb)
    # Dini hari: semua pulang, Lala tidak hadir sebelum 06.
    set_waktu(pb, 5, 0)
    assert not hadir(pb) and sesi(pb)[1] == 0xFF, (hadir(pb), sesi(pb))
    ke_district(pb, 10, "dini")
    assert not hadir(pb) and sesi(pb)[1] == 0xFF, (hadir(pb), sesi(pb))
    shot(pb, "Screenshot-HMGBC-Tahap7-40-Utara-Dini.png")
    balik_pusat_district(pb, 10, "dini")
    # Pagi weekday: Tia pusat, Sari kedai, Raka utara, Lala utara.
    set_waktu(pb, 10, 0)
    assert entity(pb, 3) and sesi(pb)[1] == 0xFF
    masuk_interior(pb, 0, "jadwal pagi"); assert sesi(pb)[1] == 0
    keluar_interior(pb, 0, "jadwal pagi")
    ke_district(pb, 10, "jadwal pagi")
    assert sesi(pb)[1] == 1 and entity(pb, 4)
    balik_pusat_district(pb, 10, "jadwal pagi")
    # Siang: Sari pusat y120 + Tia y152, Raka barat.
    set_waktu(pb, 13, 0)
    assert sesi(pb)[1] == 0 and 104 <= sesi(pb)[4] <= 120 and entity(pb, 3)
    jalan(pb, y=176, label="siang selatan"); jalan(pb, x=120, label="siang tengah")
    T.tick(pb, 90)
    assert len(sprite_sari_raka(pb, 0)) == 6 and len(sprite_entity(pb, 3)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-41-Siang-Sari-Tia.png")
    dialog_sesi(pb, 84, "Sari siang", "utara")
    ke_district(pb, 11, "jadwal siang")
    assert sesi(pb)[1] == 1 and 88 <= sesi(pb)[4] <= 104
    dialog_sesi(pb, 91, "Raka siang")
    balik_pusat_district(pb, 11, "jadwal siang")
    # Malam: pusat/kedai/toko kosong, bar jus buka.
    set_waktu(pb, 19, 0)
    assert not hadir(pb) and sesi(pb)[1] == 0xFF
    masuk_interior(pb, 0, "malam"); assert not hadir(pb) and sesi(pb)[1] == 0xFF
    ke_ngobrol(pb, 0); T.press(pb, "a", 8, 60)
    assert pb.memory[0xCB52] == 0xFF, "kedai malam dialog hantu"
    shot(pb, "Screenshot-HMGBC-Tahap7-42-Kedai-Malam.png")
    keluar_interior(pb, 0, "malam")
    masuk_interior(pb, 1, "malam"); assert not hadir(pb)
    ke_ngobrol(pb, 1); T.hold(pb, ["b", "up"], 120)
    assert T.posisi(pb)[1] >= 88, "counter bunga malam harus tetap solid"
    T.press(pb, "a", 8, 60); assert pb.memory[0xCB52] == 0xFF
    keluar_interior(pb, 1, "malam")
    ke_district(pb, 10, "malam")
    masuk_interior(pb, 4, "malam"); assert entity(pb, 4)
    keluar_interior(pb, 4, "malam")
    balik_pusat_district(pb, 10, "malam")
    # Minggu: penjaga libur berkeliaran dialog tutup, gereja buka.
    set_waktu(pb, 10, 6)
    e_rani = entity(pb, 0)
    assert entity(pb, 3) and 88 <= e_rani[2] <= 104 and e_rani[5] == 88 and e_rani[6] == 0, e_rani
    assert sesi(pb)[1] == 1 and 120 <= sesi(pb)[4] <= 136
    jalan(pb, y=176, label="Minggu selatan"); jalan(pb, x=120, label="Minggu tengah")
    T.tick(pb, 90); shot(pb, "Screenshot-HMGBC-Tahap7-43-Minggu-Pusat.png")
    dialog_berkeliaran(pb, 0, 88, "Rani Minggu libur", "selatan",
                       nama_shot="Screenshot-HMGBC-Tahap7-44-Dialog-Tutup.png")
    dialog_berkeliaran(pb, 0, 88, "Rani Minggu libur lagi", "utara")
    masuk_interior(pb, 1, "Minggu"); assert not hadir(pb)
    ke_ngobrol(pb, 1); T.hold(pb, ["b", "up"], 120)
    assert T.posisi(pb)[1] >= 88, "counter bunga Minggu tetap solid"
    T.press(pb, "a", 8, 60); assert pb.memory[0xCB52] == 0xFF
    shot(pb, "Screenshot-HMGBC-Tahap7-45-Bunga-Minggu-Kosong.png")
    keluar_interior(pb, 1, "Minggu")
    ke_district(pb, 10, "Minggu")
    set_waktu(pb, 10, 6)
    for _ in range(120):
        if entity(pb, 5) and entity(pb, 2):
            break
        T.tick(pb, 5)
    print(f"Minggu utara hadir={hadir(pb)} jam={pb.memory[0xB882]} tgl={pb.memory[0xB883]}")
    assert entity(pb, 4) and 88 <= entity(pb, 5)[2] <= 104 and 168 <= entity(pb, 2)[2] <= 184, hadir(pb)
    assert all(entity(pb, i)[5] == 88 and entity(pb, i)[6] == 0 for i in (5, 2))
    shot(pb, "Screenshot-HMGBC-Tahap7-46-Minggu-Utara.png")
    dialog_berkeliaran(pb, 5, 88, "Beni Minggu libur", "selatan")
    dialog_berkeliaran(pb, 2, 88, "Bimo Minggu libur", "utara")
    masuk_interior(pb, 4, "Minggu siang"); assert not hadir(pb)
    keluar_interior(pb, 4, "Minggu")
    balik_pusat_district(pb, 10, "Minggu")
    ke_district(pb, 11, "Minggu")
    set_waktu(pb, 10, 6)
    assert 88 <= entity(pb, 1)[2] <= 104 and 152 <= entity(pb, 6)[2] <= 168
    assert sesi(pb)[1] == 0 and 120 <= sesi(pb)[4] <= 136
    shot(pb, "Screenshot-HMGBC-Tahap7-47-Minggu-Barat.png")
    dialog_berkeliaran(pb, 1, 88, "Dimas Minggu libur", "selatan")
    dialog_berkeliaran(pb, 6, 88, "Darto Minggu libur", "utara")
    masuk_interior(pb, 7, "Minggu"); ke_ngobrol(pb, 7)
    assert entity(pb, 7), "gereja Minggu harus buka"
    shot(pb, "Screenshot-HMGBC-Tahap7-48-Gereja-Minggu.png")
    dialog(pb, 97, "Nadia Minggu", batal_warp=True)
    keluar_interior(pb, 7, "Minggu")
    balik_pusat_district(pb, 11, "Minggu")
    # Minggu malam bar jus tetap buka.
    set_waktu(pb, 19, 6); ke_district(pb, 10, "Minggu malam")
    masuk_interior(pb, 4, "Minggu malam"); assert entity(pb, 4)
    keluar_interior(pb, 4, "Minggu malam")
    balik_pusat_district(pb, 10, "Minggu malam")
    pb.stop(save=False)
    print("TES JADWAL TAHAP 7 LULUS")


def tes_dmg():
    from pyboy import PyBoy
    pb = PyBoy(str(MOD_ROM), window="null", cgb=False)
    pb.set_emulation_speed(0)
    T5.ke_pusat(pb)
    set_waktu(pb, 10, 0)
    jalan(pb, y=176, label="DMG selatan"); jalan(pb, x=120, label="DMG tengah")
    T.tick(pb, 180)
    assert entity(pb, 3) and len(sprite_dmg(pb, 3)) == 6 and len(T5.pemain_kota(pb)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-DMG-01-Pusat-Tia.png")
    dialog_berkeliaran(pb, 3, 90, "Tia DMG", "selatan",
                       nama_shot="Screenshot-HMGBC-Tahap7-DMG-02-Dialog-Tia.png")
    masuk_interior(pb, 0, "DMG"); ke_ngobrol(pb, 0); T.tick(pb, 180)
    assert len(sprite_dmg(pb, 8)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-DMG-03-Kedai-Sari.png")
    dialog(pb, 84, "Sari DMG")
    set_uang(pb, 500)
    assert tawaran_sari(pb, False, "Sari jual DMG") == 7
    assert uang(pb) == 300
    keluar_interior(pb, 0, "DMG")
    set_uang(pb, 2000)
    masuk_interior(pb, 1, "DMG"); ke_ngobrol(pb, 1); T.tick(pb, 180)
    assert len(sprite_dmg(pb, 0)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-DMG-04-Bunga-Rani.png")
    dialog(pb, 85, "Rani DMG")
    beli_bunga(pb, "toko bunga DMG", "Screenshot-HMGBC-Tahap7-DMG-05-TokoBunga.png")
    balik_pusat_dari_toko(pb, "DMG bunga")
    set_waktu(pb, 10, 0); ke_district(pb, 10, "DMG")
    assert entity(pb, 4) and sesi(pb)[1] == 1
    shot(pb, "Screenshot-HMGBC-Tahap7-DMG-06-Utara.png")
    masuk_interior(pb, 5, "DMG"); ke_ngobrol(pb, 5); T.tick(pb, 180)
    assert len(sprite_dmg(pb, 5)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-DMG-07-Kayu-Beni.png")
    dialog(pb, 95, "Beni DMG", batal_warp=True)
    keluar_interior(pb, 5, "DMG")
    balik_pusat_district(pb, 10, "DMG")
    ke_district(pb, 11, "DMG")
    masuk_interior(pb, 7, "DMG"); ke_ngobrol(pb, 7); T.tick(pb, 180)
    assert len(sprite_dmg(pb, 7)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-DMG-08-Gereja-Nadia.png")
    dialog(pb, 97, "Nadia DMG", batal_warp=True)
    keluar_interior(pb, 7, "DMG")
    balik_pusat_district(pb, 11, "DMG")
    set_waktu(pb, 19, 0); ke_district(pb, 10, "DMG malam")
    masuk_interior(pb, 4, "DMG malam"); ke_ngobrol(pb, 4); T.tick(pb, 180)
    assert len(sprite_dmg(pb, 4)) == 6
    shot(pb, "Screenshot-HMGBC-Tahap7-DMG-09-BarJus-Lala.png")
    dialog(pb, 94, "Lala DMG", batal_warp=True)
    keluar_interior(pb, 4, "DMG malam")
    balik_pusat_district(pb, 10, "DMG malam")
    pb.stop(save=False)
    print("TES DMG TAHAP 7 LULUS")


def buat_rom(pilihan, tujuan):
    hasil = T.ROM.read_bytes()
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
    rom = buat_rom((True, True, True, True), TMP_ROM)
    print(f"ROM gabungan tahap7 lokal MD5 {md5(rom)}")
    T5.VIDEO = YOUR_FILES / "Video-Tes-HMGBC-Tahap7-Kota.mp4"
    pb = PyBoy(str(TMP_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    rekam = T5.Rekam(pb)
    aktif, hitung = [False], [0]
    tick_asli = T.tick

    def tick_rekam(pb_, n=1):
        for _ in range(n):
            pb_.tick(); hitung[0] += 1
            if aktif[0] and hitung[0] % 2 == 0:
                rekam.frame()
    T.tick = tick_rekam
    try:
        T.new_game(pb); T.keluar_rumah(pb); T.tick(pb, 90)
        tunggu_sprite(pb, lambda p: len(bar(p)) == 6 and len(npc_cgb(p)) == 6
                      and len(hati_cgb(p)) == 1 and len(pemain(p)) == 6,
                      "farm gabungan tahap7")
        shot(pb, "Screenshot-HMGBC-Tahap7-Gabungan-01-Farm.png")
        assert jalan(pb, y=336, label="farm NPC baris")
        assert jalan(pb, x=152, label="farm NPC kolom")
        assert jalan(pb, y=320, label="farm NPC dekat")
        T.press(pb, "a", 8, 40)
        assert pb.memory[0xCB52] == 11
        T.tick(pb, 110); shot(pb, "Screenshot-HMGBC-Tahap7-Gabungan-02-Dialog-Farm.png")
        tutup_dialog(pb, "dialog farm gabungan")
        assert jalan(pb, x=120, label="farm balik")
        assert jalan(pb, y=304, label="farm rumah")
        T.ke_gudang_alat(pb)
        warp(pb, "up", 8, "gabungan gudang -> pusat")
        set_waktu(pb, 10, 0)
        rekam.segmen("Kota tuntas tahap 7", "Pusat: Tia berkeliaran, papan kota, kedai Sari.")
        aktif[0] = True
        for _ in range(40):
            if T.posisi(pb)[1] <= 176:
                break
            T.hold(pb, ["b", "up"], 30)
        jalan(pb, x=120, label="gabungan tengah")
        T.tick(pb, 120)
        tunggu_sprite(pb, lambda p: len(bar(p)) == 6 and len(sprite_entity(p, 3)) == 6 and len(pemain(p)) == 6, "pusat gabungan")
        shot(pb, "Screenshot-HMGBC-Tahap7-Gabungan-03-Pusat-Tia.png")
        dialog_berkeliaran(pb, 3, 90, "Tia gabungan", "selatan")
        masuk_interior(pb, 0, "gabungan"); ke_ngobrol(pb, 0); T.tick(pb, 90)
        assert len(bar(pb)) == 6 and len(sprite_sari_raka(pb, 0)) == 6 and entity(pb, 8)
        shot(pb, "Screenshot-HMGBC-Tahap7-Gabungan-04-Kedai-Sari.png")
        dialog(pb, 84, "Sari gabungan",
               "Screenshot-HMGBC-Tahap7-Gabungan-05-Dialog-Sari.png")
        keluar_interior(pb, 0, "gabungan")
        rekam.segmen("District utara berfungsi", "Raka + Lala berkeliaran, bangunan bisa dimasuki.")
        ke_district(pb, 10, "gabungan")
        jalan(pb, y=176, label="gabungan utara jalan"); jalan(pb, x=120, label="gabungan utara tengah")
        T.tick(pb, 120)
        assert len(bar(pb)) == 6 and len(sprite_entity(pb, 4)) == 6
        assert len(sprite_sari_raka(pb, 1)) == 6 and len(pemain(pb)) == 6
        shot(pb, "Screenshot-HMGBC-Tahap7-Gabungan-06-Utara-Raka-Lala.png")
        masuk_interior(pb, 5, "gabungan"); ke_ngobrol(pb, 5); T.tick(pb, 90)
        assert len(bar(pb)) == 6 and len(sprite_entity(pb, 5)) == 6
        shot(pb, "Screenshot-HMGBC-Tahap7-Gabungan-07-Kayu-Beni.png")
        dialog(pb, 95, "Beni gabungan", batal_warp=True)
        keluar_interior(pb, 5, "gabungan")
        balik_pusat_district(pb, 10, "gabungan")
        rekam.segmen("District barat + gereja", "Interior khas, NPC solid, landing pintu tepat.")
        ke_district(pb, 11, "gabungan")
        masuk_interior(pb, 7, "gabungan"); ke_ngobrol(pb, 7); T.tick(pb, 90)
        assert len(bar(pb)) == 6 and len(sprite_entity(pb, 7)) == 6
        shot(pb, "Screenshot-HMGBC-Tahap7-Gabungan-08-Gereja-Nadia.png")
        dialog(pb, 97, "Nadia gabungan", batal_warp=True)
        keluar_interior(pb, 7, "gabungan")
        balik_pusat_district(pb, 11, "gabungan")
        T.tick(pb, 120)
    finally:
        T.tick = tick_asli
        rekam.tutup()
        pb.stop(save=False)
    print("TES GABUNGAN TAHAP 7 LULUS")


def tes_audit():
    from pyboy import PyBoy
    for cgb, tujuan in ((True, STATE), (False, STATE_DMG)):
        pb = PyBoy(str(MOD_ROM), window="null", cgb=cgb)
        pb.set_emulation_speed(0)
        T.new_game(pb); T.keluar_rumah(pb); T.tick(pb, 90)
        with open(tujuan, "wb") as f:
            pb.save_state(f)
        pb.stop(save=False)
    hasil = []
    for pilihan in itertools.product([False, True], repeat=4):
        buat_rom(pilihan, AUDIT_ROM)
        for cgb in (True, False):
            pb = PyBoy(str(AUDIT_ROM), window="null", cgb=cgb)
            pb.set_emulation_speed(0)
            if not pilihan[0] and not pilihan[2] and not pilihan[3]:
                # Savestate mod tidak valid di ROM tanpa dispatcher:
                # boot new game asli buat kombinasi ini.
                T.new_game(pb); T.keluar_rumah(pb)
            else:
                with open(STATE if cgb else STATE_DMG, "rb") as f:
                    pb.load_state(f)
                pb.memory[0xC000:0xC0A0] = bytes(160)
            T.tick(pb, 180)
            mode = pb.memory[0xC0A7]
            bar_n = len(bar(pb)) if cgb else -1
            npc_n = len(npc_cgb(pb)) if cgb else len(npc_dmg(pb))
            pemain_n = len(pemain(pb))
            tia_n = -1
            if pilihan[3]:
                set_waktu(pb, 10, 0)
                T.ke_gudang_alat(pb)
                warp(pb, "up", 8, "audit gudang -> pusat")
                jalan_ok = bool(jalan(pb, y=176, label="audit pusat"))
                jalan(pb, x=120, label="audit tengah")
                T.tick(pb, 180)
                tia_n = len(sprite_entity(pb, 3)) if cgb else len(sprite_dmg(pb, 3))
            else:
                pos0 = T.posisi(pb)
                for arah in ("left", "down", "right", "up"):
                    T.hold(pb, ["b", arah], 90)
                    if T.posisi(pb) != pos0:
                        break
                jalan_ok = T.posisi(pb) != pos0
            label = "".join("1" if p else "0" for p in pilihan)
            ok = (mode == 1 and jalan_ok and pemain_n == 6
                  and (not cgb or bar_n == (6 if pilihan[0] else 0))
                  and npc_n == (6 if pilihan[2] else 0)
                  and (not pilihan[3] or tia_n == 6))
            hasil.append(ok)
            print(f"toggle HUD/teks/NPC/kota={label} {'CGB' if cgb else 'DMG'}: "
                  f"mode={mode} jalan={jalan_ok} bar={bar_n} npc={npc_n} tia={tia_n} pemain={pemain_n} {'OK' if ok else 'GAGAL'}")
            pb.stop(save=False)
    assert all(hasil), "ada kombinasi toggle tahap7 gagal"
    print(f"audit toggle tahap7: {sum(hasil)}/32 OK")

    # Dialog spam + tidur/simpan/reboot dengan hati/uang/stok.
    buat_rom((True, True, True, True), TMP_ROM)
    pb = PyBoy(str(TMP_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.new_game(pb); T.keluar_rumah(pb)
    T.ke_gudang_alat(pb); warp(pb, "up", 8, "audit gudang -> pusat")
    set_waktu(pb, 10, 0); set_uang(pb, 777)
    masuk_interior(pb, 0, "audit"); ke_ngobrol(pb, 0)
    for _ in range(120):       # tunggu transisi jadwal selesai
        e = entity(pb, 8)
        if e and e[11] != 3:
            break
        T.tick(pb, 30)
    jalan(pb, y=104, tol=2, label="audit counter Sari")
    T.hold(pb, ["up"], 8)
    for _ in range(6):
        if pb.memory[0xCB52] == 84:
            break
        T.press(pb, "a", 8, 60)
    assert pb.memory[0xCB52] == 84, \
        f"Sari audit dialog {pb.memory[0xCB52]} hadir={hadir(pb)}"
    tutup_dialog(pb, "Sari audit")
    assert tawaran_sari(pb, False, "Sari beli audit") == 7
    assert uang(pb) == 577 and pb.memory[0xB8D8] == 1
    T.press(pb, "a", 8, 40)
    assert pb.memory[0xCB52] == 92
    # Left/right/start/select memang memilih/mengonfirmasi
    # dialog pilihan asli, jadi spam aman: B + atas/bawah.
    for tombol in ("up", "down"):
        T.press(pb, tombol, 8, 40)
        assert pb.memory[0xCB52] in (92, 0xFF), f"spam {tombol} mengubah dialog {pb.memory[0xCB52]}"
    T.press(pb, "a", 8, 40)      # halaman pilihan tawaran
    T.tick(pb, 110)
    T.press(pb, "right", 8, 40)  # pilih "tidak"
    T.press(pb, "a", 8, 40)
    T.tick(pb, 110)
    tutup_dialog(pb, "dialog spam audit")
    assert pb.memory[0xC0A7] == 12 and uang(pb) == 577, f"spam akhir mode={pb.memory[0xC0A7]} uang={uang(pb)} pos={T.posisi(pb)} dialog={pb.memory[0xCB52]}"
    shot(pb, "Screenshot-HMGBC-Tahap7-Audit-Dialog-Spam.png")
    keluar_interior(pb, 0, "audit")
    jalan(pb, x=120, tol=2, label="audit gudang kolom")
    jalan(pb, y=208, label="audit gudang pintu")
    warp(pb, "down", 5, "audit pusat -> gudang")
    T.hold(pb, ["down"], 200); T.tick(pb, 120)
    assert pb.memory[0xC0A7] == 1
    jalan(pb, x=328, label="audit farm 1"); jalan(pb, y=365, label="audit farm 2")
    jalan(pb, x=296, label="audit farm 3"); jalan(pb, y=381, label="audit farm 4")
    jalan(pb, x=184, label="audit farm 5"); jalan(pb, x=120, label="audit farm 6")
    jalan(pb, y=304, tol=2, label="audit depan rumah")
    T.hold(pb, ["b", "up"], 160); T.tick(pb, 120)
    assert pb.memory[0xC0A7] == 2, f"audit rumah mode {pb.memory[0xC0A7]}"
    T.goto(pb, y=80); T.goto(pb, x=56); T.goto(pb, y=64)
    T.hold(pb, ["left"], 8)
    T.press(pb, "a", 8, 90); T.press(pb, "a", 8, 120); T.tick(pb, 300)
    print(f"bangun audit: tgl-1={pb.memory[0xB883]} jam={pb.memory[T.JAM]} uang={uang(pb)} sari={hati(pb, SARI)}")
    assert pb.memory[0xB883] == 1 and uang(pb) == 577
    assert hati(pb, SARI)[0] == 5 and pb.memory[0xB8D8] == 1
    shot(pb, "Screenshot-HMGBC-Tahap7-Audit-Bangun.png")
    pb.stop(save=True)
    pb = PyBoy(str(TMP_ROM), window="null", cgb=True)
    pb.set_emulation_speed(0)
    T.tick(pb, 1800); T.press(pb, "start", 8, 140); T.tick(pb, 180)
    print(f"reboot audit: mode={pb.memory[0xC0A7]} tgl-1={pb.memory[0xB883]} uang={uang(pb)} sari={hati(pb, SARI)}")
    assert pb.memory[0xC0A7] in (1, 2)
    assert pb.memory[0xB883] == 1 and uang(pb) == 577
    assert hati(pb, SARI)[0] == 5 and pb.memory[0xB8D8] == 1
    shot(pb, "Screenshot-HMGBC-Tahap7-Audit-Reboot.png")
    pb.stop(save=False)
    print("TES AUDIT TAHAP 7 LULUS")


def kontak():
    from PIL import Image, ImageDraw, ImageFont
    nama = [
        "Screenshot-HMGBC-Tahap7-02-Tia-Plaza.png",
        "Screenshot-HMGBC-Tahap7-06-Interior-Kedai.png",
        "Screenshot-HMGBC-Tahap7-10-Interior-Bunga.png",
        "Screenshot-HMGBC-Tahap7-13-Interior-Alat.png",
        "Screenshot-HMGBC-Tahap7-16-Interior-Restoran.png",
        "Screenshot-HMGBC-Tahap7-35-Interior-BarJus.png",
        "Screenshot-HMGBC-Tahap7-32-Interior-Kayu.png",
        "Screenshot-HMGBC-Tahap7-23-Interior-Hewan.png",
        "Screenshot-HMGBC-Tahap7-26-Interior-Gereja.png",
        "Screenshot-HMGBC-Tahap7-29-Utara-Raka-Lala.png",
        "Screenshot-HMGBC-Tahap7-43-Minggu-Pusat.png",
        "Screenshot-HMGBC-Tahap7-Gabungan-06-Utara-Raka-Lala.png",
        "Screenshot-HMGBC-Tahap7-Jalan-Tia-Kanan.png",
        "Screenshot-HMGBC-Tahap7-Jalan-Tia-Bawah.png",
        "Screenshot-HMGBC-Tahap7-Jalan-Tia-Kiri.png",
        "Screenshot-HMGBC-Tahap7-Jalan-Tia-Atas.png",
    ]
    gambar = [(n, Image.open(YOUR_FILES / n).convert("RGB"))
              for n in nama if (YOUR_FILES / n).exists()]
    assert gambar, "screenshot kontak tahap7 tidak ada"
    w, h, kolom = 320, 288, 4
    baris = (len(gambar) + kolom - 1) // kolom
    kanvas = Image.new("RGB", (kolom * w, 34 + baris * (h + 24)), (24, 24, 28))
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    kecil = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    d = ImageDraw.Draw(kanvas)
    d.text((10, 6), "Kota tuntas tahap 7 — tes emulator berskrip", font=font, fill=(255, 255, 255))
    for i, (n, g) in enumerate(gambar):
        x, y = (i % kolom) * w, 34 + (i // kolom) * (h + 24)
        d.text((x + 6, y + 4), n.replace("Screenshot-HMGBC-Tahap7-", ""), font=kecil, fill=(255, 255, 255))
        kanvas.paste(g.resize((w, h), 0), (x, y + 24))
    p = YOUR_FILES / "Kontak-Tahap7-Kota.png"
    kanvas.save(p)
    print(f"kontak {p.name} {len(gambar)} screenshot")


def main():
    assert MOD_ROM.exists(), "jalankan tools/build_patch_kota_uji.py dulu"
    T.shot = lambda pb, name, scale=4: None
    sesi = sys.argv[1:] or ["jalan", "pusat", "district", "jadwal", "dmg", "gabungan", "audit", "kontak"]
    if "jalan" in sesi:
        tes_jalan()
    if "pusat" in sesi:
        tes_pusat()
    if "district" in sesi:
        tes_district()
    if "jadwal" in sesi:
        tes_jadwal()
    if "dmg" in sesi:
        tes_dmg()
    if "gabungan" in sesi:
        tes_gabungan()
    if "audit" in sesi:
        tes_audit()
    if "kontak" in sesi:
        kontak()
    print("SEMUA TES KOTA TAHAP 7 LULUS")


if __name__ == "__main__":
    main()
