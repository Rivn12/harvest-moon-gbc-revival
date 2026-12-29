# Laporan Tahap 7 Jalur D — Fitur Pendukung + Readable

Empat IPS fitur terpisah untuk Harvest Moon GBC (USA), plus
readable assembly baru. ROM pribadi tidak didistribusikan;
deliverable hanya IPS, screenshot, dan video tes berskrip.

## Deliverable

| IPS | Ukuran | MD5 |
|---|---:|---|
| `Mod-HMGBC-Kambing.ips` | 1514 byte | `dbe4ee468f5d03d6e01b9488201fc822` |
| `Mod-HMGBC-TasNumpuk.ips` | 1226 byte | `5e851427f0f6485c1d7e77ded5bbfe17` |
| `Mod-HMGBC-FestivalBunga.ips` | 1179 byte | `05c7cc4f56ac574af447eff0f66fa6af` |
| `Mod-HMGBC-SnapshotPeternak.ips` | 924 byte | `55040bef308da71ef08635eb1b320e00` |

File proyek baru:

- `asm/src/mod_fitur_pendukung.asm` — kode empat fitur +
  readable baru di bagian akhir.
- `tools/build_patch_fitur.py` — builder + audit overlap.
- `tools/tes_fitur_pendukung.py` — tes PyBoy CGB+DMG,
  gabungan, reboot, kontak screenshot, video berlabel.

Bukti visual di `~/workspace/your_files/`:
`Kontak-Tahap7D-Fitur.png` (12 screenshot),
`Video-Tes-HMGBC-Tahap7D-Fitur.mp4` (73,5 detik, input
berskrip), dan screenshot `Screenshot-HMGBC-Tahap7D-*.png`.

## Urutan pasang

Tiap IPS fitur berisi dispatcher superset v3 yang sama
(HUD + NPC farm + kota tahap 6 + empat fitur) dan flag
fiturnya sendiri. Urutan pasang:

1. HUD stamina
2. Teks Indonesia
3. NPC farm
4. Kota tahap 6
5. IPS fitur terakhir, urutan antarfitur bebas

Memasang kota sesudah fitur akan menimpa dispatcher v3,
jadi fitur harus selalu terakhir. Cadangkan save dulu
sebelum pertama pasang, karena fitur menulis SRAM bebas
hasil audit tahap 3 (`$BA80-$BE26`).

## Fitur 1 — Kambing (mesin sapi, bukan hewan baru penuh)

Jujur tahapnya: ini **bukan hewan baru penuh**. Mesin sapi
asli dipakai utuh: record `$B949` stride 22 byte maks 4
ekor, kandang mode 3, pakan, sikat, obat, hamil/sakit,
perah susu, harga beli 5000G dan jual dari toko hewan
asli. Belum ada slot hewan kelima, perilaku kambing
tersendiri, atau badan sprite kambing; badan sprite masih
sapi.

Yang baru dan terbukti:

- Label kambing di slot teks toko/status/item, termasuk
  produk `Susu Kambing`, `Beli kambing`, `Jual kambing`,
  `Pakan_Kambing_`, `Perah_Kambing_`, status anak/muda/
  hamil/sakit. Label ditulis sebagai byte absolut, jadi
  menang atas teks Indonesia "sapi" bila dipasang sesudah
  teks, dan tetap terbaca bila dipasang sendiri.
- Palet kandang abu-cokelat-krem untuk palet OBJ 4/5 di
  mode 3.
- Ikon tanduk sprite di pojok kiri atas kandang bila ada
  record tidak kosong (tile CGB `$DA` VRAM bank 1, DMG
  `$80`, refresh frame ganjil 29/31).
- Dialog kandang sekali sehari sesudah masuk mode 3
  (tunda 30 frame), tiga varian: ada dewasa siap perah,
  masih muda, belum ada kambing. Cap hari di `$BA80-$BA82`
  disimpan +1 supaya save baru tidak terbaca sudah
  disambut.

## Fitur 2 — Tas numpuk (konsumabel berbasis stok)

Jumlah slot konsumabel disinkronkan dari stok asli, bukan
sistem inventaris baru penuh. Item yang didukung: benih
rumput `$03`, benih sayur `$04-$07`, benih terong/kacang/
wortel/brokoli `$4E-$51`, pakan sapi `$10`, pakan ayam
`$11`.

- Batas jumlah 99; stok di atas 99 dijepit ke 99.
- Slot dobel item konsumabel yang sama digabung dengan
  mengosongkan slot sesudah yang pertama, jadi membeli
  lagi tidak makan slot baru.
- Jumlah slot terpilih tampil sebagai sprite angka dua
  digit di pojok kanan atas mode 1-12 (tile CGB `$D8/$D9`
  VRAM bank 1, DMG `$08/$09`, refresh 8 byte frame genap
  56/58/60/62).
