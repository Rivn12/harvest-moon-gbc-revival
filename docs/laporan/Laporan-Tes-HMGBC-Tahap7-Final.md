# Laporan Tes Harvest Moon GBC Tahap 7 Final

Integrasi final dengan acuan mekanisme *Harvest Moon:
Friends of Mineral Town* (FoMT), ditiru sebatas yang muat
mesin Game Boy Color. Ini bukan FoMT penuh dan tidak
mengklaim setara. ROM pengguna tidak disertakan; mod
dikirim sebagai IPS untuk ROM pengguna sendiri. Tidak ada
APK launcher yang dibuat atau dikirim pada tahap ini.

## Urutan pasang IPS final

Pasang teks Indonesia dulu, sesudah itu urutan bebas.
Kambing harus sesudah teks supaya label kambing menang
atas label sapi. Dispatcher v4 identik byte-per-byte di
semua IPS mod; overlap antar-IPS hanya byte identik itu,
global checksum, dan label kambing terhadap teks. Tiga
urutan pasang berbeda terbukti menghasilkan ROM gabungan
sama, MD5 `9f833c822904fe134c8e9e9391aee9b6` (ROM lokal
tes, tidak didistribusikan).

| IPS | Byte | MD5 |
|---|---:|---|
| Mod-HMGBC-TeksIndonesia.ips | 56.405 | `8d7b3b40380acb1c5ac70d31091e36e9` |
| Mod-HMGBC-HUDStamina.ips | 976 | `ff65d2ee829244a82f5eab1bd39e2fff` |
| Mod-HMGBC-FondasiNPCUji.ips | 4.922 | `536647cd392dbff3768c93811d14a0c8` |
| Mod-HMGBC-KotaTahap7.ips | 23.629 | `7bac91cfbd899412cc1e8d9d7e81beee` |
| Mod-HMGBC-Nikah.ips | 5.383 | `49d66b3b6a04d479da4e24db25055238` |
| Mod-HMGBC-Kambing.ips | 1.489 | `0ea14f81a397e83976fb5ceba0e58aeb` |
| Mod-HMGBC-TasNumpuk.ips | 1.201 | `b677f988459d649c38efc315bbfb66af` |
| Mod-HMGBC-FestivalBunga.ips | 1.148 | `ed556bd04f87f806e1c8a56bb6af0680` |
| Mod-HMGBC-SnapshotPeternak.ips | 909 | `9b088eb48e37d7414422dcafaf0abd16` |

## NPC jalan seperti karakter pemain

- NPC farm redesain berbandana merah: sprite depan memakai
  redesain pengguna persis, arah belakang/samping konsisten.
  Pagi di timur rumah, siang jalan ke timur, Minggu jalan
  lewat celah pagar ke selatan, malam pulang jalan kaki
  lalu hilang. Fase kaki 0-3 terbukti berganti.
- Pasangan jalan antar pos pagi/siang/malam di rumah;
  anak bayi diam, anak besar berkeliaran empat titik.
- NPC kota Sari, Rani, Dimas, Bimo, Tia, Raka, Lala, Beni,
  Darto, Nadia: rute waypoint, penjaga mondar-mandir,
  transisi jadwal jalan kaki, interior khas.
- Semua NPC di atas animasi kiri, kanan, depan/bawah,
  belakang/atas, menoleh ke pemain saat diam, berhenti
  saat dialog atau pemain menghalangi, badan solid tanpa
  collision tak terlihat yang tertinggal di save.

Bukti: `Video-Tes-HMGBC-Tahap7-NPC-Jalan-4Arah.mp4`
(91 detik, input berskrip, seed keluarga dinyatakan di
video/skrip) dan `Kontak-Tahap7-Final.png` yang sudah
dilihat sendiri: NPC farm, dialog ultah, pasangan+anak
di rumah, Tia dan Sari di kota tampil utuh.

## Tabel FoMT vs adaptasi GBC

