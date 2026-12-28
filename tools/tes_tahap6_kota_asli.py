#!/usr/bin/env python3
"""Tes kota asli tahap 6 jalur A di PyBoy (ROM asli, input berskrip).

Rute: new game -> farm -> kota mode 19 (node awal, arah, jam tutup/buka)
-> Flower Shop (beli benih pakai input jumlah) -> Tool Shop (audit bug
Sprinkler/Water Can) -> Juice Bar malam -> Church (+organ via SELECT)
-> Animal Shop (beli ayam) -> Carpenter (material) -> Restaurant (cake)
-> Exit kota pukul 16.00 (jam maju + shipping) -> savestate di memori,
muat ulang, cek state utuh.

Seed khusus tes (dinyatakan jujur, bukan gameplay murni): jam SRAM
B882, uang B8EF-B8F1, flag sprinkler B898 + tanggal event BA3B-BA3D,
flag organ B8D1, 40 sel rumput grid A800, akumulator shipping B93D/B93E. Semua transaksi,
warp, dan dialog dijalankan game sendiri lewat tombol.

ROM pribadi pengguna, tidak didistribusikan; savestate hanya di RAM
proses ini. Screenshot + kontak ke ~/workspace/your_files/.
Jalankan: .venv/bin/python tools/tes_tahap6_kota_asli.py
"""
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T

YOUR_FILES = Path.home() / "workspace/your_files"
SHOTS = []
HASIL = []


def catat(nama, ok, detail=""):
    HASIL.append((nama, bool(ok), detail))
    print(f"[{'LULUS' if ok else 'GAGAL'}] {nama} {detail}")
    assert ok, f"{nama}: {detail}"


def shot(pb, nama):
    p = YOUR_FILES / f"Screenshot-HMGBC-Tahap6-{nama}.png"
    pb.screen.image.convert("RGB").resize((480, 432), 0).save(p)
    SHOTS.append((nama, p))
    print(f"shot {p.name} mode={pb.memory[0xC0A7]} node={pb.memory[0xCD2A]}")
    return p


def mode(pb):
    return pb.memory[0xC0A7]


def node(pb):
    return pb.memory[0xCD2A]


def uang(pb):
    m = pb.memory
    return m[0xB8EF] | m[0xB8F0] << 8 | m[0xB8F1] << 16


def set_uang(pb, v):
    pb.memory[0xB8EF] = v & 0xFF
    pb.memory[0xB8F0] = (v >> 8) & 0xFF
    pb.memory[0xB8F1] = (v >> 16) & 0xFF


def set_jam(pb, jam, menit4=0):
    pb.memory[0xB882] = jam
    pb.memory[0xB881] = menit4
    pb.memory[0xB880] = 0


def tekan(pb, btn, n=1, wait=90):
    for _ in range(n):
        T.press(pb, btn, 8, wait)


def ke_node(pb, target):
    for _ in range(16):
        if node(pb) == target:
            return
        T.press(pb, "left", 8, 45)  # Left/Down = node berikutnya
    raise AssertionError(f"node {node(pb)} != {target}")


def masuk(pb, target_node, target_mode, nama):
    ke_node(pb, target_node)
    tekan(pb, "a", 1, 180)
    catat(f"masuk {nama}", mode(pb) == target_mode,
          f"mode={mode(pb)} node={node(pb)}")
    tekan(pb, "a", 1, 120)  # lewati sapaan -> menu


def keluar_toko(pb, nama, node_asal):
    # B berulang: menu -> pamit -> warp. A jangan dipakai di sini,
    # bisa membeli item berikutnya bila B pertama tertelan WaitFrames.
    for _ in range(14):
        if mode(pb) == 19:
            break
        tekan(pb, "b", 1, 170)
    T.tick(pb, 120)
    catat(f"keluar {nama} ke node sama",
          mode(pb) == 19 and node(pb) == node_asal,
          f"mode={mode(pb)} node={node(pb)}")


def tunggu_uang(pb, target, maks=8):
    for _ in range(maks):
        if uang(pb) == target:
            return
        tekan(pb, "a", 1, 110)


