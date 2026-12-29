; Mod fondasi NPC uji + hati — Harvest Moon GBC (USA), tahap 5 jalur C.
;
; Isi mod (toggle "Fondasi NPC Uji" di launcher, IPS terpisah
; Mod-HMGBC-FondasiNPCUji.ips):
; 1. Area uji kecil di template farm awal (bank 17): pagar metatile
;    $0F/$01 di baris 22 kolom 5, 6, 8, 9 dengan celah jalan di
;    kolom 7, tepat di selatan rumah. NPC TIDAK diberi sel solid
;    (versi lama membuat pemain terhalang tak terlihat di timur
;    NPC); save lama yang terlanjur punya sel solid dibersihkan
;    runtime (BersihkanSelNpc). Pemain bisa menembus sprite NPC;
;    dialog/hadiah dipicu dari sekeliling NPC.
; 2. NPC uji di farm (mode 1) dengan jadwal sederhana:
;    06.00-11.59 di (168, 320) timur rumah, 12.00-17.59 di
;    (216, 320) lebih timur, Minggu 06.00-17.59 libur di
;    (112, 384) selatan pagar, 18.00-05.59 pulang (tidak tampil).
;    Ngobrol pertama hari itu dialognya menurut jadwal.
;    6 sprite 8x8 (16x24, redesain pemilik: gadis bandana merah)
;    + 1 sprite hati di atas kepalanya. CGB: tile VRAM bank 1
;    $D0-$D6, palet OBJ 6. DMG: tile bank 0 $CA-$CD/$DA-$DC
;    (celah kosong terbukti di farm + SELECT + dialog DMG),
;    atribut OBP0 sama seperti pemain. Tile disegarkan 8 byte/
;    frame bergilir (HUD frame genap, NPC frame ganjil).
; 3. Fondasi hati di SRAM kandidat bebas hasil audit tahap 3:
;    poin 0..100 di $BA60, level 0..4 di $BA61 (ambang 10/30/60/
;    90), cap hari terakhir $BA62-$BA64, flag harian $BA65,
;    hitungan ngobrol/hadiah $BA66/$BA67, magic $BA68, flag
;    event $BA69, kategori hadiah terakhir $BA6A. Ngobrol
;    pertama hari itu (tombol A) +5 poin. Hadiah (tombol B tanpa
;    arah, item slot terpilih): benih wortel/brokoli favorit
;    +15, benih sayur lain +10, pakan sapi/ayam +5, benih
;    rumput +3 (semua dikonsumsi, sekali sehari); obat/ramuan
;    ditolak -3 sekali sehari tanpa dikonsumsi; alat ditolak
;    tanpa perubahan poin dan tidak dikonsumsi. Saat poin
;    pertama mencapai level 1, event hati pertama jalan sekali
;    (dialog 4 halaman + bonus +5, flag $BA69). Dialog berubah
;    menurut level hati (5 level x 2 varian, label
;    "NPC UJI  Hati N"), sprite hati makin penuh menurut level.
;    Halaman dialog di padding bank 9 $7700 (bank 41 penuh),
;    teksnya di tools/gen_dialog_npc.py.
;
; BUKAN karakter nikah: nama masih placeholder "NPC UJI", tanpa
; lamaran atau pernikahan. Jadwal/event ini fondasi lanjutan.
;
; Hook/trampoline/dispatcher bersama mod HUD stamina ada di
; mod_bersama.inc (identik di kedua patch + flag per mod), jadi
; patch ini bisa digabung dengan patch HUD dan teks Indonesia
; urutan apa pun. Append sprite sesudah ModeVBlankDispatch,
; dialog/palette/refresh tile di hook SoundUpdate sesudah upload
; VRAM game — perbaikan glitch tahap 3, jangan dipindah ke
; sebelum DMA.

