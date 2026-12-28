# Launcher Mod — Harvest Moon GBC

Launcher untuk memasang mod ke ROM **Harvest Moon GB versi USA** (.gbc)
milikmu sendiri, tinggal pencet dari daftar mod, tanpa patch manual.
Ada dua bentuk, isinya sama persis:

- **`Launcher-Mod-HMGBC.html`** — satu file web, buka di browser HP/PC,
  bisa dipakai offline setelah tersimpan.
- **`Launcher-Mod-HMGBC.apk`** — aplikasi Android (WebView) dengan file
  picker dan simpan hasil lewat penyimpanan Android.

**Launcher ini tidak menyediakan ROM game, dan APK-nya tidak berisi ROM.**
ROM-nya kamu pilih sendiri dari penyimpanan HP-mu, semua proses berjalan
di perangkatmu, ROM tidak diunggah ke mana pun. APK juga tidak meminta
izin internet.

## Status mod saat ini

| Mod | Status | Keterangan |
| --- | --- | --- |
| HUD Stamina | ✅ Tersedia | Bar stamina permanen pojok kiri atas (hijau >50, kuning 26–50, merah ≤25), berubah real-time saat ayun alat. Terbukti di emulator PyBoy mode CGB dan DMG. |
| Teks Bahasa Indonesia + Rupiah | ✅ Tersedia | Menu, dialog utama, item, toko, harga, status, cuaca, panduan, dan prompt berbahasa Indonesia; `G` menjadi `Rp` di harga/menu/dialog/status yang terpetakan. Bisa digabung dengan HUD Stamina. |
| Fondasi NPC + Hati | ✅ Tersedia | NPC uji di farm (bisa dilewati) dengan hati 0–100 tersimpan di save dan jadwal pagi/siang/Minggu/malam pulang: ngobrol +5 sekali sehari; hadiah tombol B benih favorit +15, benih lain +10, pakan +5, benih rumput +3, obat ditolak -3, alat ditolak; event hati pertama sekali saat level 1; dialog menurut jadwal dan level hati. Jalan di GBC warna dan DMG. Fondasi uji, bukan fitur nikah. Cadangkan save dulu sebelum pertama kali memasang. |
| Kota Uji (baru) | ✅ Tersedia | Kota jalan bebas lewat pintu gudang alat: pusat, district utara dan barat, taman kolam timur, plus interior kedai Sari (NPC kota pertama) di bangunan barat laut pusat. Bangunan lain masih dummy. |
| Fitur Nikah | 🔜 Segera | Masih dalam pengerjaan, belum bisa dinyalakan |

## Cara install APK

1. Download `Launcher-Mod-HMGBC.apk` (versi 1.0, sekitar 62 KB).
2. Ketuk file-nya untuk install. Android akan bertanya soal install dari
   sumber ini — izinkan **"Install aplikasi yang tidak dikenal"** untuk
   aplikasi yang kamu pakai membuka file-nya (mis. Files/Chrome), lalu
   lanjutkan install. Ini wajar untuk APK di luar Play Store.
3. Buka aplikasi **Launcher Mod HM GBC** dari layar utama.

Syarat: Android 8.0 (API 26) atau lebih baru. Versi web tidak perlu
install apa pun, cukup buka file HTML-nya.

## Cara pakai

1. Ketuk **Pilih ROM kamu**, pilih file `.gbc` Harvest Moon GB USA
   milikmu. Launcher memeriksa judul, ukuran, dan MD5, lalu memberi tahu
   cocok atau tidak.
2. Nyalakan **HUD Stamina**, **Teks Bahasa Indonesia + Rupiah**,
   **Fondasi NPC + Hati**, dan/atau **Kota Uji** dari daftar mod-nya.
   Minimal satu mod harus aktif; keempatnya boleh dinyalakan bersamaan.
3. Ketuk **Terapkan & Download ROM Mod**. Di APK, kamu memilih lokasi
   simpan (mis. folder Download); di web, file langsung terunduh.
   Nama hasilnya `Harvest-Moon-GBC-Mod.gbc`, ROM aslimu tidak berubah.
4. Buka file hasil simpan di emulator GBC favoritmu.

Kalau mau save lama nyambung, nama file `.sav` harus sama persis dengan
nama ROM hasil mod (mis. `Harvest-Moon-GBC-Mod.sav` di samping
`Harvest-Moon-GBC-Mod.gbc`).

## ROM yang cocok

Patch dibuat untuk ROM versi persis ini. Versi lain alamat datanya beda,
hasilnya bisa rusak.

