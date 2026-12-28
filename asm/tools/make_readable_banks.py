#!/usr/bin/env python3
"""
Hasilkan src/banks_readable.asm: fungsi bank selain 0 yang sudah dinamai
(prioritas mode farm/toko/dialog + sistem dalam), assembly RGBDS
berkomentar Indonesia, dari ROM user lokal.

Byte hasil rakitan diverifikasi tools/verify_readable_banks.py terhadap
ROM asli per rentang SECTION. Tabel inline & data jadi db.
Persen jujur: hanya byte instruksi hasil traversal di dalam blok yang
dihitung sebagai kode readable; byte db data/tabel TIDAK dihitung.
"""
import bisect, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gbdis import recursive

rom = open(sys.argv[1], "rb").read()
out_path = sys.argv[2]
stats_path = sys.argv[3] if len(sys.argv) > 3 else "disassembly/stats.json"

# (bank, awal, akhir eksklusif, [(alamat, label, komentar), ...])
BLOCKS = [
 (1, 0x4019, 0x4400, [
   (0x4019, "FarmSetup", "setup mode 1 farm: tile musim [$b884], sprite pet [$b8db], grid SRAM $a000 stride $80"),
   (0x41E2, "FarmVBlank", "VBlank mode 1: update farm/dialog/warp/cuaca visual per frame"),
   (0x4224, "FarmWarpCheck", "warp farm dari [$c90f]: 1-4 bangunan, 5 kota mode 19, 6 rumah, 7 mode 28, 8-10 event mode 15"),
 ]),
 (1, 0x5F37, 0x6600, [
   (0x5F37, "UseItemFarm", "pakai item terpilih $b8f8+[$b8fb]: dispatch benih/alat/pakan, biaya stamina, stok benih berkurang"),
   (0x5FD6, "SickleTargetCheck", "cek target sabit: [$cb41] id sel, [$cb45] hasil potong per jenis tanaman"),
   (0x6545, "FarmGridClearCell", "ubah sel grid farm sesudah efek alat (sabit dll)"),
 ]),
 (1, 0x7610, 0x7900, [
   (0x7610, "EventDispatchFarm", "event hari ini [$b88c] dari [$b88d]: dispatch 1-19, termasuk kuda datang"),
   (0x76A4, "HorseArrive", "event 1: tahap kuda [$b8ea]=1, spawn entitas kuda, catat tanggal [$b8eb]"),
 ]),
 (2, 0x5039, 0x52A0, [
   (0x5039, "HouseSetup", "setup mode 2 rumah (3 varian level rumah [$b911])"),
 ]),
 (2, 0x5A81, 0x5C70, [
   (0x5B01, "CalcTomorrowWeather", "cuaca besok [$b89f]: tabel peluang per musim $5a81/$5aa1/$5ac1/$5ae1, jadwal hurricane [$b8a1], festival paksa cerah"),
 ]),
 (2, 0x67A1, 0x6D7A, [
   (0x67A1, "SleepDailyUpdate", "tidur: tanggal maju, stamina pulih, uang shipping masuk, harian sapi/ayam, event, cuaca, tanaman tumbuh"),
   (0x6882, "CropGrowOvernight", "pertumbuhan tanaman semalam: loop grid $a000 49x64 sel, handler per jenis, tanah basah/kering menurut cuaca"),
   (0x6921, "AdvanceDateToMorning", "majukan tanggal/musim/tahun, jam ke 06:00 (pengecualian [$b900]/[$b902])"),
   (0x69BB, "CropGrowGrass", "rumput: naik sampai $49 di luar Winter, reset $43/48 saat Winter"),
   (0x69DE, "CropGrowTomato", "tomat Summer: musim salah jadi tanah, disiram +1, hujan +1 lagi, hurricane bisa hancur"),
   (0x6CD1, "HurricaneCropLoop", "loop khusus hurricane sebelum pertumbuhan biasa"),
   (0x6CF9, "RestoreStaminaSleep", "pulihkan stamina menurut [$b900]/[$b902]"),
 ]),
 (3, 0x4001, 0x4300, [
   (0x4001, "CowBarnSetup", "setup mode 3 kandang sapi"),
   (0x4128, "CowBarnVBlank", "VBlank kandang sapi (mode 3)"),
 ]),
 (3, 0x63C5, 0x6600, [
   (0x63C5, "CowDailyUpdate", "harian sapi: 4 record $b949 stride 22, afeksi +6, flags harian +10, dewasa diproses $760b"),
 ]),
 (4, 0x4001, 0x4300, [
   (0x4001, "ChickenBarnSetup", "setup mode 4 kandang ayam"),
   (0x4121, "ChickenBarnVBlank", "VBlank kandang ayam (mode 4)"),
 ]),
 (4, 0x6DA9, 0x6F00, [
   (0x6DA9, "ChickenDailyUpdate", "harian ayam: 4 record $b9a7 stride 12, pakan [$b9a6] bit4-7, telur, inkubasi [$b9a5]"),
 ]),
 (5, 0x4001, 0x40C8, [
   (0x4001, "ToolShedSetup", "setup mode 5 gudang alat"),
 ]),
 (5, 0x50C9, 0x5450, [
   (0x50C9, "CollisionProbeA", "probe tabrakan arah A: hasil [$cb2f]/[$cb30]"),
   (0x51A7, "CollisionProbeB", "probe tabrakan arah B: hasil [$cb31]/[$cb32]"),
   (0x52F7, "CollisionProbeC", "probe tabrakan arah C: hasil [$cb33]/[$cb34]"),
   (0x53E2, "CollisionProbeD", "probe tabrakan arah D + alamat sel tengah [$cb35]/[$cb36]"),
 ]),
 (6, 0x55E4, 0x5900, [
   (0x55E4, "PlayerPoseDispatch", "dispatch pose pemain per item (tabel dari bank 0 $1658)"),
   (0x57C1, "HeldItemSpawnDispatch", "spawn barang dipegang, simpan id harga [$b93c] (tabel dari bank 0 $16d1)"),
 ]),
 (7, 0x4001, 0x4200, [
   (0x4001, "DialogSceneSetup", "setup mode 38 adegan dialog/tutorial bank 7"),
   (0x4073, "DialogSceneVBlank", "VBlank adegan dialog tutorial"),
 ]),
 (8, 0x4341, 0x4900, [
   (0x4341, "ToolEffectTimer", "timer efek alat; [$cb8f] hitung mundur hapus slot inventaris kosong"),
   (0x4619, "SickleEffect", "efek sabit: barang dipegang + ubah sel grid"),
   (0x466F, "HammerEffect", "efek palu: material [$b938] +6"),
   (0x46BD, "AxEffect", "efek kapak: rumput matang jadi fodder [$b93a] +1"),
   (0x4811, "HoeEffect", "efek cangkul: sel kosong $00/$0c jadi tanah tercangkul $11/00"),
 ]),
 (8, 0x50CF, 0x5250, [
   (0x50CF, "PlantSeeds3x3", "tanam benih [$cb74] area 3x3, hanya sel tercangkul $11/$12, record tabel $6500 stride 8"),
 ]),
 (8, 0x68C8, 0x69B0, [
   (0x68C8, "TransformCell", "tulis id/flags sel ke grid + tile 2x2 ke tilemap (mode 4 dikecualikan)"),
 ]),
 (9, 0x4001, 0x4709, [
   (0x4001, "TownMapSetup", "setup mode 19 peta kota 8 node (Exit/Flower/Juice/Carpenter/Church/Tool/Restaurant/Animal)"),
   (0x40C6, "TownMapVBlank", "VBlank mode 19: kursor node kota, A masuk mode toko 20-27"),
 ]),
 (9, 0x4709, 0x55A1, [
   (0x4709, "FlowerShopSetup", "setup mode 20 toko bunga: menu benih + harga"),
   (0x471E, "FlowerShopVBlank", "VBlank Flower Shop (mode 20)"),
   (0x4CC2, "JuiceBarSetup", "setup mode 21 juice bar"),
   (0x4CD8, "JuiceBarVBlank", "VBlank Juice Bar (mode 21)"),
   (0x4DF3, "CarpenterSetup", "setup mode 22 tukang kayu (ekspansi rumah)"),
   (0x4E09, "CarpenterVBlank", "VBlank Carpenter (mode 22)"),
   (0x4F00, "ToolShopSetup", "setup mode 23 toko alat"),
   (0x4F16, "ToolShopVBlank", "VBlank Tool Shop (mode 23)"),
   (0x50F6, "RestaurantSetup", "setup mode 24 restoran"),
   (0x510C, "RestaurantVBlank", "VBlank Restaurant (mode 24)"),
   (0x51FE, "AnimalShopSetup", "setup mode 25 toko hewan"),
   (0x525D, "AnimalShopVBlank", "VBlank Animal Shop (mode 25)"),
   (0x5435, "ShopMenuCommon", "mesin menu toko bersama: gambar menu, kursor, beli"),
 ]),
 (14, 0x4009, 0x4600, [
   (0x4009, "OutdoorHubSetup", "setup mode 8 area luar (pegunungan hub)"),
   (0x4140, "OutdoorHubVBlank", "VBlank mode 8"),
   (0x44AA, "OutdoorDoorCheck", "pintu area luar: id $20-$25 -> mode 5/8/9/10/11/12"),
 ]),
 (14, 0x550D, 0x6900, [
   (0x550D, "OutdoorPondSetup", "setup mode 9 gua/kolam bertorak area luar"),
   (0x55DB, "CaveVBlank", "VBlank gua/kolam (mode 9)"),
   (0x5AFE, "OutdoorRiverSetup", "setup mode 10 sungai area luar"),
   (0x5BED, "RiverVBlank", "VBlank sungai (mode 10)"),
   (0x61AB, "OutdoorForestASetup", "setup mode 11 hutan area luar A"),
   (0x6296, "ForestAVBlank", "VBlank hutan A (mode 11)"),
   (0x66B2, "OutdoorForestBSetup", "setup mode 12 hutan area luar B"),
   (0x6792, "ForestBVBlank", "VBlank hutan B (mode 12)"),
 ]),
 (15, 0x638D, 0x6E00, [
   (0x638D, "EventSceneSetup", "setup mode 15 adegan event pantai"),
   (0x6480, "BeachSceneVBlank", "VBlank adegan pantai (mode 15)"),
   (0x6CA6, "FestivalSceneSetup", "setup mode 37 adegan festival"),
   (0x6D41, "FestivalVBlank", "VBlank festival (mode 37)"),
 ]),
 (15, 0x72DE, 0x7450, [
   (0x72DE, "FadeWarpDirector", "fade warp: [$cb50] mode tujuan -> [$c0a7], pasang flag setup [$c0a6]"),
 ]),
 (29, 0x4001, 0x47E2, [
   (0x4001, "DiarySetup", "setup mode 16 diary/kalender"),
   (0x40A4, "DiaryVBlank", "VBlank diary/kalender (mode 16)"),
   (0x435D, "TitleSetup", "setup mode 17 layar judul START/CONTINUE"),
   (0x4458, "TitleVBlank", "VBlank layar judul (mode 17)"),
   (0x440C, "ValidateSave", "validasi save: magic $bff0 'BackUp_Check!#$%' + pola pagar grid di $a002; tanpa checksum isi"),
   (0x46A6, "EraseSaveSetup", "setup mode 18 konfirmasi hapus save"),
 ]),
 (29, 0x530E, 0x5450, [
   (0x530E, "NameEntrySetup", "setup mode 28/29/35 entri nama (sapi/ayam/pet)"),
 ]),
 (29, 0x521E, 0x530E, [
   (0x521E, "NewGameInit", "new game: nolkan SRAM $a000-$bffe, reset RTC, isi grid, uang 500, stamina 100, inventaris kosong"),
 ]),
 # --- Tahap 4 jalur A: handler mode + sistem dalam lanjutan ---
 (1, 0x4400, 0x5F37, [
   (0x4459, "FarmMoveStep", "langkah gerak pemain farm: timer [$cb85/$cb86], arah [$c60d]"),
   (0x44B4, "FarmEntityC780Check", "cek entitas $c780 untuk interaksi farm"),
   (0x49EB, "FarmScrollStep", "langkah scroll farm menurut [$c90d]"),
   (0x4BCB, "FarmInteractDispatch", "dispatch interaksi farm menurut arah/posisi"),
   (0x527D, "FarmActionDispatch", "dispatch aksi farm: dialog/entitas dipegang/keadaan [$cb4a-$cb8b]"),
   (0x5458, "FarmAreaSoundLoad", "muat tabel suara area farm $5557"),
   (0x595B, "FarmEntityC7A0Update", "update entitas $c7a0 di farm"),
   (0x5EF6, "FarmScanTile21", "pindai tilemap cari tile $21, bunyikan suara $26 bila ketemu"),
 ]),
 (1, 0x6600, 0x7610, [
   (0x6668, "ClearTilemapCellAttr", "hapus tile+atribut CGB sel tilemap di hl (2x2)"),
   (0x6767, "WrapTilemapColumn", "bungkus kolom alamat tilemap hl"),
   (0x6775, "UseItemFarmRest", "lanjutan dispatch pakai barang di farm (dari $64a9)"),
 ]),
 (1, 0x7900, 0x8000, [
   (0x790D, "EatMealEvent", "event makan: jenis [$cb8d], dialog $5fc1, timer [$c912]=$60"),
   (0x7951, "EventDialogTimer", "timer dialog event [$cb91], lanjut adegan bila habis"),
 ]),
 (2, 0x4001, 0x5039, [
   (0x4001, "StatusDiarySetup", "setup status diary (mode 40)"),
   (0x4179, "StatusDiaryVBlank", "VBlank status diary: B kembali mode 2/29"),
 ]),
 (2, 0x52A0, 0x5A81, [
   (0x52A0, "HouseVBlank", "VBlank rumah (mode 2)"),
 ]),
 (2, 0x5C70, 0x67A1, [
   (0x5E51, "TvWeatherAnim", "animasi ramalan cuaca TV [$cb76-$cb78]"),
   (0x5F31, "TvWeatherMessage", "pesan ramalan cuaca TV: musim/tanggal/cuaca besok [$b88a/$b88b/$b89f]"),
   (0x5FC1, "ChooseMealStock", "pilih makan acak dari stok [$b8c5-$b8cc], kurangi stok, pasang [$cb8d]"),
   (0x6048, "ChooseMealFallback", "stok jenis terpilih habis: cari stok makan lain berurutan"),
   (0x6120, "HouseEntitySpawnA", "spawn entitas rumah varian A"),
   (0x629E, "HouseEntitySpawnB", "spawn entitas rumah varian B"),
   (0x6492, "HousePetUpdate", "update pet di rumah menurut [$b89a/$b911]"),
 ]),
 (2, 0x6D7A, 0x7100, [
   (0x6D7A, "SleepEventCheck", "cek event sesudah tidur: hurricane tahun 2, tanggal event, adegan"),
 ]),
 (3, 0x4300, 0x63C5, [
   (0x4300, "CowNameEntryTimer", "timer entri nama sapi [$cc27]: habis -> mode 35"),
   (0x45A3, "CowBarnActionTimer", "timer aksi kandang sapi [$c912]"),
   (0x5188, "CowInteractResetA", "reset keadaan interaksi sapi varian A"),
   (0x56A5, "CowInteractByDirection", "interaksi sapi menurut arah pemain"),
 ]),
 (3, 0x6600, 0x7900, [
   (0x6702, "CowEntityUpdate", "update entitas sapi: posisi record [$ba12], timer, arah"),
   (0x7083, "CowStageDaily", "harian sapi: tahap anak/muda/dewasa, umur [$b949+5] ambang 14/21 hari"),
   (0x7435, "CowPregnantDaily", "harian sapi hamil/sakit: counter, afeksi, flag [$b949+9/+10]"),
   (0x7527, "CowFeedFlagCheck", "cek flag pakan sapi [$b948] per record"),
   (0x75F6, "ClearCowRecordFields", "bersihkan field record sapi [$ba12]"),
   (0x760B, "CowAffectionDecay", "afeksi sapi turun 8/10; lewat 100 ke bawah: skor [$b8f2] -10"),
   (0x762A, "InitAnimalRecords", "inisialisasi record sapi/ayam kosong $ff, nama $af, flag area"),
   (0x7684, "SpawnCowEntities", "spawn 4 entitas sapi kandang menurut tahap record"),
 ]),
 (4, 0x4300, 0x6DA9, [
   (0x4501, "ChickenMoveProbeA", "probe gerak ayam varian A"),
   (0x527A, "ChickenEggPlace", "tempatkan telur ayam di kandang"),
   (0x5788, "ChickenBarnActionTimer", "timer aksi kandang ayam [$c912]"),
 ]),
 (4, 0x6F00, 0x7000, [
   (0x6F3F, "ChickenFeedMorning", "pagi: bit pakan ayam [$b9a6] bit0-3 naik ke bit4-7"),
 ]),
 (5, 0x40C8, 0x50C9, [
   (0x40C8, "ToolShedVBlank", "VBlank gudang alat (mode 5)"),
   (0x4216, "ShedTakeToolA", "ambil/tukar alat gudang slot A [$b8f8]"),
   (0x427D, "ShedEquipTool", "pasang alat terpilih sebagai barang dipegang"),
 ]),
 (5, 0x5450, 0x6A00, [
   (0x6105, "ClearEntityC760", "bersihkan entitas $c760"),
   (0x6732, "EntityC800MoveStep", "langkah gerak entitas $c800"),
 ]),
 (6, 0x4001, 0x4730, [
   (0x4001, "SeedBagSetup", "setup daftar kantong benih (mode 6)"),
   (0x40B9, "SeedBagVBlank", "VBlank daftar kantong benih"),
   (0x4376, "DrawSeedStock", "gambar stok 9 benih [$b8d2-$b8da] ke tilemap"),
   (0x43D7, "DrawSeedStockNumber", "gambar angka stok benih a di hl"),
 ]),
 (6, 0x4730, 0x55E4, [
   (0x4730, "SeedBagStat", "STAT daftar benih: split scroll per baris [$cd64]"),
   (0x47CC, "Mode33Setup", "setup adegan pemain+sapi (mode 33, diduga lomba)"),
   (0x4924, "Mode33VBlank", "VBlank adegan mode 33"),
   (0x4EA6, "Mode33Stat", "STAT adegan mode 33: split layar per LY"),
 ]),
 (6, 0x5900, 0x7800, [
   (0x5900, "HeldItemSpawnRest", "lanjutan handler spawn barang dipegang (tabel bank0 $16e5, 121 entri)"),
 ]),
 (7, 0x4200, 0x4600, [
   (0x4422, "DialogSceneMessageStep", "langkah pesan adegan dialog tutorial"),
 ]),
 (7, 0x7800, 0x7A00, [
   (0x780B, "SgbBorderInit", "inisialisasi border SGB dari bank 7"),
 ]),
 (8, 0x4001, 0x4341, [
   (0x4001, "ToolAnimDispatch", "rst $00: efek alat menurut animasi pemain [$c602]"),
 ]),
 (8, 0x4900, 0x50CF, [
   (0x4935, "ToolEffectSoundCheck", "cek timer efek alat [$c912]=2, suara $38, spawn barang $34"),
   (0x4C16, "ToolEffectTimerCheck", "cek timer efek alat [$c912]=$10, suara $30"),
 ]),
 (8, 0x5250, 0x68C8, [
   (0x5327, "ToolTargetRecordLoad", "muat record target alat dari [$cb94+a*8]"),
 ]),
 (8, 0x69B0, 0x6D00, [
   (0x69B0, "TransformCellRest", "lanjutan transformasi sel grid (dari $68c8)"),
 ]),
 (9, 0x55A1, 0x65CD, [
   (0x55A1, "ChurchSetup", "setup Church (mode 26)"),
   (0x5641, "ChurchVBlank", "VBlank Church (mode 26)"),
   (0x566D, "PossessionsSetup", "setup possessions/status (mode 27)"),
   (0x5733, "PossessionsVBlank", "VBlank possessions/status (mode 27)"),
 ]),
 (9, 0x65CD, 0x6900, [
   (0x65CD, "CowNameSelectSetup", "setup pilih nama sapi (mode 30)"),
   (0x665E, "CowNameSelectVBlank", "VBlank pilih nama sapi"),
   (0x67D4, "ChickenNameSelectSetup", "setup pilih nama ayam (mode 31)"),
   (0x681A, "ChickenNameSelectVBlank", "VBlank pilih nama ayam"),
 ]),
 (14, 0x4600, 0x550D, [
   (0x4629, "OutdoorActionDispatch", "dispatch aksi area luar: dialog/entitas/keadaan"),
   (0x46C8, "OutdoorForageTimer", "timer forage area luar [$cc75], counter [$b9d9]"),
   (0x4733, "MountainNpcDialog", "dialog NPC area luar menurut afeksi [$b9d7] dan flag [$ba0c/$ba0d]"),
   (0x4862, "MineCell62", "Pick Ax sel $62: koordinat depan + dispatch tambang bank 15, [$cc97]=0"),
   (0x4880, "MineCell63Up", "Pick Ax sel $63 hadap atas: dispatch tambang bank 15, [$cc97]=1"),
   (0x488D, "MineCell64Up", "Pick Ax sel $64 hadap atas: dispatch tambang bank 15, [$cc97]=2"),
   (0x489A, "MineCell65Counter", "sel $65: counter [$ba0b] cap 6, barang dipegang [$cc16]=6, bersihkan sel grid"),
   (0x48C7, "OutdoorPickupOrNpc", "tangan kosong + A: sel $26 ambil jamur (id harga $3c), selain itu dialog NPC bila dekat [$cc75]"),
 ]),
 (14, 0x6900, 0x8000, [
   (0x6900, "ForestGridLoad", "muat grid hutan/forage dari data bank 14"),
   (0x7EB8, "DrawOutdoorTileBlock", "gambar blok tile 2x6 ($60/$61..$c0/$c1) ke tilemap hl, stride $20"),
 ]),
 (15, 0x6E00, 0x72DE, [
   (0x6F38, "FestivalScriptStep", "langkah skrip festival: opcode dari [bc], tabel $6f51"),
 ]),
 (16, 0x4001, 0x4FA8, [
   (0x4001, "PastureSetup", "setup pasture (mode 7)"),
   (0x40F2, "PastureVBlank", "VBlank pasture (mode 7)"),
 ]),
 (16, 0x4FA8, 0x5700, [
   (0x4FA8, "GoddessSpringSetupA", "setup Harvest Goddess spring A (mode 13)"),
   (0x4FBE, "GoddessSpringSetupB", "setup Harvest Goddess spring B (mode 14)"),
   (0x5067, "GoddessSpringVBlankA", "VBlank goddess spring A"),
   (0x507B, "GoddessSpringVBlankB", "VBlank goddess spring B"),
   (0x5095, "GoddessEventDispatch", "rst $00: dispatch event goddess menurut [$cca6]"),
   (0x51CA, "ClearNameTiles", "bersihkan tile nama di hl (4 spasi $af)"),
   (0x5497, "GoddessChoiceCheck", "cek pilihan goddess, pasang [$cca6]"),
 ]),
 (18, 0x6C75, 0x7A60, [
   (0x6C75, "AnimalTimerDecay", "kurangi timer hewan [$cc26/$cc27]"),
   (0x6C9A, "AnimalEntityInit", "inisialisasi entitas hewan dari ptr [$cbe4]"),
   (0x6D39, "AnimalRecordCheck", "cek record hewan [de]: tahap 3/4 perlakuan khusus"),
   (0x6EAD, "FodderCheck", "cek pakan [$b93a/$b93b]"),
   (0x73D2, "SetEntityAnimIfChanged", "animasi entitas hl+2 = a bila berubah, reset frame hl+3..hl+5"),
   (0x73E6, "EntityAnimFromTableCb62", "animasi entitas dari tabel $73de indeks [$cb62], nilai di record +$0d"),
 ]),
 (29, 0x47E2, 0x521E, [
   (0x47E2, "EraseSaveVBlank", "VBlank konfirmasi hapus save (mode 18)"),
   (0x5192, "GoddessSetup", "setup Harvest Goddess (mode 36)"),
   (0x521D, "GoddessVBlankRet", "VBlank mode 36: ret saja"),
 ]),
 (29, 0x56EC, 0x5900, [
   (0x56EC, "LogoSetup", "setup logo Natsume (mode 32)"),
   (0x57A5, "LogoVBlank", "VBlank logo Natsume"),
 ]),
 (29, 0x6E80, 0x7600, [
   (0x6E80, "TutorialCowSetup", "setup tutorial sapi (mode 39)"),
   (0x6F41, "TutorialCowVBlank", "VBlank tutorial sapi"),
   (0x7318, "TutorialChickenSetup", "setup tutorial ayam (mode 41)"),
   (0x73DF, "TutorialChickenVBlank", "VBlank tutorial ayam"),
 ]),
 (31, 0x4001, 0x4800, [
   (0x40D0, "LinkSetup", "setup link Ranch Center (mode 34)"),
   (0x418B, "LinkVBlank", "VBlank link Ranch Center"),
   (0x463F, "LinkClearState", "nolkan state link [$ce05/$ce08]"),
   (0x4647, "LinkQueueByte", "antre byte a ke buffer link $cdbf, state [$ce00]=2"),
   (0x465D, "LinkUpdate", "update mesin link menurut state [$ce00], checksum buffer $cdbf"),
 ]),
 (31, 0x678E, 0x6F6E, [
   (0x678E, "SerialReadyCheck", "cek siap serial: state $d600/$d604/$d605, mulai transfer SC=$81"),
   (0x67A7, "SerialLinkHandler", "handler serial link: far-call dari bank0 $3408"),
 ]),
 (31, 0x6F6E, 0x7300, [
   (0x6F6E, "CalendarSetup", "setup kalender/boot (mode 0)"),
   (0x702A, "CalendarVBlank", "VBlank kalender/boot"),
 ]),
 (31, 0x7800, 0x7A00, [
   (0x7855, "WalkModeStat", "STAT mode jalan bebas: split window"),
 ]),
 # --- Tahap 5 jalur A: mesin interaksi sel/forage + entitas ---
 # Bank 15 $4001-$638c adalah mesin interaksi area luar: koordinat
 # sel di depan pemain -> dispatch baris/kolom -> handler per sel
 # (ambil forage, tandai flag SRAM, bersihkan sel grid, spawn
 # barang dipegang). Ini fondasi titik interaksi NPC/objek kota.
 (15, 0x4001, 0x638D, [
   (0x4001, "FacingTileCoord", "koordinat sel di depan pemain menurut arah [$c60d] -> [$cc94]=x, [$cc95]=y (dispatch 4 arah)"),
   (0x400D, "FacingTileDown", "arah bawah: x=pemain_x/16, y=(pemain_y+16)/16"),
   (0x404E, "FacingTileLeft", "arah kiri: x=(pemain_x-9)/16, y=(pemain_y+8)/16"),
   (0x408F, "FacingTileRight", "arah kanan: x=(pemain_x+8)/16, y=(pemain_y+8)/16"),
   (0x40D0, "FacingTileUp", "arah atas: x=pemain_x/16, y=(pemain_y+2)/16"),
   (0x410D, "MiningRowDispatch", "rst $00: dispatch handler tambang menurut baris sel [$cc95] (Pick Ax sel $62-$64)"),
   (0x601B, "MiningPickupFinish", "selesai menambang: [$cc16]=3 (4/5 khusus area 3 baris 3), nolkan [$cb33/$cb34]"),
   (0x606E, "EntityC820NearA", "cek pemain dekat entitas $c820 (kotak x+-6, y-12..+10): hasil [$cc75]"),
   (0x60C8, "EntityC820NearB", "varian EntityC820NearA (kotak y-14..+8): hasil [$cc75]"),
   (0x6202, "MountainNpcDaily", "harian afeksi NPC gunung [$b9d7] clamp 99 dari flag [$b9d8]: bit0 ngobrol +1, bit1 +3, tanpa bit1 -3 (dugaan nama NPC)"),
   (0x6254, "SetEntityC880Anim18", "animasi entitas $c880 = $18 bila berubah, reset frame"),
   (0x6267, "EntityC880MoveByCb5a", "gerak entitas $c880 += [$cb5a/$cb5b]"),
   (0x6279, "SpawnEntityC800", "spawn entitas $c800 aktif, animasi 6, x = x layar pemain"),
   (0x629E, "RestoreMushroomTiles", "gambar ulang tile jamur menurut flag [$ba4e] bit0/bit1 ke grid+tilemap"),
 ]),
 (13, 0x5EFB, 0x5FC4, [
   (0x5EFB, "LoadTilesBank13A", "salin 15 potongan tile bank 13 ke VRAM $80e0-$86ff (CopyBytesB)"),
   (0x5FA1, "LoadTilesBank13B", "salin tile $6001/$60f1 bank 13 ke VRAM $8100/$81f0"),
   (0x5FB8, "LoadTilesBank13C", "salin tile $7001 bank 13 ke VRAM $80a0"),
 ]),
 (23, 0x7739, 0x774C, [
   (0x7739, "LookupTable23A0", "bc = entri tabel $774c indeks (b-$a0)*2 (bank teks/toko)"),
 ]),
 (27, 0x4001, 0x4021, [
   (0x4001, "ScriptStepBank27", "langkah skrip bank 27: ptr [$cd6c], panggil handler record, simpan ptr, [$cd98] += 1"),
 ]),
 (31, 0x4B85, 0x4BA1, [
   (0x4B85, "ScriptStepBank31", "langkah skrip link bank 31: ptr [$cd28], panggil handler record, simpan ptr"),
 ]),
 (31, 0x52B0, 0x52BE, [
   (0x52B0, "LookupTable31_52BE", "hl = entri tabel $52be indeks a*2"),
 ]),
]

