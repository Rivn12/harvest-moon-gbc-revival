# Peta Sistem Game — Harvest Moon GBC (USA)

Tahap 2–3 jalur A: pemetaan sistem + fungsi bernama. Bukti dari
disassembly traversal tahap 1, pembacaan kode bank 0/1/2/3/4/17/29,
decode teks, dan tes emulator PyBoy mode CGB (diff RAM/grid +
screenshot). Yang belum terbukti ditandai **dugaan**. ROM/save
pengguna tidak disertakan di paket mana pun.

## Ringkasan kemajuan assembly bernama

- Bank 0 readable: **179 label bernama, 4.067 instruksi, 7.576 byte
  kode** terverifikasi byte-identik per rentang (22 blok), naik dari
  80 label / 2.281 byte di tahap 1.
- Persen jujur: 7.576 / 11.624 byte kode bank 0 terjangkau traversal
  = **65,2% kode bank 0**; 7.576 / 1.048.576 = **0,72% ROM**.
  Traversal kode keseluruhan tetap 21,98% ROM (tidak berubah —
  tahap ini menamai, bukan menambah jangkauan traversal).
- Verifikasi: `make readable` → semua 22 rentang IDENTIK;
  `make verify` → rebuild incbin byte-identical, MD5
  `498c0a50a5e5cde16127617a97ad6162`, `cmp` bersih.

## Arsitektur mode & transisi area

Mode game di WRAM `C0A7` (42 mode), offset DMG/CGB `C0BC`.
Tabel far-call per mode: setup `$0297` (84 entri), VBlank `$0576`
(84), STAT `$3345` (42), musik `$0066` (42). Mode terbukti dari
emulator:

| Mode | Area | Bukti |
|---|---|---|
| 1 | Farm luar | emulator, musik musim `PlaySeasonMusic $0ece` |
| 2 | Rumah pemain | emulator |
| 3, 4, 6 | Bangunan farm lain (dugaan kandang sapi/ayam/stable) | musik musim sama dengan mode 1/2/5 |
| 5 | Gudang alat | emulator |
| 7, 10–12 | Area luar lain (dugaan kota/pasture/gunung) | handler bank `$0e`/`$10` |
| 8, 9, 13, 14 | Menu/status (dugaan) | handler bank `$0e`/`$10` |
| 15, 37 | Layar khusus bank `$0f`/`$2f` (dugaan festival/lomba) | tabel mode |
| 16–18, 28, 29, 32, 35, 36, 39, 41 | Layar bank `$1d` (dugaan toko kota/menu) | tabel mode |
| 19–27, 30, 31 | Event/cutscene bank 9 (dugaan) | teks event bank 9 |
| 33 | Layar bank 6 (dugaan peta/telepon) | STAT handler khusus |
| 34 | Link serial bank `$1f` | `SerialHandler $3408` |
| 38 | Dialog bank 7 | tabel mode |
| 40 | Layar bank 2 | tabel mode |
| 0, 32 | Default/boot (`$20`) | `Reset $0150` |

Transisi terbukti: pintu rumah farm↔rumah (mode 1↔2), pintu gudang
alat (1↔5). Posisi pemain piksel `C606/C607` (X), `C608/C609` (Y);
arah hadap `C60D`; posisi layar `C60A/C60B` (dugaan).

## Peta farm (grid SRAM)

- Grid peta hidup di **SRAM `A000`–`B87F`**: 49 baris × stride
  `$80`, 64 sel per baris, tiap sel 2 byte (tile + atribut).
  Diisi `InitFarmGridSram $1301` dari bank `$11` (4 strip sumber
  `$5001/$5621/$5c41/$6261`, pasangan CGB bank `$31`).
  Baris 0 dan 45 = pagar penuh, baris 46–48 = pengisi.
- Render grid awal (emulator) menunjukkan: rumah di kolom ±4–10
  baris 12–18, ladang di kolom 7–29 baris 20–28, gudang alat
  kolom 24–28 baris 22–26, bangunan lain di kolom 29–32/47–50/
  31–35/6–9, dan celah keluar di tepi barat baris 24–28
  (dugaan jalan ke kota).
- `CopyAreaGridChunk $10f5` menyalin potongan grid area
  `B911` (0/1/2) dari bank `$11` ke `A688` (6 baris × 14 byte) —
  dugaan potongan area bangunan yang bisa berubah (ekspansi).
- Tile peta digambar 2×2 oleh `DrawMapTile2x2 $1391` dan variannya
  dari tabel bank `$11` (`$694d/$6ba9/$697d` menurut bit atas
  record sel).

## Tanaman

Terbukti emulator di ladang (sel grid `AE26`, kolom 19 baris 28):

- Cangkul (Hoe id `$0c`) di tanah kosong: byte sel `0 → $11`
  (tanah tercangkul), stamina −2.
- Benih Turnip (id `$04`) di tanah tercangkul: sel `$11 → $90`,
  byte atribut `0 → $40`, stamina −1. Koreksi tahap 3: stok benih
  SRAM memang berkurang 1 per pemakaian (Turnip `B8D2`); tes
  tahap 2 tidak memeriksa byte stok itu. Screenshot
  `screenshot-tanam-turnip.png`.
- Watering Can (id `$0a`) di petak itu: stamina −2, grid tidak
  berubah dalam tes ini — dugaan kaleng kosong (belum diisi air)
  atau flag siram di byte lain. **Belum terbukti.**
- Handler pakai item di bank 1 `$5f37`: dispatch per id item.
  Benih id `$03`–`$07` dan `$4e`–`$51` (9 jenis: Grass, Turnip,
  Potato, Tomato, Corn, Eggplant, Peanut, Carrot, Broccoli).
- Harga benih (teks toko bank 27 `$7773`): Turnip 120G, Potato
  150G, Tomato 200G, Corn 300G, Eggplant 150G, Peanut 200G,
  Carrot 300G, Broccoli 500G, Grass 500G per kantong.
- Pertumbuhan per hari, musim tanam per jenis, dan harga jual
  panen: **belum terbukti** (perlu tes tidur berhari-hari).

## Hewan

- Sapi: record SRAM `B949` stride 22 byte (`$16`), 4 record
  terbukti di kode bank 3 (`B949/B95F/B975/B98B`), bitmask
  kehadiran `B948` bit 0–4 (dugaan maks 5 sapi), buffer kerja
  `BA12`. Harga beli 5000G (teks toko bank 27).
