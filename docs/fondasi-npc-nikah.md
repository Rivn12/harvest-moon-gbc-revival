# Fondasi NPC Calon Nikah — Harvest Moon GBC (USA)

Tahap 2 jalur C, 28 Desember 2026. Dokumen ini memetakan sprite,
portrait, dan dialog NPC yang sudah ada, membuktikan satu NPC uji
diam + dialog di emulator, lalu menyusun rencana bertahap menuju
kota/NPC/hati/lamaran ala Friends of Mineral Town. **NPC nikah
belum jadi**; yang terbukti baru fondasi tampil + dialog.
ROM/save/savestate tidak disertakan di mana pun.

## NPC yang sudah ada di game asli

Game asli tidak punya sistem sosial: tidak ada hati, hadiah,
lamaran, pasangan, atau anak. Yang ada tiga bentuk karakter:

1. **Portrait penjaga toko** — mode toko 20-27 (bank 9) dari kota
   mode 19. Penjaga digambar sebagai tile BG besar di belakang
   meja, bukan sprite OAM yang jalan. Terbukti emulator: node 5
   Tool Shop -> mode 23, portrait perempuan rambut merah, window
   dialog bawah menampilkan nama barang, satu sprite kursor OAM.
   Bukti `Screenshot-HMGBC-Toko-NPC-Portrait.png`. Delapan node
   kota: Exit, Flower Shop, Juice Bar, Carpenter, Church, Tool
   Shop, Restaurant, Animal Shop (bukti
   `Screenshot-HMGBC-Kota-8Node.png`).
2. **Sprite hewan/pet** — anjing/kucing di rumah memakai 4 sprite
   OAM 8x8, tile sekitar 105-122, atribut `$14`, posisi mengikuti
   struct entitas seperti pemain. Hewan kandang memakai pola
   struct yang sama di `$C600` + kelipatan 16 byte (pemain,
   lalu entitas lain di `$C760/$C780/$C7A0/$C800/$C820...`).
3. **Event dialog** — pesan bank 7 id 30-60 berisi kunjungan
   karakter (picnic, cookies, Maria, Nina, grandma egg, festival)
   dengan callback di header halaman. Ini bukti mesin dialog
   sanggup adegan karakter, tetapi karakternya tidak berdiri
   sebagai NPC di map; mereka muncul lewat event mode 15.

Tidak ditemukan NPC manusia yang berdiri/jalan di farm, kota,
atau area luar. Jadwal gerak NPC juga tidak ada; yang ada jadwal
toko buka/tutup berdasarkan jam SRAM `$B882` (toko tidak bisa
dimasuki malam, terbukti saat tes kota jam 0 gagal masuk dan jam
10 berhasil).

## Format sprite entitas

- Pemain 6 sprite OAM 8x8 membentuk badan 16x24: tile 0-5,
  atribut `$10/$11`, urutan OAM baris bawah, tengah, atas.
  Frame animasi ditimpa dinamis dari buffer WRAM sekitar
  `$C913-$CAB3` oleh handler area; flag refresh `$CB14-$CB19`,
  penyalin bank 0 `$235E` dari bank `[$CB60]+$18` (CGB).
- Struct entitas 16 byte: `+2` frame, `+6/+7` X dunia LE,
  `+8/+9` Y dunia LE, `+10` jangkar OAM kiri, `+11` jangkar OAM
  tengah, `+13` arah hadap. Record spawn disalin dari ROM saat
  setup mode.
- Shadow OAM di `$C000`, jumlah byte terpakai di HRAM `$FF99`
  saat hook VBlank DMA bank 0 `$04DA` berjalan. Menambah sprite
  sesudah sprite game adalah pola yang terbukti aman (HUD
  stamina dan NPC uji), asal slot bebas cukup (maks 40 sprite).
- VRAM bank 1 CGB tidak dipakai game di gameplay farm/rumah/
  gudang (bukti HUD stamina), jadi tile NPC buatan sendiri aman
  di sana. Palet OBJ 7 juga bebas di area yang dites. Di DMG
  tidak ada VRAM bank 1, jadi NPC cara ini khusus CGB.