def kontak():
    from PIL import Image, ImageDraw
    cols, w, h, label_h = 4, 480, 432, 28
    rows = (len(SHOTS) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * (h + label_h)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for i, (nama, p) in enumerate(SHOTS):
        x, y = (i % cols) * w, (i // cols) * (h + label_h)
        sheet.paste(Image.open(p), (x, y + label_h))
        d.text((x + 8, y + 7), nama, fill=(255, 255, 255))
    out = YOUR_FILES / "Screenshot-HMGBC-Tahap6-Kontak-Kota.png"
    sheet.save(out)
    print("kontak", out)
    return out


def main():
    T.shot = lambda pb, name, scale=4: None
    pb = T.boot()
    T.new_game(pb)
    T.keluar_rumah(pb)
    set_jam(pb, 10)
    assert T.goto(pb, y=400)
    for _ in range(40):
        T.hold(pb, ["b", "left"], 30)
        if mode(pb) == 19:
            break
    T.tick(pb, 150)
    catat("masuk kota mode 19", mode(pb) == 19, f"mode={mode(pb)}")
    catat("node awal kota = 0 Exit", node(pb) == 0, f"node={node(pb)}")
    shot(pb, "01-Kota-Node0-Exit")

    # Arah: Left/Down = berikutnya, Right/Up = sebelumnya (siklus +-1).
    tekan(pb, "left", 1, 60)
    catat("Left 0->1 Flower", node(pb) == 1, f"node={node(pb)}")
    shot(pb, "02-Kota-Node1-Flower")
    tekan(pb, "down", 1, 60)
    catat("Down 1->2 Juice", node(pb) == 2, f"node={node(pb)}")
    tekan(pb, "right", 1, 60)
    catat("Right 2->1", node(pb) == 1, f"node={node(pb)}")
    tekan(pb, "up", 1, 60)
    catat("Up 1->0", node(pb) == 0, f"node={node(pb)}")
    ke_node(pb, 7)
    shot(pb, "03-Kota-Node7-Animal")
    ke_node(pb, 1)

    # Jam tutup/buka Flower Shop 08.00-17.59.
    set_jam(pb, 7)
    tekan(pb, "a", 1, 120)
    catat("Flower jam 07 ditolak", mode(pb) == 19, f"mode={mode(pb)}")
    set_jam(pb, 18)
    tekan(pb, "a", 1, 120)
    catat("Flower jam 18 ditolak", mode(pb) == 19, f"mode={mode(pb)}")
    set_jam(pb, 8)
    set_uang(pb, 1000)  # seed tes
    stok_awal = pb.memory[0xB8D2]
    masuk(pb, 1, 20, "Flower Shop")
    shot(pb, "04-Flower-Menu")
    tekan(pb, "select", 1, 90)   # window uang
    shot(pb, "05-Flower-Select-Uang")
    tekan(pb, "select", 1, 90)
    # Beli Turnip: dialog 4 halaman -> input jumlah.
    tekan(pb, "a", 5, 110)
    shot(pb, "06-Flower-Input-Jumlah")
    q0 = pb.memory[0xCD93]
    tekan(pb, "left", 2, 70)
    q1 = pb.memory[0xCD93]
    tekan(pb, "right", 1, 70)
    q2 = pb.memory[0xCD93]
    catat("input jumlah Left=+, Right=-", (q0, q1, q2) == (0, 2, 1),
          f"qty {q0}->{q1}->{q2}")
    tekan(pb, "left", 1, 70)     # qty = 2
    tekan(pb, "a", 1, 140)       # konfirmasi bayar
    shot(pb, "07-Flower-Terima-Kasih")
    tekan(pb, "a", 6, 110)       # terima kasih + Water Can gratis
    catat("beli 2 Turnip 240G", uang(pb) == 760, f"uang={uang(pb)}")
    catat("stok Turnip +2", pb.memory[0xB8D2] == stok_awal + 2,
          f"stok={pb.memory[0xB8D2]}")
    catat("Water Can gratis pembelian pertama", pb.memory[0xB8AE] == 1,
          f"B8AE={pb.memory[0xB8AE]}")
    keluar_toko(pb, "Flower Shop", 1)

    # Tool Shop: audit bug Sprinkler bila punya Water Can.
    # Seed syarat sprinkler: flag event + tanggal event 10 hari lalu.
    pb.memory[0xB898] = 1
    pb.memory[0xB883] = 20            # tanggal-1 = 20 (tgl 21)
    pb.memory[0xBA3B] = 10            # event tgl-1 = 10, musim/tahun sama
    pb.memory[0xBA3C] = pb.memory[0xB884]
    pb.memory[0xBA3D] = pb.memory[0xB885]
    set_jam(pb, 10)
    set_uang(pb, 5000)
    masuk(pb, 5, 23, "Tool Shop")
    shot(pb, "08-Tool-Menu-Sprinkler")
    catat("menu Tool item pertama Sprinkler",
          pb.memory[0xCD33] >= 3, f"jumlah item={pb.memory[0xCD33]}")
    tekan(pb, "a", 3, 110)       # dialog sprinkler -> harga/pilihan
    shot(pb, "09-Tool-Sprinkler-Harga")
    tekan(pb, "a", 1, 160)       # Buy
    tekan(pb, "a", 4, 110)
    catat("beli Sprinkler 2000G", uang(pb) == 3000, f"uang={uang(pb)}")
    catat("flag Sprinkler B8AF=1", pb.memory[0xB8AF] == 1,
          f"B8AF={pb.memory[0xB8AF]}")
    catat("flag Water Can B8AE dibersihkan sesudah Sprinkler",
          pb.memory[0xB8AE] == 0, f"B8AE={pb.memory[0xB8AE]}")
    keluar_toko(pb, "Tool Shop", 5)

    # Juice Bar 18.00-23.59.
    ke_node(pb, 2)
    set_jam(pb, 17)
    tekan(pb, "a", 1, 120)
    catat("Juice jam 17 ditolak", mode(pb) == 19, f"mode={mode(pb)}")
    set_jam(pb, 18)
    masuk(pb, 2, 21, "Juice Bar")
    shot(pb, "10-Juice-Menu")
    tekan(pb, "a", 2, 110)       # Orange Juice -> pilihan
    shot(pb, "11-Juice-Pilihan")
    tunggu_uang(pb, 2700)        # A di pilihan = Buy 300G
    catat("beli Orange Juice 300G", uang(pb) == 2700, f"uang={uang(pb)}")
    keluar_toko(pb, "Juice Bar", 2)

    # Church + organ (SELECT di pilihan, seed flag B8D1).
    set_jam(pb, 10)
    pb.memory[0xB8D1] = 1
    ke_node(pb, 4)
    tekan(pb, "a", 1, 180)
    catat("masuk Church", mode(pb) == 26, f"mode={mode(pb)}")
    tekan(pb, "a", 2, 140)       # sapaan -> pilihan Pray/Fortune
    shot(pb, "12-Church-Pilihan")
    tekan(pb, "select", 1, 150)
    shot(pb, "13-Church-Organ")
    tekan(pb, "a", 4, 120)       # dialog organ -> main organ
    tekan(pb, "right", 2, 90)
    tekan(pb, "a", 1, 120)       # bunyikan nada
    shot(pb, "14-Church-Organ-Main")
    for _ in range(14):          # organ -> pilihan -> pamit -> kota
        if mode(pb) == 19:
            break
        tekan(pb, "b", 1, 170)
    T.tick(pb, 120)
    catat("keluar Church ke node 4", mode(pb) == 19 and node(pb) == 4,
          f"mode={mode(pb)} node={node(pb)}")

    # Animal Shop: beli ayam 500G (item kedua).
    set_uang(pb, 10000)
    for i in range(40):  # seed tes: 40 sel rumput dewasa (syarat >=36)
        pb.memory[0xA800 + 2 * i] = 0x40
        pb.memory[0xA801 + 2 * i] = 0x48
    masuk(pb, 7, 25, "Animal Shop")
    shot(pb, "15-Animal-Menu")
    tekan(pb, "right", 1, 90)    # item berikutnya: Buy a chicken
    tekan(pb, "a", 3, 110)
    shot(pb, "16-Animal-Beli-Ayam")
    tekan(pb, "a", 1, 160)       # Buy
    tunggu_uang(pb, 9500)
    catat("beli ayam 500G", uang(pb) == 9500, f"uang={uang(pb)}")
    ayam = [pb.memory[0xB9A7 + 12 * i] for i in range(8)]
    catat("record ayam tahap 2 ada", 2 in ayam, f"tahap ayam={ayam}")
    # Beli sapi: audit PayFixed 5000 lalu AddMoney 5000 di script.
    for i in range(60):  # seed rumput >=54 sel
        pb.memory[0xA800 + 2 * i] = 0x40
        pb.memory[0xA801 + 2 * i] = 0x48
    set_uang(pb, 10000)
    T.tick(pb, 700)              # dialog ayam selesai -> menu
    tekan(pb, "left", 1, 90)     # kembali item pertama: Buy a cow
    tekan(pb, "a", 3, 110)
    shot(pb, "16b-Animal-Beli-Sapi")
    tunggu_uang(pb, 5000, maks=6)
    for _ in range(30):          # dialog nama -> mode 29 entri nama
        if mode(pb) == 29:
            break
        tekan(pb, "a", 1, 130)
    catat("beli sapi -> entri nama mode 29", mode(pb) == 29,
          f"mode={mode(pb)} uang={uang(pb)}")
    shot(pb, "16c-Animal-Nama-Sapi")
    for _ in range(4):
        tekan(pb, "a", 1, 60)    # nama AAAA
    tekan(pb, "start", 1, 80)
    tekan(pb, "a", 1, 200)       # konfirmasi -> kembali Animal Shop
    for _ in range(12):
        if mode(pb) == 25:
            break
        tekan(pb, "a", 1, 150)
    catat("nama sapi -> kembali Animal Shop", mode(pb) == 25,
          f"mode={mode(pb)} uang={uang(pb)}")
    sapi = [pb.memory[0xB949 + 22 * i] for i in range(4)]
    catat("record sapi ada", any(s != 0xFF for s in sapi),
          f"tahap sapi={sapi} uang={uang(pb)}")
    keluar_toko(pb, "Animal Shop", 7)

    # Carpenter: beli material 50 = 500G.
    set_uang(pb, 10000)
    mat_awal = pb.memory[0xB938] | pb.memory[0xB939] << 8
    masuk(pb, 3, 22, "Carpenter")
    shot(pb, "17-Carpenter-Menu")
    tekan(pb, "a", 5, 110)
    tekan(pb, "a", 1, 160)       # Buy
    tunggu_uang(pb, 9500)
    mat = pb.memory[0xB938] | pb.memory[0xB939] << 8
    catat("beli material +50 / 500G",
          mat == mat_awal + 50 and uang(pb) == 9500,
          f"material={mat} uang={uang(pb)}")
    keluar_toko(pb, "Carpenter", 3)

    # Restaurant: beli Cake 300G.
    masuk(pb, 6, 24, "Restaurant")
    shot(pb, "18-Restaurant-Menu")
    tekan(pb, "a", 6, 110)
    tekan(pb, "a", 1, 160)       # Buy
    tunggu_uang(pb, 9200)
    catat("beli Cake 300G", uang(pb) == 9200, f"uang={uang(pb)}")
    keluar_toko(pb, "Restaurant", 6)

    # Exit kota pukul 16.00: shipping dipindah, jam maju 1 jam.
    pb.memory[0xB93D] = 123
    pb.memory[0xB93E] = 0
    set_jam(pb, 16)
    ke_node(pb, 0)
    shot(pb, "19-Kota-Exit-Jam16")
    tekan(pb, "a", 1, 240)
    T.tick(pb, 180)
    catat("Exit kota -> farm mode 1", mode(pb) == 1, f"mode={mode(pb)}")
    catat("jam maju 16->17", pb.memory[0xB882] == 17,
          f"jam={pb.memory[0xB882]}")
    # BUG asli: 09:431d memindah B93D->B8FC saat Exit jam 16, lalu
    # event farm jam 17 (01:7951) mengoleksi ulang akumulator yang
    # sudah kosong dan menimpa B8FC=0. Shipping 123 hilang, uang tetap.
    catat("BUG shipping hilang Exit kota jam 16",
          (pb.memory[0xB93D] | pb.memory[0xB93E] << 8) == 0
          and (pb.memory[0xB8FC] | pb.memory[0xB8FD] << 8) == 0
          and uang(pb) == 9200,
          f"B93D={pb.memory[0xB93D]} B8FC={pb.memory[0xB8FC]} uang={uang(pb)}")
    shot(pb, "20-Farm-Pulang-Kota")
    magic = bytes(pb.memory[0xBFF0:0xC000])
    catat("magic save utuh", magic == b"BackUp_Check!#$%",
          f"magic={magic!r}")

    # Savestate di memori saja: muat ulang, state harus sama.
    buf = io.BytesIO()
    pb.save_state(buf)
    buf.seek(0)
    pb2 = T.boot()
    pb2.load_state(buf)
    T.tick(pb2, 120)
    catat("muat ulang state: mode/uang/stok utuh",
          mode(pb2) == 1 and uang(pb2) == 9200
          and pb2.memory[0xB8D2] == stok_awal + 2,
          f"mode={mode(pb2)} uang={uang(pb2)} stok={pb2.memory[0xB8D2]}")
    pb2.stop(save=False)
    pb.stop(save=False)

    kontak()
    print(f"SEMUA TES TAHAP6 LULUS ({len(HASIL)} cek, {len(SHOTS)} screenshot)")


if __name__ == "__main__":
    main()
