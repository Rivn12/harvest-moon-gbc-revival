# Progress Decompile Harvest Moon GBC (USA)

## Tahap 1 — fondasi reverse engineering (28 Desember 2026)

| Ukuran | Nilai |
|---|---|
| ROM | 1.048.576 byte, 64 bank × 16 KiB, MBC3+TIMER+RAM+BATT |
| MD5 ROM acuan | `498c0a50a5e5cde16127617a97ad6162` |
| Rebuild incbin | byte-identical, MD5 sama, `cmp` bersih |
| Kode terjangkau traversal | 230.465 byte = 21,98% ROM (bank 0: 70,9%) |
| Assembly bernama terverifikasi | 80 label, 2.281 byte kode bank 0 (19% target bank 0) |
| Kode C | 0% — game aslinya assembly SM83, belum ada C |
| Ruang kosong kandidat | 29.781 byte padding akhir bank (2,84%) |
| Stamina | SRAM `B8ED`, 0–100, −2 per ayunan alat, terbukti emulator |

## Temuan kunci

- Arsitektur 42 mode game, tabel far-call per mode, bank dobel DMG/CGB
  (offset 32 bank), byte pertama tiap bank = nomor bank.
- Teks encoding sendiri: `0x00–0x19` A–Z, `0x1A–0x33` a–z,
  `0x34–0x3D` 0–9, `0xEF` spasi dialog, `0xFF` akhir pesan.
- Jam game di SRAM `B880`–`B885`, uang `B8EF`, stamina `B8ED`;
  RTC MBC3 hanya jam dinding.
- HUD: window status SELECT, OAM farm 6/40 terpakai — bar stamina layak.

## Berikutnya

1. HUD stamina di bar SELECT sebagai mod pertama terbukti.
2. Namai handler 42 mode; ganti incbin bank 0 rentang demi rentang.
3. Peta sprite pemain/NPC, inventaris, SRAM bebas.
4. Mod dasar lalu fitur nikah bertahap — lihat `docs/rencana-mod.md`.

## Tahap 2 jalur A — pemetaan sistem + fungsi bernama (28 Desember 2026)

| Ukuran | Nilai |
|---|---|
| Assembly bernama terverifikasi | 179 label, 4.067 instruksi, 7.576 byte kode bank 0 |
| Persen jujur | 65,2% kode bank 0 terjangkau; 0,72% ROM; traversal tetap 21,98% |
| Rebuild incbin | byte-identical, MD5 sama, `cmp` bersih (diverifikasi ulang) |
| Readable | 22 rentang IDENTIK (`make readable`) |

Temuan: mesin dialog + kode substitusi `$a0`–`$fd`
(`docs/dialog-encoding.md`), grid peta farm SRAM `A000`–`B87F`,
cangkul/tanam terbukti di grid, uang 24-bit maks 99.999, record
sapi/ayam, save = SRAM hidup + magic `BackUp_Check!#$%`, musim/
cuaca/jam terpetakan. Detail + yang belum terbukti:
`docs/sistem-game.md`.

## Tahap 2 jalur B — mod teks Indonesia + Rupiah + launcher (28 Desember 2026)

| Ukuran | Nilai |
|---|---|
| Entri/pola teks builder | 371 |
| Kemunculan fisik DMG+CGB | 847 |
| Unit grafis font | 12 (musim, hari, ligatur Rp) |
| Byte ROM berubah | 13.667 dalam 2.571 rentang |
| IPS teks | 20.131 byte, MD5 `ca378b47d4954fbbaf67f43e7ddf0161` |
| MD5 hasil hanya teks | `6a33e84a3a0d4aa7d1b8dfb5c14b47a5` |
| MD5 hasil HUD+teks | `3a6c3b359465ed53eae46c16ca212eb7` |
| Launcher web | 44.915 byte, dua toggle mod aktif |
| Launcher APK | 33.643 byte, tanpa ROM/save, tanpa izin INTERNET |