DEF MODE_GAME    EQU $C0A7   ; indeks mode game (1 = farm)
DEF FLAG_CGB     EQU $C0BB   ; 1 = CGB, 0 = DMG
DEF FRAME_CTR    EQU $C0A8   ; penghitung frame VBlank
DEF OAM_TERPAKAI EQU $FF99   ; HRAM: byte shadow OAM terpakai
DEF SHADOW_OAM   EQU $C000
DEF PEMAIN_X     EQU $C606   ; posisi dunia pemain X (LE)
DEF PEMAIN_Y     EQU $C608   ; posisi dunia pemain Y (LE)
DEF PEMAIN_LAYAR_X EQU $C60A ; jangkar OAM kiri pemain
DEF PEMAIN_LAYAR_Y EQU $C60B ; jangkar OAM tengah pemain
DEF DIALOG_ID    EQU $CB52   ; $FF = tidak ada dialog
DEF DIALOG_AKTIF EQU $CB56
DEF TOMBOL_TAHAN EQU $FF8A   ; tombol ditahan; nibble atas = arah
DEF TOMBOL_BARU  EQU $FF8B   ; bit 0 = A, bit 1 = B baru ditekan
; Posisi NPC menurut jadwal ada di WRAM sesi (HitungJadwalNpc):
; pagi (168,320), siang (216,320), Minggu (112,384), malam pulang.
DEF NPC_ATTR     EQU $0E     ; CGB: palet OBJ 6 + tile VRAM bank 1
DEF PESAN_NPC    EQU 11      ; id pesan dialihkan ke halaman dialog baru
DEF DIALOG_OFFSET EQU $CB53  ; offset byte halaman dalam pesan (LE)
DEF DIALOG_POS   EQU $CB55   ; posisi karakter di halaman
DEF MAGIC_SESI   EQU $CEF0   ; WRAM: magic penghitung dialog sesi
DEF HITUNG_SESI  EQU $CEF1   ; WRAM: penghitung interaksi dialog
DEF TILE_IDX_SESI EQU $CEF2  ; WRAM: indeks tile sprite NPC/hati
DEF NPC_X_SESI   EQU $CEF7   ; WRAM: X dunia NPC menurut jadwal (CEF3-CEF6 dipakai kota)
DEF NPC_Y_SESI   EQU $CEF8   ; WRAM: Y dunia NPC (byte rendah)
DEF NPC_ADA_SESI EQU $CEF9   ; WRAM: 1 = NPC tampil, 0 = pulang
DEF JADWAL_SESI  EQU $CEFA   ; WRAM: 0 pagi, 1 siang, 2 Minggu, 3 pulang
DEF JALAN_SET  EQU $CEFC   ; set tile arah aktif 0/1/2, $FF belum
DEF JALAN_MUAT EQU $CEFD   ; set tujuan<<4|potongan, $FF selesai
DEF JALAN_ARAH EQU $CEFE   ; arah hadap 0 bawah 1 kiri 2 kanan 3 atas
DEF JALAN_FASE EQU $CEFF   ; fase langkah 0-3
DEF JAM_SRAM     EQU $B882   ; SRAM bank 0: jam 0..23
DEF TANGGAL_SRAM EQU $B883   ; SRAM bank 0: tanggal-1 (0..29)
DEF MUSIM_SRAM   EQU $B884   ; SRAM bank 0: musim 0..3
DEF TAHUN_SRAM   EQU $B885   ; SRAM bank 0: tahun
DEF INV_SLOT     EQU $B8F8   ; SRAM: inventaris 3 slot ($FF kosong)
DEF INV_PILIH    EQU $B8FB   ; SRAM: slot inventaris terpilih
; Blok hati SRAM kandidat bebas $BA60-$BA7F (audit tahap 3:
; sentinel utuh sesudah tidur, warp semua area, reboot CONTINUE).
DEF HATI_POIN    EQU $BA60   ; poin hati 0..100
DEF HATI_LEVEL   EQU $BA61   ; level hati 0..4 (cache, dihitung ulang)
DEF HATI_TGL     EQU $BA62   ; cap hari: tanggal-1 interaksi terakhir
DEF HATI_MUSIM   EQU $BA63   ; cap hari: musim
DEF HATI_TAHUN   EQU $BA64   ; cap hari: tahun
DEF HATI_FLAG    EQU $BA65   ; bit 0 sudah ngobrol, bit 1 sudah hadiah
DEF HATI_NGOBROL EQU $BA66   ; total hari ngobrol (jenuh 255)
DEF HATI_HADIAH  EQU $BA67   ; total hadiah diterima (jenuh 255)
DEF HATI_MAGIC   EQU $BA68   ; $A7 = blok hati sudah diinisialisasi
DEF HATI_EVENT   EQU $BA69   ; bit 0 = event hati pertama sudah jalan
DEF HATI_KATEGORI EQU $BA6A  ; kategori hadiah terakhir (1..6)

; --- Hook + trampoline + dispatcher bersama mod HUD (tahap 3) ---
; Identik di kedua patch; flag NPC di bawah yang membedakan.
INCLUDE "mod_bersama.inc"

SECTION "npc_flag", ROM0[$00F2]
    db 1                    ; FLAG_MOD_NPC: fondasi NPC uji dipasang

; --- Entri tabel pesan id 11 dialihkan ke halaman dialog baru ---
; Isi asli id 11 bukan pesan nyata (byte sampah tanpa penutup $FF),
; jadi mengalihkannya tidak menghilangkan dialog game. Tabel pesan
; bank 0 $3421, entri 3 byte: alamat + bank.
SECTION "npc_tabel_pesan", ROM0[$3421 + 11 * 3]
    dw HalamanDialogNpc
    db BANK(HalamanDialogNpc)

; --- Area uji: sel template farm bank 17 ---
; Template blok kolom 0-15 mulai $5001, sel (baris, kolom) di
; $5001 + (baris*16 + kolom)*2. Pagar baris 22 kolom 5/6/8/9,
; celah kolom 7 tetap jalan $10/$00 seperti aslinya.
SECTION "uji_pagar_5", ROMX[$52CB], BANK[17]
    db $0F, $01             ; baris 22, kolom 5
SECTION "uji_pagar_6", ROMX[$52CD], BANK[17]
    db $0F, $01             ; baris 22, kolom 6
SECTION "uji_pagar_8", ROMX[$52D1], BANK[17]
    db $0F, $01             ; baris 22, kolom 8
SECTION "uji_pagar_9", ROMX[$52D3], BANK[17]
    db $0F, $01             ; baris 22, kolom 9

; --- Append sprite NPC sesudah ModeVBlankDispatch (padding akhir bank 41) ---

; --- Append sprite NPC sesudah ModeVBlankDispatch (bank 41) ---
SECTION "npc_append", ROMX[$7600], BANK[41]

NpcAppend:
    push af
    push bc
    push de
    push hl
    ld a, [MODE_GAME]
    cp 1
    jp nz, .selesai
    call GambarNpc          ; CGB dan DMG (tile/attr beda di dalam)
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; --- Dialog + hati + palette + refresh tile di VBlank ---
; Hook SoundUpdate: DMA + upload VRAM game sudah lewat.
SECTION "npc_vblank", ROMX[$7700], BANK[41]

