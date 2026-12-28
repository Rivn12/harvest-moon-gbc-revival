#!/usr/bin/env python3
"""
Hasilkan src/bank0_readable.asm: fungsi bank 0 yang sudah dinamai,
assembly RGBDS berkomentar Indonesia, dari ROM user lokal.
Byte hasil rakitan diverifikasi tools/verify_readable.py terhadap ROM asli
(rentang per SECTION harus identik). Tabel inline & data jadi db/dw.
"""
import bisect, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gbdis import decode, recursive

rom = open(sys.argv[1], "rb").read()
out_path = sys.argv[2]

# (awal, akhir, [(alamat, label, komentar), ...]) — akhir eksklusif
BLOCKS = [
 (0x0000, 0x0066, [
   (0x0000, "Rst00_JumpTable", "rst $00 -> dispatcher tabel lompat 2 byte/entri"),
   (0x0008, "Rst08_FarCallTable", "rst $08 -> dispatcher far-call tabel 3 byte/entri"),
   (0x0010, "Rst10_Ret", "tidak dipakai: ret"),
   (0x0018, "Rst18_Ret", "tidak dipakai: ret"),
   (0x0020, "Rst20_Ret", "tidak dipakai: ret"),
   (0x0028, "Rst28_Ret", "tidak dipakai: ret"),
   (0x0030, "Rst30_Ret", "tidak dipakai: ret (dipakai sebagai padding? lihat $0935)"),
   (0x0038, "Rst38_AddHlA", "hl += a (byte $ff padding = rst $38 ke sini)"),
   (0x0040, "VBlankVector", "interrupt VBlank -> VBlankHandler"),
   (0x0048, "StatVector", "interrupt LCD STAT -> StatHandler"),
   (0x0050, "TimerVector", "interrupt Timer -> TimerHandler"),
   (0x0058, "SerialVector", "interrupt Serial -> SerialHandler"),
   (0x0060, "JoypadVector", "interrupt Joypad: reti saja"),
   (0x0061, "ModeSoundDispatch", "a = mode [$c0a7]; far-call tabel di $0066 (musik per mode)"),
 ]),
 (0x0066, 0x00E4, []),   # tabel far-call 42 entri, db
 (0x0100, 0x0150, [
   (0x0100, "EntryPoint", "nop; jp Reset — header Nintendo di $0104-$014f jadi db"),
 ]),
 (0x0150, 0x0278, [
   (0x0150, "Reset", "simpan A boot, bank ROM 1, SP=$dfef, bersihkan HRAM, DMA, SGB?, init"),
   (0x01B1, "SoftReset", "masuk ulang dari VBlank (combo tombol): init ulang tanpa cek SGB"),
   (0x0217, "MainLoop", "per frame: far-call mode, tunggu flag [$c0a6] dari VBlank"),
   (0x026D, "WaitFrameFlag", "tunggu [$c0a6] != 0 lalu jp MainLoop"),
 ]),
 (0x0278, 0x0297, [
   (0x0278, "ModeVramBankSetup", "CGB: VRAM bank 1 sebentar; lalu far-call mode (tabel $0297)"),
 ]),
 (0x04C7, 0x0576, [
   (0x04C7, "VBlankHandler", "DMA OAM, antrean tilemap $c500, scroll/palette, joypad, sound, soft-reset combo"),
   (0x0561, "VBlankReentry", "VBlank bersarang: hanya sound update"),
   (0x056C, "ModeVBlankDispatch", "far-call handler mode dari tabel $0576 (84 entri DMG+CGB)"),
 ]),
 (0x0673, 0x0906, [
   (0x0673, "GameClockTick", "jam game di SRAM: $b880 hitung 30 -> $b881 15/jam -> $b882 jam 24 -> $b883 tanggal-1 (0-29) -> $b884 musim 0-3 -> $b885 tahun (cap 98); 05:14 pasang flag $ba40"),
   (0x070B, "UpdateHourTiles", "tile jam status dari tabel $0763 (24x3: flag AM/PM + 2 digit) -> $b915/$b917/$b918, antre salin tile"),
   (0x07AB, "UpdateDayTiles", "tile tanggal $087b (01-30) -> $b914/$ba53 dan hari (musim*30+tanggal)%7 tabel $085f -> $b919/$ba54"),
   (0x08B7, "UpdateSeasonTiles", "tile nama musim 6 byte tabel $08e1 -> $b912/$b913/$ba4f-$ba52"),
   (0x08F9, "Call0905Preserve", "panggil $0905 (ret) dengan register disimpan"),
   (0x0905, "RetStub0905", "ret saja"),
 ]),
 (0x0906, 0x0A2D, [
   (0x0906, "ClearOamShadowTail", "nolkan sisa shadow OAM $c000 mulai offset [$ff99]"),
   (0x091B, "ClearHramShadow", "nolkan $ffa4..$ffb7 (20 byte) lewat MemsetZero"),
   (0x0924, "QueuePtr", "hl = $c500 + [$ff97] (antrean perintah tilemap)"),
   (0x0930, "QueuePtrDe", "de = $c500, a = [$ff97]; rst $30 di sini ret (de tidak ditambah a)"),
   (0x0937, "QueuePush4Bit7", "QueuePush4 dengan bit7 e dipasang dulu"),
   (0x093B, "QueuePush4", "dorong 4 byte perintah ke antrean, [$ff97] += 4"),
   (0x0951, "QueueTileWrite", "antre tulis 1 tile a di hl (perintah antrean e=1)"),
   (0x095C, "FarCallD_0994", "switch bank d, call $0994, pulihkan bank"),
   (0x096C, "FarQueueTile9000", "switch bank d, call $097c, pulihkan bank"),
   (0x097C, "QueueTileCopy9000", "antre salin tile 16 byte: sumber hl+c*16, tujuan VRAM $9000+e*16"),
   (0x0994, "QueueTileCopy8000", "antre salin tile 16 byte: sumber hl+c*16, tujuan VRAM $8000+e*16"),
   (0x09C9, "DivMod16", "hl / a -> l hasil bagi, a sisa (16 bit)"),
   (0x09DC, "DivMod8", "hl / a -> l hasil bagi, a sisa (8 bit)"),
   (0x09EF, "DivMod24", "chl / a -> l hasil bagi, a sisa (24 bit)"),
   (0x0A07, "SplitDecimal", "a -> [$ffa4] satuan, [$ffa5] puluhan"),
   (0x0A19, "Mul8", "hl = a * c (8x8)"),
 ]),
 (0x0A2D, 0x0D22, [
   (0x0A2D, "ApplyScrollWindow", "shadow $ff91/$ff93/$ff95/$ff96 -> SCY/SCX/WY/WX"),
   (0x0A3E, "GetTablePtr2", "hl = ptr 2 byte dari tabel hl indeks a"),
   (0x0A47, "GetFarTablePtr3", "hl+a = ptr+bank 3 byte dari tabel hl indeks a"),
   (0x0A55, "ApplyPalettes", "shadow $c0a3..$c0a5 -> BGP/OBP0/OBP1"),
   (0x0A62, "CopyRows", "salin c baris x b byte, hl maju $20/baris"),
   (0x0A78, "DrawTextFF", "gambar teks de ke tilemap hl sampai $ff; $43/$45 pindah baris"),
   (0x0A93, "QueueTextFF", "antre gambar teks de di hl sampai $ff (lewat antrean $c500)"),
   (0x0AC1, "QueueTextLines", "bagian QueueTextFF: hitung/queue per baris $43/$45"),
   (0x0AE1, "ReadByteFromBank", "c = [hl] di bank b, bank dipulihkan"),
   (0x0AEF, "CopyList7", "daftar salin record 7 byte (src,dst,len,bank) sampai byte $ff"),
   (0x0B0E, "RngNext", "acak LCG [$ff9c] = [$ff9c]*5+$11"),
   (0x0B1D, "RngTableA", "acak dari tabel permutasi $0b46, state [$ff9c]"),
   (0x0B37, "RngTableB", "acak dari tabel permutasi $0b46, state [$ff9d]"),
   (0x0C46, "MulSigned", "chl = a * hl bertanda, tanda di [$ffa6]"),
   (0x0C7F, "NegateIfSigned", "negasikan chl bila [$ffa6] != 0"),
   (0x0C98, "Mul16", "bchl = de * hl (dua MulSigned)"),
   (0x0CBB, "AddBcToMem24", "[hl..hl+2] += bc bertanda dengan carry/borrow byte ketiga"),
   (0x0CCE, "AddBcToMem16", "[hl..hl+1] += bc (uang/jumlah 16 bit)"),
   (0x0CD5, "RtcResetZero", "nolkan register RTC $08-$0c, pilih SRAM bank 0"),
 ]),
 (0x0D22, 0x0DA9, [
   (0x0D22, "RtcRead", "RAM enable $0a->[$1fff], latch RTC 0->1 [$6000], baca reg $08 detik/$09 menit/$0a jam/$0b hari ke $c905/$c904/$c903/$c902, pilih SRAM bank 0"),
   (0x0D72, "RtcHalt", "reg kontrol $0c = $40 (halt RTC)"),
   (0x0D81, "RtcResume", "reg kontrol $0c = $00 (RTC jalan lagi)"),
   (0x0D90, "RtcSaveTimestamp", "salin $c902-$c905 ke SRAM $b886-$b889"),
 ]),
 (0x0DA9, 0x14F9, [
   (0x0DA9, "WaitVramSafe", "tunggu STAT mode aman untuk tulis VRAM (cek LY $66-$6b/$8f)"),
   (0x0DE8, "InitStatusDisplay", "init tile status jam/tanggal/musim/uang + nolkan flag dialog"),
   (0x0E54, "EntityTimerTick", "hitung mundur [$c912]; picu animasi/suara di ambang tertentu"),
   (0x0EC5, "FarCallBank1_6BA5", "far-call $6ba5 bank 1"),
   (0x0ECE, "PlaySeasonMusic", "musik farm: cuaca [$b8a0]=1/3 khusus, selain itu per musim $b884"),
   (0x0F0F, "ClearCb2fFlags", "nolkan flag $cb2f-$cb42 (sebagian)"),
   (0x0F47, "AddSignedB8F2", "[$b8f2] += a bertanda, clamp 0..255"),
   (0x0F73, "ClampFormatB938", "clamp jumlah $b938/$b939 maks 999, digit desimal $b92d-$b92f"),
   (0x0FC7, "UpdateBa44Tiles", "tile $ba44-$ba48/$ba5b menurut flag [$b90a]"),
   (0x1002, "ClampFormatB93A", "clamp jumlah $b93a/$b93b maks 999, digit $b930-$b932"),
   (0x1056, "ClampFormatMoney", "clamp uang 24-bit $b8ef-$b8f1 maks 99999, mirror $ccca, digit $b928-$b92c"),
   (0x10CB, "FormatB93D", "digit desimal nilai $b93d/$b93e -> $b933-$b937"),
   (0x10F5, "CopyAreaGridChunk", "salin potongan grid area [$b911] bank $11 ke SRAM $a688 (6 baris x 14)"),
   (0x1147, "ClearGridColumn", "nolkan 2 byte pertama 44 baris grid $a0e0 bila penanda $0e"),
   (0x1162, "AddMoneyCcc2", "uang kerja $ccc2-$ccc4 += bc clamp 99999, [$cbe2] += 1"),
   (0x11C2, "LoadDataD800A", "muat data bank $11 menurut [$b911] ke $d800 ($154 byte)"),
   (0x1205, "LoadDataD800B", "muat data bank $11 $73a5 ke $d800 ($198 byte)"),
   (0x1221, "LoadDataD800C", "muat data bank $11 $753d ke $d800"),
   (0x123D, "LoadDataD800D", "muat data bank $11 $76b3 ke $d800"),
   (0x1259, "LoadDataD800E", "muat data bank $2f $7954 ke $d800"),
   (0x1275, "LoadDataD800F", "muat data bank $2f $704c ke $d800"),
   (0x1291, "LoadDataD800G", "muat data bank $2f $724a ke $d800"),
   (0x12AD, "LoadDataD800H", "muat data bank $2f $737c ke $d800"),
   (0x12C9, "LoadDataD800I", "muat data bank $2f $7558 ke $d800"),
   (0x12E5, "LoadDataD800J", "muat data bank $2f $7756 ke $d800"),
   (0x1301, "InitFarmGridSram", "isi grid peta SRAM $a000-$b87f dari bank $11 (4 strip, 49 baris, stride $80)"),
   (0x1391, "DrawMapTile2x2", "gambar tile peta 2x2 dari tabel bank $11 menurut bit atas record"),
   (0x13E7, "DrawMapTile2x2Down", "varian DrawMapTile2x2, kursor $cb1d maju $40"),
   (0x1471, "DrawMapTile2x2Right", "varian DrawMapTile2x2, kursor $cb1d maju 2 kolom"),
 ]),
 (0x14F9, 0x1850, [
   (0x14F9, "FarCallBank5_50C9", "far-call $50c9 bank 5"),
   (0x1502, "FarCallBank5_51A7", "far-call $51a7 bank 5"),
   (0x150B, "FarCallBank5_52F7", "far-call $52f7 bank 5"),
   (0x1514, "FarCallBank5_53E2", "far-call $53e2 bank 5"),
   (0x151D, "SetPlayerAnim", "animasi pemain [$c602]=a bila berubah, reset frame"),
   (0x152A, "SetEntityC800Anim", "animasi entitas $c800 = a, aktifkan entitas"),
   (0x156B, "SetEntityC820Anim", "animasi entitas $c820 = a-4, aktifkan entitas"),
   (0x15AE, "SetEntityC760AnimA", "animasi entitas $c760 = a (varian A)"),
   (0x15CB, "SetEntityC760AnimB", "animasi entitas $c760 = a (varian B)"),
   (0x15E4, "SetEntityC760AnimC", "animasi entitas $c760 = a (varian C, timer $18)"),
   (0x15FD, "SetEntityC780AnimTool", "animasi $c780 = a + bonus tahap kuda [$b8ea] (2:+12, 3:+24; koreksi tahap 3: bukan level alat)"),
   (0x1622, "SetEntityC7A0AnimA", "animasi $c7a0 = a (+$40 bila mode != 2)"),
   (0x163D, "SetEntityC7A0AnimB", "duplikat SetEntityC7A0AnimA"),
   (0x1658, "DispatchBank6Table", "rst $08: handler indeks a dari tabel inline sesudahnya (bank 6/7)"),
   (0x16D1, "DispatchStoreB93C", "simpan a ke [$b93c], rst $08 tabel handler pesan/aksi"),
 ]),
 (0x1AE6, 0x1CF1, [
   (0x1AE6, "AddStamina", "stamina [$b8ed] += b, clamp maks [$b8ee] (bukti $b8ee = stamina maks)"),
   (0x1AFE, "MealStamina", "makan [$cb8d]: 1->+30, 3->+20, 5->+10 stamina"),
 ]),
 (0x36F4, 0x3FBA, [
   (0x36F4, "DialogUpdate", "mesin dialog: pesan [$cb52] tabel $3421, 1 karakter/frame, $ff akhir $fe tunggu A $ef spasi"),
   (0x3804, "DialogWaitPage", "byte $fe: tunggu tombol A / pilihan, lalu halaman berikut"),
   (0x383D, "DialogCloseCheck", "cek tombol B untuk tutup dialog menurut id pesan"),
   (0x38C1, "DialogSkipCheck", "pesan $3c: B melewati dialog"),
   (0x38FB, "DialogTimerTick", "hitung mundur [$cbeb], tutup window saat habis"),
   (0x3913, "DialogReadHeader", "baca header halaman 10 byte -> $cb69-$cb6f (pilihan, kursor, callback)"),
   (0x396D, "DialogChoiceInput", "input pilihan dialog kiri/kanan + A, lompat halaman target*43"),
   (0x3A18, "ClearDialogWindow", "bersihkan tile window dialog $9c22/$9c62"),
   (0x3A6F, "StatusMenuInput", "input menu status [$cb57] (pilihan B905/B906)"),
   (0x3CF8, "FarmInputDispatch", "input farm: dialog/menu status/tombol A menurut state"),
   (0x3DB3, "CheckPlayerBusy", "cek pemain sibuk (timer/animasi), pop return bila sibuk"),
   (0x3DED, "SetCbF6Timer", "pasang timer [$cbf6]=$b4 bila [$b88c] aktif"),
   (0x3DFD, "ShowStatusMessage", "tampilkan pesan status id 4 bila [$b906]=0"),
   (0x3E1A, "DrawHeldItemIcon", "gambar ikon item dipegang dari inventaris $b8f8+[$b8fb], tabel $1b20/$3ebc"),
   (0x3EFC, "HideWindow", "sembunyikan window (LCDC $c3), [$cb4c]=0"),
   (0x3F0B, "ShowWindow", "tampilkan window bawah WX=7 WY=$68 (LCDC $e3)"),
   (0x3F26, "DialogReset", "reset state dialog, tampilkan lagi pesan status bila perlu"),
   (0x3F52, "ShowMessage", "tampilkan pesan a bila tidak ada dialog aktif"),
   (0x3F6C, "FarQueueTileCopy8000", "switch bank d, antre salin tile $3f7c, pulihkan bank"),
   (0x3F7C, "QueueTileCopy8000B", "antre salin tile 16 byte ke VRAM $8000+e*16 (tulis langsung, tunggu VRAM)"),
   (0x3FA2, "PlaySound42", "bunyi $42 (konfirmasi)"),
   (0x3FAE, "PlaySound48", "bunyi $48 (pindah kursor)"),
 ]),
 (0x2160, 0x23E9, [
   (0x2160, "JumpTableDispatch", "rst $00: jp tabel 2 byte sesudah rst, indeks a"),
   (0x216C, "FarCallTableDispatch", "rst $08: entri 3 byte (alamat+bank) sesudah rst, indeks a"),
   (0x217F, "FarCall", "call hl di bank a; bank lama dibaca dari [$4000], dipulihkan sesudahnya"),
   (0x2195, "JoypadRead", "baca JOYP $ff00 dua fase -> [$ff8a] tahan, [$ff8b] baru ditekan; opsi rekam/putar SRAM"),
   (0x2242, "InstallOamDma", "salin rutin DMA 10 byte ke HRAM $ff80"),
   (0x2250, "OamDmaRoutine", "sumber salinan: ld a,$c0; ldh [$ff46],a; tunggu (jalan di HRAM)"),
   (0x225A, "LcdOffWaitVBlank", "tunggu LY=$91 lalu matikan LCD (bit7 LCDC), IE dipulihkan"),
   (0x2273, "ApplyLcdc", "[$c0a2] -> LCDC $ff40"),
   (0x2279, "ApplyInterruptEnable", "IF=0; [$c0a0] -> IE $ffff"),
   (0x2282, "MemsetZero", "nolkan bc byte mulai hl"),
   (0x228A, "ClearTilemap9B", "nolkan $9800-$9bff mundur dari $9bff (1 KiB)"),
   (0x2299, "ClearTilemap9F", "nolkan $9c00-$9fff mundur dari $9fff"),
   (0x229E, "FillTilemap9B", "isi $9800-$9bff dengan [$ffa4]"),
   (0x22D9, "DecodeTilemapStream", "stream perintah tilemap dari de, berhenti byte 0; mode salin di bit6-7"),
   (0x22F8, "CopyBytesB", "salin b byte hl -> de"),
   (0x22FF, "CopyBytesBC", "salin bc byte hl -> de"),
   (0x2308, "CopyFromBank", "salin bc byte dari bank a (hl -> de), bank dipulihkan"),
   (0x231D, "CopyRleFromBank", "salin dari bank a dengan escape $ff (RLE)"),
   (0x2334, "CopyRle", "inti RLE: $ff = ulangi byte berikut sebanyak hitungan"),
   (0x235E, "CopyTileIfFlagged", "bila flag $cb14..$cb19 aktif: salin tile 16 byte dari bank [$cb60]+$18(CGB)/$38(DMG)"),
 ]),
 (0x23E9, 0x24B1, [
   (0x23E9, "SgbSendPacket", "kirim paket SGB 16 byte x (hl[0]&7) lewat pulsa JOYP"),
   (0x241F, "SgbSendIfPresent", "kirim hanya bila [$dd00] != 0 (SGB terdeteksi)"),
   (0x2424, "DelayLoop", "tunda de=$1b58 putaran"),
   (0x2430, "SgbDetect", "uji SGB via JOYP; carry=0 bila SGB, carry=1 bila bukan"),
 ]),
 (0x2527, 0x2554, [
   (0x2527, "SoundInit", "NR52 on, volume, nolkan state kanal $d300"),
 ]),
 (0x263A, 0x276C, [
   (0x263A, "SoundUpdate", "switch bank $1e, update 6 kanal suara, pulihkan bank"),
 ]),
 (0x3311, 0x3345, [
   (0x3311, "StatHandler", "far-call handler STAT per mode (tabel $3345), tunggu LY berubah"),
   (0x3344, "JpHlStub", "jp hl (trampolin far-call)"),
 ]),
 (0x3345, 0x33C3, []),   # tabel STAT 42 entri, db
 (0x33C3, 0x3421, [
   (0x33C3, "JoypadRepeat", "auto-repeat tombol: [$cd24] hasil, jeda awal $12, ulang 7 frame"),
   (0x33F9, "TimerHandler", "TAC=$02, TMA=$eb, mulai transfer serial SC=$81"),
   (0x3408, "SerialHandler", "far-call $67a7 bank $1f (link serial)"),
 ]),
 (0x3FBA, 0x3FE6, [
   (0x3FBA, "SoundCmd22", "stub perintah suara/musik $22 -> $25c5"),
   (0x3FBE, "SoundCmd2A", "stub $2a"), (0x3FC2, "SoundCmd26", "stub $26"),
   (0x3FC6, "SoundCmd17", "stub $17"), (0x3FCA, "SoundCmd00", "stub $00"),
   (0x3FCE, "SoundCmd04", "stub $04"), (0x3FD2, "SoundCmd54", "stub $54"),
   (0x3FD6, "SoundCmd1E", "stub $1e"), (0x3FDA, "SoundCmd1B", "stub $1b"),
   (0x3FDC, "SoundCmdCall", "call $25c5 dengan a=perintah"),
   (0x3FDF, "RetStub", "ret (entri tabel mode tanpa suara)"),
   (0x3FE0, "SoundCmd08Alt", "a=$08; call $25c8"),
 ]),
 # --- Tahap 4 jalur A: handler mode, palet CGB, dispatch hewan,
 # shipping/stamina, suara, entitas, LZ, tabel dialog ---
 (0x0297, 0x04C7, [
   (0x0297, "ModeSetupTable", "tabel far-call setup 42 mode DMG + 42 CGB (3 byte/entri); sesudahnya kode palet CGB"),
   (0x039B, "LoadBgPalettesCgb", "muat 64 byte palet BG CGB dari hl ke BCPS/BCPD $ff68/$ff69"),
   (0x03AB, "LoadObjPalettesCgb", "muat 64 byte palet OBJ CGB dari hl ke OCPS/OCPD $ff6a/$ff6b"),
   (0x03BB, "InitBgPalettesWhite", "salin palet hl ke $dd02, lalu semua palet BG jadi putih $7fff"),
   (0x03DD, "LoadObjPalette3", "muat 8 byte palet OBJ indeks 24 dari hl"),
   (0x03E3, "LoadObjPalette2", "muat 8 byte palet OBJ indeks 16 dari hl"),
   (0x03E9, "LoadObjPalette5", "muat 8 byte palet OBJ indeks 40 dari hl"),
   (0x03EF, "LoadObjPalette7", "muat 8 byte palet OBJ indeks 56 dari hl"),
   (0x03FB, "LoadObjPalette6", "muat 8 byte palet OBJ indeks 48 dari hl"),
   (0x0401, "LoadBgPalette7", "muat 8 byte palet BG indeks 56 dari hl"),
   (0x0407, "LoadObjPalette8", "inti muat palet OBJ: indeks b, 8 byte dari hl, tunggu VRAM"),
   (0x0418, "LoadBgPalette8", "inti muat palet BG: indeks b, 8 byte dari hl, tunggu VRAM"),
   (0x0429, "LoadDefaultObjPalettes", "muat palet OBJ bawaan $043d/$0445"),
   (0x0436, "LoadDefaultObjPalette7", "muat palet OBJ 7 bawaan $044d"),
   (0x0455, "DrawDialogFrameTiles", "gambar tile bingkai window $0463 ke tilemap $9c00 (20x5)"),
 ]),
 (0x0576, 0x0673, [
   (0x0576, "ModeVBlankTable", "tabel far-call VBlank 42 mode DMG + 42 CGB (3 byte/entri), data saja"),
 ]),
 (0x1850, 0x1AE6, [
   (0x1850, "DispatchPastureEntity", "rst $08: handler entitas pasture bank 18, indeks a (18 entri)"),
   (0x1887, "DispatchCowEntity", "rst $08: handler entitas sapi bank 18, indeks a (22 entri)"),
   (0x18D0, "DispatchChickenEntity", "rst $08: handler entitas ayam bank 18, indeks a (8 entri)"),
   (0x18E6, "DispatchOutdoorEntity", "rst $08: handler entitas area luar bank 18, indeks a (5 entri)"),
   (0x18F6, "FarCallBank5_54CD", "far-call $54cd bank 5 (collision/grid)"),
   (0x18FF, "FarCallBank5_55A9", "far-call $55a9 bank 5"),
   (0x1908, "FarCallBank5_5689", "far-call $5689 bank 5"),
   (0x1911, "FarCallBank5_5774", "far-call $5774 bank 5"),
   (0x191A, "FarCallBank5_585F", "far-call $585f bank 5"),
   (0x1923, "CycleInventorySlot", "START: slot inventaris [$b8fb] maju 0-2, spawn barang terpilih bila ada"),
   (0x195E, "PlayerTilemapAddr", "alamat tilemap $9800 dari posisi pemain [$c60a/$c60b] + offset b/c + scroll"),
   (0x199A, "WrapTilemapAddr", "bungkus alamat tilemap hl antara $9800-$9bff dan $9c00-$9fff"),
   (0x19AA, "CheckEntityC7A0Near", "cek entitas $c7a0 dekat pemain (ambang x 11, y 28/4): hasil [$cb89]"),
   (0x19F7, "SpendStaminaWarn", "stamina [$b8ed] -= b (clamp 0); peringatan lelah [$cb91] dari tabel $1aba indeks [$b904]; 0 = batalkan pemanggil"),
 ]),
 (0x1CF1, 0x2160, [
   (0x1CFF, "AddShipping", "shipping barang dipegang [$b93c]: harga tabel $1d4e ke akumulator [$b93d] clamp 50000, hanya 06:00-16:59, bukan mode 38-41"),
   (0x1E32, "StreamPlayerTiles", "alirkan tile sprite pemain dari bank $0a DMG/$2a CGB ke VRAM bertahap per frame"),
   (0x1F64, "IncCounter24Clamp", "penghitung 24-bit [hl] += 1, clamp 99999"),
   (0x1F91, "WriteCgbAttrFromTile", "CGB: tulis atribut tile dari tabel $1fd8 menurut tile [hl-1] ke [de]"),
   (0x1FB5, "WriteCgbAttr", "CGB: tulis atribut tile a dari tabel $1fd8 ke [hl]"),
   (0x20DE, "DrawEntityOam", "gambar entitas hl ke shadow OAM $c000 mulai [$ff99], tile dari bank grafik"),
 ]),
 (0x24B1, 0x2527, [
   (0x24EA, "SgbLoadBorder", "SGB: muat border/tile dari bank c alamat hl, kirim paket SGB"),
 ]),
 (0x2554, 0x263A, [
   (0x2569, "SoundSetPriority", "simpan prioritas suara bc ke $d3a0/$d3a1, nolkan $d3a2"),
   (0x2576, "SoundMarkChannel", "tandai kanal suara aktif di $d3a2 menurut [$d39d]"),
   (0x258C, "SoundApplyPriority", "terapkan prioritas/volume kanal suara $d300 bila mask cocok"),
   (0x25C5, "SoundPlayCmd", "mainkan perintah suara/musik a (masuk SoundStartCmd)"),
   (0x25C8, "SoundPlayCmdAlt", "varian SoundPlayCmd"),
   (0x25CB, "SoundPlayCmdAlt2", "varian SoundPlayCmd"),
   (0x25CE, "SoundStartCmd", "mulai perintah suara a: entri 4 byte bank $1e $4001+a*4 ke state kanal $d300"),
 ]),
 (0x276C, 0x3311, [
   (0x276C, "SoundSequencerStep", "langkah sequencer suara: baca stream bank $1e, opcode $a0-$ff perintah, selain itu nada"),
   (0x2D67, "UpdateEntities", "update 24 entitas $c600 stride $20: dispatch per tipe + gambar OAM"),
   (0x2DA4, "DispatchEntityUpdate", "rst $08: handler update entitas menurut [hl+1], bank 5/8/18"),
   (0x2DF2, "DrawEntity", "gambar satu entitas hl ke OAM menurut animasi/arah/palet"),
   (0x31A0, "DecompressLz", "dekompresi LZ dari hl bank c ke de: header panjang, bitstream literal/back-reference"),
   (0x323D, "ClearOamShadow", "nolkan shadow OAM $c000-$c09f"),
   (0x325C, "FormatMoneyDigits", "format nilai hl 24-bit ke digit tile $cccd-$ccd1 (nol depan jadi spasi $af)"),
   (0x3268, "FormatDigitsCcca", "format nilai $ccca-$cccc ke digit tile $cccd-$ccd1"),
   (0x3304, "FormatByteDigits", "format byte a ke digit tile lewat FormatDigitsCcca"),
 ]),
 (0x3421, 0x36F4, [
   (0x3421, "DialogMessageTable", "tabel pesan dialog (ptr+bank per id), data saja; dibaca DialogUpdate $36f4"),
 ]),
]