## Mesin dialog dan trigger

- `DialogStart` bank 0 `$3F52`: input A = id pesan. Hanya jalan
  bila `$CB52 = $FF` (tidak ada dialog); menyet `$CB52` = id,
  `$CB56/$CB5F/$CC1B` = 1, lalu membuka window bawah `$9C00`
  (`$3F0B`, LCDC `$E3`). `DialogUpdate` bank 0 `$36F4` menggambar
  1 karakter per frame dari handler VBlank mode.
- Tabel pesan bank 0 `$3421`: 80 entri x 3 byte (alamat + bank),
  semua bank 7 (pasangan DMG bank 39). Satu halaman = 43 byte:
  header 10 byte (pilihan YES/NO, target halaman, posisi kursor,
  callback di bank pesan) + teks 32 byte (2 baris x 16) + byte
  penutup `$FE` lanjut / `$FF` selesai. Detail encoding di
  `docs/dialog-encoding.md`.
- Trigger objek asli contoh rumah bank 2 `$5913`: syarat
  `$CB4F=0`, `$C90E!=0`, flags sel depan `$CB34 & $02`, dialog
  tidak aktif, tombol A baru ditekan (`$FF8B & $01`), lalu
  dispatch id objek `$CB33` memanggil `$3F52` + `$1658` A=0.
  Artinya NPC yang menyatu dengan sistem asli idealnya sel
  metatile interaktif flags `$03` plus cabang handler area.
- Pesan lama yang cocok untuk sapaan NPC tanpa mengubah teks:
  id 49 "I know ranch work is difficult but keep up the good
  work." (2 halaman, tanpa pilihan, callback standar `$7078`).

## NPC uji tahap ini (terbukti emulator)

Patch terpisah `Mod-HMGBC-AreaNPCUji.ips`, sumber
`asm/src/mod_area_npc_uji.asm`, builder
`tools/build_patch_area_npc_uji.py`, tes
`tools/tes_patch_area_npc_uji.py`. Hanya CGB, hanya farm mode 1,
tidak digabung launcher/HUD/teks.

Cara kerja:

- NPC diam di koordinat dunia (168,320), timur rumah. Enam
  sprite 8x8 tile buatan sendiri (rambut/gaun pink, 16x24) di
  VRAM bank 1 `$8D00` tile `$D0-$D5`, atribut `$0F` (palet OBJ 7
  + VRAM bank 1), ditambahkan sesudah sprite game tiap VBlank
  lewat hook DMA `$04DA` + trampoline `$00E4` + rutin bank 41
  `$7600`. Tile disegarkan 8 byte/frame bergilir seperti HUD.
- Posisi layar = jangkar pemain `$C60A/$C60B` ditambah selisih
  koordinat dunia NPC-pemain; disembunyikan bila di luar layar
  atau slot OAM bebas kurang dari 6.
- Collision: sel grid farm baris 20-21 kolom 10 dibuat solid tak
  terlihat `$00/$01` di template awal. Dua baris perlu karena
  probe timur-barat memakai baris `(y+2)/16` dan probe
  utara-selatan `(y+16)/16`.
- Dialog: A baru ditekan saat pemain x 136-159, y 304-335 dan
  tidak ada dialog aktif memanggil `$3F52` id 49 lalu `$1658`
  A=0, meniru pola interaksi objek rumah. Teks tidak diubah.

Hasil tes PyBoy CGB (`SEMUA TES LULUS`):

- NPC tampil 6 sprite di depan rumah dan dari barat NPC. Bukti
  `Screenshot-HMGBC-AreaNPCUji-Farm.png` dan
  `Screenshot-HMGBC-AreaNPCUji-NPC.png`.
- Jalan kanan menabrak NPC, berhenti x=152.
- Tombol A membuka dialog id 49 halaman 1 "I know ranch work is
  diffi-" dengan NPC tetap terlihat. Bukti
  `Screenshot-HMGBC-AreaNPCUji-Dialog1.png`. A berikutnya
  menyelesaikan dialog (`$CB52` kembali `$FF`) dan pemain bisa
  jalan lagi (bukti lanjutan tes pagar/celah lulus).