NpcVBlank:
    push af
    push bc
    push de
    push hl
    ld a, [MODE_GAME]
    cp 1
    jr nz, .refresh_cgb
    call BersihkanSelNpc    ; save lama bisa punya sel solid
    call InisialisasiHati
    call HitungJadwalNpc    ; jadwal NPC menurut jam + hari
    ld hl, $7E77            ; GerakNpcFarm bank 43
    ld a, 43
    call $217F
    call RefreshTileNpc     ; frame ganjil, 8 byte (HUD genap)
    call CekDialogNpc
    ld a, [FLAG_CGB]
    or a
    jr z, .selesai          ; DMG tanpa palette CGB
    call TulisPaletNpc
    jr .selesai
.refresh_cgb:
    ; Di luar farm hanya CGB yang menyegarkan tile (bank 1 aman
    ; di semua mode); DMG tidak, tile $CA-$DC bisa dipakai mode
    ; lain dan NPC hanya tampil di farm.
    ld a, [FLAG_CGB]
    or a
    jr z, .selesai
    call RefreshTileNpc
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

    pop af
    ret

; Bersihkan sel solid tak terlihat NPC dari save lama (grid SRAM
; A000 stride $80: baris 20 kolom 10 = $AA14, baris 21 = $AA94).
; Hanya sel persis $00/$01 buatan versi lama yang dipulihkan ke
; isi aslinya ($10/$00 jalan di baris 20, $00/$00 di baris 21),
; jadi tanaman/objek pengguna di sel itu tidak disentuh.
BersihkanSelNpc:
    ld a, $0A
    ld [$0000], a           ; RAM enable MBC3
    xor a
    ld [$4000], a           ; SRAM bank 0
    ld hl, $AA14
    ld a, [hl+]
    or a
    jr nz, .sel_bawah
    ld a, [hl]
    cp 1
    jr nz, .sel_bawah
    dec hl
    ld a, $10
    ld [hl+], a
    xor a
    ld [hl], a
.sel_bawah:
    ld hl, $AA94
    ld a, [hl+]
    or a
    ret nz
    ld a, [hl]
    cp 1
    ret nz
    xor a
    ld [hl], a
    ret

; Trigger dialog: A baru ditekan, tidak ada dialog aktif, dan
; pemain berdiri di barat NPC. Mesin dialog asli yang menggambar
; window dan menunggu tombol A berikutnya. Varian dialog dipilih
; dari (penghitung interaksi sesi + tanggal) mod 4, lalu offset
; halaman ditulis ke $CB53/$CB54 sesudah ShowMessage (yang tidak
; mereset offset), sebelum DialogUpdate jalan di VBlank yang sama.

; --- Fondasi hati NPC (SRAM $BA60-$BA68) ---

; Nyalakan SRAM bank 0 (keadaan yang juga diharapkan kode game
; sesudah hook ini, sama seperti mod HUD).
AktifkanSram:
    ld a, $0A
    ld [$0000], a           ; RAM enable MBC3
    xor a
    ld [$4000], a           ; SRAM bank 0
    ret

; Carry = sudah nikah (blok keluarga mod nikah $BA80-$BA81):
; NPC farm tinggal di rumah, jadi jadwal/dialog/gerak farm
; berhenti total, bukan hanya gambarnya disembunyikan.
; Tanpa mod nikah magic tidak cocok -> NPC farm normal.
CekNikahFarm:
    call AktifkanSram
    ld a, [$BA81]
    cp $4E
    jr nz, .belum
    ld a, [$BA80]
    cp 1
    jr nz, .belum
    scf
    ret
.belum:
    or a
    ret

; Inisialisasi blok hati bila magic belum ada (save baru / save
; lama sebelum mod hati: wilayah ini 0 dari game asli), jepit
; poin ke 0..100, lalu hitung ulang level. Jalan tiap frame di
; farm, jadi hati tidak pernah bergantung cache yang basi.
InisialisasiHati:
    call AktifkanSram
    ld a, [HATI_MAGIC]
    cp $A7
    jr z, .sudah
    ld hl, HATI_POIN
    ld b, 8
    xor a
.nolkan:
    ld [hl+], a
    dec b
    jr nz, .nolkan
    ld a, $A7
    ld [HATI_MAGIC], a
.sudah:
    ld a, [HATI_POIN]
    cp 101
    jr c, .poin_ok
    ld a, 100
    ld [HATI_POIN], a
.poin_ok:
    call HitungLevelHati    ; A = poin -> A = level
    ld [HATI_LEVEL], a
    ret

; Level dari poin: 0-9 -> 0, 10-29 -> 1, 30-59 -> 2,
; 60-89 -> 3, 90-100 -> 4.
HitungLevelHati:
    cp 90
    jr nc, .l4
    cp 60
    jr nc, .l3
    cp 30
    jr nc, .l2
    cp 10
    jr nc, .l1
    xor a
    ret
.l1:
    ld a, 1
    ret
.l2:
    ld a, 2
    ret
.l3:
    ld a, 3
    ret
.l4:
    ld a, 4
    ret

; Tambah poin hati (A = jumlah), jenuh di 100, level diperbarui.
TambahPoinHati:
    ld b, a
    ld a, [HATI_POIN]
    add a, b
    cp 101
    jr c, .ok
    ld a, 100
.ok:
    ld [HATI_POIN], a
    call HitungLevelHati
    ld [HATI_LEVEL], a
    ret

; Kurangi poin hati (A = jumlah), lantai 0, level diperbarui.
KurangiPoinHati:
    ld b, a
    ld a, [HATI_POIN]
    sub b
    jr nc, .ok
    xor a
.ok:
    ld [HATI_POIN], a
    call HitungLevelHati
    ld [HATI_LEVEL], a
    ret

