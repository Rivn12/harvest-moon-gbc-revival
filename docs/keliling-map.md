# Keliling Map — Harvest Moon GBC (USA)

Tahap 2 jalur C, 28 Desember 2026. Semua alamat dari ROM pribadi
pengguna (MD5 `498c0a50a5e5cde16127617a97ad6162`) lewat disassembly
proyek ini dan tes emulator PyBoy. ROM/save/savestate tidak
disertakan di mana pun; patch uji dibagikan sebagai IPS terpisah.

## Ringkasan format peta

Game ini tidak punya satu format peta tunggal. Ada tiga lapisan
yang harus selalu diubah bersamaan supaya visual dan collision
cocok:

1. **Tile + tilemap LZ** — gambar area. Didekompresi rutin bank 0
   `$31A0` ke VRAM saat setup mode.
2. **Grid metatile 16x16** — collision, pintu warp, dan objek
   interaktif. Tiap sel 2 byte `[id][flags]`.
3. **Mode + warp** — tiap area adalah satu dari 42 mode game;
   pindah area berarti mengganti mode lewat fade.

Farm adalah pengecualian penting: tilemap-nya digambar ulang dari
grid metatile di SRAM, jadi mengubah grid farm mengubah visual
dan collision sekaligus. Area lain tilemap-nya statis hasil LZ,
jadi mengubah grid saja membuat dinding tak terlihat (atau gambar
yang bisa ditembus). Area uji tahap ini memakai farm karena itu.

## Mesin mode dan warp

- Indeks mode aktif di WRAM `$C0A7`. Tabel bank 0: musik `$0066`
  (42 entri), setup mode `$0297` (84 entri = 42 mode x CGB/DMG),
  VBlank mode `$0576` (84 entri), STAT mode `$3345` (42 entri).
  Offset DMG/CGB di `$C0BC` (0 di CGB, 42 di DMG); bank pasangan
  DMG selalu bank CGB + 32.
- Warp: handler area menulis mode tujuan ke `$CB50` dan countdown
  fade `$CB4F = $1D`. Director fade bank 15 `$72DE` menyalin
  `$CB50 -> $C0A7` dan menyet `$C0A6 = 1`; main loop bank 0
  `$0217` lalu menjalankan setup mode baru.
- Variabel warp lain: `$C90F` id warp yang sedang diproses,
  `$C911` countdown jalan masuk pintu, `$C910` varian spawn/asal,
  `$CC7B/$CC79/$CC7A` varian spawn area luar bank 14.
- Spawn pemain adalah record 16 byte yang disalin ke struct
  pemain `$C600`: `+2` frame sprite, `+6/+7` X pixel LE
  (`$C606`), `+8/+9` Y pixel LE (`$C608`), `+10` jangkar OAM kiri
  (`$C60A`), `+11` jangkar OAM tengah (`$C60B`), `+13` arah hadap
  (`$C60D`).

## Dekompresor LZ `$31A0`

Input: `C` = bank sumber, `HL` = alamat sumber, `DE` = tujuan.

- Dua byte pertama sumber = panjang output little-endian.
- Sesudah itu flag byte, bit LSB-first: bit 1 = literal 1 byte;
  bit 0 = back-reference 2 byte `b0,b1` dengan panjang
  `(b0 & $0F) + 3` dan offset `(b1 << 4) | (b0 >> 4)`, disalin
  dari output saat ini dikurangi offset.
- Terbukti persis terhadap VRAM rumah: tilemap `07:$7BFF -> $9800`
  (1024 byte), atribut CGB `20:$6840` ke VRAM bank 1 `$9800`,
  tile BG `02:$70AE -> $8800` dan `11:$785B -> $9000` (masing-
  masing 2048 byte), sprite `17:$66D8 -> $8000`.
- Pola muat area interior: tile BG LZ ke `$8800` dan `$9000`,
  sprite LZ ke `$8000`, tilemap LZ ke `$9800` (32x32 tile VRAM,
  yang terpakai biasanya 20x18), atribut CGB kadang LZ ke VRAM
  bank 1 `$9800`. LCDC gameplay `$83`/`$C3`: BG tilemap `$9800`,
  tile data signed `$8800/$9000`, window dialog `$9C00`
  (`WY=104`, `WX=7`).
- Stream update tilemap antrean `$C500` didekode bank 0 `$22D9`:
  perintah `[dest_hi][dest_lo][count | mode<<6][data...]`,
  mode 0 salin baris, 1 fill baris, 2 salin kolom stride 32,
  3 fill kolom. Ini jalur scroll/perubahan lahan/dialog, bukan
  format peta utama.