Mod teks mengganti slot tetap di dua sisi bank DMG/CGB: layar awal,
dialog pembuka, item, menu/harga/dialog toko, status, panduan, cuaca,
prompt, pilihan, dan tukar. Tile musim/hari digambar ulang menjadi
`Semi/Panas/Gugur/Salju` dan `(Min)`–`(Sab)`; glyph `0x52` menjadi
ligatur `Rp`. Bar SELECT terbukti tampil `01 Semi (Sen)06AM` dan
`500Rp`; prompt tidur terbukti `Tidur sekarang?` dengan `YA/TDK`.

Dua IPS HUD dan teks hanya tumpang tindih di global checksum
`0x014E–0x014F`. Launcher menerapkan patch terpilih lalu menghitung
ulang checksum, sehingga hasil satu mod sama persis IPS tunggal dan
hasil gabungan checksum-nya benar. Tes PyBoy CGB, DMG, dan gabungan
lulus; tes logika Node launcher lulus; video tes 64 detik dilabeli
input berskrip. Detail + batas jujur: `docs/mod-teks-indonesia.md`.

Belum dites: hardware asli, APK di HP asli, screenshot in-game
toko/panduan/status lengkap, musim selain Semi dan hari selain
Sen/Sel, caution hapus save, dan dialog panjang di luar cakupan builder.

## Tahap 2 jalur C — keliling map + NPC uji (28 Desember 2026)

Format peta tiga lapisan terpetakan: tilemap LZ, grid metatile
16x16 collision/warp, 42 mode game. Kota mode 19 ternyata layar
peta 8 node, toko mode 20-27 portrait+dialog. Area uji + NPC uji
pink diam di farm terbukti emulator: terlihat, collision pagar/NPC,
celah bisa dilewati, dialog mesin asli. Patch uji terpisah
`Mod-HMGBC-AreaNPCUji.ips`, belum digabung launcher (hook sama
dengan HUD). Detail: `docs/keliling-map.md`,
`docs/fondasi-npc-nikah.md`. Hambatan hati: SRAM bebas belum
diaudit; encoder LZ tilemap baru belum ada.

## Tahap 3 jalur B — trampoline HUD+NPC + dialog fondasi (28 Desember 2026)

| Ukuran | Nilai |
|---|---|
| IPS Fondasi NPC Uji | 935 byte, MD5 `b8b703747839acbfee73dc8f828f6e28` |
| IPS HUD Stamina (baru) | 704 byte, MD5 `cb99ad62c1318fc4c89487a42b6339c1` |
| MD5 hasil hanya NPC | `05d0e79ba6f161d15522418627effe08` |
| MD5 gabungan HUD+teks+NPC | `bae655ef0e15e09eabd43240d563451c` |
| Launcher web | 47.734 byte, tiga toggle mod aktif |
| Launcher APK | 33.643 byte, tanpa ROM/save, tanpa izin INTERNET |
| Video tes | 54,6 detik, input berskrip berlabel |

Hook/trampoline/dispatcher bersama (`asm/src/mod_bersama.inc`)
identik di patch HUD dan NPC + flag per mod `$00F1/$00F2`, jadi
ketiga mod bisa digabung urutan apa pun (overlap hanya byte
identik + checksum). Palet OBJ dipisah (HUD 7, NPC 6), penanda
OAM dimajukan tiap rutin, refresh tile diselang-seling
genap/ganjil. Dialog NPC fondasi: 4 varian x 2 halaman Bahasa
Indonesia placeholder "NPC UJI", berganti per interaksi dan
bergeser per hari, id pesan 11 dialihkan. Terbukti emulator:
bar + NPC bersamaan, collision, dialog varian 0/1, pagar/celah,
tidur, hari 2 dialog varian 3. Bukan karakter nikah: tanpa
hati/nama asli/jadwal. Detail: `docs/fondasi-npc-nikah.md`.

## Tahap 3 jalur A — bank lain readable + sistem dalam + audit SRAM (28 Desember 2026)

