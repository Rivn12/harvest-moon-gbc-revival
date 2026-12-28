# Sistem Kota — Harvest Moon GBC (USA)

Tahap 6 jalur A: peta kota mode 19, toko mode 20–26, possessions
mode 27. Bukti dari disassembly bank 9/27 + tes emulator PyBoy ROM
asli `tools/tes_tahap6_kota_asli.py` (44 cek lulus, 22 screenshot).
Yang belum terbukti ditandai **dugaan**. ROM/save pengguna tidak
disertakan di paket mana pun.

## Arsitektur singkat

- Mode aktif WRAM `C0A7`. Warp umum: tulis mode tujuan ke `CB50`,
  countdown fade `CB4F=$1D`; director bank 15 `$72DE` menyalin
  `CB50 -> C0A7`, memasang `C0A6=1`, setup mode baru jalan.
- Dua interpreter script native-code berjalan paralel di toko:
  - Script logika bank 9, pointer `CD28/CD29`, interpreter
    `09:$46ED`. Format langkah: `dw handler` + parameter inline;
    handler mengembalikan `HL` = langkah berikutnya, stub
    `09:$4700` menyimpan `HL -> CD28`.
  - Script teks/transaksi bank 27, pointer `CD6C/CD6D`,
    interpreter `27:$4001`, stub `27:$4014` menyimpan
    `HL -> CD6C` dan menaikkan `CD98`. `CD6B=1` = teks selesai.
  - VBlank toko menjalankan satu langkah tiap interpreter per
    frame, sesudah cek fade `CB4E|CB4F`, SELECT/uang `09:$4747`,
    dan auto-repeat joypad `00:$33C4` (hasil di `CD24`, jeda awal
    18 frame, ulang tiap 7 frame).
- Teks toko bank 27 adalah string lebar tetap 32 karakter
  (2 baris × 16), encoding sama dengan dialog bank 7
  (`$00-$19` A–Z, `$1A-$33` a–z, `$34-$3D` 0–9, `$EF` spasi,
  `$E9` akhir baris). Bukan halaman dialog bank 7.
- Uang 24-bit SRAM `B8EF-B8F1`, maksimum 99.999. Jam SRAM:
  `B880` sub-menit 0–29, `B881` satuan 4 menit 0–14, `B882` jam,
  `B883` tanggal−1, `B884` musim 0–3, `B885` tahun.
- Save adalah state SRAM hidup 8 KiB `A000-BFFF`; validasi yang
  diketahui hanya magic `BFF0-BFFF = BackUp_Check!#$%` dan pola
  grid `A002`. Checksum isi save tidak ditemukan.

## Mode 19 — peta kota 8 node

Setup `09:$4001`, VBlank `09:$40C6`. Bukan jalan bebas: satu layar
peta, sprite pemain + papan nama berpindah antar-node. Posisi dunia
`C606/C608` tidak berubah di kota.

Grafis CGB: tile `1C:$45E1 -> $8800`, `1C:$4001 -> $9000`, sprite
`1C:$4BF9 -> $8000`, tilemap `1C:$4FEA -> $9800`. Far-call awal
`20:$6D78` dan `08:$456E` (fungsi persis belum dinamai).

- Node aktif `CD2A` 0–7; setup mereset ke 0 bila `>=8`.
- Masuk kota dari farm (handler warp `01:$6AD5`) memasang
  `CD2A=0`: node awal adalah **Exit**, bukan Church. Catatan lama
  di `docs/keliling-map.md` yang menyebut Church itu keliru;
  terbukti kode + emulator.
- Kembali dari toko ke mode 19 mempertahankan `CD2A` (node sama),
  terbukti emulator untuk semua toko mode 20–26.
- Tabel pointer record node `09:$40B6`. Record 16 byte:

```text
dw HandlerSetNode    ; 09:41FD, parameter db node_id
dw HandlerTownInput  ; 09:4204
dw target_right      ; Right/Up  = node sebelumnya (wrap 0->7)
dw target_left       ; Left/Down = node berikutnya (wrap 7->0)
dw target_up
dw target_down
db jam_buka
db jam_tutup
db mode_tujuan       ; bit7 = khusus, hanya $82 Exit yang dipakai
```

Urutan target di record mengikuti encoding joypad `FF8A/FF8B`
(bit0 A, bit1 B, bit2 Select, bit3 Start, bit4 Right, bit5 Left,
bit6 Up, bit7 Down) dan cabang handler `09:$4204`: Right membaca
word pertama, Left kedua, Up ketiga, Down keempat. Isi semua
record hanya siklus ±1, jadi graf kota bukan graf 2D bebas.