# label bank 0 yang sudah bernama (dari make_readable.py, tanpa mengeksekusinya)
bank0_named = {}
src0 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "make_readable.py")).read()
for addr, label in re.findall(r'\((0x[0-9A-Fa-f]+), "([A-Za-z0-9_]+)",', src0):
    bank0_named[int(addr, 16)] = label

named = {}          # (bank, addr) -> label
comments = {}
for bank, start, end, funcs in BLOCKS:
    for addr, label, comment in funcs:
        named[(bank, addr)] = label
        comments[(bank, addr)] = comment

def in_block(bank, addr):
    return any(b == bank and s <= addr < e for b, s, e, _ in BLOCKS)

# Seed: label bernama + tabel dispatch terverifikasi bank0:
# handler pose pemain $1659 (40), handler spawn barang dipegang
# $16e5 (121), dispatch entitas pasture/sapi/ayam/area luar
# $1851/$1888/$18d1/$18e7 (18/24/7/5), dispatch update entitas
# $2da7 (25), handler setup/VBlank/STAT 42 mode DMG
# $0297/$0576/$3345. Lalu ekspansi tabel rst $00/$08 di kode
# terjangkau, entri hanya diterima bila di dalam blok bernama.
# Byte db/tabel tidak dihitung sebagai kode readable.
seeds = set(named)
pose_handlers = []
for off, count in [(0x1659, 40), (0x16E5, 121), (0x1851, 18),
                   (0x1888, 24), (0x18D1, 7), (0x18E7, 5),
                   (0x2DA7, 25), (0x0297, 42), (0x0576, 42),
                   (0x3345, 42)]:
    for i in range(count):
        o = off + i * 3
        bank, addr = rom[o + 2], rom[o] | (rom[o + 1] << 8)
        if bank and in_block(bank, addr):
            seeds.add((bank, addr))
            if off == 0x1659:
                pose_handlers.append((bank, addr))