| Mekanisme FoMT | Adaptasi tahap 7 | Belum muat / beda |
|---|---|---|
| Jadwal NPC jalan antar lokasi, pulang malam | Rute waypoint farm/kota/rumah, jam dan hari Minggu | Cuaca belum mengubah rute |
| Toko jam buka/tutup, hari libur | Dialog tutup/libur, papan kota, toko asli mode 20-26 | Stok toko asli, bukan dinamis |
| Hati bertahap, hadiah favorit/suka/netral/benci | Poin 0-100, level, +15/+10/+5/+3, obat -3, alat ditolak | Hati penuh hanya NPC utama |
| Ngobrol harian, event hati, ultah bonus | +5 sekali sehari, event pertama, hadiah 14 Semi +10 ekstra | Event belum banyak cabang |
| Lamaran hati merah, bulu biru, upacara gereja | Hati >= 90, slot kosong, upacara dialog, gereja Nadia ada | Belum item bulu biru/cutscene gereja |
| Pasangan di rumah, dialog waktu | Pos pagi/siang/malam, dialog waktu, hadiah sesudah nikah | Dialog musim terbatas |
| Hamil, anak tumbuh | Hamil hari ke-2, lahir +3 hari, besar umur 7 hari | Sprite bayi/besar sama |
| Festival musiman | Festival Bunga 15 Semi, hadiah benih lobak setahun sekali | Belum kalender penuh/minigame |
| Stamina + fatigue | HUD bar stamina permanen | Fatigue terpisah belum ada |
| Hewan hati/produk kualitas | Kambing mesin sapi: label, susu kambing, tanduk, dialog kandang | Reskin jujur, bukan hewan baru |
| Interior khas, dialog status | 8 interior, dialog hati/jadwal/status | Dialog cuaca terbatas |

## Tes yang lulus

- `tools/tes_tahap7_final.py audit farm keluarga toggle
  video kontak`: overlap 9 IPS bersih, 3 urutan pasang
  sama, NPC farm pagi-siang-malam-Minggu, bonus ultah
  hati 10 menjadi 40 (favorit + ngobrol + bonus ultah),
  pasangan jalan pagi-siang, anak berkeliaran, matriks
  toggle boot 42 kombinasi CGB+DMG, video dan kontak.
- `tools/tes_nikah.py utama dmg audit`: lamaran ditolak,
  batal, diterima, upacara, pasangan jalan antar slot,
  hadiah, tidur, hamil, lahir, anak besar, reboot
  CONTINUE, kota sesudah nikah, DMG, overlap.
- `tools/tes_fitur_pendukung.py`: kambing, tas 99,
  festival, snapshot, gabungan CGB+DMG, reboot.
- Kota tahap 7: sesi jalan lulus; audit toggle kelompok
  utama 32/32 CGB+DMG lulus. Sesi audit lanjutan dialog
  spam Sari belum lulus pada rute audit (dialog Sari di
  kedai tidak terbuka dari posisi audit), jadi bagian itu
  tidak diklaim lulus. Dialog/transaksi Sari terbukti di
  sesi kota lain dan tes nikah/fitur gabungan.
- Rebuild fondasi byte-identical dengan ROM acuan
  (MD5 `498c0a50a5e5cde16127617a97ad6162`).

## Bug ditemukan dan diperbaiki

- Bentrok flag, dialog, SRAM, WRAM, tile, dispatcher
  antar jalur kota/nikah/fitur: renumber dan dispatcher
  v4 bersama.
- Spawn NPC jalan macet berulang; stub far-call keluarga
  nyasar bank; hasil helper menghalangi ditimpa far-call.
- Tabel target pasangan nyasar bank; gerak anak pindah
  bank karena section penuh.
- Pos siang pasangan menutup kolom pintu rumah; digeser.
- Sprite bunga festival hilang sesudah DMA; digambar
  lewat shadow OAM append.
- Deteksi tes lama untuk tile hati, anak DMG, Tia DMG,
  dan savestate mod di ROM tanpa dispatcher diperbaiki.

## Batas jujur dan sisa risiko

- Readable assembly 132.210 byte = 12,61% ROM. Kode C
  tetap 0% karena game aslinya assembly SM83.
- Kambing reskin mesin sapi, festival sederhana, snapshot
  bukan save-state emulator, upacara dialog sederhana,
  nama NPC farm masih placeholder, sprite anak bayi/besar
  sama.
- A dengan benih terpilih di plaza festival bisa kepakai
  game sebelum dialog festival; klaim hadiah tetap jalan.
- NPC yang jalurnya dihalangi pemain berhenti menunggu;
  pemain perlu minggir supaya jadwal lanjut.
- HP dan hardware asli belum dites. Semua bukti dari
  emulator PyBoy CGB+DMG, input berskrip, seed dinyatakan
  di skrip tes. Belum diklaim 100% bebas bug.

## Deliverable

- 9 IPS final di atas.
- `Laporan-Tes-HMGBC-Tahap7-Final.md` dan `.txt`.
- `Kontak-Tahap7-Final.png`.
- `Video-Tes-HMGBC-Tahap7-Final.mp4` (174 detik) dan
  `Video-Tes-HMGBC-Tahap7-NPC-Jalan-4Arah.mp4` (91 detik).
- `Decompile-HMGBC-Tahap7.zip` tanpa ROM, save, dan APK.