| Node | Nama | Record | Posisi sprite | Buka | Tutup | A |
|---:|---|---:|---|---:|---:|---|
| 0 | Exit | `09:40DC` | `($98,$50)` | 0 | 24 | khusus `$82` |
| 1 | Flower Shop | `09:40EC` | `($88,$40)` | 8 | 18 | mode 20 |
| 2 | Juice Bar | `09:40FC` | `($50,$30)` | 18 | 24 | mode 21 |
| 3 | Carpenter | `09:410C` | `($20,$48)` | 8 | 18 | mode 22 |
| 4 | Church | `09:411C` | `($08,$50)` | 8 | 18 | mode 26 |
| 5 | Tool Shop | `09:412C` | `($28,$80)` | 8 | 18 | mode 23 |
| 6 | Restaurant | `09:413C` | `($58,$88)` | 8 | 18 | mode 24 |
| 7 | Animal Shop | `09:414C` | `($88,$80)` | 8 | 18 | mode 25 |

Posisi sprite dari tabel `09:$41BD` (2 byte/node, pasangan untuk
`DrawEntityOam 00:$20DE`); frame dari `09:$41CD` bila `B8EC=0`,
`09:$41D5` bila bukan (dugaan gender). Papan nama tabel
`09:$41DD` 4 byte/node, semua berpusat sekitar x=`$50`. Animasi
`CD69` counter 0–15, `CD6A` frame 0–3. `CD2B` dinolkan setup kota;
dipakai dispatch pulang Animal Shop (lihat mode 25).

### Tombol A, jam, penolakan

Handler `09:$4204`, cabang A di `09:$424F`:

- B tidak melakukan apa-apa. Arah memutar node + suara `$48`.
- Node 0 Exit melewati cek flag; rentang 0–24 selalu lolos jam.
- Node 4 Church ditolak bila `B89A == 1`.
- Node bukan Exit ditolak bila `B890 != 0`, `B891 != 0`, atau
  `B899 == 1`. Arti persis flag ini belum bernama final:
  `B890/B891` terkait spawn entitas pengunjung farm
  (`01:$55EC`, `01:$5647`), dibersihkan pukul 18.00 dan saat
  tidur; `B899` bit0 terkait event area luar, nilai ganjil diubah
  jadi 3 pukul 18.00; `B89A` terkait update pet di rumah
  (`02:$6492`, `02:$6547`). Jangan mengarang nama resmi.
- Jam dicek `jam_buka <= B882 < jam_tutup`: tepat jam tutup
  ditolak. Toko/gereja 08.00–17.59, Juice Bar 18.00–23.59.
  Terbukti emulator: Flower 07.00/18.00 ditolak, 08.00 masuk;
  Juice 17.00 ditolak, 18.00 masuk.
- Penolakan hanya suara `$51`, tanpa dialog "tutup". Script
  kembali ke handler input node yang sama.
- Berhasil: format/clamp uang `00:$1056`, suara `$42`, lalu
  `CB50=mode`, `CB4F=$1D`. Byte tujuan berbit7: nilai `& $7F`;
  khusus 2 mengarahkan script ke `09:$415C` (Exit).

### Keluar kota

Script Exit `09:$415C`, handler `09:$42B5`:

- Jam awal 5: script `09:$4164`, handler `09:$4347` memasang jam
  05.52 (`B882=5`, `B881=13`), warp farm mode 1, spawn `C910=5`.
  Tidak menambah satu jam penuh.
- Selain itu: panggil `00:$0F73` (belum dinamai); bila jam 16,
  `09:$431D` memindahkan akumulator shipping `B93D/B93E` ke
  `B8FC/B8FD` lalu menolkan akumulator (akumulator nol juga
  menolkan `B8FC/B8FD`); `09:$436A` memajukan jam 1 jam termasuk
  rollover tanggal/musim/tahun; bila sesudah maju jam 5 dan
  `B881=14`, `B881` jadi 13; bila jam sesudah maju 18:
  `B890=B891=C760=0`, tulis `AE30=$10`, `AE31=0` (wilayah grid
  farm, arti persis belum dipetakan), `B899` ganjil jadi 3.
  Terakhir `CB56=0`, `C910=5`, warp mode 1.