named = {}
for _, _, funcs in BLOCKS:
    for addr, label, _ in funcs:
        named[addr] = label

# Traversal hanya di dalam blok. Seed = label bernama, lalu ekspansi
# tabel dispatch rst $00/$08 yang ditemukan di kode terjangkau:
# entri tabel hanya diterima bila alamatnya di dalam blok bernama
# (metode sama dengan analyze.py, dibatasi blok). Byte db/tabel
# tidak dihitung sebagai kode readable.
def in_block(addr):
    return any(s <= addr < e for s, e, _ in BLOCKS)

# Label tabel murni bukan seed: byte tabelnya db, bukan kode.
NO_SEED = {0x0297, 0x0576, 0x3421}
seeds = {(0, a) for a in named if a not in NO_SEED}
for _ in range(12):
    insns_all = recursive(rom, sorted(seeds))
    baru = set()
    for (bank, addr), ins in insns_all.items():
        if bank != 0 or ins.kind != "rst" or ins.target not in (0x00, 0x08):
            continue
        size = 2 if ins.target == 0 else 3
        for k in range(128):
            o = addr + 1 + k * size
            if o + size > len(rom):
                break
            a = rom[o] | (rom[o + 1] << 8)
            b = rom[o + 2] if size == 3 else (0 if a < 0x4000 else bank)
            if not (0x150 <= a <= 0x7FFF) or b > 63:
                break
            if a < 0x4000 and b != 0:
                break
            if b == 0 and in_block(a) and (0, a) not in seeds:
                baru.add((0, a))
    if not baru:
        break
    seeds |= baru
