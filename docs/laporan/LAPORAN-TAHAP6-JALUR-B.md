# Laporan Decompile Harvest Moon GBC — Tahap 6 Jalur B

Kota berfungsi: empat bangunan pusat bisa dimasuki, layanan
jualan asli tersambung, NPC plaza berkeliaran, plus audit bug
menyeluruh sesuai permintaan "pokoknya liatin jika ada bug".
ROM/save pengguna tidak disertakan; yang dibagikan hanya IPS,
laporan, screenshot, dan video tes berskrip. APK tidak
dibangun di jalur ini. `docs/sistem-kota.md` tidak diubah.

## Fitur terbukti in-game

- **Empat interior pusat kota** (semua memakai ulang mode 12,
  sub-area `$CEF6` dipilih posisi pemain saat mendekati
  pintu, keluar mendarat persis di depan bangunan asal):
  kedai Sari barat laut (72,72), toko bunga Rani timur laut
  (168,72), toko alat Dimas barat daya (72,176), restoran
  Bimo tenggara (168,176). NPC diam 6 sprite bentuk
  redesain pemilik, palet OBJ 5 warna beda (teal/pink/biru/
  oranye), dialog Indonesia natural sopan 2 varian bergilir
  id pesan placeholder 84/85/86. Layout ruang keempatnya
  sama (rak/meja/karpet tahap 5); yang beda penghuni,
  dialog, dan layanannya — dinyatakan apa adanya.
- **Toko asli tersambung, bukan cuma dialog.** Ngobrol Rani
  membuka toko bunga asli mode 20, ngobrol Dimas membuka
  toko alat asli mode 23, sesudah dialog tutup (node kota
  `$CD2A` diset 1/5). Beli benih lobak di toko bunga
  terbukti: uang 500 -> 380, stok benih turnip 0 -> 1.
  Keluar toko balik kota node mode 19 lalu Exit ke farm —
  itu perilaku asli toko, bukan balik jalan bebas.
- **Transaksi restoran Bimo asli.** Makan 100G: uang SRAM
  berkurang 500 -> 400 dan stamina 50 -> 80 (AddStamina
  asli, clamp maks). Uang 50: dialog id 88, tidak dipotong.
  Stamina penuh: dialog id 89, tidak dipotong.
- **NPC kota berkeliaran: Tia** di plaza pusat, jalan
  horizontal x 88..152 y 120 (1 px per 4 frame, ping-pong,
  berhenti selama dialog), dialog id 90. Sprite utuh 6 di
  kedua ujung jalurnya, tidak terpotong tepi layar.
- **Regresi utuh:** district barat mode 11, utara mode 10,
  kolam timur mode 9, warp balik gudang mode 5, collision
  meja/rak interior dan bangunan selatan (tidak menembus).

## Cara tes

1. Terapkan `Mod-HMGBC-KotaUji.ips` ke ROM sendiri (MD5
   `498c0a50a5e5cde16127617a97ad6162`). IPS manual gabungan:
   kota diterapkan **terakhir** (dispatcher superset).
2. Dari farm masuk gudang alat, jalan utara ke pusat kota.
   Sapa Tia yang jalan di plaza dengan tombol A.
3. Masuk empat bangunan pusat dari pintunya, sapa
   penghuninya. Rani/Dimas membuka toko aslinya (jam buka
   toko asli berlaku; tes menyet jam 10). Bimo: siapkan
   uang >= 100G dan stamina belum penuh buat makan.
4. Keluar interior selalu mendarat di depan bangunan asal.

## Bukti tes emulator

`tools/tes_tahap6_kota.py` (PyBoy, input berskrip, sesi
cgb/dmg/gabungan/audit): **SEMUA TES KOTA TAHAP 6 LULUS**.

- CGB: Tia berkeliaran 88..152 + dialog + berhenti saat
  dialog; 4 interior + dialog + spawn keluar persis; beli
  benih toko bunga asli; toko alat asli + keluar; transaksi
  Bimo sukses/kurang/kenyang; collision; warp barat/utara/
  kolam/gudang dengan landing tiap pintu dicek.
- DMG: Tia + dialog, interior bunga + warp toko asli +
  keluar, transaksi Bimo, spawn keluar restoran.
- Gabungan 4 toggle urutan launcher (HUD + teks + NPC/hati
  + kota terakhir, ROM gabungan lokal MD5
  `7b54682b928f3981d707f0e74be31cb9`): farm bar/NPC/hati/
  dialog id 11, pusat Tia, kedai Sari, restoran Bimo
  transaksi — bar HUD 6 + NPC kota 6 + pemain 6 utuh,
  bersih glitch. Video `Video-Tes-HMGBC-Tahap6-Kota.mp4`
  57,6 detik berlabel input berskrip.