- Terbukti emulator: Exit jam 16.00 -> farm mode 1, jam 17.00,
  mendarat di tepi barat farm. **Bug shipping asli**: koleksi
  jalan dua kali dan hasilnya hilang. Diperbaiki di IPS kota
  tahap 6 final dengan men-NOP koleksi di Exit (CGB bank 9
  `$42C2`, DMG bank 41 `$42B5`) supaya event farm jam 17
  mengoleksi sekali; terbukti CGB+DMG + pembanding ROM asli
  (`tools/tes_tahap6_final.py`). Exit jam 16 lewat menit 0:
  event jam 17 terlewat, akumulator tetap dibayar saat tidur
  bersama `B8FC`, jadi uang tidak hilang.

## Mesin toko bersama mode 20–25

| Mode | Toko | Setup | VBlank | Script bank 9 | Sapaan teks | Pamit teks |
|---:|---|---|---|---|---|---|
| 20 | Flower | `09:4709` | `09:471E` | `09:48A1` | `27:6E08` | `27:714C` |
| 21 | Juice | `09:4CC2` | `09:4CD8` | `09:4D01` | `27:50DC` | `27:5240` |
| 22 | Carpenter | `09:4DF3` | `09:4E09` | `09:4E32` | `27:4E0C` | `27:4EE7` |
| 23 | Tool | `09:4F00` | `09:4F16` | `09:4F3F` | `27:4888` | `27:4A4F` |
| 24 | Restaurant | `09:50F6` | `09:510C` | `09:5135` | `27:68AC` | `27:6A4C` |
| 25 | Animal | `09:51FE` | `09:525D` | `09:5286` | `27:559C` | `27:59B8` |
| 26 | Church | `09:55A1` | `09:5641` | `09:5661` | `27:620C` | di script sama |
| 27 | Possessions | `09:566D` | `09:5733` | `09:5811` | — | — |

Parameter setup toko 11 byte di sesudah setup
(Flower `09:4713`, Juice `09:4CCD`, Carpenter `09:4DFE`,
Tool `09:4F0B`, Restaurant `09:5101`, Animal `09:5252`):

```text
dw addr_lz_1, db bank_lz_1   ; -> VRAM $9500
dw addr_lz_2, db bank_lz_2   ; -> VRAM $8A00
dw addr_tilemap, db bank     ; -> VRAM $9800
dw script_bank9
```

| Mode | LZ1 | LZ2 | Tilemap |
|---:|---|---|---|
| 20 | `1C:57AE` | `1C:630F` | `1C:65CD` |
| 21 | `1C:58A4` | `1C:5EE9` | `1C:61DA` |
| 22 | `1C:59AD` | `1C:6F8A` | `1C:727C` |
| 23 | `1C:5A2F` | `1C:6B3C` | `1C:6E33` |
| 24 | `1C:5BDC` | `1C:6724` | `1C:69E5` |
| 25 | `1C:5CE7` | `1C:73D3` | `1C:69E5` |

`ShopMenuCommon 09:$5435`: far-call palet/atribut CGB
`20:$556C`; tile bersama `1C:$5618 -> $8800`, `1C:$519A -> $9000`;
tiga stream parameter; salin sebagian tilemap ke window `$9C00`,
bersihkan dua baris teks, tulis bingkai/ikon; 10 tile font/ikon
bank `$11` ke `$8F20-$8FBF` lewat `09:$5590`; `CD28` = script
toko; nolkan `CD30-CD33`, `CB5C`; tile kursor `CD9A=$4C`,
`CD9B=$9F`; window `WY=$68`, `WX=$07`; fade `CB4E=$1D`,
LCDC `$C3`, suara `$54`. Indeks toko 0–5 ditulis setup ke HRAM
`FFA4` hanya sebagai scratch palet saat setup, bukan variabel
persisten.

Portrait NPC adalah tile statis dari stream LZ parameter, bukan
entitas berjalan. Terbukti screenshot: Flower perempuan rambut
pink, Juice perempuan rambut pirang, Carpenter laki-laki
berjenggot, Tool perempuan rambut merah ponytail, Restaurant
rambut cokelat, Animal laki-laki tua berkumis, Church perempuan
berkerudung biru di antara lilin/kaca patri. Nama penjaga tidak
disebut di teks yang dibaca; jangan mengarang nama.

### Variabel menu/transaksi