insns = {a: i for (b, a), i in insns_all.items()
         if b == 0 and any(s <= a and a + i.size <= e for s, e, _ in BLOCKS)}
# byte yang tertutup instruksi
covered = set()
for a, i in insns.items():
    covered.update(range(a, a + i.size))

# label otomatis untuk target di dalam blok
auto = {}
for a, i in insns.items():
    if i.target is not None and i.kind in ("call", "call_cc", "jp", "jp_cc", "jr", "jr_cc"):
        if any(s <= i.target < e for s, e, _ in BLOCKS) and i.target not in named:
            auto[i.target] = f"L_{i.target:04x}"

def rewrite(ins):
    t = ins.text
    if ins.target is not None and ins.kind in ("call", "call_cc", "jp", "jp_cc", "jr", "jr_cc"):
        lab = named.get(ins.target) or auto.get(ins.target)
        if lab:
            t = t.replace(f"${ins.target:04x}", lab)
    return t

lines = ["; Fungsi bank 0 yang sudah dinamai — Harvest Moon GBC (USA).",
         "; Dihasilkan tools/make_readable.py dari ROM user lokal; byte hasil",
         "; rakitan diverifikasi identik dengan ROM asli per rentang SECTION.",
         "; Komentar Indonesia; nama fungsi dari bukti perilaku instruksi.", ""]