Batas NPC uji: diam, satu arah hadap, satu dialog lama, hanya
farm, hanya CGB, hanya save baru (sel collision dari template),
tidak ada hati/nama/jadwal. Ini fondasi, bukan NPC nikah.

## Rencana bertahap menuju FoMT

Urutan yang disarankan, tiap tahap patch IPS terpisah + tes
emulator sebelum lanjut:

1. **NPC diam multi-area** — generalisasi rutin NPC uji: tabel
   record NPC per mode (mode, x, y, tile, palet, id pesan),
   hook yang sama, collision sel grid per area. Perlu gabungan
   trampoline dengan HUD supaya dua patch bisa hidup bersama.
   Estimasi: kode 400-700 byte + 12 byte/NPC + tile 96 byte/NPC.
2. **Dialog baru** — tambah halaman pesan di padding bank 7
   (dan 39 untuk DMG) dan entri tabel pesan baru, atau pakai
   ulang id lama yang tidak terpakai. Perlu memastikan tabel
   `$3421` bisa diperpanjang tanpa menimpa data sesudahnya;
   bila tidak, alihkan pembaca tabel ke tabel baru di padding.
   Estimasi: 43 byte/halaman dialog.
3. **Hati + hadiah** — variabel hati per NPC di SRAM bebas,
   naik saat dialog pertama hari itu dan saat diberi item
   kesukaan, turun/berhenti saat diberi item benci. Perlu audit
   SRAM + checksum save dulu (lihat bawah) dan hook pemberian
   item dari inventaris. Estimasi: 1 byte hati + 1 byte flag
   harian per NPC, kode 300-600 byte.
4. **Dialog per tingkat hati** — id pesan dipilih dari hati
   (mis. 0-2/3-5/6-8/9-10), portrait/sprite berubah warna atau
   frame. Estimasi: 4-6 halaman per NPC.
5. **Kota jalan bebas + rumah NPC** — ubah kota node mode 19
   jadi mode grid seperti farm, atau buat sub-area rumah NPC
   memakai ulang mode interior. Ini tahap terbesar: tilemap,
   grid, handler, warp. Estimasi 3-5 KiB per area baru tanpa
   berbagi tile (lihat `docs/keliling-map.md`).
6. **Lamaran** — item khusus (mis. bulu biru) sebagai item
   inventaris baru atau pakai ulang item langka, trigger dialog
   pilihan YES/NO memakai header pilihan mesin dialog, syarat
   hati penuh + rumah level tertentu (`$B911`). Status lamaran
   1-2 byte SRAM.
7. **Upacara + pasangan di rumah** — event mode 15 di gereja
   (node Church sudah ada), lalu NPC pasangan spawn di rumah
   mode 2 dengan dialog harian. Perlu record spawn rumah dan
   pengecualian tidur/level rumah.
8. **Anak** — tahap terakhir: sprite kecil, dialog, pertumbuhan
   per musim. Butuh variabel umur + event kelahiran.

## Kebutuhan ruang

- ROM: padding `$FF` total 29.781 byte; kandidat besar bank 9
  `$7597` 2665, bank 15 `$78AE` 1874, bank 31 `$7932` 1742,
  bank 41 sisa sesudah patch uji ~2300, bank 32 sisa sesudah HUD
  ~2600. Kode NPC multi-area + hati + lamaran realistis
  2-4 KiB; dialog 5 NPC x 6 halaman x 43 byte = ~1,3 KiB;
  tile 5 NPC x 96 byte = 480 byte. Semua muat di padding tanpa
  memperbesar ROM, asal dibagi antar bank dan far-call dipakai.