| Alamat | Arti |
|---|---|
| `CD28/CD29` | pointer script logika bank 9 |
| `CD2A` | node kota aktif |
| `CD2B` | dispatch pulang Animal Shop (0 normal, 1 nama sapi, 2/3 jual/nama) |
| `CD30` | indeks item terpilih |
| `CD31` | indeks item teratas terlihat (scroll) |
| `CD32` | baris kursor 0–4 |
| `CD33` | jumlah item menu |
| `CD34+` | record item, stride 5: `dw detail`, `dw dialog`, `db ikon` |
| `CD6B` | flag script teks selesai |
| `CD6C/CD6D` | pointer script teks bank 27 |
| `CD6E/CD6F` | sisa/posisi karakter teks |
| `CD70/CD71` | pointer sumber teks |
| `CD72+` | buffer teks 32 karakter (nama disisipkan di sini) |
| `CD92` | jumlah maksimum bisa dibeli (99 − stok) |
| `CD93` | jumlah dipilih |
| `CD94/CD95` | harga satuan |
| `CD96/CD97` | total harga |
| `CD98` | frame counter script teks / kedip kursor / acak |
| `CD99` | pilihan 0/1 |
| `CD9A/CD9B` | tile kursor |
| `CB5C` | tile pengisi kosong menu |
| `CB68` | indeks nada organ 0–39 |
| `CCCA-CCCC` | mirror uang untuk format digit |
| `CCCD-CCD1` | digit uang tampil |

Record item: `+0` script detail bank 27 (label + harga di window
saat kursor bergerak, dipasang `09:$4B6B`), `+2` script dialog
beli (dipasang MenuInput saat A), `+4` ikon di meja.

### Handler bank 9

| Handler | Arti |
|---|---|
| `09:41FD` | SetNode, parameter `db node` |
| `09:4204` | TownInput, parameter 4 word target + jam/mode |
| `09:42B5` | ExitTown, parameter word script jam 5 |
| `09:4347` | ExitTown jam 5 -> 05.52, warp farm |
| `09:436A` | jam maju 1 jam + rollover |
| `09:431D` | koleksi shipping `B93D -> B8FC` |
| `09:4747` | SELECT toggle window uang "Latest Funds" |
| `09:4816` | gambar kursor + highlight atribut CGB `20:$5720` |
| `09:484E` | panah scroll atas/bawah |
| `09:4896` | cek item id di inventaris `B8F8-B8FA` |
| `09:491D/4D7D/4EB0/4FBE/51B1/5331` | bangun menu Flower/Juice/Carpenter/Tool/Restaurant/Animal |
| `09:49AE` | tambah item kondisional record 9 byte |
| `09:4B09` | preset ikon slot menu `$7C` |
| `09:4B27` | DrawMenuRow, parameter `[dest][row][iconDest]` |
| `09:4B6B` | SetDetailText dari record item `CD30` |
| `09:4B8A` | ClampMenuIndex sesudah menu dibangun ulang |
| `09:4BB5` | BranchMenuCount `[ptr_isi][ptr_kosong]` |
| `09:4BC3` | MenuInput `[ptr_scroll][ptr_noscroll][ptr_B][ptr_A]` |
| `09:4C96` | Jump script bank 9 |
| `09:4C9C` | SetTextScript, parameter word bank 27, `CD6B=0` |
| `09:4CAB` | WaitTextDone, tunggu `CD6B != 0` |
| `09:4CB5` | WarpTown19 |

MenuInput: A memasang dialog item lalu lompat ptr A; B lompat
ptr B (pamit); Right item berikutnya, Left sebelumnya; 5 baris
terlihat. Pola script toko: idle teks `27:4695` -> bangun menu ->
gambar 5 baris -> sapaan -> tunggu -> cabang kosong -> detail ->
MenuInput -> tunggu dialog -> bangun ulang + clamp -> menu lagi
atau pamit -> WarpTown19. Carpenter/Tool memakai Jump ke cabang
menu sesudah sapaan/transaksi, hasil akhirnya sama.

SELECT di menu mengganti window label jadi "Latest Funds" +
uang; terbukti screenshot, tidak menimpa portrait/ikon/kursor.

### Handler bank 27