dispatch_seeds = set(seeds)
# Tahap 5: pola far-call terverifikasi (sama dengan analyze.py):
# ld hl,$addr / ld a,bank / call FarCall $217f, dan switch+call
# ld a,bank / ld [$2100],a / call $4000-$7fff. Target hanya
# diterima bila di dalam blok bernama, jadi data/tabel yang
# kebetulan cocok pola tidak dihitung sebagai kode.
RE_A = re.compile(r"ld a, \$([0-9a-f]{2})$")
RE_H = re.compile(r"ld h, \$([0-9a-f]{2})$")
RE_L = re.compile(r"ld l, \$([0-9a-f]{2})$")
RE_HL = re.compile(r"ld hl, \$([0-9a-f]{4})$")
for _ in range(12):
    insns_all = recursive(rom, sorted(seeds))
    baru = set()
    by_bank = {}
    for (bank, addr), ins in insns_all.items():
        by_bank.setdefault(bank, []).append(ins)
    for bank, lst in by_bank.items():
        lst.sort(key=lambda i: i.addr)
        for idx, ins in enumerate(lst):
            if ins.kind not in ("call", "call_cc") or ins.target is None:
                continue
            if ins.target != 0x217F and not (
                    ins.target >= 0x4000 and any(
                        p.text == "ld [$2100], a"
                        for p in lst[max(0, idx - 3):idx])):
                continue
            a_imm = h_imm = l_imm = hl_imm = None
            switched = False
            for j in range(idx - 1, max(-1, idx - 9), -1):
                p = lst[j]
                if p.addr + p.size != lst[j + 1].addr:
                    break
                m = RE_A.match(p.text)
                if m and a_imm is None: a_imm = int(m.group(1), 16)
                m = RE_H.match(p.text)
                if m and h_imm is None: h_imm = int(m.group(1), 16)
                m = RE_L.match(p.text)
                if m and l_imm is None: l_imm = int(m.group(1), 16)
                m = RE_HL.match(p.text)
                if m and hl_imm is None: hl_imm = int(m.group(1), 16)
                if p.text == "ld [$2100], a": switched = True
            if a_imm is None or a_imm > 63:
                continue
            if ins.target == 0x217F:
                tgt = hl_imm if hl_imm is not None else (
                    (h_imm << 8 | l_imm)
                    if h_imm is not None and l_imm is not None else None)
            elif switched:
                tgt = ins.target
            else:
                tgt = None
            if tgt is not None and a_imm and in_block(a_imm, tgt) \
                    and (a_imm, tgt) not in seeds:
                baru.add((a_imm, tgt))
    for (bank, addr), ins in insns_all.items():
        if ins.kind != "rst" or ins.target not in (0x00, 0x08):
            continue
        size = 2 if ins.target == 0 else 3
        for k in range(128):
            o = bank * 0x4000 + (addr - 0x4000) + 1 + k * size
            if o + size > len(rom):
                break
            a = rom[o] | (rom[o + 1] << 8)
            b = rom[o + 2] if size == 3 else (0 if a < 0x4000 else bank)
            if not (0x150 <= a <= 0x7FFF) or b > 63:
                break
            if a < 0x4000 and b != 0:
                break
            if b and in_block(b, a) and (b, a) not in seeds:
                baru.add((b, a))
    if not baru:
        break
    seeds |= baru
    dispatch_seeds |= baru