; Event hati pertama: bila poin sudah mencapai level 1 (>=10)
; dan flag event belum terpasang, pasang flag, beri bonus +5,
; kembalikan carry = 1 (pemanggil menampilkan dialog event).
; Save tahap 4 yang poinnya sudah >=10 ikut kena sekali di
; interaksi positif berikutnya. Selain itu carry = 0.
CekEventHati:
    ld a, [HATI_EVENT]
    bit 0, a
    jr nz, .tidak
    ld a, [HATI_POIN]
    cp 10
    jr c, .tidak
    ld a, [HATI_EVENT]
    or $01
    ld [HATI_EVENT], a
    ld a, 5
    call TambahPoinHati
    scf
    ret
.tidak:
    or a                    ; carry = 0
    ret

; Jadwal NPC dari jam SRAM + hari pekan. Posisi aktual
; diurus mesin jalan (GerakNpcFarm bank 43): NPC berjalan
; kaki ke pos jadwal, pulang jalan ke pintu rumah.
; Hasil JADWAL_SESI 0 pagi, 1 siang, 2 Minggu, 3 pulang.
HitungJadwalNpc:
    call CekNikahFarm
    jr nc, .jadwal_ok
    ld a, 3
    ld [JADWAL_SESI], a     ; pulang: tidak ada di farm
    xor a
    ld [NPC_ADA_SESI], a
    ret
.jadwal_ok:
    ld a, [JAM_SRAM]
    cp 6
    jr c, .pulang
    cp 18
    jr nc, .pulang
    ld a, [MUSIM_SRAM]
    ld b, a
    add a, a
    add a, a
    add a, a
    add a, a
    add a, a
    sub b
    sub b                   ; musim * 30
    ld b, a
    ld a, [TANGGAL_SRAM]
    add a, b
.mod7:
    cp 7
    jr c, .hari_ok
    sub 7
    jr .mod7
.hari_ok:
    cp 6
    jr z, .minggu
    ld a, [JAM_SRAM]
    cp 12
    jr nc, .siang
    xor a
    jr .simpan
.siang:
    ld a, 1
    jr .simpan
.minggu:
    ld a, 2
.simpan:
    ld [JADWAL_SESI], a
    ld a, [NPC_ADA_SESI]
    cp 1
    ret z
    ld a, [JALAN_SET]
    cp 3
    ret nc                  ; belum init: spawn di GerakNpcFarm
    ld a, 1
    ld [NPC_ADA_SESI], a
    ret
.pulang:
    ld a, 3
    ld [JADWAL_SESI], a
    ret

; Naikkan penghitung jenuh 255 di alamat HL.
NaikkanJenuh:
    ld a, [hl]
    cp 255
    ret z
    inc a
    ld [hl], a
    ret

; Bila tanggal/musim/tahun berubah dari cap terakhir, ini hari
; baru: cap diperbarui dan flag harian direset. Perbandingan
; tiga byte supaya hari yang sama tahun depan tetap hari baru.
CekHariBaru:
    ld a, [TANGGAL_SRAM]
    ld b, a
    ld a, [HATI_TGL]
    cp b
    jr nz, .baru
    ld a, [MUSIM_SRAM]
    ld b, a
    ld a, [HATI_MUSIM]
    cp b
    jr nz, .baru
    ld a, [TAHUN_SRAM]
    ld b, a
    ld a, [HATI_TAHUN]
    cp b
    ret z
.baru:
    ld a, [TANGGAL_SRAM]
    ld [HATI_TGL], a
    ld a, [MUSIM_SRAM]
    ld [HATI_MUSIM], a
    ld a, [TAHUN_SRAM]
    ld [HATI_TAHUN], a
    xor a
    ld [HATI_FLAG], a
    ret

; Trigger interaksi: pemain di sekeliling NPC, tidak ada dialog
; aktif. A = ngobrol, B tanpa arah ditahan = beri hadiah benih
; (B + arah tetap lari seperti biasa, tidak memicu hadiah).
CekDialogNpc:
    call CekNikahFarm
    ret c
    ld a, [DIALOG_ID]
    cp $FF
    ret nz
    ld a, [DIALOG_AKTIF]
    or a
    ret nz
    ld a, [NPC_ADA_SESI]
    or a
    ret z                   ; NPC pulang menurut jadwal
    ; Pemain di sekeliling NPC jadwal: dx -32..+31, dy -16..+39
    ; dari posisi NPC sesi (wrap unsigned menolak yang di luar).
    ld a, [PEMAIN_X + 1]
    or a
    ret nz
    ld a, [NPC_X_SESI]
    ld b, a
    ld a, [PEMAIN_X]
    sub b
    add a, 32
    cp 64
    ret nc
    ld a, [PEMAIN_Y + 1]
    cp 1
    ret nz
    ld a, [NPC_Y_SESI]
    ld b, a
    ld a, [PEMAIN_Y]
    sub b
    add a, 16
    cp 56
    ret nc
    ldh a, [TOMBOL_BARU]
    bit 0, a
    jr nz, NgobrolNpc
    bit 1, a
    ret z
    ldh a, [TOMBOL_TAHAN]
    and $F0                 ; arah ditahan = lari, bukan hadiah
    ret nz
    jr HadiahNpc

; Ngobrol: ngobrol pertama hari itu +5 poin dan dialognya
; menurut jadwal (pagi/siang/Minggu); ngobrol berikutnya dialog
; menurut level hati sesudah poin ditambah, varian bergilir dari
; penghitung sesi + tanggal. Event hati pertama mengalahkan
; keduanya sekali saja.
NgobrolNpc:
    call AktifkanSram
    call CekHariBaru
    ld c, 0                 ; C = 1 bila ngobrol pertama hari ini
    ld a, [HATI_FLAG]
    bit 0, a
    jr nz, .sudah_hari_ini
    or $01
    ld [HATI_FLAG], a
    ld hl, HATI_NGOBROL
    call NaikkanJenuh
    ld a, 5
    call TambahPoinHati
    ld c, 1
