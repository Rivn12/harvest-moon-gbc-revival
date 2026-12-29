# Laporan Tes HM GBC — Perbaikan Bug + Kota Rumah Aset Asli

Tanggal: 29 Desember 2026. Emulator PyBoy, input berskrip.
ROM asli pengguna hanya dipakai lokal; yang dibagikan IPS,
laporan, screenshot, video, dan zip proyek tanpa ROM/save/APK.

## Yang diperbaiki

### NPC rumah jalan samping nempel tembok

Tiga sebab ketemu dan diperbaiki:

1. Target malam pasangan lama (72,72) ada di dalam lemari,
   dan rute jalan menyamping dulu di y88 sepanjang perapian,
   jadi kelihatan nempel tembok/furniture. Sekarang target
   di lantai bebas dan jalan menyamping hanya lewat jalur
   tengah ruangan (y104–120): turun/naik dulu ke tengah,
   menyamping, baru ke target.
2. Byte arah menoleh tertimpa `pop bc`, arah jadi 104/72
   bukan 0–15. Urutan pop diperbaiki, arah/fase dan posisi
   basi divalidasi.
3. Offset tile set samping `set*128` meluber di register
   8-bit, jadi sprite depan tampil saat jalan samping.
   Byte tinggi sekarang `set>>1`. Bug yang sama di NPC
   farm ikut diperbaiki.

Pasangan dan anak tetap jalan 4 arah (kiri, kanan, depan,
belakang) dengan animasi kaki dan profil samping asli.

### Bug/glitch lain dari audit menyeluruh

- Dialog Sari/Raka mati total: far-call pengecek NPC
  terdekat masih bank 31 padahal kodenya sudah pindah
  bank 10. Sekarang dialog Sari/Raka hidup lagi, termasuk
  rute audit dialog spam yang dulu belum lulus.
- Temp append tahap 6 menimpa state NPC farm
  (`$CEF7–$CEFA`); dipindah ke temp kota transient.
- NPC farm sesudah nikah berhenti total di jadwal, gerak,
  dan dialog. Dulu badannya tak terlihat tapi tetap bisa
  didorong dan diajak dialog.
- Temp baris gambar keluarga dipisah dari penghitung
  refresh tile, jadi refresh tile keluarga tidak kelaparan.
- Scan NPC pesaing dialog menolak entri hadir basi dari
  area lain.
- Rute interior Bimo/Beni/Nadia digeser menghindari
  meja/altar.
- Kotak dialog rumah dipersempit; bayi diam dekat
  perapian, tidak menghalangi jalur ke kasur dan tidak
  merebut dialog pengumuman pasangan.

## Desain kota baru: rumah aset game asli

Bangunan district pusat (mode 8), utara (mode 10), dan
barat (mode 11) sekarang bentuk rumah farm asli HM GBC:
atap merah, jendela, pintu kayu diagonal, dinding kayu,
dengan palet atap/dinding farm. Tile aslinya (AB/AC/AD/BC,
7C/4C/4D, 69/6A/6B/7B, B5/B6/B9/7D) ditanam runtime
8 byte/frame ke slot bangunan lama dan diverifikasi
tandanya, jadi tidak ada gambar baru yang digambar tangan.
Kios jadi rumah kecil atap merah. Interior mode 12 tetap
memuat tile aslinya sendiri dan palet kota dipulihkan,
jadi rak/meja interior tidak berubah. DMG juga tampil
bentuk rumah yang sama dalam monokrom.

Bukti visual: `Kontak-HMGBC-Perbaikan-KotaRumah.png` dan
`Video-Tes-HMGBC-Perbaikan-KotaRumah.mp4` (42 detik:
pasangan jalan di rumah, lalu pusat kota rumah asli).

## Hasil tes emulator

- `tes_nikah.py utama dmg audit`: LULUS semua.
- `tes_tahap7_final.py audit keluarga toggle`: LULUS,
  matriks toggle 42 kombinasi CGB+DMG.
- `tes_tahap7_kota.py jalan`: LULUS (NPC 4 arah).
- `tes_tahap7_kota.py pusat`: LULUS.
- `tes_tahap7_kota.py district`: LULUS.
- `tes_tahap7_kota.py dmg`: LULUS.
- `tes_tahap7_kota.py audit`: LULUS (toggle 32/32,
  dialog spam Sari, tidur/simpan/reboot).
- `tes_fitur_pendukung.py`: LULUS semua.
- `tes_tahap7_kota.py jadwal`: berjalan sampai segmen
  Minggu pusat tanpa assertion gagal, tapi melebihi
  batas waktu sesi tes 15 menit, jadi belum dinyatakan
  lulus penuh.
- `tes_tahap7_kota.py gabungan`: rute tesnya sendiri
  sempat tersangkut NPC solid di spawn; perbaikan rute
  tes sedang diverifikasi, belum dinyatakan lulus.

## IPS yang berubah

Pasang teks Indonesia dulu, lalu IPS lain; kambing
sesudah teks. Kota tahap 7 dipasang terakhir.

- `Mod-HMGBC-FondasiNPCUji.ips` MD5
  `c654720222417596eb95bb587b13cfde`
- `Mod-HMGBC-KotaTahap7.ips` MD5
  `ebc0715fb842f54f9e2a9ea7b2c7c2e4`
- `Mod-HMGBC-Nikah.ips` MD5
  `53f67ad0af6cf2bf3c691479af2d7ec1`

IPS lain tidak berubah dari tahap 7 final.

## Batas jujur

- Belum dites di HP/hardware asli.
- NPC kota masih bisa berhenti kalau pemain berdiri lama
  tepat di rutenya (belum ada timer minggir).
- Solid NPC kota masih satu kolom grid; sprite yang tidak
  sejajar grid bisa menembus sebagian.
- Dialog NPC masih bisa dari belakang counter dalam zona
  dialog; belum syarat hadap/line-of-sight.
- Snapshot belum menyimpan sub-area interior.
- Rumah kota memakai bentuk rumah farm yang sama untuk
  semua bangunan; belum variasi warna atap per toko.