- Encoder LZ dibuat tahap 3: `tools/lz_tilemap.py`
  (`dekompres`/`kompres`, uji `python3 tools/lz_tilemap.py uji`).
  Round-trip lulus 10 stream terpetakan (tilemap/atribut/tile BG/
  sprite rumah, mode 8, tilemap kota mode 19); ukuran encoder baru
  hanya 1-4 byte lebih besar dari stream asli. Encoder tidak pernah
  mengeluarkan offset 0 atau offset melebihi output yang sudah
  ditulis, jadi selalu memakai jalur salin biasa decoder `$31A0`.

## Grid metatile dan collision

- Sel 16x16 pixel, 2 byte `[id][flags]`. Pointer grid disimpan
  di SRAM: `$B90C` stride baris (byte), `$B90D` byte tinggi base,
  `$B90E` byte rendah base. Area non-farm: stride `$22` (17 sel),
  base WRAM `$D800`. Farm: stride `$80` (64 sel), base SRAM
  `$A000`, wilayah `$A000-$B7FF` = 48 baris x 64 sel persisten.
- Definisi gambar metatile: tabel bank 17, 4 byte per id (tile
  2x2), digambar bank 0 `$1391`. Tabel dipilih dari dua bit atas
  flags: `flags & $C0 == $80` -> `17:$694D`, `== $40` ->
  `17:$6BA9`, selain itu `17:$697D`; offset definisi `id * 4`.
- Probe collision di bank 5 lewat stub bank 0 `$14F9` ->
  `05:$50C9`, `$1502` -> `05:$51A7`, `$150B` -> `05:$52F7`,
  `$1514` -> `05:$53E2`. Hasil probe: `$CB2F/$CB30` dan
  `$CB31/$CB32` id/flags sel dua sisi badan, `$CB33/$CB34`
  id/flags sel tengah/depan (interaksi), `$CB35/$CB36` alamat
  sel tengah.
- Baris probe tidak sama untuk semua arah, terbukti dari kode
  dan tes patch uji: probe utara-selatan `05:$50C9` memakai
  kolom `(x-7)/16` dan `(x+7)/16`, baris `(y+16)/16`; probe
  timur-barat `05:$51A7` memakai baris `(y+2)/16`. Akibatnya
  objek diam setinggi satu sel harus solid di dua baris grid
  supaya tidak bisa ditembus dari samping (lihat sel NPC uji).
- Flags yang terbukti: bit 0 (`$01`) solid; `$80` sel pintu warp
  farm; `$81` objek bangunan/pohon solid di area luar; `$82`
  sel khusus bangunan; `$03` objek interaktif rumah; `$02` satu
  sel rumah (dugaan pintu keluar). Makna lengkap belum final.
- Loader grid area non-farm (bank 0, salin mentah ke `$D800`):

  | Loader | Area | Sumber grid | Ukuran |
  |---|---|---|---:|
  | `$11C2` | rumah mode 2 | bank 17, varian level rumah `$B911`: `$7251`/`$70FD`/`$6FA9` | 340 |
  | `$1205` | kandang sapi mode 3 | `11:$73A5` | 408 |
  | `$1221` | kandang ayam mode 4 | `11:$753D` | 340 |
  | `$123D` | gudang alat mode 5 | `11:$76B3` | 340 |
  | `$1259` | event mode 15 | `2F:$7954` | 374 |
  | `$1275` | area luar mode 8 | `2F:$704C` | 510 |
  | `$1291` | area luar mode 9 | `2F:$724A` | 306 |
  | `$12AD` | area luar mode 10 | `2F:$737C` | 476 |
  | `$12C9` | area luar mode 11 | `2F:$7558` | 510 |
  | `$12E5` | area luar mode 12 | `2F:$7756` | 510 |

- Template farm awal disalin bank 0 `$1301` dari bank 17 dalam
  4 blok kolom 16 sel: `$5001 -> $A000`, `$5621 -> $A020`,
  `$5C41 -> $A040`, `$6261 -> $A060`, tiap blok 49 baris.
  Sel (baris, kolom) blok pertama di `$5001 + (baris*16+kolom)*2`.
  Template hanya disalin saat new game.

## Peta mode lokasi dan rantai warp

