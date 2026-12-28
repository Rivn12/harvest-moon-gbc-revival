#!/usr/bin/env python3
"""Suntikkan patch IPS mod ke Launcher Mod Harvest Moon GBC.

Membaca IPS HUD Stamina, IPS Teks Bahasa Indonesia + Rupiah,
IPS Fondasi NPC + Hati, dan IPS Kota Uji,
meng-encode keduanya base64, lalu menulis:
  1. HTML web  : ~/workspace/your_files/Launcher-Mod-HMGBC.html
  2. Asset APK : ~/workspace/launcher-hmgbc-android/src/main/assets/launcher.html

Kedua file berasal dari template yang sama
(hm-gbc-decomp/launcher/launcher-template.html) supaya web dan APK
tidak pernah beda isi. Jalankan ulang setiap IPS berubah.

Contoh:
  # Kedua IPS sudah ada di lokasi bawaan, sekalian build ulang APK:
  python3 tools/embed_launcher.py --build-apk

  # IPS di lokasi lain:
  python3 tools/embed_launcher.py \
      --ips-hud /path/Mod-HMGBC-HUDStamina.ips \
      --ips-teks /path/Mod-HMGBC-TeksIndonesia.ips \
      --ips-npc /path/Mod-HMGBC-FondasiNPCUji.ips \
      --ips-kota /path/Mod-HMGBC-KotaUji.ips

  # Belum ada IPS: hasilkan launcher dengan semua toggle nonaktif
  # (label MENUNGGU PATCH), untuk menyiapkan APK lebih dulu:
  python3 tools/embed_launcher.py --tanpa-ips --build-apk

ROM game tidak pernah dibaca atau disertakan oleh skrip ini.
"""
import argparse
import base64
import hashlib
import pathlib
import re
import subprocess
import sys

HOME = pathlib.Path.home()
TEMPLATE_BAWAAN = HOME / "workspace/hm-gbc-decomp/launcher/launcher-template.html"
IPS_HUD_BAWAAN = HOME / "workspace/your_files/Mod-HMGBC-HUDStamina.ips"
IPS_TEKS_BAWAAN = HOME / "workspace/your_files/Mod-HMGBC-TeksIndonesia.ips"
IPS_NPC_BAWAAN = HOME / "workspace/your_files/Mod-HMGBC-FondasiNPCUji.ips"
IPS_KOTA_BAWAAN = HOME / "workspace/your_files/Mod-HMGBC-KotaUji.ips"
HTML_BAWAAN = HOME / "workspace/your_files/Launcher-Mod-HMGBC.html"
ASSET_BAWAAN = HOME / "workspace/launcher-hmgbc-android/src/main/assets/launcher.html"
BUILD_SH = HOME / "workspace/launcher-hmgbc-android/build.sh"

# Nama konstanta di template -> placeholder yang diganti base64 IPS.
PATCH = {
    "PATCH_HUD_STAMINA_BASE64": "__PATCH_HUD_STAMINA_BASE64__",
    "PATCH_TEKS_INDONESIA_BASE64": "__PATCH_TEKS_INDONESIA_BASE64__",
    "PATCH_FONDASI_NPC_BASE64": "__PATCH_FONDASI_NPC_BASE64__",
    "PATCH_KOTA_UJI_BASE64": "__PATCH_KOTA_UJI_BASE64__",
}


def validasi_ips(data: bytes, sumber: pathlib.Path, label: str) -> None:
    if len(data) < 8 or data[:5] != b"PATCH":
        sys.exit(f"GAGAL: {sumber} bukan file IPS valid (tidak diawali 'PATCH').")
    if b"EOF" not in data[5:]:
        sys.exit(f"GAGAL: {sumber} tidak punya penanda EOF IPS.")
    # Jalan menyusuri catatan IPS untuk memastikan strukturnya utuh.
    pos = 5
    catatan = 0
    while pos < len(data):
        if data[pos:pos + 3] == b"EOF":
            pos += 3
            break
        if pos + 5 > len(data):
            sys.exit(f"GAGAL: {sumber} terpotong di catatan ke-{catatan + 1}.")
        ukuran = int.from_bytes(data[pos + 3:pos + 5], "big")
        pos += 5
        if ukuran == 0:  # RLE
            if pos + 3 > len(data):
                sys.exit(f"GAGAL: {sumber} catatan RLE terpotong.")
            pos += 3
        else:
            if pos + ukuran > len(data):
                sys.exit(f"GAGAL: {sumber} catatan ke-{catatan + 1} melebihi ukuran file.")
            pos += ukuran
        catatan += 1
    else:
        sys.exit(f"GAGAL: {sumber} berakhir tanpa EOF.")
    sisa = len(data) - pos
    if sisa not in (0, 3):
        sys.exit(f"GAGAL: {sumber} punya {sisa} byte sisa sesudah EOF (harus 0 atau 3).")
    print(f"IPS {label} valid: {catatan} catatan, {len(data)} byte, "
          f"MD5 {hashlib.md5(data).hexdigest()}")