- Ayam: record `B9A7` stride 12 byte di kode bank 4
  (`B9A7/B9B3/B9BF/B9CB/…`), buffer `BA28`. Harga beli 500G.
  Jumlah maks ayam belum dihitung dari kode.
- Pakan: Cow Feed id `$10`, Chicken Feed id `$11`; jumlah fodder
  `B93A/B93B` dan material `B938/B939` clamp 999
  (`ClampFormatB93A/B938` bank 0), digit tampil `B930`–`B932` /
  `B92D`–`B92F`. Silo menyimpan fodder (dialog tur farm id 63–64).
- Telur dijual 75G ke NPC (dialog id 53). Susu/keju/mentega ada di
  teks toko (Milker, Cheese Maker, Butter Maker) — harga dan
  mekaniknya **belum terbukti**.
- Field record hewan (nama, umur, hati, sakit) belum dipetakan.

## Musim, waktu, cuaca

- `GameClockTick $0673`: `B880` hitung 0–29 → `B881` 0–14 per jam
  (1 satuan = 4 menit game) → `B882` jam 0–23 → `B883` tanggal−1
  0–29 → `B884` musim 0–3 (Spring/Summer/Fall/Winter) → `B885`
  tahun, cap 98. Jam berhenti bila flag `CB81/CB4E/CB56` aktif
  (dialog/menu/dalam ruangan tertentu). Pukul 05:14 memasang flag
  `BA40` (dugaan pemicu pesan jam 6 pagi).
- Tile status: `UpdateHourTiles $070b` (tabel `$0763`, format
  12 jam + flag AM/PM), `UpdateDayTiles $07ab` (tanggal 01–30,
  hari = (musim×30 + tanggal−1) % 7, Senin = 0),
  `UpdateSeasonTiles $08b7` (tile nama musim).
- Cuaca/event di `B8A0`: 0 normal, 1 dan 3 memicu musik khusus
  (`PlaySeasonMusic`), 3 = badai/hurricane (kode bank 2 `$479f`
  memasang `B8A0=3` + nama cuaca `B924`). `B89F` = cuaca besok
  (dugaan, dari pasangan tulis bank 2). Jadwal event `B8A1/B8A2`
  = tanggal pemicu (bank 2 `$46bb/$4742`), `FF` = belum dijadwal,
  `$80` = selesai. Arti persis nilai 1 vs 2 (hujan vs salju)
  **dugaan** dari dialog ramalan cuaca id 12–21.
- RTC MBC3 hanya jam dinding (`RtcRead $0d22`), timestamp simpan
  di `B886`–`B889`.

## Uang & harga

- Uang **24-bit** `B8EF`–`B8F1`, clamp maks **99.999**
  (`ClampFormatMoney $1056`), mirror WRAM `CCCA`–`CCCC`, digit
  tampil `B928`–`B92C`. Uang kerja transaksi `CCC2`–`CCC4`
  (`AddMoneyCcc2 $1162`, clamp sama).
- `AddBcToMem16 $0cce` adalah penambah 16-bit umum (220 situs
  panggil); `AddBcToMem24 $0cbb` untuk nilai 24-bit bertanda.
- Harga terbukti dari teks: sapi 5000G, ayam 500G, Brush 800G,
  Orange Juice 300G, benih di atas, telur (jual ke NPC) 75G,
  uang di laci rumah 1000G. Harga alat lain/ekspansi rumah
  **belum terbukti**.

## Alat & inventaris

- Inventaris 3 slot SRAM `B8F8`–`B8FA` (`$ff` = kosong), slot
  terpilih `B8FB` (awal 2 = kosong). Ambil Hoe dari gudang:
  `B8F8 = $0c`, `B8FB = 0`, nama tampil `B924`–`B927` = "Hoe"
  (terbukti emulator). START mengganti slot.
- Id item (tabel `$1b20` + dispatch bank 1 `$5f37`):
  `$00` Cow Medicine, `$01` M.Potion, `$02` Cow Bell (dugaan),
  `$03` Grass Seeds, `$04` Turnip, `$05` Potato, `$06` Tomato,
  `$07` Corn, `$08` Milker (dugaan), `$09` Brush (dugaan),
  `$0a` Water Can, `$0b` Sickle, `$0c` Hoe, `$0d` Hammer,
  `$0e` Ax, `$10` Cow Feed, `$11` Chicken Feed, `$12` Sprinkler,
  `$13` Super Sickle, `$14` Super Hoe, `$15` Super Ax,
  `$16` Super Hammer, `$4e` Eggplant, `$4f` Peanut, `$50` Carrot,
  `$51` Broccoli, `$52` P.Medicine, `$53` Pick Ax, `$54` Umbrella,
  `$55` Fishing Rod (dugaan, tidak ada di dispatch farm).
- Koreksi tahap 3: `B8EA` **bukan** level alat, melainkan tahap
  kuda (0 belum ada, 1 anak kuda, 2, 3 dewasa); bonus animasi
  +12/+24 di `SetEntityC780AnimTool $15fd` mengikuti tahap itu.
  Upgrade alat adalah item Super terpisah (`$13`–`$16`).
- Stamina: `B8ED` sekarang, `B8EE` maks (**terbukti** dari
  `AddStamina $1ae6` yang clamp ke `B8EE`), −2 per ayunan alat,
  −1 tanam benih, +30/+20/+10 makan (`MealStamina $1afe`,
  jenis makan `CB8D`), +20 makan siang, pulih penuh tidur.
  `B8F2` = nilai bertanda clamp 0–255 (`AddSignedB8F2 $0f47`,
  dugaan kebahagiaan/kesehatan), `B8EB` awal `$80` (dugaan).

## Save SRAM

- Save adalah **state SRAM hidup utuh** 8 KiB `A000`–`BFFF`:
  grid peta `A000`–`B87F`, state game `B880`–`BA5F` (kurang
  lebih), sisanya buffer. Tidak ada salinan save terpisah yang
  ditemukan; game menulis langsung ke SRAM saat bermain.
- Validasi save (`1d:$440c`): magic 16 byte di `BFF0` =
  `BackUp_Check!#$%` (ASCII) **dan** 16 byte di `A002` cocok
  pola baris pagar grid (`$0e` lalu `$01`×15). Tidak ditemukan
  checksum isi save — **dugaan tidak ada**, hanya dua cek itu.
- New game (`1d:$521e`): nolkan `A000`–`BFFE`, reset RTC, isi grid
  farm, jam 6, tanggal−1 = `$ff` (jadi 0 saat bangun pertama),
  stamina 100/100, uang 500, inventaris kosong, `B906 = 1`.