.sudah_hari_ini:
    call CekEventHati
    ld a, 21                ; dialog event hati pertama
    jp c, TampilkanDialogIndeks
    ld a, c
    or a
    jr z, .dialog_level
    ld a, [JADWAL_SESI]
    cp 3
    jr nc, .dialog_level    ; jaga-jaga: pulang tidak dialog jadwal
    add a, 18               ; indeks dialog jadwal 18..20
    jp TampilkanDialogIndeks
.dialog_level:
    ; Penghitung sesi: reset bila magic tidak cocok.
    ld a, [MAGIC_SESI]
    cp $A5
    jr z, .hitung_ok
    ld a, $A5
    ld [MAGIC_SESI], a
    xor a
    ld [HITUNG_SESI], a
.hitung_ok:
    ld a, [TANGGAL_SRAM]
    ld b, a
    ld a, [HITUNG_SESI]
    inc a
    ld [HITUNG_SESI], a
    dec a
    add a, b
    and 1                   ; varian 0/1 di dalam level
    ld b, a
    ld a, [HATI_LEVEL]
    add a, a                ; level * 2 varian
    add a, b                ; indeks dialog 0..9
    jp TampilkanDialogIndeks

; Hadiah: item di slot inventaris terpilih, tombol B tanpa arah.
; Kategori (id item dari tabel sistem game):
;   favorit  benih wortel $50 / brokoli $51      +15 dikonsumsi
;   biasa    benih sayur $04-$07, $4E-$4F        +10 dikonsumsi
;   pakan    pakan sapi $10 / ayam $11           +5  dikonsumsi
;   rumput   benih rumput $03                    +3  dikonsumsi
;   obat     obat sapi $00, ramuan $01, cegah $52
;            ditolak -3 sekali sehari, TIDAK dikonsumsi
;   alat     lonceng/alat/payung/joran dll.
;            ditolak, poin tetap, TIDAK dikonsumsi
; Hadiah diterima hanya sekali sehari; penolakan tidak mengunci
; hadiah hari itu, jadi pemain bisa mencoba item lain.
HadiahNpc:
    call AktifkanSram
    call CekHariBaru
    ld a, [HATI_FLAG]
    bit 1, a
    ld a, 12                ; dialog "sudah hadiah hari ini"
    jp nz, TampilkanDialogIndeks
    ld a, [INV_PILIH]
    ld b, a                 ; B = slot terpilih (A dipakai indeks dialog)
    cp 3
    ld a, 11                ; dialog "pilih item dulu"
    jp nc, TampilkanDialogIndeks
    ld a, b
    ld hl, INV_SLOT
    rst $38                 ; hl = slot terpilih
    ld a, [hl]
    cp $FF
    ld a, 11
    jp z, TampilkanDialogIndeks
    ld a, [hl]
    cp $02
    jp c, .obat             ; $00-$01 obat/ramuan
    cp $03
    jp c, .alat             ; $02 lonceng sapi
    jr z, .rumput           ; $03 benih rumput
    cp $08
    jr c, .biasa            ; $04-$07 benih sayur
    cp $10
    jp c, .alat             ; $08-$0F alat
    cp $12
    jr c, .pakan            ; $10-$11 pakan
    cp $4E
    jp c, .alat             ; $12-$4D alat super dll.
    cp $50
    jr c, .biasa            ; $4E-$4F benih terong/kacang
    cp $52
    jr c, .favorit          ; $50-$51 benih wortel/brokoli
    cp $53
    jp c, .obat             ; $52 obat cegah
    jp .alat                ; $53+ beliung/payung/joran
.favorit:
    ld b, 15
    ld c, 13
    ld d, 1
    jr .diterima
.biasa:
    ld b, 10
    ld c, 10
    ld d, 2
    jr .diterima
.pakan:
    ld b, 5
    ld c, 15
    ld d, 4
    jr .diterima
.rumput:
    ld b, 3
    ld c, 14
    ld d, 3
.diterima:
    ld a, d
    ld [HATI_KATEGORI], a
    ld a, $FF
    ld [hl], a              ; item dikonsumsi
    ld a, [HATI_FLAG]
    or $02
    ld [HATI_FLAG], a
    push bc
    ld hl, HATI_HADIAH
    call NaikkanJenuh
    pop bc
    ld a, b
    call TambahPoinHati
    ; Ulang tahun NPC 14 Semi ala FoMT: hadiah +10 ekstra.
    ld a, [MUSIM_SRAM]
    or a
    jr nz, .bukan_ultah
    ld a, [TANGGAL_SRAM]
    cp 13
    jr nz, .bukan_ultah
    push bc
    ld a, 10
    call TambahPoinHati
    pop bc
.bukan_ultah:
    call CekEventHati
    ld a, 21                ; event hati pertama mengalahkan hadiah
    jp c, TampilkanDialogIndeks
    ld a, c
    jp TampilkanDialogIndeks
.obat:
    ld a, 5
    ld [HATI_KATEGORI], a
    ld a, [HATI_FLAG]
    bit 2, a
    ld a, 16                ; dialog tolak obat
    jp nz, TampilkanDialogIndeks
    ld a, [HATI_FLAG]
    or $04                  ; -3 hanya sekali sehari
    ld [HATI_FLAG], a
    ld a, 3
    call KurangiPoinHati
    ld a, 16
    jp TampilkanDialogIndeks