- Jumlah tersimpan di SRAM `$BA90-$BA92`, magic `$BA93`.
- `START+Kiri` membuka dialog info tas; varian penuh bila
  jumlah slot terpilih 99. Ganti slot bawaan START
  dibatalkan kode supaya slot terpilih tidak berubah.
  SELECT tidak dipakai karena membuka status asli.
- Batas tahap: hasil panen/forage yang dipegang belum
  ikut numpuk.

## Fitur 3 — Festival Bunga (sederhana, bukan adegan asli)

Festival sederhana baru, bukan adegan festival asli
mode 37 dan belum ada NPC festival khusus selain NPC kota
yang sudah ada bila mod kota terpasang.

- Tanggal 15 Semi, jam 09.00-17.59, titik plaza mode 8
  koordinat dunia (120,120): pusat kota bila mod kota
  terpasang, hub area luar asli bila tidak.
- Dialog sambutan sekali setahun (cap `$BA84`).
- Sprite tiga bunga di titik festival (tile CGB `$DB`,
  DMG `$81`; bila tahap 6 terpasang tile hati `$D7/$DD`
  dipakai ulang supaya tidak bentrok refresh hati).
  Sprite ditulis langsung ke OAM dari VBlank karena hook
  append tidak jalan tiap frame di mode 8 asli.
- Tekan A dalam kotak 40x40 sekitar titik festival: dapat
  benih lobak 1 kantong sekali setahun (stok `$B8D2` +1,
  flag `$B8B5=1`, cap klaim `$BA83`). Stok penuh 99 tidak
  menghanguskan klaim. Klaim kedua tahun yang sama
  ditolak dialog. Hari lain festival tidak muncul.

## Fitur 4 — Snapshot Peternak (bukan save state emulator)

Bukan save state emulator. Kontrol `START+Atas` simpan,
`START+Bawah` muat, hanya mode lokasi 1-12 dan dialog
kosong, cooldown 60 frame. Ganti slot bawaan START
dibatalkan kode.

Yang disimpan:

- SRAM `$B880-$BA7F` (512 byte) ke `$BC00-$BDFF`: waktu,
  uang, stamina, inventaris, stok, hewan, hati NPC.
- Entitas pemain `$C600-$C61F` ke `$BE00-$BE1F`.
- Header mode `$BE20`, checksum 16-bit `$BE21-$BE22`,
  magic `$5A` di `$BE23`, tahun/musim/tanggal
  `$BE24-$BE26`.

Muat hanya berhasil bila magic cocok, mode saat muat sama
dengan mode saat simpan, dan checksum cocok. Yang tidak
ikut: grid ladang, entitas selain pemain, VRAM, musik,
RNG, dialog/timer sesi. Jadi snapshot cocok buat
mengulang hari yang sama di tempat yang sama, bukan buat
melompat keadaan secara bebas.

## Readable assembly

Dua fungsi traversal yang sebelumnya masih `db` di blok
bernama tahap 5 kini readable di akhir
`mod_fitur_pendukung.asm` sebagai fondasi byte-identical,
bukan mod:

- Bank 15 `FadePaletteStep` `$714C-$7265`: 160 instruksi,
  282 byte. Langkah fade palet, hitung mundur `$CB4E`,
  tabel kecerahan, palet CGB.
- Bank 7 `SgbBorderRefresh` `$787A-$79CC`: 157 instruksi,
  339 byte. Refresh border SGB berdasarkan `$DD00`, mode,
  dan data border.

Total readable baru 317 instruksi / 621 byte instruksi
traversal (bukan `db`). Readable total naik dari 131.589
byte (12,55% ROM) menjadi 132.210 byte (**12,61% ROM**,
57,4% dari 230.465 byte kode traversal). **C tetap 0%**
karena game asli assembly SM83. Rebuild fondasi
byte-identical terverifikasi `make -C asm verify`
(MD5 asli = rebuild `498c0a50a5e5cde16127617a97ad6162`).
Duplikat CGB tidak dihitung supaya persen tidak
menggelembung. Integrasi nanti sebaiknya memindahkan
readable ini ke `banks_readable.asm`.

## Tes yang dijalankan

Builder (`python3 tools/build_patch_fitur.py`):

- Validasi MD5/ukuran ROM asli, hook, flag padding,
  padding bank tujuan, placeholder ID dialog 100-103.
- Rakit per fitur, overlay, label kambing slot tetap,
  checksum global, diff hanya wilayah izin, IPS
  diterapkan ulang ke ROM asli menghasilkan ROM mod
  persis.
- Gabungan empat IPS dua urutan berlawanan sama selain
  checksum.
- Audit overlap terhadap IPS HUD/teks/NPC farm/kota
  tahap 6: overlap beda hanya dispatcher v3, trampoline,
  checksum, dan label kambing (148 byte vs teks).
- `make -C asm verify` byte-identical.

PyBoy (`.venv/bin/python tools/tes_fitur_pendukung.py`,
semua sesi lulus):