- Nama pemain 4 tile `B8F4`–`B8F7`, nama hewan `B8DC`–`B8DF`
  (dugaan dari init `1d:$51e5`), gender/pet `B8EC`/`B8DB`
  (dugaan dari init yang sama).

## Sprite pemain & NPC

- Entitas WRAM stride `$20`: pemain `C600`, lalu `C620`, `C640`,
  … `C760`, `C780`, `C7A0`, `C800`, `C820`. Field terbukti:
  `+0` aktif, `+2` id animasi, `+6/+7` X piksel, `+8/+9` Y piksel,
  `+10/+11` posisi layar (dugaan), `+13` arah hadap pemain.
- Setter animasi bank 0: `SetPlayerAnim $151d`,
  `SetEntityC800Anim $152a`, `SetEntityC820Anim $156b`,
  `SetEntityC760AnimA/B/C $15ae/$15cb/$15e4`,
  `SetEntityC780AnimTool $15fd`, `SetEntityC7A0AnimA/B $1622/$163d`.
- OAM di rumah: pemain 6 sprite 8×16 tile 0–5, anjing 4 sprite
  tile `$6a`–`$7a` (terbukti emulator). Di farm 6/40 slot terpakai.
- Tile sprite disalin per frame dari bank grafik DMG/CGB
  (`CopyTileIfFlagged $235e`: bank `CB60+$18` CGB / `+$38` DMG)
  dan antrean `QueueTileCopy8000 $0994`. Bank sumber sprite
  pemain persisnya **belum dipetakan** (nilai `CB60` per mode).
- NPC kota: kota adalah menu toko (teks bank 27), bukan peta jalan
  bebas — belum ditemukan entitas NPC kota yang berjalan.
  NPC event muncul lewat dialog bank 7 (Maria, Nina, dll.).

## Tabel alamat RAM/SRAM penting

| Alamat | Isi | Status |
|---|---|---|
| `A000`–`B87F` | grid peta farm 49×64 sel × 2 byte | terbukti |
| `B880` / `B881` / `B882` | sub-menit 0–29 / menit 0–14 / jam 0–23 | terbukti |
| `B883` / `B884` / `B885` | tanggal−1 0–29 / musim 0–3 / tahun cap 98 | terbukti |
| `B886`–`B889` | timestamp RTC saat simpan | terbukti |
| `B88B` | tanggal tampil 1–30 | terbukti emulator |
| `B88C` / `B88D` | flag event/dialog | dugaan |
| `B892`, `B89B` | awal `$80` | dugaan |
| `B89F` / `B8A0` | cuaca besok / cuaca hari ini | dugaan/terbukti sebagian |
| `B8A1` / `B8A2` | tanggal jadwal event | terbukti kode |
| `B8C5`–`B8CC` | stok makan/minum rumah (koreksi tahap 4, bukan afeksi NPC) | terbukti |
| `B8DC`–`B8DF` | nama hewan 4 tile | dugaan |
| `B8DB` / `B8EC` | pilihan pet / gender | dugaan |
| `B8EA` | tahap kuda 0–3 (koreksi tahap 3) | terbukti kode |
| `B8EB` | awal `$80` | dugaan |
| `B8ED` / `B8EE` | stamina / stamina maks | terbukti |
| `B8EF`–`B8F1` | uang 24-bit maks 99999 | terbukti |
| `B8F2` | nilai bertanda clamp 0–255 | dugaan |
| `B8F4`–`B8F7` | nama pemain 4 tile | terbukti |
| `B8F8`–`B8FA` / `B8FB` | inventaris 3 slot / slot terpilih | terbukti |
| `B902` | awal `$16` | dugaan |
| `B905` / `B906` | pilihan menu status | terbukti kode |
| `B90A` / `B90B` | flag tile status / flag grid | dugaan |
| `B90C`–`B90E` | lebar + alamat grid aktif | terbukti kode |
| `B911` | varian area grid 0/1/2 | terbukti kode |
| `B912`–`B923`, `BA44`–`BA5F` | buffer tile status/dialog | terbukti sebagian |
| `B924`–`B927` | nama pendek 4 tile | terbukti |
| `B928`–`B937` | digit desimal tampil | terbukti |
| `B938`/`B93A` | material / fodder (16-bit, clamp 999) | terbukti |
| `B93C` | id barang dipegang untuk harga shipping tabel `$1d4e` | terbukti kode |
| `B948` / `B949`+ | bitmask sapi / record sapi stride 22 | terbukti kode |
| `B9A7`+ | record ayam stride 12 | terbukti kode |
| `BA40` | flag jam 05:14 | dugaan |
| `BFF0`–`BFFF` | magic `BackUp_Check!#$%` | terbukti |
| `C0A7` / `C0BC` | mode game / offset DMG-CGB | terbukti |
| `C500` | antrean perintah tilemap/tile | terbukti |
| `C600`+ | entitas stride `$20` | terbukti |
| `CB52`–`CB58` | state dialog | terbukti |
| `CCCA`–`CCCC` | mirror uang | terbukti |

## Tahap 3 jalur A — bank lain readable + sistem dalam

### Assembly bernama bank lain

`asm/src/banks_readable.asm` dihasilkan `tools/make_readable_banks.py`,
diverifikasi `tools/verify_readable_banks.py`. Persen jujur hanya
menghitung byte instruksi traversal di dalam blok bernama; byte `db`
data/tabel tidak dihitung sebagai kode readable.

| Bank | Label bernama | Instruksi | Byte kode | % kode traversal bank |
|---:|---:|---:|---:|---:|
| 1 farm/event | 8 | 1.574 | 3.470 | 23,3% |
| 2 rumah/cuaca/tidur | 9 | 1.230 | 2.343 | 22,2% |
| 3 kandang sapi | 2 | 362 | 866 | 6,5% |
| 4 kandang ayam | 2 | 344 | 663 | 5,9% |
| 5 gudang/collision | 5 | 567 | 1.100 | 13,9% |
| 6 pose pemain | 2 (+40 handler tabel) | 241 | 521 | 5,3% |
| 7 adegan dialog | 1 | 48 | 114 | 6,8% |
| 8 efek alat/tanam | 7 | 834 | 1.620 | 18,6% |
| 9 kota/toko | 9 | 380 | 744 | 29,7% |
| 14 area luar | 7 | 1.004 | 2.265 | 14,8% |
| 15 event/fade | 3 | 580 | 1.177 | 8,5% |
| 29 menu/save | 6 | 420 | 985 | 26,8% |
| **Total bank lain** | **61** | **7.584** | **15.868** | **1,51% ROM** |