- SRAM: grid farm `$A000-$B7FF`, save game sekitar
  `$B880-$BA5C` (referensi disassembly tertinggi `$BA5C`, plus
  `$BFF0`). Wilayah `$BA5D-$BFEF` belum terbukti bebas: bisa
  jadi buffer kerja, bagian save slot lain, atau checksum.
  **Jangan** menaruh hati di sana sebelum audit save/load dan
  checksum membuktikan byte itu persisten dan tidak ditimpa.
  Kebutuhan data nikah kecil: 5 NPC x 2 byte + status pasangan/
  lamaran/anak ~8 byte = di bawah 32 byte.
- WRAM: hook NPC hanya memakai register dan shadow OAM; tabel
  NPC dibaca dari ROM. Variabel sesi (NPC terdekat, dialog
  terakhir) cukup 4-8 byte WRAM yang terbukti bebas, belum
  dipilih.

## Hambatan persis

- Hook VBlank `$04DA` + trampoline `$00E4` sudah dipakai HUD
  stamina dan patch uji ini secara terpisah; gabungan keduanya
  belum dibuat dan tidak boleh asal tumpuk IPS.
- NPC uji hanya CGB. DMG butuh tile di VRAM bank 0 yang terbukti
  kosong per area dan palet DMG, atau dinyatakan tidak didukung.
- Sel collision NPC dari template farm hanya berlaku save baru;
  NPC di area statis butuh sel grid area itu diubah + tilemap
  visual disesuaikan, atau collision perangkat lunak di hook.
- Dialog baru belum terbukti: tabel pesan 80 entri belum diaudit
  ruang sesudahnya, callback header per pesan belum dinamai.
- SRAM bebas untuk hati belum terbukti; ini penghambat utama
  tahap hati/lamaran, bukan ruang ROM.
- Jadwal gerak NPC belum ada fondasinya: NPC jalan butuh update
  posisi per frame, animasi arah, dan collision NPC-pemain dua
  arah. NPC diam adalah langkah pertama yang disengaja.

## Tahap 3 jalur B — gabungan HUD+NPC + dialog fondasi (28 Desember 2026)

Trampoline gabungan selesai dan terbukti emulator. **Ini tetap
fondasi NPC uji, bukan karakter nikah**: tanpa hati, hadiah,
jadwal, lamaran, atau nama asli (placeholder jelas "NPC UJI").

### Cara gabungan bekerja

- Hook `$04DA`, trampoline `$00E4`, dan dispatcher bank 9 `$7600`
  (`asm/src/mod_bersama.inc`) identik byte-per-byte di patch HUD
  dan patch NPC. Tiap patch menyet flag-nya sendiri di padding
  bank 0 (`$00F1` HUD, `$00F2` NPC); dispatcher far-call rutin
  yang flag-nya 1 (HUD bank 32 `$7200`, NPC bank 41 `$7600`).
  Overlap kedua IPS hanya byte identik itu + global checksum,
  jadi gabungan sama persis urutan apa pun diterapkan, termasuk
  bertiga dengan teks Indonesia (terverifikasi MD5 sama untuk
  semua urutan). Generator IPS tidak boleh menggabung celah
  melintasi byte flag — record gabungan akan menulis ulang flag
  mod lain dengan `$FF` dan mematikannya; builder sudah menjaga.
- Tiap rutin memajukan HRAM `$FF99` sesudah menambahkan 6
  sprite-nya, jadi sprite NPC menempel sesudah bar HUD. Game
  mereset `$FF99` ke 0 sesudah DMA (`$04F4`), jadi aman.
- Palet OBJ dipisah: HUD palet 7, NPC palet 6 (sprite game di
  farm hanya memakai palet 0/1, terbukti dump OAM).
- Refresh tile VRAM diselang-seling: HUD frame genap, NPC frame
  ganjil. Menulis 16 byte sekaligus di hook terbukti menggeser
  penulisan tile sprite game saat dialog membuka (sprite pemain
  dan teks dialog rusak); 8 byte/frame bersih.

### Dialog fondasi bergilir