insns = {k: i for k, i in insns_all.items()
         if in_block(k[0], k[1])}
# buang instruksi yang menyeberangi akhir bloknya
insns = {k: i for k, i in insns.items()
         if any(b == k[0] and s <= k[1] and k[1] + i.size <= e
                for b, s, e, _ in BLOCKS)}
covered = set()
for (bank, addr), i in insns.items():
    covered.update((bank, a) for a in range(addr, addr + i.size))

auto = {(b, a): f"PoseHandler{a:04x}" for b, a in pose_handlers
        if (b, a) not in named}
for b, a in sorted(dispatch_seeds):
    if (b, a) not in named and (b, a) not in auto:
        auto[(b, a)] = f"Dispatch_b{b:02d}_{a:04x}"
used_bank0 = {}
for (bank, addr), i in insns.items():
    if i.target is None or i.kind not in ("call", "call_cc", "jp", "jp_cc", "jr", "jr_cc"):
        continue
    if i.target < 0x4000 and i.target in bank0_named:
        used_bank0[i.target] = bank0_named[i.target]
    elif in_block(bank, i.target) and (bank, i.target) not in named:
        auto[(bank, i.target)] = f"L_b{bank:02d}_{i.target:04x}"

def rewrite(bank, ins):
    t = ins.text
    if ins.target is not None and ins.kind in ("call", "call_cc", "jp", "jp_cc", "jr", "jr_cc"):
        lab = None
        if ins.target < 0x4000:
            lab = bank0_named.get(ins.target)
        else:
            lab = named.get((bank, ins.target)) or auto.get((bank, ins.target))
        if lab:
            t = t.replace(f"${ins.target:04x}", lab)
    return t

