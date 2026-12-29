#!/usr/bin/env python3
"""Tes integrasi final Harvest Moon GBC tahap 7 (acuan FoMT).

Gabungan 9 IPS urutan final + urutan acak, overlap audit,
NPC farm jalan kaki antar jadwal + bonus ulang tahun ala
FoMT, pasangan/anak jalan di rumah, matriks toggle kelompok
utama CGB+DMG, video NPC jalan 4 arah, kontak screenshot.
Seed memori dinyatakan di kode; gerak/dialog lewat tombol
dan jam game. ROM/save pengguna tidak didistribusikan.
Jalankan: .venv/bin/python tools/tes_tahap7_final.py [bagian]
Bagian: audit farm keluarga toggle video kontak
"""
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tes_emulator as T
import tes_tahap5_kota as T5
from build_mod_teks import terapkan_ips, md5

YOUR_FILES = Path.home() / "workspace/your_files"
IPS_FINAL = ("Mod-HMGBC-TeksIndonesia.ips",
             "Mod-HMGBC-HUDStamina.ips",
             "Mod-HMGBC-FondasiNPCUji.ips",
             "Mod-HMGBC-KotaTahap7.ips",
             "Mod-HMGBC-Nikah.ips",
             "Mod-HMGBC-Kambing.ips",
             "Mod-HMGBC-TasNumpuk.ips",
             "Mod-HMGBC-FestivalBunga.ips",
             "Mod-HMGBC-SnapshotPeternak.ips")
ROM_FINAL = Path("/tmp/hm-gbc-tahap7-final.gbc")
shot, oam = T5.shot, T5.oam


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
    return bytes(rom)


def parse_ips(data):
    i, out = 5, {}
    while data[i:i + 3] != b"EOF":
        off = int.from_bytes(data[i:i + 3], "big")
        ln = int.from_bytes(data[i + 3:i + 5], "big")
        i += 5
        if ln == 0:
            rle = int.from_bytes(data[i:i + 2], "big")
            val = data[i + 2]
            i += 3
            for k in range(rle):
                out[off + k] = val
        else:
            for k in range(ln):
                out[off + k] = data[i + k]
            i += ln
    return out


def tes_audit():
    semua = {n: parse_ips((YOUR_FILES / n).read_bytes())
             for n in IPS_FINAL}
    for a, b in itertools.combinations(IPS_FINAL, 2):
        beda = sorted(k for k in set(semua[a]) & set(semua[b])
                      if semua[a][k] != semua[b][k])
        # Beda yang diizinkan: checksum + label kambing vs teks
        # (kambing dipasang sesudah teks supaya label menang).
        luar = [k for k in beda if k not in (0x014E, 0x014F)
                and not ("Kambing" in a + b
                         and "TeksIndonesia" in a + b)]
        assert not luar, (a, b, [hex(x) for x in luar[:8]])
    print("overlap 9 IPS: hanya dispatcher/trampoline identik, "
          "checksum, label kambing vs teks")
    urutan = [IPS_FINAL,
              (IPS_FINAL[0],) + tuple(reversed(IPS_FINAL[1:])),
              (IPS_FINAL[0], IPS_FINAL[4], IPS_FINAL[8],
               IPS_FINAL[2], IPS_FINAL[6], IPS_FINAL[1],
               IPS_FINAL[7], IPS_FINAL[3], IPS_FINAL[5])]
    roms = [buat_rom(u, Path(f"/tmp/hm-gbc-final-urut{i}.gbc"))
            for i, u in enumerate(urutan)]
    assert roms[0] == roms[1] == roms[2], "urutan pasang beda hasil"
    print(f"3 urutan pasang ROM sama MD5 {md5(roms[0])}")
    buat_rom(IPS_FINAL, ROM_FINAL)
    print("TES AUDIT FINAL LULUS")


def boot_final(cgb=True):
    from pyboy import PyBoy
    if not ROM_FINAL.exists():
        buat_rom(IPS_FINAL, ROM_FINAL)
    pb = PyBoy(str(ROM_FINAL), window="null", cgb=cgb)
    pb.set_emulation_speed(0)
    T.shot = lambda pb_, name, scale=4: None
    T.new_game(pb)
    T.keluar_rumah(pb)
    T.tick(pb, 120)
    return pb


def npc_farm(pb):
    return tuple(pb.memory[0xCEF7:0xCF00])  # x,y,ada,jadwal,?,set,muat,arah,fase


