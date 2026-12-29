# Laporan Tahap 7 Jalur B — Nikah + Anak

Tanggal: 29 Desember 2026. Fokus jalur ini: lamaran,
upacara, pasangan tinggal di rumah, hati pasangan tetap
jalan, kehamilan, kelahiran, dan anak di rumah untuk NPC
farm gadis bandana merah hasil redesain pemilik (dipakai
persis, nama masih placeholder fondasi "NPC UJI"; dialog
pasangan memakai label "PASANGAN", tidak mengarang nama).

IPS: `Mod-HMGBC-Nikah.ips` 3.420 byte, MD5
`06910fa081cf8405e61a4578b7c2f234`, untuk ROM sendiri MD5
acuan `498c0a50a5e5cde16127617a97ad6162`. ROM/save/APK tidak
didistribusikan. Urutan pasang: HUD stamina + teks Indonesia
+ NPC farm + kota tahap 6, IPS nikah **terakhir** (dispatcher
superset v3). Cadangkan save dulu sebelum pertama pasang
(blok keluarga SRAM baru dengan magic pengaman).

## Fitur dan cara tes manual

### 1. Lamaran + upacara

Cara tes: naikkan hati NPC farm sampai level 4 (poin
90-100), berdiri di dekatnya menurut jadwal, pilih slot
inventaris yang kosong, tekan B tanpa arah, lalu pilih
YA/TIDAK dengan kiri/kanan + A.

Hasil terbukti emulator:

- Hati di bawah 90 + YA: ditolak sopan ("Maaf ya hatiku /
  belum siap nih. / Hati penuh dulu."), status tetap belum
  nikah, poin tidak berubah, tidak ada hukuman.
- Hati cukup + TIDAK: batal tanpa perubahan apa pun.
- Hati cukup + YA: upacara dialog 4 halaman di farm
  ("Hari bahagia!" sampai "Mulai sekarang / aku di
  rumahmu."), status nikah + tanggal nikah tersimpan, poin
  jadi 100. Selama dialog upacara NPC masih tampil di farm;
  sesudah dialog tutup ia tidak lagi muncul di jadwal farm
  karena pindah ke rumah pemain.

Syaratnya jelas: poin hati minimal 90. Pemicu slot kosong
dipilih supaya tidak bentrok hadiah (B slot berisi) dan
lari (B + arah); belum ada item lamaran khusus seperti bulu
biru karena item inventaris baru belum terpetakan.

### 2. Pasangan tinggal di rumah + hati tetap jalan

Cara tes: masuk rumah pagi, siang, dan malam; ngobrol A di
dekat pasangan; beri hadiah B dengan item slot terpilih;
tidur di kasur seperti biasa.

Hasil: pagi pasangan di dekat perapian (104,88), siang di
ruang tengah (88,128), malam di samping kasur (72,72),
sprite redesain yang sama + hati penuh di atas kepala.
Ngobrol pertama hari itu +5 poin dan dialognya menurut
waktu (pagi/siang/malam), ngobrol berikutnya dialog
pasangan. Hadiah sama seperti di farm: favorit benih
wortel/brokoli +15, benih sayur +10, pakan +5, rumput +3
(dikonsumsi, sekali sehari), obat ditolak -3 sekali sehari
tanpa dikonsumsi, alat ditolak. Hadiah kedua hari yang sama
ditolak sopan. Badan pasangan tidak solid (bisa ditembus,
sama NPC lain) dan tidak menghalangi pintu/kasur; tidur
bersama aman, bangun hari berikutnya pasangan sudah di
posisi pagi dan status utuh.

### 3. Anak

Cara tes: tidur 2 malam sesudah nikah, ngobrol pasangan,
lalu tidur 3 malam lagi dan ngobrol pasangan lagi; anak
bisa diajak ngobrol dengan A di dekatnya.

Hasil: hari nikah ke-2 pasangan hamil, diumumkan saat
ngobrol berikutnya ("Ada kabar baik. / Aku lagi hamil.").
Hamil 3 hari kemudian anak lahir, diumumkan saat ngobrol
("Anak kita lahir!"), lalu anak sprite kecil 16x16 topi/
gaun merah tinggal di tengah rumah (104,112) dan bisa
diajak ngobrol ("Dia senyum terus / lihat kamu."). Umur 7
hari anak masuk tahap besar: posisinya bergeser menurut
waktu (pagi 72,112; siang 104,112; malam 88,88), sprite
dan dialognya masih sama. Semua hitungan hari diproses
dari cap tanggal/musim/tahun di SRAM, jadi utuh melewati
tidur, simpan, dan reboot CONTINUE (terbukti persis sama).

## Teknis buat integrasi

- File baru jalur ini saja: `asm/src/mod_nikah.asm`,
  `asm/src/dialog_nikah_a.inc`, `asm/src/dialog_nikah_b.inc`
  (dihasilkan `tools/build_patch_nikah.py`),
  `tools/build_patch_nikah.py`, `tools/tes_nikah.py`,
  laporan ini. File kota/fondasi/README/PROGRESS tidak
  diubah.
- Dispatcher superset v3 bank 9 `$7600-$76FF` (163 byte
  berubah): append HUD, NPC farm, kota, tahap 6, nikah;
  VBlank HUD, nikah-pre (lamaran sebelum dialog hadiah NPC
  farm), NPC farm, nikah-post (sembunyikan NPC farm sesudah
  nikah, sesi/interaksi rumah), tahap 6, kota. Flag nikah
  `$00F5`. Overlap IPS nikah terhadap empat IPS gabungan
  hanya wilayah hook/trampoline/dispatcher/checksum yang
  memang diganti superset ini (audit di tes).
- Ruang ROM padding `$FF`: kode gambar/refresh bank 41
  `$7C99` (sesudah kode NPC farm berakhir `$7C98`), kode
  interaksi bank 5 `$7D2F`, dialog id 94 bank 6 `$7D0B`,
  dialog id 95 bank 27 `$7D73`, interaksi rumah bank 31
  `$7D91` (sesudah dialog Sari A berakhir `$7D90`). Id pesan
  94/95 isi aslinya placeholder kosong.
- SRAM keluarga `$BA80-$BA8D` (sesudah hati farm/Sari/Raka
  `$BA60-$BA7C` + guard `$BA7D-$BA7F`): status, magic `$4E`,
  tanggal/musim/tahun nikah, hari nikah, hamil, hari hamil,
  anak (0/1/2), umur anak, cap proses harian, flag
  pengumuman. Save lama aman: wilayah ini 0 dari game asli,
  magic belum ada berarti blok dinolkan sekali.
- Sesi WRAM `$CF20-$CF29` dengan magic + validasi mode.
- Tile: CGB pasangan VRAM bank 1 `$D0-$D6` palet OBJ 6,
  anak `$D8-$DB`. DMG pasangan/hati/anak tile `$80-$8A`
  (celah bebas di rumah; tile farm `$CA-$DC` dipakai latar
  rumah). Refresh hanya slot frame idle (CGB frame genap
  potongan HUD 28-31 + frame ganjil potongan 14-15 di luar
  kota; DMG frame ganjil di rumah), total tulis VRAM hook
  tetap 8 byte/frame pola aman tahap 3.

## Bukti tes emulator

Semua PyBoy input berskrip (bukan main seperti manusia);
hati tinggi, slot kosong, item hadiah, jam, dan hitungan
hari keluarga sebagian disemai sebagai simulasi, sedangkan
lamaran/dialog/warp/tidur/reboot lewat tombol asli.
Screenshot dilihat sendiri di `Kontak-Nikah.png` (14 layar:
pilihan lamaran, ditolak, upacara, rumah pagi/siang/malam,
dialog pasangan, hamil, anak bayi/besar, reboot, kota,
DMG rumah/anak — bersih, karakter utuh, hati merah).

- `tools/tes_nikah.py utama` — gabungan 5 IPS CGB: dialog
  farm jadwal+level, lamaran ditolak/batal/diterima,
  upacara, pasangan pagi/siang/malam, ngobrol +5 (90->95),
  hadiah favorit +15 jenuh 100 + hadiah kedua ditolak,
  tembus badan pasangan, tidur bersama, hamil, lahir,
  dialog anak, anak besar, SELECT status rumah bersih,
  simpan/reboot CONTINUE keluarga persis sama, kota pusat
  Sari + dialog sesudah nikah. Lulus.
- `tools/tes_nikah.py dmg` — lamaran + upacara DMG,
  pasangan/hati tile `$80-$86`, dialog pasangan, anak tile
  `$87-$8A` + dialog anak, keluar rumah farm DMG bersih.
  Lulus.
- `tools/tes_nikah.py audit` — overlap IPS nikah vs HUD/
  teks/NPC farm/kota tahap 6 hanya wilayah izin superset.
  Lulus.
- `tools/tes_nikah.py video kontak` — video berskrip
  `Video-Tes-HMGBC-Nikah.mp4` 36,6 detik (lamaran, pasangan
  di rumah, anak) + kontak screenshot. Lulus.

## Bug ditemukan dan diperbaiki

1. **Satuan dialog tertimpa nomor bank far-call.** Lamaran
   membuka satuan salah karena satuan dilewatkan di A yang
   dipakai FarCall untuk nomor bank. Satuan sekarang
   dilewatkan di B.
2. **Call antar-bank tanpa far-call.** Callback lamaran dan
   interaksi rumah di bank 31 sempat memanggil label bank 5
   langsung (alamatnya benar, banknya salah), sehingga
   dialog pasangan tidak terbuka. Sekarang SRAM diaktifkan
   inline di callback dan penghitung jenuh diduplikat khusus
   bank 31.
3. **Tile hati pasangan salah.** `push/pop bc` di penggambar
   badan mengembalikan nomor tile sehingga hati menggambar
   tile badan lagi. Dibuang; hati penuh tampil.
4. **Anak besar berdiri di atas meja.** Posisi siang anak
   besar semula di atas perabot timur; digeser ke lantai
   tengah rumah, posisi bayi juga digeser dari tepi dapur.

## Batas jujur / sisa risiko

- Upacara masih dialog sederhana di farm, belum adegan
  gereja/event mode 15, belum tamu/musik khusus.
- Nama NPC masih placeholder fondasi; belum ada nama asli,
  portrait, atau dialog event hati khusus pasangan selain
  waktu/varian/hamil/lahir.
- Pasangan/anak pindah seketika menurut jam tanpa animasi
  jalan/arah, badan belum solid, anak bayi dan besar sprite
  serta dialognya sama (beda posisi saja).
- Timeline keluarga disederhanakan buat game: hamil hari
  nikah ke-2, lahir 3 hari sesudahnya, besar umur 7 hari.
  Belum ada pilihan nama anak, anak kedua, atau cerai.
- Lamaran butuh NPC farm tampil dan slot kosong terpilih;
  tanpa mod NPC farm lamaran tidak bisa dipicu (pasangan
  yang sudah nikah tetap tampil di rumah dari lapisan ini).
- Belum dites hardware asli/HP, festival, link serial, dan
  save lama dari sebelum mod hati dalam rute penuh (blok
  keluarga magic-nya sama pola hati yang sudah terbukti).
- Integrasi launcher/toggle belum dikerjakan jalur ini;
  IPS nikah manual diterapkan terakhir.