- Kambing CGB+DMG: record dewasa dialog offset 0, ikon
  tanduk tampil, record/afeksi mesin sapi utuh, kandang
  kosong hari berikut dialog offset 172, label
  `Susu Kambing` ada di slot toko.
- Tas CGB+DMG: slot dobel benih lobak tergabung, jumlah
  12 tampil sprite angka dan SRAM `$BA90=12`, stok 150
  dijepit 99, dialog penuh `START+Kiri` offset 86.
- Festival CGB+DMG: sambutan offset 0, sprite bunga
  tampil (CGB 2, DMG 3 dari 3), hadiah stok lobak 5 ke 6
  offset 86, klaim ulang ditolak offset 172 stok tetap,
  hari lain tidak ada dialog festival.
- Snapshot CGB+DMG: simpan offset 0, ubah uang/stamina/
  inventaris/posisi lalu muat offset 86 dan keadaan
  kembali persis, muat beda mode ditolak offset 172 uang
  tidak berubah.
- Gabungan HUD+teks+NPC farm+kota tahap 6+empat fitur
  CGB+DMG: bar HUD 6 sprite dan NPC farm tampil, angka
  tas tampil, sprite pemain 6 utuh, snapshot simpan/muat
  uang 888 kembali, masuk pusat kota dialog festival
  offset 0, Tia 6 sprite di plaza, dialog kandang
  kambing offset 0. Di gabungan, tekan A di plaza
  membuka dialog NPC kota (id 90) karena NPC dekat titik
  festival; hadiah festival sendiri terbukti di tes
  festival terpisah.
- Reboot CONTINUE: jumlah tas 21, cap klaim/sambutan
  festival, magic snapshot, dan uang 432 persisten.
- Screenshot kontak dan frame video dilihat sendiri:
  dialog kambing/festival/tas/snapshot terbaca, angka
  12/99/07/06 tampil, bunga plaza tampil, tidak ada
  sprite pemain rusak pada screenshot gabungan.

Seed jam/tanggal/uang/stok/record di tes dinyatakan di
kode sebagai simulasi waktu berlalu; warp/dialog/transaksi
lewat tombol atau warp resmi. Bukti hanya PyBoy; hardware
asli dan HP asli belum dites.

## Bug ditemukan dan diperbaiki selama tes

- Cap dialog kambing awal sama dengan tanggal save baru
  (0), jadi dialog tidak pernah muncul. Cap kini disimpan
  +1, dan sesi WRAM `$CF20-$CF2E` diinisialisasi magic
  `$CF2F=$D7` di dispatcher.
- Dispatcher append awalnya tidak memanggil snapshot.
- Dialog tas/snapshot awalnya `SELECT+arah`, tetapi SELECT
  membuka status asli dan menimpa dialog. Kontrol diganti
  `START+arah` dan ganti slot bawaan START dibatalkan.
- Refresh tile angka salah hitung potongan (`srl` dua
  kali), digit satuan tidak pernah ter-refresh. Diperbaiki
  jadi potongan 0-3 dari frame 56/58/60/62.
- `FestivalCekDialog` awalnya mem-pop register pemanggil
  VBlank, sehingga sprite bunga tidak pernah digambar dan
  dialog festival tampil kosong. Diperbaiki; sesudah itu
  dialog festival terbaca dan bunga tampil.
- Label `Maximum Cow` (11 karakter) tidak muat
  `Kambing Maks` (12), diganti `Kamb. Maks.`.

## Sisa risiko dan catatan integrasi

- Kambing masih reskin/mesin sapi: badan sprite sapi,
  belum hewan baru penuh. Tas numpuk baru konsumabel
  berbasis stok. Festival sederhana di titik plaza, bukan
  adegan asli. Snapshot bukan save state emulator.
- SRAM bebas `$BA80-$BE26` kandidat kuat dari audit
  tahap 3, bukan jaminan mutlak di semua mode, festival
  asli, link, atau hardware asli. Cadangkan save.
- Flag fitur `$00F5-$00F8` dan ID dialog 100-103 dapat
  bentrok dengan jalur paralel; integrator mungkin perlu
  renumber. Dialog festival bank 28 `$7E88` bergantung
  dialog tahap 6 berakhir sebelum alamat itu.
- Dispatcher v3 mengharuskan IPS fitur dipasang terakhir.
- Sprite bunga CGB teramati 2 dari 3 pada satu sampling
  OAM (DMG 3 dari 3); bunga tetap terlihat di screenshot,
  tetapi slot OAM mode 8 asli sempit.
- Menahan arah sebelum START bisa membuat pemain jalan
  beberapa pixel atau warp pintu bila tepat di depan
  pintu; tekan arah singkat lalu START.
- Readable baru masih di `mod_fitur_pendukung.asm` supaya
  tidak bentrok jalur paralel; pindahkan ke
  `banks_readable.asm` saat integrasi.