def tes_farm():
    pb = boot_final(True)
    x0, y0 = npc_farm(pb)[:2]
    print(f"NPC farm pagi pos=({x0},{y0}) state={npc_farm(pb)}")
    assert npc_farm(pb)[2] == 1 and (x0, y0) != (0, 0)
    shot(pb, "Screenshot-HMGBC-Tahap7Final-01-NpcFarm-Pagi.png")
    # Siang: NPC jalan kaki ke pos timur, fase/arah berubah.
    pb.memory[T.JAM] = 13
    arah_terlihat, fase_terlihat = set(), set()
    for _ in range(340):
        T.tick(pb, 7)
        arah_terlihat.add(npc_farm(pb)[7])
        fase_terlihat.add(npc_farm(pb)[8])
        if npc_farm(pb)[:2] == (216, 64):
            break
    print(f"NPC farm siang pos={npc_farm(pb)[:2]} "
          f"arah={sorted(arah_terlihat)} fase={sorted(fase_terlihat)}")
    assert npc_farm(pb)[:2] == (216, 64), npc_farm(pb)
    assert len(fase_terlihat) >= 2, "fase kaki tidak berganti"
    shot(pb, "Screenshot-HMGBC-Tahap7Final-02-NpcFarm-Siang.png")
    # Malam: pulang jalan kaki lalu hilang (pemain minggir).
    T.goto(pb, y=368)
    T.goto(pb, x=184)
    pb.memory[T.JAM] = 20
    for _ in range(120):
        T.tick(pb, 30)
        if npc_farm(pb)[2] == 0:
            break
    print(f"NPC farm malam ada={npc_farm(pb)[2]} pos={npc_farm(pb)[:2]}")
    assert npc_farm(pb)[2] == 0
    # Bonus ulang tahun ala FoMT: 14 Semi hadiah favorit
    # +15 dan bonus ultah +10 (hati awal disemai 10).
    pb.memory[T.JAM] = 8
    pb.memory[0xB884] = 0          # musim Semi
    pb.memory[0xB883] = 13         # tanggal 14
    # Pemain disemai ke utara ladang supaya tidak menghalangi
    # rute Minggu NPC lewat celah pagar.
    pb.memory[0xC606] = 152
    pb.memory[0xC607] = 0
    pb.memory[0xC608] = 64
    pb.memory[0xC609] = 1
    # 14 Semi jatuh Minggu: NPC di pos selatan pagar.
    for _ in range(300):
        T.tick(pb, 30)
        if npc_farm(pb)[2] == 1 and npc_farm(pb)[:2] == (112, 128):
            break
    print(f"NPC Minggu {npc_farm(pb)} pemain={T.posisi(pb)}")
    assert npc_farm(pb)[:2] == (112, 128), npc_farm(pb)
    assert T.goto(pb, y=336) and T.goto(pb, x=112, tol=8) \
        and T.goto(pb, y=384, tol=8), T.posisi(pb)
    pb.memory[0xBA60] = 10         # poin hati
    pb.memory[0xBA65] = 0          # flag harian bersih
    pb.memory[0xB8F8] = 0x50       # benih wortel favorit
    pb.memory[0xB8FB] = 0
    T.press(pb, "b", 8, 60)
    print(f"ultah NPC: dialog={pb.memory[0xCB52]} "
          f"hati={pb.memory[0xBA60]}")
    assert pb.memory[0xCB52] == 11
    assert pb.memory[0xBA60] >= 35, pb.memory[0xBA60]
    shot(pb, "Screenshot-HMGBC-Tahap7Final-03-UltahNpc.png")
    pb.stop(save=False)
    print("TES FARM FINAL LULUS")


def tes_keluarga():
    pb = boot_final(True)
    # Seed nikah + anak besar buat bukti jalan rumah.
    pb.memory[0xBA80] = 1
    pb.memory[0xBA81] = 0x4E
    pb.memory[0xBA88] = 2          # anak besar
    pb.memory[T.JAM] = 8
    assert T.goto(pb, y=336, tol=2) and T.goto(pb, x=120, tol=2)
    T5.warp(pb, "up", 2, "final masuk rumah")
    T.tick(pb, 240)
    sesi = lambda: tuple(pb.memory[0xCFE0:0xCFE0 + 16])
    print(f"keluarga pagi sesi={sesi()}")
    assert sesi()[2] == 1 and sesi()[5] == 1
    shot(pb, "Screenshot-HMGBC-Tahap7Final-04-Keluarga-Pagi.png")
    # Pasangan jalan pagi -> siang, anak berkeliaran.
    anak_awal = sesi()[6:8]
    pb.memory[T.JAM] = 13
    for _ in range(80):
        T.tick(pb, 30)
        if sesi()[3:5] == (104, 128):
            break
    print(f"keluarga siang sesi={sesi()}")
    assert sesi()[3:5] == (104, 128), sesi()
    pb.memory[0xB881] = 8          # menit: target anak berganti
    for _ in range(80):
        T.tick(pb, 30)
        if sesi()[6:8] != anak_awal:
            break
    print(f"anak berkeliaran {anak_awal} -> {sesi()[6:8]}")
    assert sesi()[6:8] != anak_awal
    shot(pb, "Screenshot-HMGBC-Tahap7Final-05-Keluarga-Siang.png")
    pb.stop(save=False)
    print("TES KELUARGA FINAL LULUS")