- 4 varian x 2 halaman dialog BARU berbahasa Indonesia di bank 41
  sesudah kode NPC, format mesin asli (header 10 byte + 2x16
  teks + `$FE`/`$FF`), callback `ret` di bank yang sama (pola
  callback standar pesan asli). Entri tabel pesan id 11 dialihkan
  ke sana; isi asli id 11 byte sampah tanpa penutup, bukan pesan
  nyata, jadi tidak ada dialog game yang hilang.
- Varian = (penghitung interaksi sesi + tanggal-1 SRAM `$B883`)
  mod 4: berganti tiap diajak bicara dan bergeser tiap hari.
  Penghitung WRAM `$CEF1` + magic `$CEF0` (stabil melewati
  dialog, tidur, hari ke-2 di emulator; tertimpa game = reset
  aman, tidak menyentuh save). Offset halaman dipilih lewat
  `$CB53/$CB54` sesudah `ShowMessage` (yang tidak meresetnya).
- Isi varian: sapaan/nama placeholder, kerja di ladang, cuaca,
  kenalan lagi nanti. Bukan dialog hati/lamaran.

### Bukti tes

`tools/tes_tahap3_gabungan.py` (PyBoy CGB, ROM gabungan tiga IPS
+ checksum ulang seperti launcher) `SEMUA TES LULUS`: bar 6
segmen hijau + NPC 6 sprite + pemain utuh bersamaan di farm dan
selama dialog, collision NPC (berhenti x=152), dialog varian 0
"NPC UJI Halo! / Aku NPC uji." lalu varian 1 "NPC UJI Kerja /
di ladang ya?", pagar/celah, tidur (prompt teks Indonesia),
hari 2 bar+NPC tampil dan dialog bergeser ke varian 3 "NPC UJI
Nanti / kita kenalan". ROM hanya NPC: NPC tampil, bar tidak ada.
HUD sendirian (CGB+DMG) dites ulang lulus sesudah perubahan
dispatcher. Screenshot `Screenshot-HMGBC-Tahap3-*.png`, video
berskrip berlabel `Video-Tes-HMGBC-Tahap3-HUD-NPC.mp4` (54,6
detik). Launcher web+APK kini tiga toggle (HUD, Teks Indonesia,
Fondasi NPC Uji) + Fitur Nikah tetap SEGERA; tes logika Node
semua 7 kombinasi = IPS berurutan + checksum, hasil satu toggle
= IPS langsung persis, APK tanpa ROM/save/izin INTERNET.

### Batas jujur tahap 3

- NPC tetap diam satu arah di farm, hanya CGB, pagar/collision
  hanya save baru (save lama: NPC tampil + dialog jalan, tapi
  bisa ditembus karena sel solid dari template).
- Penghitung dialog hanya sesi (WRAM), reset saat power off;
  pergeseran harian dari tanggal tetap jalan.
- Id pesan 11 dialihkan: kalau ternyata ada jalur langka game
  yang memakai id 11, dialognya jadi dialog NPC uji.
- Belum dites hardware asli dan APK di HP asli.
- Berikutnya menuju nikah tetap: audit SRAM bebas untuk hati,
  NPC multi-area/jadwal, kota jalan bebas, lamaran/upacara.

## Perbaikan collision/dialog/clipping NPC (28 Des 2026)

Laporan video pengguna: karakter tidak bisa jalan ke timur
melewati NPC. Penyebab sel solid tak terlihat baris 20-21 kolom 10
dari template. Perbaikan: sel itu tidak lagi ditulis ke template,
save lama dibersihkan runtime oleh `BersihkanSelNpc` (grid SRAM
`$AA14`/`$AA94`, hanya sel persis `$00/$01` dipulihkan), pemain
bisa menembus sprite NPC uji, dialog dipicu dari sekeliling NPC
(x 136-199, y 304-359). Clipping tepi layar diperbaiki per baris
sprite (versi lama menyembunyikan seluruh NPC saat sebagian di
luar layar). Dialog dua kali berturut dan dari sisi timur bersih
di tes emulator; frame dialog di video pengguna juga bersih.

## Tahap 4 jalur C — fondasi hati + NPC DMG (28 Desember 2026)