| | Nilai |
| --- | --- |
| Judul di header ROM | `HARVEST-MOON GB` |
| Versi | USA (SGB Enhanced, GB Compatible) |
| Ukuran | 1.048.576 byte |
| MD5 ROM asli | `498c0a50a5e5cde16127617a97ad6162` |

Kalau judul/ukuran ROM-mu tidak cocok, launcher menolak. Kalau MD5-nya
beda tapi judul dan ukuran sama, launcher memberi peringatan — patch
tetap bisa diterapkan, tapi hasilnya belum tentu benar. Cadangkan ROM
aslimu dulu.

## Batasan jujur

- **Belum bisa main langsung di dalam launcher.** Hasilnya file `.gbc`
  untuk emulator GBC terpisah.
- **Patch HUD Stamina, Teks Indonesia, Fondasi NPC + Hati, dan Kota
  Uji sudah tertanam** dan keempat toggle-nya aktif. Hasil launcher
  satu mod sama persis IPS-nya (hanya HUD MD5
  `b85ac5399e50c1ed2edaf84423bb3b20`, hanya teks
  `ac9c3cf1b940f31e8c6af71c859d04ea`, hanya NPC+hati
  `160ffaa1b4b1b0aa532536ecefd60501`, hanya kota
  `8a177a9952cb14a1a8ed7e1ddc681f43`), gabungan berempat MD5-nya
  `bf5baa6b304338cd7c95cfb623556629`. IPS-IPS hanya tumpang tindih di
  global checksum dan hook/dispatcher bersama yang identik; launcher
  menghitung ulang checksum sesudah menerapkan mod terpilih. Fitur
  Nikah masih SEGERA — NPC uji belum karakter nikah (tanpa nama
  asli/lamaran; jadwalnya baru di farm), dan bangunan kota masih
  dummy tanpa interior.
- Mod teks belum menerjemahkan seluruh skrip game. Cakupan, pilihan
  kata yang tidak muat, dan bagian yang belum dites ada di
  `hm-gbc-decomp/docs/mod-teks-indonesia.md`.
- APK ditandatangani kunci debug (bukan Play Store), makanya Android
  meminta izin install dari sumber ini.
- Logika launcher sudah dites di Node dengan ROM acuan: ukuran, judul,
  dan MD5 terbaca benar; patch IPS (catatan biasa + RLE), base64
  jembatan simpan Android, hasil semua 15 kombinasi toggle, dan checksum
  global terbukti benar. Tapi **APK ini belum dites di HP asli** — kalau
  file picker atau simpan-nya bermasalah di HP-mu, kirim screenshot-nya.

## Untuk yang membangun ulang (embed IPS + build APK)

Sumbernya ada di workspace:

- Template web: `hm-gbc-decomp/launcher/launcher-template.html`
- Skrip embed: `hm-gbc-decomp/tools/embed_launcher.py`
- Proyek Android: `launcher-hmgbc-android/` (`build.sh`, tanpa Gradle)

Setelah `Mod-HMGBC-HUDStamina.ips`, `Mod-HMGBC-TeksIndonesia.ips`,
`Mod-HMGBC-FondasiNPCUji.ips`, dan `Mod-HMGBC-KotaUji.ips` ada di
`your_files/`, satu perintah menyuntikkan keempat patch ke HTML web +
asset APK lalu membangun ulang APK:

```sh
python3 ~/workspace/hm-gbc-decomp/tools/embed_launcher.py --build-apk
```

Skrip memvalidasi struktur keempat IPS dulu, menulis
`your_files/Launcher-Mod-HMGBC.html` dan asset APK dari template yang
sama, lalu `build.sh` merakit APK dan memverifikasi: tanda tangan,
zipalign, tidak ada izin INTERNET, dan tidak ada file ROM/save di dalam
APK. Tanpa `--build-apk`, hanya HTML + asset yang diperbarui.
`--tanpa-ips` menghasilkan versi dengan semua toggle nonaktif.

Tes logika sesudah embed:

```sh
node ~/workspace/hm-gbc-decomp/launcher/tes_logika.js \
  ~/workspace/your_files/Launcher-Mod-HMGBC.html \
  /path/ke/rom-kamu.gbc \
  ~/workspace/your_files/Mod-HMGBC-HUDStamina.ips \
  ~/workspace/your_files/Mod-HMGBC-TeksIndonesia.ips \
  ~/workspace/your_files/Mod-HMGBC-FondasiNPCUji.ips \
  ~/workspace/your_files/Mod-HMGBC-KotaUji.ips
```

Tidak ada ROM `.gbc`/`.gb` di paket ini. Patch IPS boleh dibagikan,
ROM game tidak.