| Ukuran | Nilai |
|---|---|
| Assembly bernama bank lain | 61 label, 7.584 instruksi, 15.868 byte kode, 26 blok |
| Total readable | 240 label, 11.651 instruksi, 23.444 byte = 2,24% ROM, 10,2% kode traversal |
| Persen per bank | bank 9 29,7%, 29 26,8%, 1 23,3%, 2 22,2%, 8 18,6%, 14 14,8%, 5 13,9%, 15 8,5%, 7 6,8%, 3 6,5%, 4 5,9%, 6 5,3% kode traversal bank masing-masing |
| Readable | 22 rentang bank 0 + 26 rentang bank lain IDENTIK (`make readable`) |
| Rebuild incbin | byte-identical, MD5 sama, `cmp` bersih (diverifikasi ulang) |
| Kandidat SRAM bebas | `BA5D`–`BFEF` 1.427 byte; usulan hati `BA60`–`BA7F` |

Peta 42 mode terbukti screenshot emulator per mode (kota 8 node,
toko 20–27, diary, judul, hapus save, entri nama, festival,
tutorial). Tanaman lengkap: 9 jenis, musim, id tahap, harga benih
dan jual, stok berkurang, pertumbuhan disiram/hujan terbukti
injeksi sel + tidur. Hewan: sapi maks 4, ayam maks 4, kuda tahap
`B8EA` (koreksi: bukan level alat), harga susu/telur/keju/mentega.
Cuaca: peluang per musim, hurricane terjadwal, efek hujan/salju/
cerah. Ekonomi harga beli/jual dan urutan tidur/shipping
terpetakan. Audit SRAM: referensi immediate tertinggi `BA5C` lalu
magic `BFF0`, tanpa checksum isi; sentinel `BA60`–`BA7F` + titik
sebar sampai `BFE0` utuh sesudah tidur, warp kota/toko/farm/
gudang/kandang/area luar/rumah, dan reboot CONTINUE
(`tools/tes_sistem_tahap3.py` lulus). Detail:
`docs/sistem-game.md`, `docs/audit-sram.md`. Belum terbukti: field
record hewan persis, cara dapat Super tool, sentinel di
festival/link/DMG.


## Tahap 3 jalur C — teks lanjutan + kota jalan bebas (28 Desember 2026)

| Ukuran | Nilai |
|---|---:|
| Entri/pola teks builder | 989 (naik dari 371 tahap 2) |
| Kemunculan fisik DMG+CGB | 2.023 (naik dari 847) |
| Byte ROM berubah teks | 38.448 dalam 5.984 rentang |
| IPS teks | 53.911 byte, MD5 `7fe169e286027c9e46721c37040ac423` |
| MD5 hasil hanya teks | `6cd9cb1a078a846b2d2603307968cd44` |
| MD5 gabungan HUD+teks | `11a9ec7426572c75b1ffd937c072a603` |
| Encoder LZ tilemap | `tools/lz_tilemap.py`, round-trip 10 stream lulus |
| IPS kota uji mode 8 | 944 byte, MD5 `a9b1d55465b6ac619a310fac06cb5814` |
| MD5 hasil kota uji | `0d8986513f908b0d02fbb9fe05ac9928` |

Teks lanjutan (`tools/teks_tahap3.py`, dipanggil builder sebelum
entri lama): dialog toko tukang kayu/jus/gereja/restoran, dialog
panjang bank 7/39, 10/42, 12/44, 16/48, tukar lanjutan bank 31/63,
`Hari_ini` bank 2/34, label kredit staf bank 6/38. Toggle launcher
tetap sama; launcher final tidak direbuild di jalur ini (koordinasi
IPS/docs, sintesis koordinator). Tes PyBoy lulus: CGB/DMG/gabungan
HUD+teks, toko Juice Bar/Carpenter/Church/Restaurant screenshot
in-game, kota uji CGB+DMG. Video slideshow 28 detik berlabel input
berskrip. Sisa Inggris jujur: papan nama node sprite, nama staf/
`USA Advisor`, label sempit tukar, `Male/Female`, `Dog/Cat`,
`Fall`, `AM/PM`, `Ranch Network`, `Croissant`, `Timer`, istilah
`Master Ranch`/`Power Berry`. Detail: `docs/mod-teks-indonesia.md`.