def base64_terbungkus(data: bytes) -> str:
    teks = base64.b64encode(data).decode("ascii")
    return "\n" + "\n".join(
        teks[i:i + 76] for i in range(0, len(teks), 76)) + "\n"


def render(template: str, base64_per_patch: dict) -> str:
    html = template
    for konstanta, placeholder in PATCH.items():
        base64_ips = base64_per_patch[konstanta]
        if placeholder in html:
            html = html.replace(placeholder, base64_ips)
            continue
        # Template sudah pernah terisi: ganti isi konstanta yang lama.
        pola = re.compile(
            r"(const " + konstanta + r" = `)[A-Za-z0-9+/=\s]*(`;)")
        html, jumlah = pola.subn(
            lambda m: m.group(1) + base64_ips + m.group(2), html, count=1)
        if jumlah != 1:
            sys.exit(f"GAGAL: placeholder/konstanta {konstanta} "
                     "tidak ditemukan di template.")
    return html


def baca_patch(path: pathlib.Path, label: str) -> str:
    if not path.is_file():
        sys.exit(f"GAGAL: file IPS {label} belum ada: {path}\n"
                 "Tunggu IPS-nya jadi, atau pakai --tanpa-ips untuk "
                 "menyiapkan launcher dulu.")
    data = path.read_bytes()
    validasi_ips(data, path, label)
    return base64_terbungkus(data)


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ips-hud", dest="ips_hud", type=pathlib.Path,
                    default=IPS_HUD_BAWAAN,
                    help=f"file IPS HUD Stamina (bawaan: {IPS_HUD_BAWAAN})")
    ap.add_argument("--ips", dest="ips_hud", type=pathlib.Path,
                    default=argparse.SUPPRESS,
                    help="alias lama untuk --ips-hud")
    ap.add_argument("--ips-teks", dest="ips_teks", type=pathlib.Path,
                    default=IPS_TEKS_BAWAAN,
                    help="file IPS Teks Bahasa Indonesia + Rupiah "
                         f"(bawaan: {IPS_TEKS_BAWAAN})")
    ap.add_argument("--ips-npc", dest="ips_npc", type=pathlib.Path,
                    default=IPS_NPC_BAWAAN,
                    help=f"file IPS Fondasi NPC Uji (bawaan: {IPS_NPC_BAWAAN})")
    ap.add_argument("--ips-kota", dest="ips_kota", type=pathlib.Path,
                    default=IPS_KOTA_BAWAAN,
                    help=f"file IPS Kota Uji (bawaan: {IPS_KOTA_BAWAAN})")
    ap.add_argument("--tanpa-ips", action="store_true",
                    help="hasilkan launcher tanpa patch (semua toggle nonaktif)")
    ap.add_argument("--template", type=pathlib.Path, default=TEMPLATE_BAWAAN)
    ap.add_argument("--out-html", type=pathlib.Path, default=HTML_BAWAAN)
    ap.add_argument("--out-asset", type=pathlib.Path, default=ASSET_BAWAAN)
    ap.add_argument("--build-apk", action="store_true",
                    help="setelah embed, jalankan build.sh proyek Android")
    args = ap.parse_args()

    if not args.template.is_file():
        sys.exit(f"GAGAL: template tidak ada: {args.template}")
    template = args.template.read_text(encoding="utf-8")

    if args.tanpa_ips:
        print("Mode --tanpa-ips: semua patch dikosongkan, "
              "ketiga toggle mod akan nonaktif.")
        base64_per_patch = {konstanta: "" for konstanta in PATCH}
    else:
        base64_per_patch = {
            "PATCH_HUD_STAMINA_BASE64": baca_patch(args.ips_hud, "HUD Stamina"),
            "PATCH_TEKS_INDONESIA_BASE64": baca_patch(
                args.ips_teks, "Teks Indonesia"),
            "PATCH_FONDASI_NPC_BASE64": baca_patch(
                args.ips_npc, "Fondasi NPC + Hati"),
            "PATCH_KOTA_UJI_BASE64": baca_patch(args.ips_kota, "Kota Uji"),
        }

    html = render(template, base64_per_patch)
    for tujuan in (args.out_html, args.out_asset):
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        tujuan.write_text(html, encoding="utf-8")
        print(f"Ditulis: {tujuan} ({len(html.encode('utf-8'))} byte)")

    if args.build_apk:
        if not BUILD_SH.is_file():
            sys.exit(f"GAGAL: build.sh tidak ada: {BUILD_SH}")
        print("== Build APK ==")
        subprocess.run(["bash", str(BUILD_SH)], check=True)


if __name__ == "__main__":
    main()