Hati NPC uji sekarang hidup di SRAM dan NPC tampil juga di DMG.
**Ini tetap fondasi**: nama masih placeholder "NPC UJI", NPC
diam di farm, belum jadwal/lamaran/pernikahan/nama asli.

### Alamat hati SRAM

Blok kandidat audit tahap 3 `$BA60-$BA7F`, yang dipakai 9 byte:

| Alamat | Isi |
|---|---|
| `$BA60` | poin hati 0..100 |
| `$BA61` | level hati 0..4 (cache, dihitung ulang tiap frame farm) |
| `$BA62-$BA64` | cap hari interaksi terakhir: tanggal-1, musim, tahun |
| `$BA65` | flag harian: bit 0 sudah ngobrol, bit 1 sudah hadiah |
| `$BA66` | total hari ngobrol (jenuh 255) |
| `$BA67` | total hadiah diterima (jenuh 255) |
| `$BA68` | magic `$A7` blok hati terinisialisasi |

Sisa `$BA69-$BA7F` belum dialokasikan. Save lama aman: wilayah
ini 0 dari game asli, magic belum ada -> blok dinolkan sekali.
Tetap backup save sebelum pertama kali memasang mod hati.
Ambang level: 0-9 -> 0, 10-29 -> 1, 30-59 -> 2, 60-89 -> 3,
90-100 -> 4.

### Cara hati naik

- **Ngobrol (tombol A di dekat NPC)**: pertama hari itu +5 poin.
  Ngobrol lagi hari yang sama dialog tetap jalan (varian
  bergilir), poin tidak naik.
- **Hadiah uji (tombol B tanpa arah ditahan, di dekat NPC)**:
  benih di slot inventaris terpilih dikonsumsi, +10 poin,
  sekali sehari. Benih = item `$03-$07` dan `$4E-$51`. Alat
  tidak diterima supaya alat pemain tidak hilang; tanpa benih
  NPC meminta memilih benih dulu. B + arah tetap lari biasa.
- Maksimum +15/hari, level 4 tercapai sekitar 6-7 hari rajin.
- Hari baru dideteksi dari cap tanggal/musim/tahun, jadi flag
  harian reset sesudah tidur dan tetap benar tahun berikutnya.

### Dialog menurut level + gaya bahasa

5 level hati x 2 varian x 2 halaman + 3 dialog hadiah, teks di
`tools/gen_dialog_npc.py` (hasilnya `asm/src/dialog_npc.inc`).
Baris pertama label placeholder + indikator: `NPC UJI  Hati N`.
Dialog dipilih dari level sesudah poin ditambah, jadi naik level
langsung terasa di sapaan berikutnya. Sprite hati 8x8 di atas
kepala NPC makin penuh menurut level (outline kosong -> penuh).

Gaya dialog: Bahasa Indonesia natural dan sopan, ringkas, enak
dibaca anak Gen Z, tanpa slang berlebihan dan tanpa kaku.
Contoh gaya yang dipakai:

- Hati 0: "Halo apa kabar?" / "Aku baru di sini" / "santai aja ya."
- Hati 1: "Ketemu lagi!" / "Ladangmu makin" / "rapi lho."
- Hati 2: "Sudah makan?" / "Istirahat juga" / "penting lho."
- Hati 3: "Kalau capek" / "cerita aja ya." / "Aku simak kok."
- Hati 4: "Ketemu kamu tuh" / "hariku ringan." / "Makasih ya."
- Hadiah: "Wah makasih ya!" / "Benihnya aku" / "tanam baik-baik."

Catatan font: font game tidak punya koma (`$40` itu tanda seru),
jadi teks dialog ditulis tanpa koma. Dialog lama tahap 3 yang
kaku ("Belum ada nama asli di sini" dsb.) sudah diganti semua.

### NPC di DMG