.alat:
    ld a, 6
    ld [HATI_KATEGORI], a
    ld a, 17                ; dialog tolak alat
    jp TampilkanDialogIndeks

; Tampilkan dialog satuan indeks A (offset dari tabel).
TampilkanDialogIndeks:
    add a, a                ; offset tabel dw
    ld hl, TabelOffsetDialog
    rst $38                 ; hl += a (rutin bawaan game)
    ld a, [hl+]
    ld e, a
    ld a, [hl]
    ld d, a
    ; lanjut ke TampilkanDialogNpc

; Tampilkan dialog NPC pada offset DE lewat mesin dialog asli.
; Offset ditulis sebelum ShowMessage (pola terbukti tahap 3:
; ShowMessage tidak mereset $CB53/$CB54).
TampilkanDialogNpc:
    ld a, e
    ld [DIALOG_OFFSET], a
    ld a, d
    ld [DIALOG_OFFSET + 1], a
    xor a
    ld [DIALOG_POS], a
    ld a, PESAN_NPC
    call $3F52              ; ShowMessage(id pesan)
    ld a, $00
    call $1658              ; pola interaksi objek rumah sesudah dialog
    ret

; Offset byte tiap satuan dialog: 2 halaman x 43 byte = 86 byte.
; Indeks 0..9 level hati, 10..17 hadiah, 18..20 jadwal,
; 21 event hati pertama (4 halaman, menempati satuan 21+22).
TabelOffsetDialog:
    dw 0*86, 1*86, 2*86, 3*86, 4*86, 5*86, 6*86, 7*86
    dw 8*86, 9*86, 10*86, 11*86, 12*86, 13*86, 14*86, 15*86
    dw 16*86, 17*86, 18*86, 19*86, 20*86, 21*86


; Tambahkan 6 sprite NPC + 1 sprite hati sesudah sprite game.
; D = OAM x kiri, E = OAM y atas. Tile bawah berganti kaki
; langkah saat fase 1/3; arah kiri flip OAM + tukar tile;
; fase 3 depan/belakang kaki cermin (flip baris bawah saja).
GambarNpc:
    ld a, [NPC_ADA_SESI]
    cp 1
    ret nz
    ld a, [JALAN_SET]
    cp 3
    ret nc                  ; tile arah belum termuat
    ldh a, [OAM_TERPAKAI]
    cp 160 - 28 + 1
    ret nc
    ; dx = NPC x - pemain_x; hanya terima -96..95.
    ld hl, PEMAIN_X
    ld a, [NPC_X_SESI]
    sub [hl]
    ld d, a
    ld a, 0
    inc hl
    sbc a, [hl]
    or a
    jr z, .dx_positif
    cp $FF
    ret nz
    ld a, d
    cp 160
    ret c
    jr .dx_ok
.dx_positif:
    ld a, d
    cp 96
    ret nc
.dx_ok:
    ld a, [PEMAIN_LAYAR_X]
    add a, d
    ld d, a
    cp 169
    ret nc
    ; dy = NPC y - pemain_y (y NPC byte tinggi selalu 1).
    ld hl, PEMAIN_Y
    ld a, [NPC_Y_SESI]
    sub [hl]
    ld e, a
    ld a, 1
    inc hl
    sbc a, [hl]
    or a
    jr z, .dy_positif
    cp $FF
    ret nz
    ld a, e
    cp 160
    ret c
    jr .dy_ok
.dy_positif:
    ld a, e
    cp 96
    ret nc
.dy_ok:
    ld a, [PEMAIN_LAYAR_Y]
    sub 8
    add a, e
    ld e, a
    ; Bob 1px saat fase langkah.
    ld a, [JALAN_FASE]
    and 1
    jr z, .tanpa_bob
    dec e
.tanpa_bob:
    ld a, e
    cp 161
    ret nc
    ldh a, [OAM_TERPAKAI]
    ld l, a
    ld h, HIGH(SHADOW_OAM)
    ld c, 0                 ; baris 0 bawah, 1 tengah, 2 atas
.baris:
    ; Indeks tile kiri baris ini di B, flip di TILE_IDX_SESI.
    xor a
    ld [TILE_IDX_SESI], a
    ld a, c
    or a
    jr nz, .bukan_bawah
    ld a, [JALAN_FASE]
    and 1
    jr z, .bukan_bawah
    ld b, 6                 ; kaki langkah kiri
    jr .flip_cek
.bukan_bawah:
    ld a, c
    add a, a
    ld b, a                 ; 0/2/4
.flip_cek:
    ld a, [JALAN_ARAH]
    cp 1
    jr z, .flip
    ld a, c
    or a
    jr nz, .tanpa_flip
    ld a, [JALAN_FASE]
    cp 3
    jr nz, .tanpa_flip
    ld a, [JALAN_ARAH]
    cp 1
    jr z, .tanpa_flip
    cp 2
    jr z, .tanpa_flip
.flip:
    ld a, $20
    ld [TILE_IDX_SESI], a
    inc b                   ; tile kanan digambar di kiri
.tanpa_flip:
    ; sprite kiri
    ld a, e
    cp 161
    jr c, .y_kiri_ok
    xor a
.y_kiri_ok:
    ld [hl+], a
    ld a, d
    ld [hl+], a
    ld a, b
    call TulisTileAttrNpc
    ; sprite kanan: indeks tile pasangan
    ld a, [TILE_IDX_SESI]
    or a
    jr z, .kanan_biasa
    dec b
    jr .kanan_ok
.kanan_biasa:
    inc b