| Mode | Setup CGB | Area | Bukti |
|---:|---|---|---|
| 1 | `01:$4019` | farm | emulator |
| 2 | `02:$5039` | rumah (3 varian level `$B911`) | emulator |
| 3 | `03:$4001` | kandang sapi | tilemap + loader |
| 4 | `04:$4001` | kandang ayam | tilemap + loader |
| 5 | `05:$4001` | gudang alat | emulator tahap 1 |
| 6 | `06:$4001` | rumah kaca / layar tanam (dugaan) | kode warp gudang + tilemap |
| 7 | `10:$4001` | pegunungan/kolam (dugaan) | kode warp kandang sapi + tilemap |
| 8 | `0E:$4009` | area luar hub | kode warp + grid |
| 9 | `0E:$550D` | area luar kolam | grid + tilemap |
| 10 | `0E:$5AFE` | area luar gua/tambang-like | grid + tilemap |
| 11 | `0E:$61AB` | padang berpagar | grid + tilemap |
| 12 | `0E:$66B2` | padang berpagar | grid + tilemap |
| 15 | `0F:$638D` | event/director + fade | kode |
| 19 | `09:$4001` | kota 8 node | emulator |
| 20-27 | bank 9 | interior toko/menu | emulator (mode 23) |
| 28 | `1D:$530E` | tujuan warp khusus farm | kode, belum dipetakan |

Rantai warp yang terbukti dari kode/emulator:

- Farm pintu bangunan (sel `$80`): rumah baris 19 kolom 7 id
  `$3D`, kandang sapi baris 19 kolom 19 id `$3E`, kandang ayam
  baris 19 kolom 28 id `$3F`, gudang baris 27 kolom 24 id `$40`.
  Handler bank 1 `$6A09` menyet `$C90F` 1-4; selesai countdown,
  mode tujuan = mode sekarang + `$C90F` (1->2/3/4/5).
- Farm keluar kota: sel id `$13` flags 0 di kolom 0 baris 24-28,
  handler bank 1 `$6AD5` -> mode 19 kota. Terbukti emulator:
  jalan barat dari farm masuk kota, node awal Church.
- Rumah -> farm terbukti emulator: dari spawn rumah (128,64)
  jalan kiri lalu bawah, mode 2->1 di posisi rumah (88,131),
  mendarat depan rumah farm sekitar (120,304).
- Gudang mode 5: objek id `$80` + tombol A -> mode 6
  (`05:$413B` -> `05:$4340`); jalan utara layar atas
  (`05:$4355`, hadap `$C60D=3`, `$C60B < $38`) -> countdown ->
  mode 8 area luar (`05:$442F`), spawn varian `$CC79/$CC7B=0`;
  keluar selatan -> farm mode 1 spawn varian 3.
- Kandang sapi mode 3: keluar dengan `$CC28=$FF` -> farm,
  selain itu -> mode 7 (`03:$5680`).
- Area luar bank 14, handler pintu `0E:$44AA`: sel depan flags
  bit 0 dan id `$20` -> mode 5 gudang, `$21` -> mode 8,
  `$22` -> mode 9, `$23` -> mode 10, `$24` -> mode 11,
  `$25` -> mode 12, masing-masing menyet `$CC7B` 0-4.
  Posisi pintu dari grid: mode 8 punya `$20` (14,7), `$22`
  (11,14), `$23` (1,7), `$24` (11,0); mode 9/10 `$21` kembali
  ke mode 8; mode 11 `$21` (13,15) ke mode 8 dan `$25` (1,7)
  ke mode 12; mode 12 `$24` (14,7) kembali ke mode 11.
  Jadi mode 8-12 sudah merupakan jaringan area luar yang bisa
  dijelajahi dari gudang, bukan area mati.
- Spawn area luar bergantung `$CC7A` (asal): contoh mode 11
  `0E:$6648`, `$CC7A=0` spawn (216,216) scroll (88,112),
  selain itu spawn (120,48) scroll (40,0).

## Kota mode 19: 8 node, bukan jalan bebas

Koreksi atas catatan lama "kota hanya menu": kota adalah layar
peta satu layar dengan pemain sprite yang melompat antar node
bangunan, bukan jalan bebas dan bukan menu teks saja.

- Setup `09:$4001`: tile LZ bank 28 (`1C:$45E1 -> $8800`,
  `1C:$4001 -> $9000`, sprite `1C:$4BF9 -> $8000`, tilemap
  `1C:$4FEA -> $9800`), scroll 0, node aktif `$CD2A` (0-7),
  record node 16 byte di bank 9 `$40DC` + node*16, posisi sprite
  pemain dan papan nama dari tabel `$41BD/$41CD/$41DD`.
- Node terbukti screenshot emulator (jam diset siang khusus tes
  karena toko tutup malam): 0 Exit, 1 Flower Shop, 2 Juice Bar,
  3 Carpenter, 4 Church, 5 Tool Shop, 6 Restaurant,
  7 Animal Shop. Bukti: `Screenshot-HMGBC-Kota-8Node.png`.