NPC sekarang tampil di DMG juga, bukan hanya CGB. Tile badan +
hati di celah VRAM bank 0 `$CA-$CD` dan `$DA-$DC` (kosong
terbukti di farm, SELECT, dan dialog DMG asli; refresh tile
hanya jalan di farm), atribut OBP0 sama seperti pemain. CGB
tetap tile VRAM bank 1 `$D0-$D6` palet OBJ 6. Dialog, hati, dan
hadiah jalan sama di DMG. Risiko jujur: celah tile DMG belum
dites dengan tanaman dewasa/hewan di farm; kalau game memuat
grafik ke tile itu di farm, refresh NPC akan menimpanya.

### Bukti tes

`tools/tes_tahap4_hati.py` (PyBoy, ROM gabungan HUD + teks
Indonesia + NPC hati, urutan IPS apa pun sama di luar checksum)
`SEMUA TES TAHAP 4 LULUS`:

- CGB: bar 6 + NPC 6 + hati 1 + pemain utuh bersamaan; ngobrol
  0 -> 5 poin, ngobrol kedua tetap 5; hadiah tanpa benih ditolak
  sopan; hadiah benih 5 -> 15 poin level 0 -> 1, benih
  dikonsumsi, hadiah kedua ditolak; dialog berubah label
  Hati 0 -> Hati 1; jalan menembus NPC; tidur hari 2 hati utuh
  lalu ngobrol 15 -> 20; simpan + reboot + CONTINUE hati utuh
  persis (20, level 1, flag 1, ngobrol 2, hadiah 1) dan NPC +
  hati tampil lagi.
- Level 4: poin disemai 95 (simulasi hati tinggi), ngobrol asli
  jenuh di 100, dialog label Hati 4, sprite hati penuh; ROM
  hanya NPC tanpa HUD juga jalan.
- DMG: bar 6 + NPC 6 tile `$CA-$CD/$DA-$DB` + hati `$DC` +
  pemain 6; dialog Hati 0, ngobrol +5, hadiah benih +10 level 1,
  SELECT status bersih.
- Benih hadiah di tes disemai ke slot inventaris lewat memori
  emulator; yang diuji mekanisme konsumsi/poin/dialog, bukan
  rute membeli benih. Screenshot `Screenshot-HMGBC-Tahap4-*.png`,
  video berskrip `Video-Tes-HMGBC-Tahap4-HatiNPC.mp4` (68 detik).
- Hook glitch tahap 3 tidak diubah: append sesudah
  `ModeVBlankDispatch`, refresh/dialog di hook `SoundUpdate`,
  refresh tetap 8 byte/frame ganjil.

### Batas jujur tahap 4

- NPC diam satu arah di farm saja; belum jadwal, multi-area,
  nama asli, portrait, lamaran, pernikahan, anak.
- Hadiah baru benih; belum kesukaan/benci per item, belum
  hadiah hasil panen/produk (item seperti itu belum terpetakan
  sebagai item inventaris yang bisa diberikan).
- Hati belum dites festival/link/hardware asli; audit SRAM
  tahap 3 juga belum menutup jalur itu. Backup save tetap wajib.
- Bank 41 hampir penuh sesudah dialog hati (kode + dialog
  berakhir `$7F85`); NPC kedua/dialog lebih banyak butuh bank
  padding lain.
- Berikutnya menuju nikah: nama + jadwal NPC pilihan pengguna,
  hadiah per kesukaan, lamaran dengan syarat level hati.

## Tahap 5 jalur C — hadiah variasi + event + jadwal (28 Desember 2026)

Ekspansi fitur in-game di atas fondasi tahap 4. **Tetap bukan
karakter nikah**: nama placeholder "NPC UJI", tanpa lamaran/
pernikahan/anak, NPC hanya di farm (jadwalnya di dalam farm).

### Hadiah per kategori (tombol B, item slot terpilih)

| Kategori | Item | Nilai | Dikonsumsi |
|---|---|---:|---|
| Favorit | benih wortel `$50`, brokoli `$51` | +15 | ya |
| Biasa | benih sayur `$04-$07`, `$4E-$4F` | +10 | ya |
| Pakan | pakan sapi `$10`, ayam `$11` | +5 | ya |
| Rumput | benih rumput `$03` | +3 | ya |
| Obat | obat sapi `$00`, ramuan kawin `$01`, obat cegah `$52` | -3 | tidak |
| Alat | lonceng/alat/payung/joran/dll. | 0 | tidak |