.kanan_ok:
    ld a, e
    cp 161
    jr c, .y_kanan_ok
    xor a
.y_kanan_ok:
    ld [hl+], a
    ld a, d
    add a, 8
    ld [hl+], a
    ld a, b
    call TulisTileAttrNpc
    ld a, e
    sub 8
    ld e, a
    inc c
    ld a, c
    cp 3
    jr nz, .baris
    ; Hati di atas kepala (indeks tile 8).
    xor a
    ld [TILE_IDX_SESI], a
    ld a, e
    cp 161
    jr c, .hati_y_ok
    xor a
.hati_y_ok:
    ld [hl+], a
    ld a, d
    add a, 4
    ld [hl+], a
    ld a, 8
    call TulisTileAttrNpc
    ldh a, [OAM_TERPAKAI]
    add a, 28
    ldh [OAM_TERPAKAI], a
    ret

; Tulis tile indeks A (0-5 badan, 6-7 kaki, 8 hati) + atribut
; ke OAM di HL. Flip dari TILE_IDX_SESI ($20 atau 0).
; CGB tile $D0-$D8 bank 1 palet OBJ 6; DMG tile celah
; $CA-$CD/$DA-$DE atribut OBP0. BC/DE dipertahankan.
TulisTileAttrNpc:
    push bc
    push de
    ld b, a
    ld a, [FLAG_CGB]
    or a
    ld de, TabelTileIdDmg
    jr z, .pilih
    ld de, TabelTileIdCgb
.pilih:
    ld a, b
    add a, e
    ld e, a
    jr nc, .tanpa_carry
    inc d
.tanpa_carry:
    ld a, [de]
    ld [hl+], a
    ld a, [FLAG_CGB]
    or a
    ld a, $00
    jr z, .atribut
    ld a, NPC_ATTR
.atribut:
    push hl
    ld hl, TILE_IDX_SESI
    or [hl]
    pop hl
    ld [hl+], a
    pop de
    pop bc
    ret

TabelTileIdCgb:
    db $D0, $D1, $D2, $D3, $D4, $D5, $D6, $D7, $D8
TabelTileIdDmg:
    db $CA, $CB, $CC, $CD, $DA, $DB, $DD, $DE, $DC


TulisPaletNpc:
    ld a, $B0               ; indeks palet OBJ 6 + auto-increment
    ldh [$FF6A], a
    xor a
    ldh [$FF6B], a
    ldh [$FF6B], a          ; warna 0 transparan
    ld a, $88
    ldh [$FF6B], a
    ld a, $08
    ldh [$FF6B], a          ; warna 1 $0888
    ld a, $FD
    ldh [$FF6B], a
    ld a, $14
    ldh [$FF6B], a          ; warna 2 $14FD merah #EF3929
    ld a, $5F
    ldh [$FF6B], a
    ld a, $53
    ldh [$FF6B], a          ; warna 3 $535F kulit #FFD6A5

    ret

; Segarkan tile NPC 8 byte/frame ganjil (HUD frame genap).
; Bila set arah baru sedang dimuat: 2 potongan (16 byte) per
; frame ganjil supaya belok selesai ~16 frame; NPC berhenti
; selama muat. Selain itu rawat bergilir 16 potongan badan/
; kaki set aktif + 2 potongan hati (siklus 18), supaya tile
; yang tertimpa sprite game pulih sendiri.
RefreshTileNpc:
    ld a, [FRAME_CTR]
    and 1
    ret z                   ; frame ganjil saja
    ld a, [JALAN_MUAT]
    cp $FF
    jr z, .rawat
    ; Muat 2 potongan set tujuan lewat rutin bank 62.
    ld b, a
    and $0F
    ld c, a                 ; C = potongan
    ld a, b
    swap a
    and $0F
    ld b, a                 ; B = set tujuan
    push bc
    call SalinChunkJalanFarmJauh
    pop bc
    inc c
    ld a, c
    cp 16
    jr nc, .muat_selesai
    push bc
    call SalinChunkJalanFarmJauh
    pop bc
    inc c
    ld a, c
    cp 16
    jr nc, .muat_selesai
    ld a, b
    swap a
    or c
    ld [JALAN_MUAT], a
    ret
.muat_selesai:
    ld a, b
    ld [JALAN_SET], a
    ld a, $FF
    ld [JALAN_MUAT], a
    ret
.rawat:
    ld a, [JALAN_SET]
    cp 3
    ret nc
    ld a, [FRAME_CTR]
    srl a
    and 31
    cp 18
    ret nc
    ld c, a                 ; potongan rawat 0-17
    cp 16
    jr nc, .rawat_hati
    ld a, [JALAN_SET]
    ld b, a
    jp SalinChunkJalanFarmJauh
.rawat_hati:
    call AktifkanSram
    ld a, [HATI_LEVEL]
    cp 5
    jr c, .level_ok
    ld a, 4
.level_ok:
    ld b, a
    ld a, c
    sub 16
    ld c, a
    ld hl, $7EB6            ; SalinHatiFarm bank 42
    ld a, 42
    jp $217F

; Far-call salin chunk sprite jalan bank 62.
; B = set arah, C = potongan 0-15. BC dipertahankan rutin sana.
SalinChunkJalanFarmJauh:
    ld hl, $7EB3
    ld a, 42
    jp $217F

; Rutin salin chunk sprite jalan farm, bank 42 padding.
; Data sprite di bank 39 (depan persis redesain pemilik).
SECTION "npc_salin_jalan", ROMX[$7EB3], BANK[42]
    jp SalinChunkJalanFarm
    jp SalinHatiFarm        ; $7EB6