all_addrs = sorted(set(insns) | set(named) | set(auto))
for start, end, funcs in BLOCKS:
    comments = {a: c for a, _, c in funcs}
    lines.append(f'SECTION "readable_{start:04x}", ROM0[${start:04x}]')
    addr = start
    while addr < end:
        if addr in named:
            lines.append("")
            lines.append(f"; {comments[addr]}")
            lines.append(f"{named[addr]}:")
        elif addr in auto:
            lines.append(f"{auto[addr]}:")
        if addr in insns and addr in covered:
            ins = insns[addr]
            lines.append(f"    {rewrite(ins):<30} ; ${addr:04x}")
            addr += ins.size
        else:
            i = bisect.bisect_right(all_addrs, addr)
            nxt = all_addrs[i] if i < len(all_addrs) and all_addrs[i] < end else end
            chunk = rom[addr:min(nxt, addr + 12)]
            lines.append("    db " + ", ".join(f"${c:02x}" for c in chunk)
                         + f" ; ${addr:04x} data/tabel")
            addr += len(chunk)
    lines.append("")

open(out_path, "w").write("\n".join(lines))
print(f"{out_path}: {len(named)} fungsi bernama, {len(insns)} instruksi, "
      f"{len(covered)} byte kode di {len(BLOCKS)} blok")