- Tombol arah memindah node, papan nama sprite berganti, tombol
  A masuk mode toko 20-27 (terbukti node 5 Tool Shop -> mode 23
  dengan portrait penjaga dan window dialog; bukti
  `Screenshot-HMGBC-Toko-NPC-Portrait.png`). Posisi dunia pemain
  `$C606/$C608` tidak berubah di kota; yang bergerak hanya OAM.
- Untuk target kota ala FoMT, mode 19 adalah fondasi paling
  murah: node bisa ditambah/diubah jadi rumah NPC, tetapi jalan
  bebas di kota berarti mode baru atau mengubah handler node
  menjadi gerak grid seperti farm.

## Area uji tahap ini (terbukti emulator)

Patch terpisah `Mod-HMGBC-AreaNPCUji.ips` (463 byte), sumber
`asm/src/mod_area_npc_uji.asm`, builder
`tools/build_patch_area_npc_uji.py`, tes
`tools/tes_patch_area_npc_uji.py`. Tidak digabung ke launcher,
tidak mengubah mod teks, dan tidak bisa digabung mentah dengan
patch HUD stamina karena memakai hook `$04DA` + trampoline
`$00E4` yang sama (gabungan harus satu trampoline memanggil dua
rutin; belum dibuat).

Isi area uji: pagar metatile `$0F/$01` di template farm baris 22
kolom 5, 6, 8, 9 dengan celah jalan kolom 7, selatan rumah.
Karena template hanya disalin saat new game, area uji muncul di
save baru, bukan save lama.

Hasil tes PyBoy CGB (`SEMUA TES LULUS`):

- New game -> keluar rumah -> farm mode 1 posisi (120,304),
  pagar dan NPC terlihat. Bukti
  `Screenshot-HMGBC-AreaNPCUji-Farm.png`.
- Pemain jalan ke barat NPC (144,320), NPC 6 sprite tampil.
  Bukti `Screenshot-HMGBC-AreaNPCUji-NPC.png`.
- Jalan kanan menabrak sel NPC, berhenti x=152 (tidak menembus
  kolom 10). Jalan selatan di kolom 5 menabrak pagar, berhenti
  y=336 sebelum baris pagar 22. Bukti
  `Screenshot-HMGBC-AreaNPCUji-Pagar.png`.
- Celah pagar kolom 7 bisa dilewati sampai y=416 selatan pagar.
  Bukti `Screenshot-HMGBC-AreaNPCUji-Celah.png`.
- Diff patch hanya 413 byte di wilayah izin: hook, trampoline,
  5 sel template farm, kode bank 41 `$7600-$7786`, checksum.
  IPS terverifikasi diterapkan ke ROM asli = ROM mod persis.

## Ruang kosong dan kebutuhan berikutnya

- Padding `$FF` akhir bank total 29.781 byte. Kandidat besar:
  bank 32 `$71D4` 3628 (sudah dipakai HUD mulai `$7200`, jangan
  tabrak), bank 41 `$7567` 2713 (dipakai patch uji mulai
  `$7600`), bank 9 `$7597` 2665, bank 15 `$78AE` 1874,
  bank 31 `$7932` 1742, bank 38 `$7A63` 1437, bank 28 `$7ACD`
  1331, bank 6 `$7B06` 1274, bank 11 `$7C17` 1001.
- Satu area interior baru ala rumah butuh kira-kira: tile BG
  terkompresi 2x ~700-1200 byte, sprite ~700-1200, tilemap
  ~300, atribut ~170, grid mentah 340-510, setup+VBlank+handler
  300-800 byte kode, spawn record 16 byte per pintu. Total
  realistis 3-5 KiB per area baru bila tile tidak berbagi;
  berbagi tile area luar bank 10 seperti mode 8-12 menekan
  kebutuhan jadi tilemap+grid+handler saja (~1 KiB).
- Mode baru tidak bisa ditambah begitu saja: tabel mode tetap
  42 entri. Pilihan realistis: (a) pakai ulang mode yang jarang
  dipakai, (b) satu mode hub dengan sub-area dipilih variabel
  (seperti mode 8-12 memakai `$CC7B`), atau (c) perluas tabel
  mode dan semua tabel sejajarnya (musik/setup/VBlank/STAT) —
  pekerjaan besar, belum terbukti aman.
- DMG: patch uji area (pagar template) berlaku juga di DMG
  karena template farm sama, tetapi NPC uji hanya CGB. Data
  area baru harus dibuat dua sisi (bank CGB dan pasangan +32)
  atau dinyatakan CGB saja.