| Handler | Arti |
|---|---|
| `27:4021` | SetTextState `[src][count][pos]` |
| `27:4034` | TypeText, 1 karakter/frame, `$AF` dilewati |
| `27:40B9` | DrawTile/font queue |
| `27:40E6` | ClearWin area menu `$99C2/$9A02` |
| `27:4113` | Copy2: dua kali `[src][dst][count]` (teks + nama) |
| `27:412D` | ChoiceReset `CD99=0` |
| `27:4134` | WaitAB, kursor berkedip |
| `27:4168` | Choice2 `[ptr0][ptr1]`, B = ptr1, Right=1, Left=0 |
| `27:41F7` | QtySetup `[alamat_stok][harga]` |
| `27:4218` | QtyInput `[ptr_A][ptr_B]`; **Left menambah, Right mengurangi** |
| `27:4385` | PayFixed `[harga][ptr_gagal]` |
| `27:43A7` | PayQty `[ptr_gagal][alamat_stok]` |
| `27:43D7` | IfFlagOrItem `[alamat][item][ptr]` |
| `27:43F1` | SetFlag1 `[alamat]` |
| `27:43FB` | SetByte12 `[alamat] = $0C` |
| `27:4405` | GiveFlagIfNotOwned `[alamat][item]` |
| `27:4418` | ClearFlag `[alamat][item]`, plus tulis `$FF` ke ROM bila item dimiliki |
| `27:442D` | AddByte99 `[alamat][n]` clamp 99 |
| `27:443F` | AddWord999 `[alamat][n]` clamp 999 |
| `27:4474` | Choice2Sel `[ptr0][ptr1][ptr_B][ptr_SELECT]` |
| `27:4523/452A` | FrameReset / WaitFrames `[n]`, A/B melewati |
| `27:453D` | TextDone `CD6B=1` |
| `27:4545` | RandomBranch, tabel offset `27:4560` dari `CD98 & $0F` |
| `27:4570/4592` | stamina ±10 clamp, `B8F2` ±10 |
| `27:45AB/45BA/45C8` | `B8F2` +20 / −40 / −20 |
| `27:45D6` | HealFrac `[shift]`: stamina += maks >> shift |
| `27:45F2/4611` | IfCowFree / IfChickenFree `[ptr_penuh]` |
| `27:461B` | IfGrass `[n][ptr_kurang]`, hitung sel rumput grid |
| `27:4648/4655/4662` | warp mode 29 / 30 / 31 |
| `27:466F` | AddChicken, record kosong -> tahap 2 |
| `27:468F` | JumpPtr, script idle `27:4695` |
| `27:4699/46A4/46B1` | cek inventaris / cek uang / potong uang |
| `27:46C2` | kuda dewasa `B8EA=3` |
| `27:46CA` | IfSickCow `[ptr_sakit][ptr_sehat]` |
| `27:46EC` | RandomOnce `[mask][ptr_berhasil][ptr_gagal]`, flag `BA3F` |
| `27:4707/472A` | sembuhkan sapi sakit / proteksi sapi dewasa |
| `27:4756` | IfBa3e `[ptr]`, `BA3E` 1 -> 2 |
| `27:476B` | AddMoney `[nilai]`, clamp 99.999 (`27:7C4B`) |
| `27:4779/47EB` | musik organ berhenti / musik `$54` |
| `27:4785` | far-call `09:6882` gambar nama nada organ |
| `27:4797` | OrganInput `[ptr_redraw]`, `CB68` 0–39 |
| `27:47F7` | Choice2 varian kursor `$9A02/$9A0F` |