Total readable bank 0 + bank lain: 240 label bernama, 11.651
instruksi, **23.444 byte = 2,24% ROM** dan 10,2% dari 230.465 byte
kode traversal. `make readable`: 22 rentang bank 0 + 26 rentang
bank lain semuanya IDENTIK. `make verify`: rebuild incbin tetap
byte-identical, MD5 sama, `cmp` bersih.

### Peta 42 mode (terbukti screenshot emulator per mode)

| Mode | Area/layar | Mode | Area/layar |
|---:|---|---:|---|
| 0 | kalender/boot | 21 | Juice Bar |
| 1 | farm | 22 | Carpenter |
| 2 | rumah | 23 | Tool Shop |
| 3 | kandang sapi | 24 | Restaurant |
| 4 | kandang ayam | 25 | Animal Shop |
| 5 | gudang alat | 26 | Church |
| 6 | daftar kantong benih | 27 | possessions/status |
| 7 | pasture | 28/29/35 | entri nama sapi/ayam/pet |
| 8 | pegunungan hub | 30/31 | pilih nama sapi/ayam |
| 9 | gua bertorak | 32 | logo Natsume boot |
| 10 | sungai | 33 | adegan pemain+sapi (lomba, dugaan) |
| 11/12 | hutan A/B | 34 | link Ranch Center |
| 13/14 | Harvest Goddess spring | 36 | Harvest Goddess |
| 15 | adegan pantai | 37 | festival |
| 16 | diary/kalender | 38/39/41 | tutorial shipping/sapi/ayam |
| 17 | layar judul | 40 | status diary |
| 18 | konfirmasi hapus save | | |
| 19 | peta kota 8 node | 20 | Flower Shop |

Warp: handler menulis mode tujuan `CB50` + countdown fade `CB4F`;
director bank 15 `$72de` menyalin `CB50 -> C0A7` dan memasang
`C0A6=1` supaya main loop menjalankan setup mode baru. `C90F` id
warp, `C911` countdown pintu, `C910` varian spawn. Farm
(`01:4224`): `C90F` 1–4 ke rumah/kandang sapi/kandang ayam/gudang,
5 ke kota mode 19, 6 ke rumah varian spawn 1, 7 ke mode 28,
8–10 event mode 15. Area luar (`0e:44aa`): id pintu `$20`–`$25`
ke mode 5/8/9/10/11/12. Kota mode 19 bukan jalan bebas: 8 node,
A masuk mode toko 20–27. Grid non-farm stride `$22` base WRAM
`D800`; farm stride `$80` base SRAM `A000`. Probe collision bank 5
`$50c9/$51a7/$52f7/$53e2`, hasil `CB2F`–`CB36`.

### Tanaman lengkap

Dispatch pakai item `01:5f37`; tanam 3×3 `08:50cf` hanya di sel
tercangkul `$11` kering / `$12` basah. Flags sel: bit6 `$40`
tanaman, bit3 `$08` sudah disiram, bit0 `$01` matang. Panen manual
hanya pada id maksimum persis. Harga jual dari tabel bank 0
`$1d4e` indeks id barang dipegang `B93C`.

| Tanaman | Musim | Id awal–maks | Matang mulai | Benih | Jual |
|---|---|---|---:|---:|---:|
| Grass | selain Winter | `$40`–`$49` | `$43` | 500G | fodder +1 |
| Turnip | Spring | `$90`–`$98` | `$94` | 120G | 60G |
| Potato | Spring | `$a0`–`$ac` | `$a6` | 150G | 80G |
| Tomato | Summer | `$50`–`$60` | `$54` | 200G | 120G |
| Corn | Summer | `$70`–`$88` | `$76` | 300G | 150G |
| Eggplant | Fall | `$b0`–`$b8` | `$b4` | 150G | 60G |
| Peanut | Fall | `$c0`–`$cc` | `$c6` | 200G | 80G |
| Carrot | Winter | `$d0`–`$dc` | `$d6` | 300G | 150G |
| Broccoli | Winter | `$e0`–`$f0` | `$e4` | 500G | 150G |

Stok benih `B8D2`–`B8DA`, flag punya `B8B4`–`B8BC`; stok habis
mengosongkan slot inventaris lewat timer `CB8F` + bank 8 `$4341`.
Pertumbuhan semalam `02:6882`: musim salah jadi tanah tercangkul;
disiram +1 id; hujan/hurricane +1 lagi dan memasang flag basah;
salju membasahi tanah kosong tanpa pertumbuhan ekstra; cerah
mengeringkan tanah basah. Terbukti emulator
(`tools/tes_sistem_tahap3.py`): Turnip disiram+hujan `$90/48 ->
$92/48`, kering `$90/40 -> $91/48`, tomat musim salah jadi
`$12/00`, rumput `$40/40 -> $41/40`, tanah `$11 -> $12`.
Hurricane dapat menghancurkan tanaman jadi tanah basah (tabel
128 byte per jenis, indeks frame counter `C0A8 & $7f` — peluang
per sel belum dites). Loop lompat hari/RTC bank 2 `$4a15` memanen
otomatis tanaman maksimum ke uang kerja dengan nilai lebih rendah
untuk sebagian jenis (Tomato 100, Corn 120, Peanut 60, Carrot 120,
Broccoli 120); ini bukan panen otomatis tidur biasa.

### Hewan lengkap

- Sapi maks **4**: record `B949` stride 22, harian `03:63c5`.
  Field `+0` tahap (`$ff` kosong, 0/1 muda, ≥2 dewasa), `+6`
  afeksi/kesehatan clamp `$ff`, `+10` flags harian (bit0 afeksi
  +3, bit2 +1, bit3 di luar — cerah memberi semua record +5,
  bit4 menahan proses dewasa `03:760b`). Beli 5000G, Cow Feed
  700G stok `B946`, Cow Medicine 1000G, M.Potion 4000G,
  P.Medicine 2000G (teks: cegah sakit 30 hari), Brush 800G,
  Milker 1800G. Susu jual 350/250/150G menurut ukuran,
  cheese/butter 300G, Cheese/Butter Maker 30000G.
- Ayam maks **4**: record `B9A7` stride 12, harian `04:6da9`.
  `+0` tahap (`$ff` kosong, 1 anak, 2/3 dewasa), `+1` umur/tahap,
  `+2` status telur. Pakan harian `B9A6` bit4–7, inkubasi `B9A5`
  menetas jadi anak ayam bila ada slot kosong. Beli 500G,
  Chicken Feed 500G stok `B947`, telur shipping 70G (dialog NPC
  menyebut 75G — beda jalur jual).