## Kota uji jalan bebas tahap 3 (mode 8 dipakai ulang)

Patch terpisah `Mod-HMGBC-KotaUji.ips` (944 byte, MD5
`a9b1d55465b6ac619a310fac06cb5814`), builder
`tools/build_patch_kota_uji.py`, tes `tools/tes_patch_kota_uji.py`.
Belum masuk launcher dan belum digabung HUD/teks; koordinasi lewat
IPS/docs saja, rebuild launcher final oleh koordinator.

Area luar mode 8 (hub utara gudang alat) diubah jadi kota uji kecil
jalan bebas, bukan kota penuh ala FoMT dan bukan mengubah kota node
mode 19. Empat pintu warp asli dipertahankan: utara grid (1,7) id
`$23` ke mode 10, barat (11,0) id `$24` ke mode 11, timur (11,14)
id `$22` ke mode 9, selatan (14,7) id `$20` balik gudang mode 5.
Spawn dari gudang `(120,208)`.

Layout 15x15 sel terpakai: jalan vertikal kolom 6-8, jalan
horizontal baris 11, plaza baris 7-8 kolom 5-9, empat bangunan
dummy solid 3x2 sel, pohon/tunggul solid, pagar keliling, celah
pintu utara/barat/timur, tangga pintu selatan. Bangunan masih
dummy: belum ada interior toko/rumah NPC baru, NPC kota, jadwal,
atau hati.

Data yang diubah builder (diff hanya wilayah izin + checksum,
706 byte berubah, IPS terverifikasi = ROM mod persis, MD5 ROM mod
lokal `0d8986513f908b0d02fbb9fe05ac9928`):

- Tilemap mode 8 CGB bank 10 `$54E5` dan DMG bank 42 `$54E5`:
  tilemap kota 1024 byte terkompres LZ baru 236 byte, muat slot
  asli 452 byte.
- Atribut CGB mode 8 bank 32 `$4566`: atribut kota 1024 byte
  terkompres 144 byte, muat slot asli 178 byte. Tanpa ini tile
  yang dipindah tampak belang karena palet atribut asli mengikuti
  posisi objek lama.
- Grid collision/warp bank 47 `$704C`, 510 byte: sel bebas
  `00/00`, solid `00/81`, pintu `[id]/81`.

Tes PyBoy input berskrip lulus CGB dan DMG: new game -> farm ->
gudang mode 5 -> kota uji mode 8 `(120,208)` -> plaza `(120,120)`
-> utara `(120,64)` -> tabrak bangunan dummy berhenti `(136,204)`
tidak menembus -> warp selatan balik gudang mode 5 `(88,45)`.
Screenshot `Screenshot-HMGBC-KotaUji-1-Masuk.png` sampai
`Screenshot-HMGBC-KotaUji-5-BalikGudang.png`,
`Screenshot-HMGBC-KotaUji-DMG-Plaza.png`, kontak
`Kontak-Tahap3-KotaUji.png`, dan video slideshow berlabel
`Video-Tes-HMGBC-Tahap3-Teks-KotaUji.mp4` sudah dilihat sendiri:
jalan/plaza/tangga/pagar terbaca, bangunan dummy dinding tan trim
atap biru, pohon berupa tunggul merah kecil.

Hambatan berikutnya: interior bangunan kota, NPC kota/jadwal/hati,
perluasan tabel 42 mode, dan penggabungan patch kota dengan
HUD/teks/launcher belum dibuat. Mode 8 asli sebagai hub area luar
digantikan layout kota uji walaupun empat warp dipertahankan.
Hardware asli/APK HP asli belum dites; bukti dari PyBoy.

## Belum terbukti / hambatan

- Identitas persis mode 6 dan 7 masih dugaan dari tilemap dan
  kode warp; belum dimasuki di emulator pada tahap ini.
- Mode 28 dan warp farm `$C90F` 6-10 belum dipetakan tujuannya
  secara in-game.
- Encoder LZ belum ada; tilemap area statis baru belum bisa
  dibuat tanpa encoder atau penulisan mentah di padding.
- Makna lengkap flags metatile dan id metatile per area belum
  dinamai satu-satu; baru id pintu/objek penting yang pasti.
- Area uji hanya save baru. Menerapkan perubahan grid ke save
  lama perlu kode yang menulis sel saat setup farm, dengan
  risiko menimpa tanaman/bangunan pemain — belum dibuat.

## Kota diperluas tahap 4 jalur B (pusat + utara + kolam timur)