Bayar: cek uang cukup dulu (`27:46A4`), kurang -> suara `$51` +
lompat ptr gagal (dialog uang kurang), cukup -> potong langsung
(`27:46B1`) + suara `$42`, baru efek/stok/flag. Batal (B atau
Don't Buy) tidak memotong uang. QtyInput: A hanya berhasil bila
jumlah > 0, B membatalkan, total dibatasi stok maksimum 99.

## Katalog per toko

Record kondisional `09:49AE` 9 byte:
`dw alamat_stok, db mask_musim, db mask_nama, dw detail, dw dialog, db ikon`.
Item ditolak bila stok `>=99`; mask musim dicocokkan tabel
`[01,02,04,08]` dari `B884`; mask nama dicocokkan tabel
`09:4A09` yang diindeks `B8F4` (huruf pertama nama pemain:
A–Z = 2, a–z = 4, 0–9 = 8, lain = 1).

### Flower Shop mode 20 — bangun menu `09:491D`

| Benih | Stok | Musim | Mask nama | Harga | Dialog |
|---|---|---|---|---:|---|
| Turnip | `B8D2` | Spring | `$1F` | 120G | `27:6E26` |
| Potato | `B8D3` | Spring | `$1F` | 150G | `27:6E7B` |
| Tomato | `B8D4` | Summer | `$1F` | 200G | `27:6ED0` |
| Corn | `B8D5` | Summer | `$1F` | 300G | `27:6F25` |
| Eggplant | `B8D6` | Fall | `$0B` | 150G | `27:6F7A` |
| Peanut | `B8D7` | Fall | `$15` | 200G | `27:6FCF` |
| Carrot | `B8D8` | Winter | `$13` | 300G | `27:7024` |
| Broccoli | `B8D9` | Winter | `$0D` | 500G | `27:7079` |
| Grass | `B8DA` | Spring–Fall | `$1F` | 500G | `27:70DA` |

Benih Fall/Winter terbelah huruf pertama nama: huruf besar
dapat Eggplant+Carrot, huruf kecil Peanut+Broccoli, digit
keempatnya. Beli pakai QtyInput + PayQty; stok naik sejumlah
beli; flag benih `B8B4-B8BC` dipasang bila item belum dimiliki.
Pembelian benih pertama memberi Water Can gratis
(flag `B8AE=1`, teks `27:7651`), kecuali sudah punya Water Can
atau Sprinkler. Terbukti emulator: 2 Turnip 240G, stok +2,
`B8AE=1`. Sapaan menyisipkan nama pemain ke buffer `CD72`.

### Juice Bar mode 21 — bangun menu `09:4D7D`

| Minuman | Syarat | Harga | Efek |
|---|---|---:|---|
| Orange Juice | selalu | 300G | HealFrac 0 (penuh) |
| Apple Juice | total hari >= 134 | 500G | HealFrac 0 (penuh) |
| Wild Grape Juice | stok `B8CA < 99` | 300G | stok +10 |
| Green Tea | stok `B8CB < 99` | 200G | stok +10 |
| Milk | stok `B8CC < 99` dan `B942 != 0` | 100G | stok +10 |

Total hari dihitung `09:50D0` (tahun×120 + musim×30 + tanggal−1);
Apple Juice ditambah bila `09:4DE0` (hari − 134) tidak carry.
Minuman di tempat langsung menyembuhkan; yang stok adalah
bekal rumah 10 cup. Terbukti emulator: Orange Juice 300G.
`B942` belum bernama final (terkait sapi di bank 3, dugaan skor
ranch/susu); jangan klaim resmi.

### Carpenter mode 22 — bangun menu `09:4EB0`

| Item | Syarat | Harga | Efek |
|---|---|---:|---|
| Material | material `B938/B939 < 999` | 500G | material +50 clamp 999 |
| Home Expansion | level rumah `B911 != 2`, `B8FE = 0` | — | `B8FE=1`, tukang datang besok |

Ekspansi tidak dibayar di toko: dialog `27:4E9B` memasang
`B8FE=1`; kunjungan tukang kayu besok (event `02:6E81`,
visitor `B88D=11`) yang memberi tahu biaya/material. Biaya
persis di dialog bank 7, di luar cakupan kota, belum dipetakan.
Terbukti emulator: material +50 / 500G. Handler menyalin
**6 byte** record expansion ke record menu stride 5 — kandidat
bug, dampak belum terbukti.

### Tool Shop mode 23 — bangun menu `09:4FBE`

| Alat | Syarat | Harga | Flag |
|---|---|---:|---|
| Sprinkler | `B898 != 0`, `B8AF = 0`, item `$12` belum punya, >= 7 hari sejak tanggal event `BA3B-BA3D` | 2000G | `B8AF=1`, `B8AE=0` |
| Brush | `B8AD = 0`, item `$09` belum punya | 800G | `B8AD=1` |
| Saddlebag | `B8C2 = 0`, tahap kuda `B8EA = 2` | 2500G | `B8C2=1` |
| Milker | `B8AC = 0`, item `$08` belum punya | 1800G | `B8AC=1` |
| Cheese Maker | `B942 >= 200`, `B944 = 0` | 30000G | `B944=1` |
| Butter Maker | `B942 >= 200`, `B943 = 0` | 30000G | `B943=1` |

Sprinkler: event siap dipasang `02:6E67` (`B898=1`,
visitor `B88D=10`, tanggal dicatat `01:7778` ke `BA3B-BA3D`);
sapaan varian "Sprinkler is ready" bila `BA3E=1` (`27:48AA`,
lalu `BA3E=2`). Dialog `27:492A`: punya Water Can -> teks
"2000G along with A Water Can" (`27:4949`), tidak punya ->
"2000G." (`27:493F`); sesudah bayar flag Water Can dibersihkan.
Terbukti emulator: bayar 2000G, `B8AF=1`, `B8AE=0`. Cara
memperoleh Super Tool tidak ada di katalog ini.

### Restaurant mode 24 — bangun menu `09:51B1`

| Makanan | Syarat | Harga | Efek |
|---|---|---:|---|
| Cake | selalu | 300G | HealFrac 2 (maks/4) |
| Lunch Box | selalu | 500G | HealFrac 1 (maks/2) |
| Croissant | stok `B8C5 < 99` | 300G | stok +10 |
| Rice Ball | stok `B8C6 < 99` | 200G | stok +10 |
| Meat Dumpling | stok `B8C7 < 99` | 100G | stok +10 |

Terbukti emulator: Cake 300G. Stok awal new game makanan/minuman
rumah 10 (`1D:5276`), Milk 0.

### Animal Shop mode 25 — bangun menu `09:5331`

| Item | Syarat | Harga | Efek |
|---|---|---:|---|
| Buy a cow | rumput >= 54 sel, slot sapi kosong | 5000G | warp mode 29 nama sapi |
| Buy a chicken | rumput >= 36 sel, slot ayam kosong | 500G | record ayam tahap 2 |
| Cow Feed | `B8C0 = 0`, item `$10` belum punya | 700G | `B8C0=1`, `B946=12` |
| Chicken Feed | `B8C1 = 0`, item `$11` belum punya | 500G | `B8C1=1`, `B947=12` |
| Cow Medicine | `B8AB = 0`, item `$00` belum punya | 1000G | `B8AB=1` |
| M.Potion | `B8B2 = 0`, item `$01` belum punya | 4000G | `B8B2=1` |
| P.Medicine | `B945 >= 8`, `B8B1 = 0`, item `$52` belum punya | 2000G | `B8B1=1` |
| Sell a cow | ada record sapi bukan `$FF` | — | warp mode 30 pilih sapi |
| Sell a chicken | ada record ayam bukan `$FF` | — | warp mode 31 pilih ayam |

- Rumput dihitung `27:461B`: sel grid `A000` sepanjang `$0C40`,
  byte0 `& $F0 == $40` dan byte1 `== $48`. Kurang rumput ->
  dialog penolakan; slot penuh (4 record sapi `B949` stride 22,
  4 record ayam `B9A7` stride 12) -> dialog "too many animals".
- Beli sapi: PayFixed 5000 lalu AddMoney 5000 (refund sementara),
  warp mode 29 entri nama; sesudah nama selesai uang dipotong
  5000 dan record sapi tahap 1 dibuat. Pulang ke Animal Shop
  `CD2B=1`: script `09:5302` + teks `27:55F1` nama bagus,
  `B8F2 +20`, Cow Bell gratis pertama kali (`B8B3=1`).
  Terbukti emulator: uang 10000 di entri nama, 5000 sesudah
  pulang, record sapi tahap 1.
- Beli ayam langsung `27:466F`, terbukti emulator 500G,
  record tahap 2.
- Jual: mode 30 setup `09:65CD`, mode 31 `09:67D4`, daftar nama
  dari record, script `09:66B7`/`09:681A`-area, teks bank 27.
  Harga jual helper `27:7C72` sapi (field >= `$A0`: 12000,
  >= `$50`: 8000, lain 5000) dan `27:7C82` ayam (tahap 3:
  15000, lain 500), ditambah lewat AddMoney clamp 99.999.
  Formula persis field sapi belum dipetakan; jual belum dites
  emulator tahap ini.
- Setup Animal dispatch `CD2B` di `09:5208`: 0 normal (script
  `09:5286`), 1 pulang nama sapi, 2/3 pulang jual/nama (script
  `09:5302`, teks idle, tanpa sapaan ulang).

### Church mode 26 — script `27:620C`

Setup custom `09:55A1`: tile `06:$7771 -> $8800`,
`1E:$6E55 -> $9000`, tilemap `1C:$780D -> $9800`. Script bank 9
`09:5661` hanya SetTextScript `27:620C` -> WaitTextDone ->
WarpTown19. Semua logika di script teks. Gratis, tidak ada
PayFixed di script Church.

- Sapaan "Good Afternoon <nama>" + "How can I help you today?"
  Pilihan Pray / Fortune Telling (`27:4474` Choice2Sel), B =
  pamit, SELECT = organ bila `B8D1 != 0`.
- Pray: dialog, tunggu 255 frame, IfSickCow:
  - Ada sapi sakit (tahap 4): RandomOnce mask `$0F`, flag harian
    `BA3F` (direset harian `15:61D7`). Berhasil (1/16 dari
    `CD98`) -> `27:4707` sembuhkan sapi sakit pertama jadi
    tahap 2, dialog mukjizat. Gagal -> "prayers will be heard".
  - Tidak ada: RandomOnce mask `$1F` (1/32) -> `27:472A`
    proteksi sapi dewasa tahap 2 (field +20 nol jadi 7),
    dialog Harvest Goddess. Gagal -> dialog sama.
  - Sesudah itu kembali ke pilihan.
- Fortune Telling: RandomBranch 3 hasil dari `CD98 & $0F`:
  bagus -> stamina +10, `B8F2 +10`; normal -> tanpa efek
  (`27:458F` no-op); buruk -> stamina −10, `B8F2 −10`.
  Kembali ke pilihan.
- Organ (SELECT, seed flag di tes): dialog, musik berhenti,
  OrganInput `CB68` 0–39, Right/Left ganti nada, A bunyikan
  (far-call `09:6A24`), nama nada digambar `09:6882`
  (terbukti screenshot "SE24"), B keluar -> pilihan lagi.
- Terbukti emulator: masuk, pilihan, organ, keluar ke node 4.

### Possessions mode 27 — bukan toko

Setup `09:566D`, helper `09:5680`, VBlank `09:5733`, interpreter
sendiri `09:5749`, script `09:5811`. Masuk dari rumah mode 2
(interaksi objek, `02:58A5` warp mode 27), bukan dari node kota.
B keluar ke mode 2 rumah (`09:5E7D`), A halaman berikutnya,
arah mengubah bit kursor `CD64`. Halaman: pemain (nama `B8F4`,
uang, pet `B8DB/B8DC`, kuda `B8EA/B8E6`), sapi, ayam, dan
status lain; `CD63` jumlah halaman, `CD64` indeks/kursor,
`CD65/CD66` animasi sprite pet/kuda, `CD67` frame counter.
Isi tiap halaman belum dipetakan rinci; tidak dites emulator
tahap ini.

## Variabel SRAM kota/toko

| Alamat | Arti |
|---|---|
| `B880-B885` | sub-menit, 4-menit, jam, tanggal−1, musim, tahun |
| `B890/B891` | flag pengunjung farm, blokir toko |
| `B898` | event Sprinkler siap |
| `B899` | flag event area luar, nilai 1 blokir toko |
| `B89A` | flag pet/event, nilai 1 blokir Church |
| `B8AB/B8AC/B8AD` | Cow Medicine / Milker / Brush |
| `B8AE/B8AF` | Water Can / Sprinkler |
| `B8B1/B8B2/B8B3` | P.Medicine / M.Potion / Cow Bell |
| `B8B4-B8BC` | flag benih Grass, Turnip…Broccoli |
| `B8C0/B8C1/B8C2` | Cow Feed / Chicken Feed / Saddlebag |
| `B8C5-B8C7` | stok Croissant, Rice Ball, Meat Dumpling |
| `B8CA-B8CC` | stok Wild Grape Juice, Green Tea, Milk |
| `B8D1` | flag akses organ Church |
| `B8D2-B8DA` | stok benih Turnip…Grass |
| `B8DB/B8DC` | pet ada / nama pet |
| `B8EA` | tahap kuda 0–3 |
| `B8EC` | dugaan gender pemain |
| `B8ED/B8EE` | stamina / stamina maksimum |
| `B8EF-B8F1` | uang 24-bit |
| `B8F2` | skor/luck, diubah fortune/pray/nama sapi |
| `B8F4-B8F7` | nama pemain 4 karakter |
| `B8F8-B8FA` | slot inventaris item terpegang |
| `B8FC/B8FD` | shipping terkoleksi, dibayar saat tidur |
| `B8FE` | permintaan ekspansi rumah |
| `B911` | level rumah |
| `B938/B939` | material clamp 999 |
| `B93D/B93E` | akumulator shipping hari ini |
| `B942` | skor sapi dugaan, ambang Cheese/Butter/Milk |
| `B943/B944` | Butter Maker / Cheese Maker |
| `B945` | skor sapi dugaan, ambang P.Medicine >= 8 |
| `B946/B947` | timer pakan sapi/ayam = 12 saat beli feed |
| `B949+` | 4 record sapi stride 22, tahap `$FF` kosong |
| `B9A7+` | 4 record ayam stride 12, tahap `$FF` kosong |
| `BA3B-BA3D` | tanggal event Sprinkler |
| `BA3E` | tahap sapaan Sprinkler 0/1/2 |
| `BA3F` | flag mukjizat pray hari ini |

## Batas jujur

- DMG belum dites tahap ini; pasangan bank teks toko dugaan
  bank 59 belum diverifikasi ulang.
- Hardware asli belum dites; semua bukti emulator PyBoy CGB.
- Jual sapi/ayam, possessions, ekspansi rumah, item mahal
  (Cheese/Butter Maker), dan event langka (mukjizat pray)
  dipetakan dari kode, belum dites emulator.
- Flag `B890/B891/B899/B89A`, `B942`, `B945`, `B8F2` belum
  bernama final.
- Seed tes dinyatakan di docstring
  `tools/tes_tahap6_kota_asli.py`: jam, uang, flag sprinkler +
  tanggal event, flag organ, sel rumput, akumulator shipping.
  Transaksi/warp/dialog dijalankan game lewat tombol.