- Kuda: tahap `B8EA` 0–3, tanggal datang `B8EB`, event 1 bank 1
  `$76a4` memasang tahap 1 + spawn entitas. Pet `B8DB`, nama
  `B8DC`–`B8DF`, posisi simpan `B8E2`–`B8E5`.
- Nama/umur persis/hati/sakit/hamil field record belum dipetakan.

### Cuaca, musim, tidur

Cuaca `B8A0` hari ini, `B89F` besok: 0 cerah, 1 hujan, 2 salju,
3 hurricane. Peluang besok dari tabel 32 entri `02:5a81` dst:
Spring 29 cerah/3 hujan, Summer 25/7 (+hurricane terjadwal
`B8A1`), Fall 29/3, Winter 21 cerah/11 salju. Festival tertentu
memaksa cerah; hari hurricane besoknya dipaksa cerah. Umbrella
memasang cuaca besok hujan/salju kecuali hurricane. Efek: musik
dan visual farm berubah, hujan/hurricane menyiram + pertumbuhan
ekstra, salju membasahi tanah, cerah mengeringkan.

Urutan tidur `02:67a1`: tanggal maju + jam 06:00, stamina pulih
menurut `B900/B902` (rute normal terbukti 100/100), akumulator
shipping `B8FC/B8FD` + `B93D/B93E` masuk uang clamp 99.999,
harian sapi/ayam (kecuali Spring tanggal 1), event tanggal,
cuaca besok jadi hari ini, pertumbuhan tanaman + hitung cuaca
berikutnya. Shipping harian clamp 50.000 dan hanya diterima
06:00–16:59 di mode biasa.

### Ekonomi & alat

Harga beli terbukti teks toko: benih di tabel tanaman; sapi 5000,
ayam 500, Brush 800, Milker 1800, Sprinkler 2000, Saddlebag 2500,
Butter/Cheese Maker 30000, Cow Medicine 1000, M.Potion 4000,
Cow Feed 700, Chicken Feed 500, P.Medicine 2000, 50 material
500G, jus/makanan 100–500G. Harga jual: tanaman di tabel, telur
70, susu 150/250/350, cheese/butter 300, forage area luar 100.
Uang awal 500G, laci rumah 1000G, maks 99.999.

Alat biasa biaya stamina 2, benih 1, Super tool/sprinkler/pick
ax/umbrella 3. Super Sickle/Hoe/Ax/Hammer adalah item terpisah
`$13`–`$16` berefek area lebih besar; tidak ditemukan level alat
per alat maupun harga upgrade di teks — cara memperoleh Super
tool belum dipetakan. Stamina awal terbukti emulator 100/100;
tabel `B904` di bank 0 `$1aba` (50–100) diduga level stamina
maksimum lanjutan, belum diverifikasi urutannya.

### Save SRAM & kandidat bebas

Layout: grid farm `A000`–`B87F`, state `B880`–`BA5C`, kandidat
bebas `BA5D`–`BFEF` (1.427 byte), magic `BFF0`–`BFFF`. Audit
lengkap + bukti sentinel emulator: `docs/audit-sram.md`.
Kandidat hati usulan `BA60`–`BA7F` (32 byte, guard `BA5D`–`BA5F`),
1 byte hati + 1 byte flag per NPC cukup untuk fondasi.

## Belum terbukti (jangan diklaim)

- Field record sapi/ayam persis (nama, hati, sakit, hamil,
  kualitas susu), bitmask sapi `B948`, `B9A3/B9A4`.
- Cara memperoleh Super tool, harga ekspansi rumah persis,
  urutan tabel stamina `B904`, arti `B900/B902`, `B8F2`,
  `B8C5`–`B8CC`.
- Peluang hancur tanaman per sel saat hurricane; beda persis loop
  tanaman tidur/hurricane/greenhouse/lompat hari.
- Sentinel SRAM belum dites di festival/link/semua mode; kandidat
  bebas kuat tapi bukan jaminan mutlak.
- Checksum save selain magic + pola grid (tidak ditemukan).

## Tahap 4 jalur A — handler mode + sistem dalam lanjutan

### Assembly bernama (metode persen jujur)

Seed traversal diperluas dari label bernama ke tabel dispatch yang
terverifikasi: handler setup/VBlank/STAT 42 mode DMG, handler pose
pemain (40), handler spawn barang dipegang (121), dispatch entitas
pasture/sapi/ayam/area luar bank 18 (18/24/7/5), dispatch update
entitas (25), lalu ekspansi tabel `rst $00/$08` di kode terjangkau
dengan entri hanya diterima bila alamatnya di dalam blok bernama.
Byte `db` data/tabel tidak dihitung. Label semantik manusia tetap
dibedakan dari label otomatis `L_…`/`Dispatch_…`: persen di bawah
adalah byte instruksi di dalam rentang bernama yang terjangkau
dispatch, bukan klaim semua fungsi sudah dinamai semantik.

| Ukuran | Nilai |
|---|---:|
| Bank 0 | 233 label (3 label tabel), 6.246 instruksi, 11.219 byte, 30 blok = 96,5% kode traversal bank 0 |
| Bank lain | 179 label, 51.530 instruksi, 104.422 byte, 63 blok |
| Total readable | 412 label, 57.776 instruksi, 115.641 byte = 11,03% ROM, 50,2% dari 230.465 byte kode traversal |
| Kenaikan dari tahap 3 | +172 label, +46.125 instruksi, +92.197 byte |
| Verifikasi | `make readable` 93 rentang IDENTIK; `make verify` byte-identical MD5 `498c0a50a5e5cde16127617a97ad6162`, `cmp` bersih |

Per bank (% kode traversal bank): 1: 99,98%, 2: 100%, 3: 100%,
4: 99,9%, 5: 65,2%, 6: 100%, 7: 79,0%, 8: 99,0%, 9: 100%,
14: 80,1%, 15: 21,9%, 16: 99,7%, 18: 82,7%, 29: 100%, 31: 85,8%.
Sisi CGB (bank +32) belum dibuat readable menyeluruh; angka total
di atas cakupan DMG + bank bersama 18/31, bukan seluruh ROM.
Kode C tetap 0%: game asli assembly SM83.

### Tabel handler 42 mode (DMG)

Setup dari tabel bank 0 `$0297`, VBlank `$0576`, STAT `$3345`
(3 byte/entri: alamat + bank). `00:33c3` adalah awal
`JoypadRepeat`, dipakai mode menu tanpa split layar khusus.