SalinChunkJalanFarm:
    push bc
    ; Sumber = tabel + set*128 + potongan*8.
    ld a, b
    add a, a
    add a, a
    add a, a
    add a, a
    add a, a
    add a, a
    add a, a               ; set * 128 byte rendah
    ld l, a
    ld a, b
    srl a                  ; set 2 -> byte tinggi 1
    ld h, a                ; (tanpa ini samping = depan)
    ld a, c
    add a, a
    add a, a
    add a, a
    ld e, a
    ld d, 0
    add hl, de
    ld de, $7E69
    add hl, de
    ; Tujuan.
    ld a, [$C0BB]           ; FLAG_CGB
    or a
    jr z, .tujuan_dmg
    ld a, c
    add a, a
    add a, a
    add a, a
    ld e, a
    ld d, $8D               ; $8D00 + potongan*8, tile $D0..
    ld a, 1
    ldh [$FF4F], a
    jr .salin
.tujuan_dmg:
    ld a, c
    add a, a
    push hl
    ld hl, TabelTujuanJalanDmg
    rst $38
    ld a, [hl+]
    ld e, a
    ld a, [hl]
    ld d, a
    pop hl
.salin:
    REPT 8
        ld a, [hl+]
        ld [de], a
        inc de
    ENDR
    xor a
    ldh [$FF4F], a
    pop bc
    ret
; Salin potongan tile hati: B level, C potongan 0/1.
SalinHatiFarm:
    ld a, b
    add a, a
    add a, a
    add a, a
    add a, a
    ld b, a
    ld a, c
    add a, a
    add a, a
    add a, a
    add a, b
    ld hl, TabelTileHati
    rst $38
    ld a, [$C0BB]
    or a
    jr z, .hati_dmg
    ld a, c
    add a, a
    add a, a
    add a, a
    add a, $80              ; tile hati $D8
    ld e, a
    ld d, $8D
    ld a, 1
    ldh [$FF4F], a
    jr .hati_salin
.hati_dmg:
    ld a, c
    add a, a
    add a, a
    add a, a
    add a, $C0              ; tile hati DMG $DC
    ld e, a
    ld d, $8D
.hati_salin:
    REPT 8
        ld a, [hl+]
        ld [de], a
        inc de
    ENDR
    xor a
    ldh [$FF4F], a
    ret

; Tujuan DMG per potongan: badan $CA-$CD/$DA-$DB, kaki
; $DD-$DE (celah farm DMG, probe tahap 4 + integrasi).
TabelTujuanJalanDmg:
    dw $8CA0, $8CA8, $8CB0, $8CB8, $8CC0, $8CC8, $8CD0, $8CD8
    dw $8DA0, $8DA8, $8DB0, $8DB8, $8DD0, $8DD8, $8DE0, $8DE8
; Tile hati 8x8 per level 0..4: outline saja -> makin penuh.
; Warna 2 merah outline+isi (CGB palet OBJ 6), 3 highlight.
TabelTileHati:
    ; level 0: outline merah kosong
    db $00,$66, $00,$99, $00,$81, $00,$81
    db $00,$42, $00,$24, $00,$18, $00,$00
    ; level 1
    db $00,$66, $00,$99, $00,$81, $00,$81
    db $00,$42, $00,$3C, $00,$18, $00,$00
    ; level 2
    db $00,$66, $00,$99, $00,$81, $00,$81
    db $00,$7E, $00,$3C, $00,$18, $00,$00
    ; level 3
    db $00,$66, $00,$99, $00,$FF, $00,$FF
    db $00,$7E, $00,$3C, $00,$18, $00,$00
    ; level 4: penuh + highlight
    db $00,$66, $60,$FF, $00,$FF, $00,$FF
    db $00,$7E, $00,$3C, $00,$18, $00,$00
SECTION "npc_sprite_jalan", ROMX[$7E69], BANK[39]
INCLUDE "sprite_jalan_farm.inc"
SECTION "npc_gerak_jalan", ROMX[$7E77], BANK[43]
    jp GerakNpcFarm
INCLUDE "jalan_farm_core.inc"
SECTION "npc_helper_jalan", ROMX[$7EA8], BANK[44]
    jp MenolehPemainFarm
    jp MuatSetFarm
    jp PemainMenghalangiFarm
    jp DorongPemainFarm
INCLUDE "jalan_farm_helpers.inc"



; Halaman dialog NPC uji: 4 varian x 2 halaman, format mesin asli
; (header 10 byte + teks 2 baris x 16 + penutup $FE/$FF). Header:
; tanpa pilihan, callback = ret di bank ini (pola callback standar
; pesan asli, mis. $7078 bank 7 juga ret). Encoding huruf sama
; dengan dialog asli ($00-$19 A-Z, $1A-$33 a-z, $EF spasi).
; Nama "NPC UJI" placeholder jelas uji, bukan karakter nikah.


; Halaman dialog NPC di padding bank 9 $7700 (sesudah dispatcher
; bersama $7600-$7639; bank 41 tidak muat lagi sesudah dialog
; hadiah/jadwal/event tahap 5). Isi: 5 level hati x 2 varian +
; 8 dialog hadiah + 3 dialog jadwal + event 4 halaman, format
; mesin asli. Teks + encoder di tools/gen_dialog_npc.py,
; hasilnya asm/src/dialog_npc.inc. Entri tabel pesan id 11 (isi
; asli sampah) dialihkan ke sini; callback ret di bank yang sama.
SECTION "npc_dialog", ROMX[$7700], BANK[9]
HalamanDialogNpc:
INCLUDE "dialog_npc.inc"
CallbackDialogNpc:
    ret