Hadiah diterima sekali sehari; penolakan tidak mengunci hadiah
hari itu (pemain bisa coba item lain), dan -3 obat hanya sekali
sehari (flag harian bit 2). Dialog tiap kategori beda, gaya
natural sopan sama. Kategori terakhir disimpan di `$BA6A`
(1 favorit, 2 biasa, 3 rumput, 4 pakan, 5 obat, 6 alat).
Maksimum sekarang +20/hari (ngobrol 5 + favorit 15).

### Event hati pertama

Saat poin pertama mencapai level 1 (>=10) lewat ngobrol/hadiah
diterima, event jalan sekali: dialog 4 halaman ("Eh tunggu
dulu." ... "Makasih ya sudah baik sama aku.") + bonus +5.
Flag persisten `$BA69` bit 0; save tahap 4 yang poinnya sudah
>=10 kena event susulan sekali di interaksi positif berikutnya.
Event mengalahkan dialog jadwal/hadiah/level pada interaksi itu.

### Jadwal NPC sederhana

Dari jam SRAM `$B882` + hari pekan `(musim*30+tanggal-1) mod 7`
(Senin 0, Minggu 6), dihitung tiap frame farm ke WRAM sesi
`$CEF7-$CEFA` (CEF3-CEF6 dipakai NPC kota jalur B):

| Waktu | Posisi | Dialog ngobrol pertama |
|---|---|---|
| 06.00-11.59 | (168,320) timur rumah | "Pagi! Udah siap..." |
| 12.00-17.59 | (216,320) lebih timur | "Siang! Aku lagi jalan..." |
| Minggu 06.00-17.59 | (112,384) selatan pagar | "Hari ini libur..." |
| 18.00-05.59 | pulang, tidak tampil | tidak bisa interaksi |

Ngobrol pertama hari itu dialognya jadwal (+5); ngobrol
berikutnya dialog level hati. NPC berpindah seketika saat jam
berubah (belum jalan kaki/animasi arah), tetap bisa ditembus,
interaksi dari sekeliling posisi jadwalnya.

### Teknis

Halaman dialog pindah ke padding bank 9 `$7700` (1.978 byte:
10 level + 8 hadiah + 3 jadwal + event 4 halaman), karena bank
41 penuh; kode NPC bank 41 berakhir sekitar `$7C98`. Dialog
bank 9 tidak tumpang tindih dispatcher `$7600` maupun teks
Indonesia. Gabungan empat IPS: HUD/teks/NPC urutan apa pun,
kota wajib terakhir (dispatcher superset jalur B menang).

### Bukti tes

`tools/tes_tahap5_jalur_c.py` `SEMUA TES TAHAP 5 JALUR C LULUS`:
gabungan empat IPS, rute CGB pagi->obat -3->rumput +3->event
->favorit +15->pakan +5->siang->Minggu->malam pulang->tidur
asli->reboot CONTINUE (hati 55, event utuh), DMG dialog jadwal
+ event favorit, ROM NPC saja event susulan + cap 100.
Item/jam/tanggal disemai lewat memori (simulasi); tidur dan
reboot asli. Screenshot `Screenshot-HMGBC-Tahap5-*.png`
(ringkasan `Screenshot-HMGBC-Tahap5-Ringkasan.png` dilihat
sendiri), video berskrip
`Video-Tes-HMGBC-Tahap5-HatiJadwal.mp4` 121,2 detik.

### Batas jujur tahap 5

- Jadwal hanya di farm, pindah seketika tanpa animasi jalan;
  belum jadwal kota/rumah NPC, nama asli, portrait, lamaran.
- Hadiah dari item inventaris yang ada; hasil panen/produk
  (susu/telur) belum jadi item yang bisa diberikan.
- Event baru satu (level 1); event level berikutnya belum ada.
- Hati/jadwal belum dites festival/link/hardware asli.