| Mode | Area | Setup | VBlank | STAT |
|---:|---|---|---|---|
| 0 | kalender/boot | `31:6f6e` | `31:702a` | `00:33c3` |
| 1 | farm | `01:4019` | `01:41e2` | `31:7855` |
| 2 | rumah | `02:5039` | `02:52a0` | `31:7855` |
| 3 | kandang sapi | `03:4001` | `03:4128` | `31:7855` |
| 4 | kandang ayam | `04:4001` | `04:4121` | `31:7855` |
| 5 | gudang alat | `05:4001` | `05:40c8` | `31:7855` |
| 6 | daftar benih | `06:4001` | `06:40b9` | `06:4730` |
| 7 | pasture | `16:4001` | `16:40f2` | `00:33c3` |
| 8 | pegunungan hub | `14:4009` | `14:4140` | `31:7855` |
| 9 | gua/kolam | `14:550d` | `14:55db` | `31:7855` |
| 10 | sungai | `14:5afe` | `14:5bed` | `31:7855` |
| 11 | hutan A | `14:61ab` | `14:6296` | `31:7855` |
| 12 | hutan B | `14:66b2` | `14:6792` | `31:7855` |
| 13 | goddess spring A | `16:4fa8` | `16:5067` | `00:33c3` |
| 14 | goddess spring B | `16:4fbe` | `16:507b` | `00:33c3` |
| 15 | pantai | `15:638d` | `15:6480` | `31:7855` |
| 16 | diary/kalender | `29:4001` | `29:40a4` | `29:435c` |
| 17 | judul | `29:435d` | `29:4458` | `29:4675` |
| 18 | hapus save | `29:46a6` | `29:47e2` | `00:33c3` |
| 19 | peta kota | `09:4001` | `09:40c6` | `00:33c3` |
| 20 | Flower Shop | `09:4709` | `09:471e` | `00:33c3` |
| 21 | Juice Bar | `09:4cc2` | `09:4cd8` | `00:33c3` |
| 22 | Carpenter | `09:4df3` | `09:4e09` | `00:33c3` |
| 23 | Tool Shop | `09:4f00` | `09:4f16` | `00:33c3` |
| 24 | Restaurant | `09:50f6` | `09:510c` | `00:33c3` |
| 25 | Animal Shop | `09:51fe` | `09:525d` | `00:33c3` |
| 26 | Church | `09:55a1` | `09:5641` | `00:33c3` |
| 27 | possessions | `09:566d` | `09:5733` | `00:33c3` |
| 28 | entri nama sapi | `29:530e` | `29:533d` | `00:33c3` |
| 29 | entri nama ayam | `29:530e` | `29:533d` | `00:33c3` |
| 30 | pilih nama sapi | `09:65cd` | `09:665e` | `00:33c3` |
| 31 | pilih nama ayam | `09:67d4` | `09:681a` | `00:33c3` |
| 32 | logo | `29:56ec` | `29:57a5` | `00:33c3` |
| 33 | pemain+sapi | `06:47cc` | `06:4924` | `06:4ea6` |
| 34 | link | `31:40d0` | `31:418b` | `00:33c3` |
| 35 | entri nama pet | `29:530e` | `29:533d` | `00:33c3` |
| 36 | Harvest Goddess | `29:5192` | `29:521d` | `00:33c3` |
| 37 | festival | `15:6ca6` | `15:6d41` | `00:33c3` |
| 38 | tutorial shipping | `07:4001` | `07:4073` | `00:33c3` |
| 39 | tutorial sapi | `29:6e80` | `29:6f41` | `31:7855` |
| 40 | status diary | `02:4001` | `02:4179` | `00:33c3` |
| 41 | tutorial ayam | `29:7318` | `29:73df` | `31:7855` |

Catatan: VBlank mode 36 `29:521d` hanya `ret`, tepat sebelum
`NewGameInit 29:521e`. Bank 18 adalah library update entitas
hewan/area bersama (dispatch bank 0 `$1850/$1887/$18d0/$18e6`),
bukan bank mode tersendiri. `ShopMenuCommon 09:5435` adalah setup
bersama layar toko (dekompresi LZ, window, OAM, musik), bukan
logika beli; logika beli/harga tersebar di VBlank/dialog tiap toko.

### Hewan detail (record)

Sapi: 4 record `B949` stride 22, buffer kerja `BA12`, bitmask
pakan/kehadiran `B948` (bit 0–3 per sapi, bit 4 sapi hamil).

- `+0` tahap: `$ff` kosong, 0 anak, 1 muda, 2 dewasa, 3 hamil
  (satu pada satu waktu, flag HRAM `ffa5`), 4 sakit.
- `+1`–`+4` nama 4 tile, awal `$af` kosong.
- `+5` counter umur/kehamilan: tahap 0 naik tiap hari, sudah 14
  pada pemeriksaan berikutnya reset dan jadi tahap 1; tahap 1
  ambang 21 jadi tahap 2. Terbukti emulator
  (`tools/tes_sistem_tahap4.py`): umur 14 → tahap 1, umur 0.
- `+6` afeksi/kesehatan 0–255: flag harian bit0 +3, bit2 +1;
  sekurang-kurangnya satu sapi di luar pada hari cerah memberi
  semua record +5 (perilaku kode, bukan hanya sapi di luar);
  bit7 +10 sekaligus membersihkan `+5`/`+9` (diduga melahirkan/
  perawatan khusus). `03:760b` mengurangi 8 atau 10 pada kondisi
  tertentu; turun melewati 100 dari atas mengurangi skor `B8f2`
  sebesar 10. Terbukti emulator: dewasa afeksi 102 flag bit2 →
  95 (102 +1 −8), anak afeksi 50 flag bit0 → 53.
- `+9` flag sakit/kehamilan terkait; `+10` flag harian (bit0/bit2
  bonus afeksi, bit3 di luar, bit4 menahan proses dari bitmask
  pakan `B948`, bit7 proses khusus), dibersihkan sesudah harian.
- `+20` counter perlindungan obat: bukan 0 melewati peluang sakit
  dan berkurang; 0 berarti ada peluang acak sakit tahap 4.
  `B945` counter kejadian sakit cap 10, tiap sakit `B8f2` −10.
  `B8f2` karena itu menguat sebagai skor/kebahagiaan ranch
  (clamp 0–255), belum nama resmi.