lines = ["; Fungsi bank lain yang sudah dinamai — Harvest Moon GBC (USA).",
         "; Dihasilkan tools/make_readable_banks.py dari ROM user lokal; byte",
         "; hasil rakitan diverifikasi identik dengan ROM asli per rentang.",
         "; Komentar Indonesia; nama fungsi dari bukti perilaku instruksi.",
         "; Label bank 0 di bawah hanya alamat EQU, bukan salinan kode.", ""]
for addr in sorted(used_bank0):
    lines.append(f"DEF {used_bank0[addr]} EQU ${addr:04x}")
lines.append("")

per_bank = {}
# alamat berlabel/instruksi per bank untuk lompatan db yang cepat
addrs_by_bank = {}
for b, a in list(insns) + list(named) + list(auto):
    addrs_by_bank.setdefault(b, []).append(a)
for b in addrs_by_bank:
    addrs_by_bank[b] = sorted(set(addrs_by_bank[b]))
for bank, start, end, funcs in BLOCKS:
    lines.append(f"; RENTANG bank={bank} awal=${start:04x} akhir=${end:04x}")
    lines.append(f'SECTION "readable_b{bank:02d}_{start:04x}", ROMX[${start:04x}], BANK[{bank}]')
    addr = start
    while addr < end:
        if (bank, addr) in named:
            lines.append("")
            lines.append(f"; {comments[(bank, addr)]}")
            lines.append(f"{named[(bank, addr)]}:")
        elif (bank, addr) in auto:
            lines.append(f"{auto[(bank, addr)]}:")
        if (bank, addr) in insns:
            ins = insns[(bank, addr)]
            lines.append(f"    {rewrite(bank, ins):<30} ; {bank:02d}:${addr:04x}")
            addr += ins.size
        else:
            lst = addrs_by_bank.get(bank, [])
            i = bisect.bisect_right(lst, addr)
            nxt = lst[i] if i < len(lst) and lst[i] < end else end
            off = bank * 0x4000 + (addr - 0x4000)
            chunk = rom[off:off + min(nxt - addr, 12)]
            lines.append("    db " + ", ".join(f"${c:02x}" for c in chunk)
                         + f" ; {bank:02d}:${addr:04x} data/tabel")
            addr += len(chunk)
    lines.append("")
    st = per_bank.setdefault(bank, [0, 0, 0])
    st[0] += sum(1 for (b, a) in named if b == bank and start <= a < end)
    st[1] += sum(1 for (b, a) in insns if b == bank and start <= a < end)
    st[2] += sum(1 for (b, a) in covered if b == bank and start <= a < end)

open(out_path, "w").write("\n".join(lines))

trav = {}
if os.path.exists(stats_path):
    trav = {int(k): v for k, v in
            json.load(open(stats_path))["per_bank_code_bytes"].items()}
total_named = sum(v[0] for v in per_bank.values())
total_insns = sum(v[1] for v in per_bank.values())
total_bytes = sum(v[2] for v in per_bank.values())
print(f"{out_path}: {total_named} fungsi bernama, {total_insns} instruksi, "
      f"{total_bytes} byte kode di {len(BLOCKS)} blok")
for bank in sorted(per_bank):
    n, ins, byt = per_bank[bank]
    base = trav.get(bank)
    pct = f"{100.0 * byt / base:.1f}% kode traversal bank" if base else "?"
    print(f"  bank {bank:2d}: {n} label, {ins} instruksi, {byt} byte ({pct})")
print(f"  total bank lain: {total_bytes} byte = "
      f"{100.0 * total_bytes / len(rom):.2f}% ROM")