Patch terpisah diperbarui `Mod-HMGBC-KotaUji.ips` (1.962 byte,
MD5 `74d46476858a058d2debe57d8f4323d4`), builder
`tools/build_patch_kota_uji.py`, tes `tools/tes_patch_kota_uji.py`.
Belum masuk launcher. Overlap IPS terhadap teks Indonesia, HUD
stamina, dan Fondasi NPC Uji versi terkini hanya global checksum
header `0x014E-0x014F` (parse IPS langsung); gabungan keempatnya
+ hitung ulang checksum terbukti jalan di PyBoy sampai plaza kota
(`Screenshot-HMGBC-GabunganTahap4B-KotaPlaza.png`, MD5 ROM
gabungan lokal `bf5baa6b304338cd7c95cfb623556629`).

- **Pusat mode 8** lebih padat dari tahap 3: 4 bangunan dummy
  3x2, 2 kios 1 sel, plaza 5x4, 4 pohon, jalan vertikal kolom
  6-8, jalan horizontal baris 4 dan 10-11, pagar keliling.
  Empat pintu asli dipertahankan: utara mode 10, barat mode 11,
  timur mode 9, selatan balik gudang mode 5.
- **District utara mode 10** (grid 14 baris): 2 bangunan, 2
  kios, plaza, 4 pohon, jalan vertikal + 2 horizontal, pagar,
  pintu selatan balik pusat. Tilemap LZ 244/251 byte slot,
  atribut 142/145. Sprite Peri Panen asli berdiri di jalan
  tengah dan menghalangi kolom tengah; pemain bisa lewat jalur
  samping (terbukti tes, bukan bug patch).
- **Timur mode 9**: kolam asli dipertahankan sebagai taman kota
  (tileset-nya beda dari mode 8/10), pintu barat balik pusat.
- **Barat mode 11/12 tidak diubah — hambatan persis:** itu
  ladang Peri Panen. Setup mengubah sel bebas grid WRAM jadi
  tanah solid `62/01`/`63/01`, dan pemain terkunci di spawn
  pintu timur (208,208) bahkan di ROM asli (terbukti emulator
  tahap 4, rute sama di ROM asli dan mod). District barat
  butuh mengubah kode handler ladang, di luar patch data
  jalur ini; jangan klaim kota barat jalan bebas sebelum
  handler itu dibedah jalur asm.
- Encoder LZ optimal baru `kompres_optimal` di
  `tools/lz_tilemap.py` (DP token termurah) untuk slot sempit;
  round-trip lulus, hasil stream asli mode 8 449 byte vs
  greedy 455. Catatan lama "encoder LZ belum ada" di bagian
  hambatan bawah sudah kedaluwarsa sejak tahap 3.
- Atribut CGB district utara dari rantai stream bank 32
  (`$46B0`, sesudah mode 8 `$4566` dan mode 9 `$4618`);
  warna screenshot tidak belang, jadi urutan rantai mode
  8/9/10 terkonfirmasi visual.

Tes PyBoy input berskrip lulus CGB + DMG: gudang -> pusat ->
plaza -> utara -> plaza utara -> balik pusat -> kolam timur ->
balik pusat -> tabrak bangunan dummy berhenti x=136 (tidak
menembus) -> warp selatan balik gudang; DMG pusat + utara.
Screenshot `Screenshot-HMGBC-KotaUji4-*.png`, kontak
`Kontak-Tahap4-KotaUji.png` sudah dilihat sendiri: jalan,
plaza, bangunan atap biru dinding tan, kios, pohon tunggul,
pagar, dan tangga terbaca; bangunan tetap dummy tanpa
interior/NPC kota/jadwal/hati. Hardware asli belum dites.

## Kota lanjutan tahap 5 jalur B (interior + NPC kota + barat)

Patch diperbarui `Mod-HMGBC-KotaUji.ips` (4.321 byte, MD5
`f5313613bfc01cccd0c217de59de3a10`), builder
`tools/build_patch_kota_uji.py` + kode
`asm/src/mod_kota_uji.asm`, tes `tools/tes_tahap5_kota.py`.
Detail + bukti: `LAPORAN-TAHAP5-JALUR-B.md`.

- **Interior kedai mode 12**: pintu sel id `$25` di bangunan
  barat laut pusat (baris 3 kolom 4) masuk interior spawn
  (120,208); pintu keluar id `$21` baris 14 kolom 7 balik
  pusat. Asal interior memberi `$CC7A=4` yang tidak ada di
  tabel spawn/scroll mode 8 asli (0..3); handler di bekas
  fungsi soil menambah spawn depan kedai (72,72) CGB+DMG,
  asal lain memakai tabel asli persis.