- `03:762a` inisialisasi record hewan kosong; `03:7684` spawn
  entitas 4 sapi kandang menurut tahap. Field `+7/+8` dan pasangan
  posisi `+14`–`+19` belum bernama persis; urutan hamil/melahirkan
  dan peluang sakit per record belum terbukti penuh.

Ayam: 4 record `B9a7` stride 12, buffer `BA28`.

- `+0` tahap: `$ff` kosong, 1 anak, 2/3 dewasa (tahap 3 memberi
  bit tambahan mask telur). `+1` counter umur/status: anak sudah
  7 pada pemeriksaan berikutnya reset dan jadi dewasa; terbukti
  emulator. Dewasa diberi pakan dan `+2` bukan 0: `+1` naik,
  pada 3 reset `+1`/`+2`. Dewasa tanpa pakan: `+1=0`, `+2=1`.
- `+2` status telur/sakit terkait: telur dicatat bila `+2 != 1`.
  Nama persis status ini belum diklaim.
- `B9a6` bit4–7 slot pakan (bit0–3 naik ke bit4–7 sesudah 06:00
  oleh `04:6f3f`), dibersihkan sesudah harian. `B9a4` bitmask
  telur per slot. Terbukti emulator: slot1 berpakan → `B9a4=02`,
  `B9a6` bersih.
- `B9a5` inkubasi berkurang tiap hari; mencapai 0/`$80` menetas
  ke slot kosong sebagai tahap 1 bila ada slot, kandang penuh
  membuat telur menunggu. Terbukti emulator: `B9a5=1` → anak
  ayam slot2, `B9a5=0`.

### Makanan rumah (koreksi `B8c5`–`B8cc`)

Bukan afeksi NPC: stok makan/minum rumah. `02:5fc1` memilih jenis
acak dari tabel `$5fae`, mengurangi stok, memasang `CB8D`;
stok habis dicari pengganti berurutan `02:6048`. Pemetaan jenis →
stok: 0→`B8c5`, 1→`B8ca`, 2→`B8c6`, 3→`B8cb`, 4→`B8c7`,
5→`B8cc`. `MealStamina $1afe`: jenis 1 +30, 3 +20, 5 +10 stamina.
Terbukti emulator: hanya `B8cc=5` → bangun `B8cc=4`, `CB8D=5`.
Stok awal new game teramati `B8c5–B8cc = 9,10,10,0,0,10,10,0`.

### Cuaca TV, payung, jadwal event

- Ramalan TV `02:5f31`: `B88a` musim besok, `B88b` tanggal besok
  −1, `B89f` cuaca besok; hurricane hari ini pesan khusus.
  Nilai cuaca 4 ditangani kode TV tetapi penulis `B89f=4` belum
  ditemukan — jangan klaim nilai 4 pasti dipakai.
- Payung farm `01:633c`: musim besok Winter → cuaca besok salju
  (2); selain itu bukan hurricane → hujan (1); hurricane tidak
  ditimpa.
- `02:5b01`: cuaca hari ini hurricane memaksa besok cerah;
  tanggal festival/event tertentu memaksa cerah. `B8a1` tanggal
  hurricane terjadwal Summer, `B8a2` tanggal event pemaksa cerah;
  keduanya diacak akhir Spring tahun 0 dan disalin ke `BA4c`/
  `BA4d` pada kejadian terkait. Arti persis `B893`, `BA4c`,
  `BA4d` belum selesai dipetakan.

### Ekonomi: shipping dan stamina

- `AddShipping $1cff`: ditolak mode tutorial 38/39/41, hanya
  06:00–16:59. Harga dari tabel 16-bit `$1d4e` indeks id barang
  dipegang `B93c`, masuk akumulator `B93d/B93e` clamp 50.000;
  counter 24-bit `B93f` dan `BA35` naik lewat `$1f64` clamp
  99.999. Harga bukan nol terbaca: indeks 26:150, 27:120, 31:60,
  33:80, 35:350, 37:250, 39:150, 41:70, 60:100, 64:300, 65:300,
  97–102:500, 105:150, 106:60, 107:80, 108:150, 113:1500.
  Pemetaan semua indeks ke nama barang belum dicocokkan penuh
  dengan handler spawn bank 6, jadi nama per indeks belum diklaim.
- `SpendStaminaWarn $19f7`: stamina `B8ed` −B clamp 0, timer
  peringatan lelah `CB91` dari tabel `$1aba` indeks `B904`×4
  (nilai timer teramati `$b4/$6e/$50/$a0`); stamina sudah 0
  membatalkan aksi pemanggil (`C912=1`). Urutan persis `B904`
  masih perlu dirumuskan hati-hati.

### Mesin bank 0 lanjutan

- Palet CGB `$039b`–`$0455`: muat palet BG/OBJ 64/8 byte lewat
  `BCPS/BCPD`/`OCPS/OCPD`, palet bawaan, tile bingkai window.
- Dispatch bank 18 `$1850`–`$18f5`; far-call bank 5
  `$18f6`–`$1922`; `CycleInventorySlot $1923` (START slot 0–2);
  alamat/wrap tilemap `$195e/$199a`; cek entitas dipegang `$19aa`.
- Streaming tile sprite `$1e32` (bank `$0a` DMG/`$2a` CGB),
  atribut CGB `$1f91/$1fb5`, gambar entitas OAM `$20de`.
- Border SGB `$24ea`; perintah suara `$2554`–`$2639` (data musik
  bank `$1e`, entri 4 byte/ID); sequencer suara `$276c`, state
  kanal WRAM `D300` 6 kanal stride `$19`.
- Update entitas `$2d67`: 24 entitas `C600` stride `$20`, dispatch
  tipe `$2da4` ke bank 5/8/18, gambar animasi `$2df2`.
- Dekompresor LZ `$31a0` (pasangan encoder `tools/lz_tilemap.py`),
  nolkan OAM `$323d`, format desimal/uang `$325c`–`$3304`,
  tabel pesan dialog `$3421`–`$36f3` (data, dibaca `$36f4`).

### Belum terbukti tahap 4 (jangan diklaim)

- Entry point cluster bank 13 `$5efb`; sisi CGB readable
  menyeluruh; kode event bank 15 `$4001`–`$638c` sebagian besar
  belum terjangkau seed dispatch yang dikenal (bank 15 baru
  21,9% traversal).
- Nama barang semua indeks harga shipping; logika beli tiap toko;
  cara memperoleh Super tool; harga ekspansi rumah persis.