def tes_toggle():
    from pyboy import PyBoy
    kelompok = [IPS_FINAL[1], IPS_FINAL[0], IPS_FINAL[2],
                IPS_FINAL[3]]      # HUD, teks, NPC farm, kota
    lulus = 0
    for pilihan in itertools.product([False, True], repeat=4):
        ips = [k for k, p in zip(kelompok, pilihan) if p]
        # Kambing tidak ikut matriks ini; urutan bebas.
        rom = Path("/tmp/hm-gbc-final-toggle.gbc")
        buat_rom(ips, rom)
        for cgb in (True, False):
            pb = PyBoy(str(rom), window="null", cgb=cgb)
            pb.set_emulation_speed(0)
            T.tick(pb, 900)
            assert pb.memory[0xFF40] & 0x80, "LCD mati/crash"
            pb.stop(save=False)
            lulus += 1
    # Tiap fitur sendiri + gabungan penuh, CGB+DMG boot title.
    for nama in IPS_FINAL[4:]:
        rom = Path("/tmp/hm-gbc-final-toggle.gbc")
        buat_rom([IPS_FINAL[0], nama], rom)
        for cgb in (True, False):
            pb = PyBoy(str(rom), window="null", cgb=cgb)
            pb.set_emulation_speed(0)
            T.tick(pb, 900)
            assert pb.memory[0xFF40] & 0x80
            pb.stop(save=False)
            lulus += 1
    print(f"matriks toggle boot: {lulus} kombinasi OK "
          f"(16 kelompok utama + 5 fitur, CGB+DMG)")
    print("TES TOGGLE FINAL LULUS")


def tes_video():
    pb = boot_final(True)
    T5.VIDEO = YOUR_FILES / "Video-Tes-HMGBC-Tahap7-NPC-Jalan-4Arah.mp4"
    rekam = T5.Rekam(pb)
    hitung = [0]
    tick_asli = T.tick

    def tick_rekam(pb_, n=1):
        for _ in range(n):
            pb_.tick()
            hitung[0] += 1
            if hitung[0] % 2 == 0:
                rekam.frame()

    T.tick = tick_rekam
    try:
        rekam.segmen("NPC farm jalan 4 arah (input berskrip)",
                     "Pagi diam menoleh, siang jalan ke timur, "
                     "malam pulang ke rumah.")
        T.tick(pb, 180)
        pb.memory[T.JAM] = 13
        for _ in range(60):
            T.tick(pb, 30)
            if npc_farm(pb)[:2] == (216, 64):
                break
        T.tick(pb, 120)
        pb.memory[T.JAM] = 20
        for _ in range(90):
            T.tick(pb, 30)
            if npc_farm(pb)[2] == 0:
                break
        rekam.segmen("Pasangan + anak jalan di rumah",
                     "Status keluarga disemai buat video singkat; "
                     "pasangan jalan antar pos, anak berkeliaran.")
        pb.memory[0xBA80] = 1
        pb.memory[0xBA81] = 0x4E
        pb.memory[0xBA88] = 2
        pb.memory[T.JAM] = 8
        T.goto(pb, y=336, tol=2)
        T.goto(pb, x=120, tol=2)
        T5.warp(pb, "up", 2, "video masuk rumah")
        T.tick(pb, 240)
        pb.memory[T.JAM] = 13
        T.tick(pb, 900)
        pb.memory[T.JAM] = 20
        T.tick(pb, 900)
    finally:
        T.tick = tick_asli
        rekam.tutup()
        pb.stop(save=False)
    print("TES VIDEO JALAN 4 ARAH LULUS")


def kontak():
    from PIL import Image, ImageDraw, ImageFont
    pola = ["Screenshot-HMGBC-Tahap7Final-*.png",
            "Screenshot-HMGBC-Tahap7-0[1-9]*.png",
            "Screenshot-HMGBC-Nikah-*.png",
            "Screenshot-HMGBC-Tahap7D-Gabungan*.png"]
    nama = []
    for p in pola:
        nama += sorted(x.name for x in YOUR_FILES.glob(p))
    nama = nama[:16]
    gambar = [(n, Image.open(YOUR_FILES / n).convert("RGB"))
              for n in nama]
    assert len(gambar) >= 8, gambar
    w, h, kolom = 320, 288, 4
    baris = (len(gambar) + kolom - 1) // kolom
    kanvas = Image.new("RGB", (kolom * w, baris * (h + 28)),
                       (24, 24, 28))
    font = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    d = ImageDraw.Draw(kanvas)
    d.text((10, 4), "Tahap 7 final — tes emulator berskrip",
           font=font, fill=(255, 255, 255))
    for i, (n, g) in enumerate(gambar):
        x, y = (i % kolom) * w, (i // kolom) * (h + 28) + 28
        kanvas.paste(g.resize((w, h), 0), (x, y))
    p = YOUR_FILES / "Kontak-Tahap7-Final.png"
    kanvas.save(p)
    print(f"kontak {p.name} {len(gambar)} screenshot")


def main():
    bagian = sys.argv[1:] or ["audit", "farm", "keluarga",
                              "toggle", "video", "kontak"]
    if "audit" in bagian:
        tes_audit()
    if "farm" in bagian:
        tes_farm()
    if "keluarga" in bagian:
        tes_keluarga()
    if "toggle" in bagian:
        tes_toggle()
    if "video" in bagian:
        tes_video()
    if "kontak" in bagian:
        kontak()
    print("SEMUA TES TAHAP 7 FINAL LULUS")


if __name__ == "__main__":
    main()