- **District barat mode 11 dibuka**: hambatan ladang Peri
  tahap 4 adalah panggilan soil setup (grid `14:$67F8` /
  `46:$6793` dan cap tilemap `14:$750A` / `46:$74A5` untuk
  mode 11+12); keempatnya di-NOP per mode/sisi, lalu
  tilemap/grid barat diganti district (spawn 208,208, pintu
  timur id `$21` balik pusat spawn 32,176). Sprite Peri asli
  tetap berdiri dekat pintu timur dan menghalangi sebagian
  lane; lane y=208 bisa lewat.
- **NPC kota pertama Sari**: diam di interior (168,104),
  sprite bentuk redesain pemilik palet OBJ 5 teal, dialog
  Indonesia 2 varian bergilir lewat id pesan 84 (entri
  placeholder kosong, tidak bentrok id 11 NPC farm).
  Dispatcher kota superset HUD+NPC+kota (flag `$00F3`, kode
  bank 15); launcher menerapkan kota terakhir, IPS manual
  juga harus kota terakhir. Refresh tile kota dilewati di CGB
  bila mod NPC farm terpasang (tile `$D0-$D5` sama) supaya
  total tulis VRAM tetap 8 byte/frame (pelajaran LY144).
- Slot stream: barat tilemap 220/228, atribut 130/136;
  interior tilemap 158/179, atribut 125/129.

## Kota berfungsi tahap 6 jalur B (4 interior + layanan asli)

Patch diperbarui `Mod-HMGBC-KotaUji.ips` (5.739 byte, MD5
`c4fd1535e3d7a85917c9333e568e916a`), builder
`tools/build_patch_kota_uji.py` + kode
`asm/src/mod_kota_uji.asm`, tes `tools/tes_tahap6_kota.py`.
Detail + audit bug: `LAPORAN-TAHAP6-JALUR-B.md`.

- **Empat bangunan pusat bisa dimasuki**: kedai Sari (barat
  laut), toko bunga Rani (timur laut), toko alat Dimas
  (barat daya), restoran Bimo (tenggara). Keempatnya memakai
  ulang interior mode 12; sub-area `$CEF6` dipilih dari
  posisi pemain saat mendekati pintu (utara/selatan dari y,
  barat/timur dari x 120), spawn keluar per sub-area di
  depan bangunan asal. Layout ruang sama; NPC, palet OBJ 5,
  dialog (id pesan placeholder 84-86), dan layanan beda.
- **Layanan asli tersambung**: ngobrol Rani/Dimas membuka
  toko bunga mode 20 / toko alat mode 23 asli sesudah dialog
  tutup (node `$CD2A` diset 1/5; keluar toko balik kota
  node mode 19, perilaku asli). Beli benih lobak terbukti
  uang 500->380 dan stok benih +1. Bimo jual makan 100G:
  uang SRAM `$B8EF` berkurang, stamina +30 lewat AddStamina
  asli `$1AE6`; uang kurang (id 88) dan kenyang (id 89)
  tidak dipotong.
- **NPC plaza Tia** berkeliaran horizontal x 88..152 y 120
  di pusat (1 px/4 frame, berhenti saat dialog), dialog
  id 90. Badan NPC kota tidak solid (bisa ditembus).
- Dialog kota pindah ke padding bank 9 `$7700` (bank 15
  tidak muat 7 id); dispatcher superset tetap, kota
  diterapkan terakhir.
- Audit bug tahap 6: 32/32 kombinasi toggle HUD/teks/NPC/
  kota x CGB/DMG dari savestate pusat OK, dialog spam
  A/B/arah/Start/Select tidak tumpang/warp, tidur maju hari
  + save + reboot CONTINUE utuh. Bug ditemukan/diperbaiki:
  deteksi sub-area utara selalu bunga (`xor a` menghapus
  carry `cp` sebelum `jr c`).

## Integrasi final tahap 6 (B + C satu IPS)

Builder yang sama kini menghasilkan satu IPS final
`Mod-HMGBC-KotaTahap6.ips` (11.322 byte, MD5
`331a5fcd0377738d4a026ddd85b1b165`; alias
`Mod-HMGBC-KotaUji.ips` isi sama) berisi kota jalan bebas +
Sari/Raka tahap 6 + perbaikan shipping. Tidak ada urutan
IPS kota vs NPC kota yang bisa salah lagi; IPS ini tetap
diterapkan terakhir sesudah HUD/teks/NPC farm (dispatcher
superset v2 bank 9, flag kota `$00F3`, tahap 6 `$00F4`).

Keputusan integrasi:

- **Kedai sub-area 0 digerbang** di `mod_kota_uji.asm`:
  gambar/dialog/palet NPC kota lama dimatikan khusus kedai,
  Sari terjadwal tahap 6 yang tampil (tidak dobel, tidak ada
  dialog hantu saat Sari di plaza/barat/pulang). Gerbang
  `ret` percobaan jalur C yang mematikan semua NPC kota
  dicabut, jadi Rani/Dimas/Bimo/Tia tetap hidup.
- **Tia digeser ke jalur selatan plaza y 152** (x 88..152)
  supaya tidak bentrok Sari siang / Raka Minggu di
  (120,120); ketiganya hidup bersamaan, dialog zona
  tumpang tindih dimenangkan tahap 6 (VBlank jalan duluan).
- **Jadwal Sari kedai pagi cek sub-area 0**: mode 12 dipakai
  bersama 4 interior, tanpa cek ini Sari ikut tampil di
  interior Rani/Dimas/Bimo pagi hari.
- **Dialog kota pindah bank 11 `$7C17`** (946 byte): posisi
  lama bank 9 `$7700` menimpa dialog level/hadiah NPC farm
  di gabungan toggle. Bank 11 bebas di semua mod lain.
- **Palet hati tahap 6 diperbaiki**: blok hati ditulis ke
  palet OBJ 6 (indeks `$B0`), bukan mendarat di palet 4
  entitas district.
- **Bug shipping asli diperbaiki**: koleksi di Exit kota
  jam 16 di-NOP (CGB bank 9 `$42C2`, DMG bank 41 `$42B5`),
  event farm jam 17 mengoleksi sekali + dialog, tidur
  membayarnya. Terbukti CGB+DMG, pembanding ROM asli masih
  kehilangan shipping.

Audit final (`tools/tes_tahap6_kota.py`,
`tools/tes_tahap6_npc_kota.py`, `tools/tes_tahap6_final.py`):
32/32 kombinasi toggle dari savestate farm (shadow OAM
dibersihkan; kota off jalan dicek di farm karena grid mode 8
asli mengunci spawn pusat), warp landing semua pintu,
collision, dialog spam, plaza bertiga, interior pagi,
dialog level farm gabungan, tidur/save/reboot. Detail:
`LAPORAN-TAHAP6.md`.

## Perbaikan bug + kota rumah aset asli (29 Des 2026)

- **NPC rumah jalan samping nempel tembok**: tiga sebab.
  Target malam pasangan lama (72,72) di dalam lemari dan
  rute menyamping dulu di y88 sepanjang perapian; byte arah
  menoleh tertimpa `pop bc` (arah jadi 104/72, bukan 0-15);
  offset tile set samping `set*128` meluber 8-bit sehingga
  sprite depan tampil saat jalan samping (juga NPC farm).
  Perbaikan: target lantai bebas, jalan samping hanya jalur
  tengah y104-120, sanitasi arah/posisi basi, byte tinggi
  offset `set>>1`. Pasangan/anak tetap jalan 4 arah.
- **Dialog Sari/Raka mati**: far-call `KotaLebihDekat6`
  masih bank 31 padahal kode pindah bank 10 integrasi
  tahap 7. Diperbaiki ke bank 10; scan pesaing kini juga
  menolak entri hadir basi beda mode (`HADIR_MODE`).
- **Overlap WRAM**: temp append tahap 6 memakai
  `$CEF7-$CEFA` = state NPC farm; dipindah ke temp kota
  transient `$CFC6-$CFC9`. Temp baris append keluarga
  dipisah dari penghitung refresh tile (`$CFDE`).
- **NPC farm sesudah nikah** berhenti total di jadwal,
  gerak, dan dialog (gate blok keluarga `$BA80/$BA81`),
  bukan hanya gambarnya disembunyikan.
- **Rute interior** Bimo/Beni/Nadia digeser menghindari
  meja/altar; kotak dialog rumah dipersempit; bayi diam
  dekat perapian (72,96), tidak menghalangi jalur kasur.
- **Desain kota rumah aset asli**: bangunan district
  8/10/11 memakai tile rumah farm asli (atap merah
  AB/AC/AD/BC, jendela 7C/4C/4D, pintu kayu 69/6A/6B/7B,
  dinding B5/B6/B9/7D) + palet atap/dinding farm, ditanam
  runtime 8 byte/frame ke slot bangunan lama dengan
  verifikasi tanda. Interior mode 12 memuat tile aslinya
  sendiri dan palet kota dipulihkan, jadi rak/meja tidak
  berubah. Kios jadi rumah kecil atap merah.