- Arti persis `B893`, `BA4c`, `BA4d`, `B900`, `B902`, urutan
  `B904`; apakah cuaca 4 dipakai; field sapi `+7/+8`, posisi
  `+14`–`+19`, urutan hamil/melahirkan, peluang sakit; nama
  status `+2` ayam.
- Sentinel SRAM festival/link/semua mode/DMG (tetap dari tahap 3).

## Tahap 5 jalur A — mesin interaksi sel, tambang, NPC area luar

Fokus fitur, bukan persen kosong: readable yang mendukung
ekspansi fitur (entitas/dialog/warp/interaksi), fondasi tetap
byte-identical. Seed traversal generator diperluas ke pola
far-call terverifikasi (`ld hl,$addr` / `ld a,bank` /
`call FarCall $217f` dan switch+call, sama dengan
`analyze.py`), target hanya diterima bila di dalam blok
bernama. Blok baru: bank 15 `$4001`–`$638c` (mesin tambang),
bank 13 `$5efb`–`$5fc3` (muat tile), bank 23 `$7739`,
bank 27 `$4001`, bank 31 `$4b85`/`$52b0`, awal blok serial
bank 31 dimajukan ke `$678e`.

| Ukuran | Nilai |
|---|---:|
| Bank 0 | 233 label, 6.246 instruksi, 11.219 byte (tidak berubah) |
| Bank lain | 213 label, 59.432 instruksi, 120.370 byte, 69 blok |
| Total readable | 446 label, 65.678 instruksi, 131.589 byte = 12,55% ROM, 57,1% dari 230.465 byte kode traversal |
| Kenaikan tahap 4 | +34 label, +7.902 instruksi, +15.948 byte |
| Verifikasi | `make readable` 99 rentang IDENTIK; `make verify` byte-identical MD5 `498c0a50a5e5cde16127617a97ad6162`, `cmp` bersih |

Per bank (% kode traversal bank): 1/2/3/5/6/8/9/13/14/18/23/27/29
100%, 4 99,9%, 16 99,7%, 31 95,3%, 15 86,8%, 7 79,0%, bank 0
96,5%. Sisa traversal sebagian besar dugaan false-positive
data/tabel yang terdecode sebagai kode (mis. bank 31 `$50ab`,
bank 16 `$6f21`, bank 15 `$79fa`+) dan sisi CGB yang belum
readable menyeluruh — tidak dikejar sebagai persen kosong.
Kode C tetap 0%.

### Mesin interaksi sel area luar (fondasi fitur)

- Probe sel depan pemain: collision bank 5 mengisi
  `CB2F`–`CB36`; `CB33` = id sel di depan. Aksi area luar
  `14:4629` (`OutdoorActionDispatch`): tangan kosong + A ke
  `14:48c7` (`OutdoorPickupOrNpc`) — sel `$26` (jamur)
  diambil jadi barang dipegang id harga `B93C=60` (100G),
  flag jamur `BA4E` bit0/bit1 (barat/timur), sel grid
  `D800` stride `$22` berubah `$26 -> $03`; selain itu bila
  dekat NPC `CC75` masuk dialog `14:4733`
  (`MountainNpcDialog`). Terbukti emulator
  (`tools/tes_sistem_tahap5.py`, screenshot
  `screenshot-tahap5-mode8.png` +
  `screenshot-tahap5-forage.png`): mode 8 dari gudang,
  probe `CB33=$26`, sesudah A `B93C=60`, `BA4E=$01`, grid
  `$03/$81`, pemain memegang jamur merah, NPC area luar
  terlihat di kanan.
- Tambang: Pick Ax (`$53`) pada sel `$62/$63/$64` ->
  `14:4862/$4880/$488d` (`MineCell62/63Up/64Up`, varian
  `CC97` 0/1/2) -> far-call bank 15 `FacingTileCoord
  $4001` (koordinat sel depan `CC94/CC95` menurut arah
  `C60D`, 4 varian) -> `MiningRowDispatch $410d` dispatch
  baris `CC95` (14 baris) -> dispatch kolom `CC94` (14
  kolom), handler per sel 54 byte: cek flag kehadiran
  record `B9DE`+ / area `CC79` (4 = record `B9F2`+),
  pasang bit terambil, `CC92/CC93` alamat tile, bersihkan
  sel grid, `MiningPickupFinish $601b` (`CC16=3`, khusus
  area 3 baris 3 kolom 5/9 -> 4, kolom 7 -> 5). Sel `$65`
  -> counter `BA0B` cap 6, `CC16=6`.
- NPC area luar: entitas `$c820`, cek dekat
  `15:606e/$60c8` (`EntityC820NearA/B`, hasil `CC75`).
  Afeksi `B9D7` clamp 99, flag harian `B9D8` (bit0
  ngobrol, bit1 hadiah), harian `15:6202`
  (`MountainNpcDaily`): +1/+3, tanpa bit1 −3. Dialog
  berubah ambang afeksi 10/30/50/60/90 (`14:4733` dst,
  pesan `$b1`–`$c2`, `$bc/$ee`), flag dialog sekali
  `BA0C`, hadiah alat menaikkan afeksi +10 + skor `B8F2`
  +10 (`14:4694`). Nama persis NPC ini **dugaan** (belum
  dicocokkan teks dialognya).
- Entitas lain: `15:6254` animasi `$c880=$18`,
  `15:6267` gerak `$c880 += CB5A/CB5B`, `15:6279` spawn
  `$c800`, `15:629e` gambar ulang tile jamur dari `BA4E`,
  `18:73d2` `SetEntityAnimIfChanged`, `18:73e6` animasi
  dari tabel indeks `CB62`, `14:7eb8` blok tile 2x6.
- Skrip/link: `27:4001` dan `31:4b85` langkah skrip
  (ptr `CD6C`/`CD28`, handler record, simpan ptr),
  `31:463f/$4647/$465d` state/antre/update link,
  `31:678e` cek siap serial. `13:5efb` muat tile VRAM.

### Belum terbukti tahap 5 (jangan diklaim)

- Nama persis NPC area luar dan isi dialog ambang afeksi;
  hasil tambang per sel/area (`CC16` 3/4/5 jadi barang
  apa persisnya) belum dites emulator (perlu Pick Ax +
  gua mode 9); record kehadiran tambang `B9DC`–`BA06`
  formula persis per area belum dirumuskan.
- Kode mati dugaan `14:4931` sesudah `ret` di `$4930`
  (id harga `$18`) tidak dilabeli/dihitung.
- Sisi CGB readable, entry bank 13 selain muat tile,
  Super tool, logika beli toko: tetap belum.