- Screenshot `Screenshot-HMGBC-Tahap6-*.png` + kontak
  `Kontak-Tahap6-Kota.png` dilihat sendiri: Tia ungu di
  plaza, dialog Sari/Rani/Dimas/Bimo terbaca, toko bunga
  asli portrait, gabungan HUD — bersih, karakter utuh.

## Audit bug (permintaan khusus)

Diperiksa: collision tak terlihat/jalur ketutup, dialog
tumpang tindih, glitch sprite/VBlank, warp mendarat salah
tiap pintu, NPC terpotong tepi, save/tidur/reboot, semua
kombinasi toggle HUD/teks/NPC/kota CGB+DMG.

**Bug ditemukan dan diperbaiki (1):**

- Deteksi sub-area bangunan utara selalu memilih toko bunga:
  `xor a` sesudah `cp 120` menghapus carry sebelum `jr c`,
  jadi kedai Sari tidak pernah terpilih dari pendekatan
  utara. Ketemu dari assert sub-area di tes CGB, diperbaiki
  `ld a, 0` (tidak mengubah flag), tes ulang lulus.

**Bukan bug patch (perilaku asli, diverifikasi pembanding):**

- Entitas kecil asli di plaza pusat menghalangi lane y138;
  rute tes lewat y112. Sprite Peri asli menghalangi sebagian
  lane barat/utara (sejak tahap 4/5).
- Beli di toko asli: jumlah diatur tombol kiri (panah kiri
  di layar jumlah) sesudah teks selesai; A spam saja
  berputar di deskripsi barang. Sama persis di ROM asli.
- Keluar toko asli balik kota node mode 19, bukan kota
  jalan bebas.

**Hasil audit lain:**

- Toggle: 32/32 kombinasi HUD/teks/NPC/kota x CGB/DMG dari
  savestate pusat: mode 8, jalan ke plaza bisa, bar HUD
  sesuai toggle (CGB), sprite Tia 6 hanya bila kota on,
  pemain selalu 6 — tidak ada glitch sprite/VBlank.
- Dialog spam A/B/arah/Start/Select selama dialog Sari:
  id tetap 84 sampai tutup bersih, tidak warp, tidak
  tumpang dialog kedua.
- Tidur lewat kasur: tanggal maju ke 2, stamina pulih 100,
  uang 777 utuh; save + reboot CONTINUE masuk rumah,
  tanggal/uang utuh.
- Warp landing dicek tiap pintu: 4 interior, barat, utara,
  kolam, gudang, toko bunga/alat, Exit kota node.

**Sisa risiko jujur:**

- Badan NPC kota (termasuk Tia) tidak solid, pemain bisa
  menembusnya. Collision NPC butuh grid dinamis, belum.
- Interior keempat bangunan layoutnya sama; belum ada
  dekor/tile khusus per toko, jadwal NPC, atau hati kota.
  Bangunan district utara/barat masih dummy tanpa interior.
- Toko asli mengikuti jam buka aslinya; ngobrol Rani/Dimas
  malam hari membuka toko yang mungkin tutup (dialog asli).
- Audit toggle dari savestate pusat, bukan new game penuh
  per kombinasi; rute penuh dibuktikan di kota saja CGB/DMG
  dan gabungan 4 toggle.
- Bukti dari PyBoy; hardware asli dan APK di HP asli belum
  dites di jalur ini. Launcher web belum di-embed ulang IPS
  tahap 6 di jalur ini (koordinator integrasi final).

## File deliverable

| File | Ukuran | MD5 |
|---|---:|---|
| `Mod-HMGBC-KotaUji.ips` | 5.739 byte | `c4fd1535e3d7a85917c9333e568e916a` |
| `Video-Tes-HMGBC-Tahap6-Kota.mp4` | 57,6 detik | — |
| `Kontak-Tahap6-Kota.png` | ringkasan 8 screenshot | — |
| `Screenshot-HMGBC-Tahap6-*.png` | CGB + DMG + gabungan + audit | — |

Sumber: `asm/src/mod_kota_uji.asm`,
`asm/src/dialog_kota.inc` (generator
`tools/gen_dialog_kota.py`, 7 id pesan 84-90), builder
`tools/build_patch_kota_uji.py`, tes
`tools/tes_tahap6_kota.py`, docs `docs/keliling-map.md`
bagian tahap 6. ROM mod lokal MD5
`0805db00de5c2fedb6d31a70d2b81dea`, 4.944 byte berubah,
diff hanya wilayah izin builder, IPS terverifikasi =
ROM mod persis. Stream LZ pusat tilemap 249/452 (4 pintu),
district/interior sama tahap 5.
