# Mod Teks Bahasa Indonesia + Rupiah — Harvest Moon GBC (USA)

Mod ini menerjemahkan menu, dialog utama, item, toko, harga, status,
cuaca, panduan, dan prompt yang terjangkau aman ke Bahasa Indonesia,
sekaligus mengganti mata uang `G` menjadi `Rp` di tempat yang sudah
terpetakan. Mod dibagikan sebagai patch IPS terpisah dan juga tersedia
sebagai toggle di Launcher Mod; ROM mod hanya untuk pemilik ROM asli
dan tidak disertakan di paket mana pun.

- ROM asli: *Harvest Moon GB* USA (SGB Enhanced, GB Compatible),
  1.048.576 byte, MD5 `498c0a50a5e5cde16127617a97ad6162`
- Patch: `~/workspace/your_files/Mod-HMGBC-TeksIndonesia.ips`
  (56.405 byte, MD5 `8d7b3b40380acb1c5ac70d31091e36e9`)
- MD5 ROM hasil patch: `8974697b033e7c7dc5149a16ac566d57`
- Builder: `tools/build_mod_teks.py`
- Tes emulator: `tools/tes_mod_teks.py`, `tools/tes_tahap3_toko.py`
- Data terjemahan tahap 3: `tools/teks_tahap3.py`
- Data tahap 4 (teks sisa + papan nama kota): `tools/teks_tahap4.py`
- Data tahap 5 jalur C (sisa Inggris terjangkau): `tools/teks_tahap5.py`
- Tes papan nama kota: `tools/tes_papan_kota.py`
- Rekam video tes: `tools/rekam_tes_teks.py`

## Cara pakai

Paling mudah lewat Launcher Mod (`Launcher-Mod-HMGBC.html` atau
`Launcher-Mod-HMGBC.apk`): pilih ROM USA milikmu, nyalakan toggle
**Teks Bahasa Indonesia + Rupiah**, lalu terapkan. Toggle ini bisa
dinyalakan sendiri atau digabung dengan **HUD Stamina**.

Untuk membangun ulang dari sumber:

```bash
python3 tools/build_mod_teks.py          # ROM mod lokal di build/ + IPS
.venv/bin/python tools/tes_mod_teks.py   # tes PyBoy CGB + DMG + gabungan
.venv/bin/python tools/rekam_tes_teks.py # video tes input berskrip
```

Builder menolak ROM yang ukuran/MD5-nya tidak cocok. Setiap pola teks
asli harus ditemukan persis sebanyak yang diharapkan di bank yang
disebut, teks baru harus sama panjang dengan slot aslinya, diff hanya
boleh berada di bank wilayah teks/font/checksum, dan IPS yang
diterapkan ke ROM asli harus menghasilkan ROM mod persis.

## Cakupan

Angka berikut adalah hitungan builder, bukan klaim seluruh skrip game
sudah diterjemahkan:

| Ukuran | Nilai |
|---|---:|
| Entri/pola teks unik di builder | 1.009 |
| Kemunculan fisik di ROM, termasuk sisi DMG dan CGB | 2.070 |
| Unit grafis font yang digambar ulang | 12 |
| Tile font fisik yang berubah | 96 (48 di bank 17 + 48 di bank 49) |
| Byte ROM berubah | 40.709 byte dalam 6.079 rentang |
| Papan nama node kota digambar ulang | 8 papan (CGB + DMG) |

Rincian entri/kemunculan per kategori:

| Kategori | Entri | Kemunculan fisik |
|---|---:|---:|
| Cuaca | 28 | 54 |
| Daftar acara/musik | 13 | 26 |
| Daftar benih | 9 | 36 |
| Dialog pembuka | 26 | 46 |
| Dialog panjang (acara/panduan/status akhir) | 481 | 871 |
| Dialog toko | 123 | 260 |
| Dialog toko lanjutan (tukang kayu/jus/gereja/restoran) | 100 | 206 |
| Harga toko | 9 | 18 |
| Item | 33 | 37 |
| Kredit staf | 14 | 30 |
| Layar awal | 10 | 20 |
| Menu toko | 27 | 54 |
| Panduan | 16 | 34 |
| Pilihan | 4 | 74 |
| Prompt | 16 | 30 |
| Status | 48 | 138 |
| Tukar/Ranch Center | 12 | 26 |
| Tukar lanjutan + label status hewan | 40 | 110 |