Kota jalan bebas: mode 8 dipakai ulang jadi kota uji kecil (jalan,
plaza, 4 bangunan dummy solid, pagar, pohon tunggul, 4 warp asli
dipertahankan, warp balik gudang terbukti). Tilemap LZ baru
236/452 byte, atribut CGB 144/178 byte, grid bank 47 `$704C`.
Bukan kota penuh FoMT: belum interior/NPC kota/jadwal/hati, belum
masuk launcher, belum gabung HUD/teks. Detail:
`docs/keliling-map.md`.

## Sprite NPC redesain pemilik (28 Desember 2026 malam)

- Zip redesain pemilik ditanam menggantikan NPC pink placeholder:
  gadis desa berbandana merah, rambut kepang, gaun merah + celemek.
  PNG 16x24, tepat 3 warna (#422110, #EF3929, #FFD6A5) +
  transparan; palet OBJ 6 jadi $0888/$14FD/$535F. Sumber di
  `assets/sprite-npc-redesain/`, tile di `TabelTileNpc`
  (`asm/src/mod_fondasi_npc.asm`).
- IPS Fondasi NPC + launcher web/APK dibangun ulang (tanpa ROM).
- Tes `tools/tes_sprite_npc_redesain.py` lulus: gabungan
  HUD+teks+NPC, tile VRAM = PNG redesain 96 byte persis, jalan
  melewati NPC, dialog bersih, video 13 detik. NPC tetap hanya
  CGB (desain lama); DMG bar+pemain tampil, tanpa NPC.

## Tahap 4 jalur A — bank readable berikutnya + sistem dalam lanjutan (28 Desember 2026)

| Ukuran | Nilai |
|---|---:|
| Bank 0 readable | 233 label, 6.246 instruksi, 11.219 byte, 30 blok (96,5% kode traversal bank 0) |
| Bank lain readable | 179 label, 51.530 instruksi, 104.422 byte, 63 blok |
| Total readable | 412 label, 57.776 instruksi, 115.641 byte = 11,03% ROM, 50,2% kode traversal |
| Kenaikan tahap 3 | +172 label, +46.125 instruksi, +92.197 byte |
| Readable | 93 rentang IDENTIK (`make readable`) |
| Rebuild incbin | byte-identical, MD5 `498c0a50a5e5cde16127617a97ad6162`, `cmp` bersih |
| Kode C | 0% (assembly SM83 asli) |

Seed traversal diperluas ke tabel dispatch terverifikasi (handler
42 mode DMG, pose, spawn barang dipegang, dispatch entitas bank 18,
update entitas, ekspansi `rst $00/$08` terbatas blok bernama);
byte `db` tidak dihitung, label otomatis dibedakan dari label
semantik. Per bank: 1/2/3/6/9/29 ±100%, 4 99,9%, 8 99,0%,
16 99,7%, 31 85,8%, 18 82,7%, 14 80,1%, 7 79,0%, 5 65,2%,
15 21,9% kode traversal bank. Sisi CGB belum readable menyeluruh.

Sistem baru: tabel handler setup/VBlank/STAT 42 mode; bank 18
library entitas hewan/area; record sapi/ayam detail (tahap, umur
14/21 dan 7 hari, afeksi +3/+1/−8, telur, inkubasi); koreksi
`B8C5`–`B8CC` stok makan rumah (bukan afeksi NPC); ramalan cuaca
TV, payung, jadwal hurricane/event; `AddShipping $1cff` clamp
50.000 + tabel harga `$1d4e`; `SpendStaminaWarn $19f7`; palet CGB,
suara/sequencer, update entitas, dekompresor LZ `$31a0`, tabel
dialog. Tes emulator `tools/tes_sistem_tahap4.py` lulus (injeksi
record sapi/ayam + stok makan, tidur resmi). Detail:
`docs/sistem-game.md`, `LAPORAN-TAHAP4-JALUR-A.md`. Belum terbukti:
entry bank 13, nama semua indeks harga shipping, logika beli toko,
Super tool, field hewan tertentu, sentinel festival/link/DMG.
Mod/launcher tidak disentuh jalur ini.

## Tahap 4 jalur B — kota diperluas + teks sisa/papan + gaya natural (28 Desember 2026)

| Ukuran | Nilai |
|---|---:|
| IPS kota uji diperluas | 1.962 byte, MD5 `74d46476858a058d2debe57d8f4323d4` |
| Entri teks builder | 1.002 (naik dari 989), 2.057 kemunculan fisik |
| Revisi gaya natural sopan | 75 entri lama |
| IPS teks | 56.261 byte, MD5 `fe17afd84c0d9a807c4c89417176cd18` |

Pusat kota mode 8 lebih padat + district utara mode 10 baru +
taman kolam timur mode 9 asli; barat mode 11/12 tidak diubah
(handler ladang Peri mengunci pemain, terbukti ROM asli juga).
Papan nama 8 node kota mode 19 berbahasa Indonesia (Balik, Toko
Bunga, Kedai Jus, Tukang Kayu, Gereja, Toko Alat, Restoran,
Toko Hewan). Bangunan kota tetap dummy tanpa interior/NPC kota.
Tes PyBoy kota CGB+DMG, papan 8 node CGB + 2 DMG, teks lulus.
Detail: `docs/keliling-map.md`, `docs/mod-teks-indonesia.md`,
`LAPORAN-TAHAP4-JALUR-B.md`.

## Tahap 4 jalur C — fondasi hati NPC + NPC DMG (28 Desember 2026)

| Ukuran | Nilai |
|---|---:|
| Hati SRAM | poin 0–100 `$BA60`, level 0–4 `$BA61`, magic `$BA68=$A7` |
| Naik hati | ngobrol +5, hadiah benih +10, masing-masing sekali sehari |
| IPS Fondasi NPC + Hati | 2.367 byte, MD5 `17a6d695907ed05955830d1772953d40` |
| IPS HUD Stamina | tidak berubah, MD5 `07323b16f43a3d752025181d4a1deb80` |

Dialog 5 level x 2 varian + 3 dialog hadiah Bahasa Indonesia
natural sopan, label `NPC UJI  Hati N`, sprite hati di atas
kepala makin penuh; NPC sekarang tampil juga di DMG. Tes PyBoy
CGB+DMG lulus termasuk tidur hari 2 dan reboot CONTINUE hati
utuh. Belum nama asli/jadwal/lamaran/nikah; hadiah baru benih.
Detail: `docs/fondasi-npc-nikah.md`, `LAPORAN-TAHAP4-JALUR-C.md`.

## Tahap 4 integrasi — launcher empat toggle + tes gabungan (28 Desember 2026)

| Ukuran | Nilai |
|---|---:|
| Toggle launcher | HUD Stamina, Teks Indonesia, Fondasi NPC + Hati, Kota Uji (baru) |
| Launcher web | 102.555 byte, MD5 `096d8a61ff070e878d830053d7ad2f7c` |
| Launcher APK | 62.315 byte, MD5 `aa5f9c9bb69ce793ca790bc7a19dbbf8`, tanpa ROM, tanpa izin INTERNET |
| MD5 gabungan empat mod | `bf5baa6b304338cd7c95cfb623556629` |
| Tes logika launcher | 15/15 kombinasi = IPS berurutan + checksum ulang, urutan apa pun sama |

Overlap empat IPS hanya global checksum `0x014E-0x014F` (hook
HUD/NPC identik). Tes gabungan emulator `tools/tes_tahap4_gabungan.py` lulus
CGB+DMG (farm bar+NPC+hati dialog/hadiah, plaza + district
utara, papan kota), video gabungan 33,4 detik berskrip.
Laporan akhir: `LAPORAN-TAHAP4.md`.

## Tahap 5 jalur A — mesin interaksi sel/tambang/NPC area luar (28 Desember 2026)

| Ukuran | Nilai |
|---|---:|
| Total readable | 446 label, 65.678 instruksi, 131.589 byte = 12,55% ROM, 57,1% kode traversal |
| Kenaikan tahap 4 | +34 label, +7.902 instruksi, +15.948 byte |
| Readable | 99 rentang IDENTIK (`make readable`) |
| Rebuild incbin | byte-identical, MD5 `498c0a50a5e5cde16127617a97ad6162`, `cmp` bersih |
| Kode C | 0% (assembly SM83 asli) |

Fokus fitur: seed far-call terverifikasi di generator +
blok bank 15 mesin tambang `$4001`–`$638c`, bank 13 muat
tile, skrip bank 27/31, label interaksi area luar bank 14.
Mesin interaksi sel terpetakan: probe `CB33`, jamur `$26`
-> id harga 60 + flag `BA4E`, Pick Ax sel `$62`–`$64` ->
dispatch baris/kolom bank 15 per sel, NPC `$c820` dekat
`CC75`, afeksi `B9D7` + dialog ambang. Tes emulator
`tools/tes_sistem_tahap5.py` lulus (ambil jamur mode 8,
screenshot tahap 5). Detail: `docs/sistem-game.md`,
`LAPORAN-TAHAP5-JALUR-A.md`. Mod/launcher tidak disentuh
jalur ini.

## Tahap 6 — kota berfungsi, integrasi final (28 Desember 2026)

| Ukuran | Nilai |
|---|---:|
| IPS kota final | 11.322 byte, MD5 `331a5fcd0377738d4a026ddd85b1b165` |
| Byte ROM berubah | 10.421, hanya wilayah izin builder |
| Toggle audit | 32/32 kombinasi HUD/teks/NPC/kota x CGB/DMG |
| Kota asli terpetakan | 8 node mode 19, toko mode 20-26, possessions 27 |

Jalur A memetakan kota asli (jam, katalog, transaksi, 44 cek
emulator) dan menemukan bug shipping Exit jam 16.00. Jalur B
membuat kota jalan bebas berfungsi: 4 interior, layanan toko
asli tersambung, transaksi Bimo, Tia berkeliaran. Jalur C
menambah Sari/Raka berhati + jadwal + hadiah + jualan Sari.
Integrator menggabungkan B+C jadi satu IPS (gerbang kedai
sub-area, Tia jalur selatan plaza, jadwal Sari cek sub-area,
dialog kota pindah bank 11, palet hati diperbaiki) dan
memperbaiki bug shipping di CGB + DMG. Laporan akhir:
`LAPORAN-TAHAP6.md`; detail jalur di `LAPORAN-TAHAP6-JALUR-*.md`,
sistem kota asli di `docs/sistem-kota.md`, kota jalan bebas di
`docs/keliling-map.md`.


## Tahap 7 — integrasi final ala FoMT (29 Desember 2026)

| Ukuran | Nilai |
|---|---|
| IPS final | 9 IPS, dispatcher v4 identik, urutan bebas sesudah teks |
| NPC jalan | farm, pasangan, anak, kota: 4 arah, fase kaki, solid |
| Kota | 8 interior, district utara/barat, toko asli mode 20-26 |
| Keluarga | lamaran hati >= 90, upacara, hamil, anak lahir/besar |
| Fitur | kambing reskin mesin sapi, tas 99, festival, snapshot |
| Readable | 132.210 byte = 12,61% ROM; C 0% |
| Toggle | 32/32 kelompok utama CGB+DMG + matriks fitur final |
| Hardware asli | belum dites |

Mekanisme Friends of Mineral Town yang ditiru sebatas muat
mesin GBC dan yang belum muat dicatat di
`docs/mekanisme-fomt.md`.