Contoh hasil:

- `Name?` → `Nama?`
- `Pilihlah hewanmu?`
- Dialog pembuka peri berbahasa Indonesia, termasuk ajakan memulihkan
  peternakan dan menjadikannya Master Ranch.
- Item: `Sickle/Hoe/Hammer/Ax` → `Sabit/Cangkul/Palu/Kapak`;
  `Milker` → `Alat Perah`; `Water Can.` → `Penyiram`;
  benih menjadi `Benih Lobak`, `Benih Kentang`, dan seterusnya.
- Toko benih: `Benih Lobak / 1 kantong Rp120`, kentang Rp150,
  tomat Rp200, jagung Rp300, terong Rp150, kacang Rp200,
  wortel Rp300, brokoli Rp500, rumput Rp500.
- Toko hewan/alat: sapi Rp5000, ayam Rp500, Sikat Rp800,
  Alat Perah Rp1800, Penyemprot Rp2000, Tas Pelana Rp2500,
  Pembuat Mentega/Keju Rp30000.
- Status SELECT: `01 Semi (Sen)06AM` dan uang `500Rp`;
  hari kedua terbukti `02 Semi (Sel)06AM`.
- Prompt tidur: `Tidur sekarang?` dengan pilihan `YA / TDK`.
- Pilihan toko: `Beli / Tidak`.
- Tahap 3: dialog tukang kayu (`Hai AAAA.`, 50 Bahan Rp500),
  toko jus (`Hai. Mau minum sesuatu?`, Jus Jeruk Rp300),
  gereja (`Selamat sore AAAA.`, `Berdoa / Ramalan Nasib`), dan
  restoran (`Ahh, AAAA. Mau makan`, Kue) terbukti screenshot.
- Tahap 3 juga menerjemahkan dialog panjang bank 7/39 (kuda hilang,
  kiriman, gempa, piknik, burung/baling-baling hilang, jus buah,
  penyemprot, perluasan rumah, Nina/Maria, telur nenek, rumah kayu,
  Palu Super, tahun baru, bantuan Peri Panen, tur farm, tanaman
  Kakek), bank 10/42 (kandang, Peri Panen, Dewi Panen, sabit),
  bank 12/44 (cangkul, Kapak Emas, ringkasan tahun/status akhir,
  piknik/malam musim panas), bank 16/48 (acara malam, kue, Nina,
  doa hewan mati), dialog tukar lanjutan bank 31/63, label
  `Hari_ini` bank 2/34, dan label kredit staf bank 6/38.

- Tahap 4: label tukar `Sapi Muda`, `Sapi Hamil`, `Sapi Sakit`,
  `Telur`, `Anak Ayam`, `Ayam Emas`, header `BIJI`, `Susu`,
  `Penasihat USA`, `Kroisan`, `Waktu` (dulu Timer), dan
  `Jaringan Ternak` (dulu Ranch Network). Papan nama node kota
  mode 19 sekarang Indonesia semua: `Balik`, `Toko Bunga`,
  `Kedai Jus`, `Tukang Kayu`, `Gereja`, `Toko Alat`, `Restoran`,
  `Toko Hewan` (Exit jadi Balik karena slot papan keluar hanya
  16 px, "Keluar" tidak muat).

- Tahap 5 jalur C: pemindaian ulang kata Inggris umum di ROM
  teks (konteks dicek satu per satu) menemukan daftar alat
  bank 16/48 `Fishing Rod/PickAx/Umbrella` -> `Joran/Beliung/
  Payung`, label tukar `Susu Size/Size` -> `Isi Susu/Isi`,
  `Power Berry` -> `Berry Sakti`, dan satu halaman dialog jus
  varian DMG yang lolos tahap 3 ("good but thank you anyway"
  -> "tapi makasih"). Gaya tetap natural sopan ringkas.

## Gaya bahasa (tahap 4)

Syarat pengguna: enak dibaca anak Gen Z, tidak kaku, tapi tetap
formal/sopan — natural dan ringkas, tanpa slang berlebihan.
75 entri lama yang kaku direvisi tahap ini, contohnya:

- `...Bangun!` -> `...Bangun ya`; `ingin kuminta` ->
  `minta tolong`; `terabaikan` -> `terbengkalai`;
  `tidak ada penerus! Jadi!` -> `nggak ada penerusnya.`;
  `Kamu yang menggantikanku` -> `Jadi kamu yang gantiin aku ya`;
  `datang mengecek keadaanmu` -> `aku mampir buat lihat hasilmu`.
- `Pastikan kamu menyiramnya tiap hari` -> `Jangan lupa siram
  tiap hari ya`; `Sebaiknya berhenti beli` -> `Udah ya stop beli
  dulu`; `Tunggu! Aku tak bisa jual sapi` -> `Tunggu dulu! Aku
  belum bisa jual sapi`; `Beri nama sapinya` -> `Kasih nama
  sapinya ya`; `Selamat datang! Masuklah` -> `Selamat datang!
  Yuk masuk`; `Silakan nikmati` -> `Silakan dicoba`.
- Cuaca: `Cuacanya hangat tiap hari` -> `Hari ini hangat banget
  ya`; `Besok cuacanya cerah` -> `Besok cerah. Enak buat kerja`;
  `Wah! Sudah jam 6 pagi` -> `Wah udah jam 6 pagi!`.
- Font game tidak punya koma dan titik dua, jadi kalimat
  revisi ditulis tanpa keduanya.

## Pendekatan teknis

Tidak ada kode baru dan tidak ada teks yang diperpanjang. Semua
penggantian memakai slot panjang tetap yang sudah ada di ROM, sehingga
offset pesan, header halaman dialog, dan struktur data tidak bergeser.

Bank game berpasangan DMG/CGB dengan selisih 32 bank. Builder selalu
mengubah dua sisi yang relevan, misalnya dialog bank 7 dan 39, toko
bank 27 dan 59, status bank 9 dan 41, serta font bank 17 dan 49.
Sebagian redaksi asli berbeda tipis antara dua sisi; pola seperti itu
ditangani terpisah dan hitungan kemunculannya dikunci di builder.

Papan nama kota adalah sprite grafis di stream LZ mode 19
(CGB bank 28 `$4BF9` slot 1.009 byte, DMG bank 60 `$4CD7` slot
1.028 byte). Tile teks tiap papan unik, jadi digambar ulang
dengan font sempit proporsional 3x7 di latar yang sama, lalu
stream dikompres ulang encoder LZ optimal
(`tools/lz_tilemap.py: kompres_optimal`): hasil 948 dan 966
byte, muat slot asli. Bingkai dan tile ujung papan tidak diubah.

Nama musim dan hari bukan string biasa, melainkan tile gambar
pre-render di bank font. Tile itu digambar ulang dengan font sempit:

- Musim: `Semi`, `Panas`, `Gugur`, `Salju`
- Hari: `(Min)`, `(Sen)`, `(Sel)`, `(Rab)`, `(Kam)`, `(Jum)`, `(Sab)`

Kode glyph `0x52`, yang aslinya glyph kali dan tidak ditemukan dipakai
teks asli yang berarti, digambar ulang sebagai ligatur `Rp` satu sel.
Harga dalam menu/dialog ditulis sebagai awalan, misalnya `Rp120` dan
`Rp5000`. Pada bar SELECT slot mata uang berada sesudah placeholder
digit, jadi tampilannya `500Rp`; ini mengikuti posisi slot aslinya
tanpa mengubah kode renderer angka.

## Pilihan kata dan yang tidak muat

- `Male/Female` dipertahankan. Stream layar awal menyalin kata dari
  pertanyaan ke opsi; percobaan mengganti pertanyaan menjadi
  `Pria/Wanita` merusak opsi hasil salinan. Pertanyaannya menjadi
  `Kamu itu Male? / Female?`.
- `Dog/Cat` dipertahankan karena slot stream hanya 3–4 huruf;
  `Anjing/Kucing` tidak muat aman. Pertanyaannya sudah Indonesia:
  `Pilihlah hewanmu?`.
- Pilihan umum memakai `YA/TDK`, bukan `YA/TIDAK`. Sel tepat sebelum
  opsi kedua dikosongkan game untuk kursor, jadi opsi kedua harus mulai
  di posisi `NO` aslinya dan `TIDAK` penuh akan keluar kotak/tertimpa
  kursor.
- Di toko, `Buy/Don't Buy` menjadi `Beli/Tidak` karena posisi opsi
  kedua di sana cukup aman untuk kata penuh.
- Layar tukar tetap `YA/NO`, dan jual hewan tetap `Ya/No`, karena opsi
  kedua berada di ujung baris. Bentuk pendek `Sell/No` menjadi
  `Jual/Tdk`.
- `Fall` pada daftar acara/musik dipertahankan karena slotnya hanya
  4 karakter dan `Gugur` butuh 5. Tile musim di bar status tetap
  `Gugur` karena itu gambar font terpisah.
- `AM/PM` dipertahankan karena umum dipakai di Indonesia dan singkatan
  pagi/malam ambigu dalam slot itu.
- `Ranch Network` -> `Jaringan Ternak`, `Timer` -> `Waktu`, dan
  `Croissant` -> `Kroisan` sejak tahap 4 (slotnya ternyata muat).
- `Peanut Seeds` menjadi `Benih Kacang`; `Benih Kacang Tanah` tidak
  muat di slot item.
- `P.Medicine` menjadi `Obat Cegah` karena dialognya menjelaskan obat
  itu mencegah sapi sakit selama 30 hari.
- `M.Potion` menjadi `Ramuan Kawin` sesuai konteks dialog mengawinkan
  sapi.

## Kompatibilitas dengan HUD Stamina

IPS teks dan IPS HUD Stamina hanya tumpang tindih di global checksum
header `0x014E–0x014F`. Karena itu keduanya bisa digabung: terapkan
dua IPS berurutan, lalu hitung ulang global checksum dari ROM gabungan.
Launcher melakukan koreksi checksum itu otomatis setiap kali menerapkan
mod terpilih. Untuk satu mod saja, hasil launcher tetap sama persis
dengan penerapan IPS tunggalnya.

MD5 hasil tahap 3 (sudah berubah di tahap 4, lihat header dokumen):

| Kombinasi | MD5 ROM hasil |
|---|---|
| Hanya HUD Stamina | `77813b8a2b139a25d432da3663875e39` |
| Hanya Teks Indonesia + Rupiah | `6cd9cb1a078a846b2d2603307968cd44` |
| HUD Stamina + Teks Indonesia | `11a9ec7426572c75b1ffd937c072a603` |

## Bukti tes

Tes PyBoy `tools/tes_mod_teks.py` lulus penuh untuk tiga rute:

1. **CGB:** title, `Nama?`, gender, hewan, dialog pembuka, rumah,
   keluar ke farm, status SELECT, gudang alat, ambil cangkul, ayun
   cangkul 5 kali, pulang, prompt tidur `YA/TDK`, bangun hari 2,
   status SELECT hari 2.
2. **DMG:** title, `Nama?`, gender, hewan, dialog pembuka, keluar
   rumah, status SELECT.
3. **Gabungan HUD + teks:** title, `Nama?`, gender, hewan, dialog
   pembuka, keluar rumah, status SELECT dengan bar HUD.

Screenshot utama di `~/workspace/your_files/`:

- `Screenshot-Tes-HMGBC-Teks-1-Nama.png`
- `Screenshot-Tes-HMGBC-Teks-1-Gender.png`
- `Screenshot-Tes-HMGBC-Teks-1-Hewan.png`
- `Screenshot-Tes-HMGBC-Teks-1-Dialog-Pembuka.png`
- `Screenshot-Tes-HMGBC-Teks-3-Status-SELECT.png`
- `Screenshot-Tes-HMGBC-Teks-6-Prompt-Tidur.png`
- `Screenshot-Tes-HMGBC-Teks-7-Status-Hari2.png`
- `Screenshot-Tes-HMGBC-Teks-DMG-Status-SELECT.png`
- `Screenshot-Tes-HMGBC-Gabungan-Status-HUD.png`

Video `Video-Tes-HMGBC-TeksIndonesia.mp4` berdurasi sekitar 64 detik
dan jelas dilabeli **input berskrip PyBoy — bukan main manual**.
Screenshot dan frame video sudah dilihat sendiri: `Nama?`,
`Kamu itu Male? / Female?`, `Pilihlah hewanmu?`, dialog pembuka,
`01 Semi (Sen)06AM`, `500Rp`, `Tidur sekarang?`, `YA/TDK`, dan
`02 Semi (Sel)06AM` terbaca rapi.

Tes toko tahap 3 `tools/tes_tahap3_toko.py` lulus: rute farm barat
ke kota node mode 19, Juice Bar malam mode 21, Carpenter mode 22,
Church mode 26, Restaurant mode 24 (jam diset khusus tes karena jam
buka berbeda). Screenshot `Screenshot-HMGBC-Tahap3-TokoJus-*.png`,
`Screenshot-HMGBC-Tahap3-TukangKayu-*.png`,
`Screenshot-HMGBC-Tahap3-Gereja-*.png`, dan
`Screenshot-HMGBC-Tahap3-Restoran-*.png` sudah dilihat sendiri dalam
`Kontak-Tahap3-Toko.png`: nama pemain AAAA utuh, harga `Rp300`/
`Rp500`, pilihan `Beli / Tidak`, dan menu gereja terbaca.
Video ringkas `Video-Tes-HMGBC-Tahap3-Teks-KotaUji.mp4` (28 detik,
slideshow screenshot tes) dilabeli **input berskrip PyBoy — bukan
main manual**.

Tes papan kota `tools/tes_papan_kota.py` lulus: keliling 8 node
kota mode 19 CGB + 2 node DMG, screenshot
`Screenshot-HMGBC-PapanKota-*.png` dan kontak
`Kontak-Tahap4-PapanKota.png` sudah dilihat sendiri — kedelapan
papan terbaca jelas. Tes teks utama `tools/tes_mod_teks.py`
juga lulus ulang sesudah revisi gaya (dialog pembuka
`AAAA... Bangun ya` terbaca di screenshot).

## Batasan jujur dan yang belum dites

- Ini bukan terjemahan seluruh skrip game. Pemindaian halaman dialog
  ROM hasil mod hanya menyisakan istilah/nama yang dipertahankan
  (`Master Ranch`/`Master` gelar, `Festival`, `Super`, `OK`, lawa
  `He he he`). Papan nama kota, label tukar sempit, `USA
  Advisor`, `Ranch Network`, `Croissant`, dan `Timer` sudah
  Indonesia sejak tahap 4. Yang masih Inggris dan alasannya:
  nama staf di kredit (nama orang), `Male/Female` dan `Dog/Cat`
  (slot stream 3-4 huruf + salinan opsi), `Fall` (slot 4,
  "Gugur" butuh 5), `AM/PM` (umum di Indonesia), dan `NO` pada
  caution hapus save (slot 2).
- Dialog panjang bank 7/10/12/16 dan tukar bank 31 dibuktikan dari
  data ROM/builder dan pemindaian ulang; tidak semuanya dicapai
  screenshot in-game karena banyak yang event/akhir tahun/link.
- Panduan alat dan sebagian layar status juga dibuktikan dari data
  ROM/builder; interaksi buku panduan dan status lengkap belum
  terjangkau screenshot khusus.
- Label item di gudang alat belum terbukti lewat screenshot khusus;
  screenshot gudang menunjukkan ruangan/rak, bukan label `Cangkul`.
- Musim selain `Semi` dan hari selain `Sen/Sel` sudah digambar di font
  dua sisi, tetapi belum dibuktikan lewat screenshot in-game.
- Layar caution hapus save sudah diterjemahkan dalam slot stream,
  tetapi belum dites lewat save asli; tes tidak membuat/menghapus save
  pengguna. `NO` pada caution itu dipertahankan karena slotnya
  hanya 2 karakter.
- Hardware Game Boy asli belum dites; semua bukti gameplay dari PyBoy.
- APK launcher belum dites di HP asli. Logika launcher sudah dites di
  Node, dan APK terverifikasi tidak berisi ROM/save serta tidak meminta
  izin INTERNET, tetapi file picker/simpan Android tetap perlu dicoba
  di perangkat nyata.
