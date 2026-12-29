; Mod fitur pendukung tahap 7 jalur D — Harvest Moon GBC (USA).
;
; Empat fitur terpisah, dirakit per fitur oleh
; tools/build_patch_fitur.py (-D FITUR_KAMBING / FITUR_TAS /
; FITUR_FESTIVAL / FITUR_SNAPSHOT; tanpa -D = keempatnya,
; untuk tes gabungan). Tiap IPS berisi dispatcher superset v3
; yang sama (HUD + NPC farm + kota tahap 6 + 4 fitur) dan flag
; fiturnya sendiri, jadi urutan pasang: HUD, teks, NPC farm,
; kota tahap 6, lalu IPS fitur TERAKHIR (urutan antarfitur
; bebas). Flag mod yang tidak dipasang tetap $FF dan rutinnya
; tidak pernah dipanggil dispatcher.
;
; Tahap jujur tiap fitur (detail LAPORAN-TAHAP7-JALUR-D.md):
; 1. Kambing: BUKAN hewan baru penuh. Mesin sapi asli dipakai
;    utuh (record $B949 stride 22 maks 4, kandang mode 3,
;    pakan, sikat, obat, hamil/sakit, perah susu, harga beli
;    5000G, jual). Yang baru: label kambing di slot teks
;    toko/status/item, produk bernama susu kambing, palet
;    kandang abu-cokelat + ikon tanduk, dialog kandang.
;    Badan sprite masih sapi, belum ada slot hewan kelima.
; 2. Tas numpuk: jumlah slot konsumabel (benih 9 jenis +
;    pakan sapi/ayam) disinkronkan dari stok asli, dibatasi
;    99, slot dobel item yang sama digabung jadi satu slot,
;    jumlah tampil sebagai sprite angka dua digit di pojok
;    kanan atas dan tersimpan di SRAM $BA90-$BA92. Hasil
;    panen/forage yang dipegang belum ikut numpuk.
; 3. Festival Bunga: festival sederhana baru tanggal 15 Semi
;    jam 09.00-17.59 di titik plaza mode 8 (pusat kota bila
;    mod kota terpasang, hub area luar asli bila tidak).
;    Dialog sambutan sekali setahun, sprite bunga, tekan A
;    di titik festival dapat benih lobak 1 kantong sekali
;    setahun. Bukan adegan festival asli mode 37.
; 4. Snapshot peternak: START+Atas simpan, START+Bawah
;    muat. BUKAN save state emulator: yang disimpan keadaan
;    SRAM $B880-$BA7F (waktu, uang, stamina, inventaris,
;    stok, hewan, hati NPC) + posisi pemain, di SRAM bebas
;    $BC00-$BE26 dengan checksum. Grid ladang, entitas,
;    VRAM, musik, dan RNG tidak ikut; muat hanya di mode
;    lokasi yang sama dengan saat simpan.
;
; SRAM bebas sesudah blok hati $BA60-$BA7C (audit tahap 3):
;   $BA8E-$BA90 cap dialog kandang kambing (tgl/musim/tahun)
;   $BA91       tahun+1 klaim hadiah festival (0 = belum)
;   $BA92       tahun+1 sambutan festival (0 = belum)
;   $BA90-$BA92 jumlah tas slot 0-2, $BA93 magic $A9
;   $BC00-$BDFF snapshot SRAM $B880-$BA7F (512 byte)
;   $BE00-$BE1F snapshot entitas pemain $C600-$C61F
;   $BE20 mode, $BE21-$BE22 checksum, $BE23 magic $5A,
;   $BE24-$BE26 tahun/musim/tanggal snapshot
; Cadangkan save dulu sebelum pertama pasang.
;
; Refresh tile fitur hanya memakai slot frame yang idle di
; mod lain (tas: frame genap 56/58/60/62 sesudah HUD istirahat;
; kambing: ganjil 29/31; festival: ganjil 61/63 dan dilewati
; bila tahap 6 terpasang karena tile hati $D7 dipakai ulang),
; 8 byte per frame, pola aman tahap 3 tetap dijaga.

DEF MODE_GAME    EQU $C0A7
DEF FLAG_CGB     EQU $C0BB
DEF FRAME_CTR    EQU $C0A8
DEF OAM_TERPAKAI EQU $FF99
DEF SHADOW_OAM   EQU $C000
DEF PEMAIN_X     EQU $C606
DEF PEMAIN_Y     EQU $C608
DEF PEMAIN_LAYAR_X EQU $C60A
DEF PEMAIN_LAYAR_Y EQU $C60B
DEF DIALOG_ID    EQU $CB52
DEF DIALOG_AKTIF EQU $CB56
DEF DIALOG_OFFSET EQU $CB53
DEF DIALOG_POS   EQU $CB55
DEF TOMBOL_TAHAN EQU $FF8A   ; A01 B02 SELECT04 START08 R10 L20 U40 D80
DEF TOMBOL_BARU  EQU $FF8B
DEF JAM_SRAM     EQU $B882
DEF TANGGAL_SRAM EQU $B883   ; tanggal-1
DEF MUSIM_SRAM   EQU $B884
DEF TAHUN_SRAM   EQU $B885
DEF INV_SLOT     EQU $B8F8
DEF INV_PILIH    EQU $B8FB
DEF SESI_FITUR   EQU $CFF0   ; +0 mode sebelumnya, +1 tunda dialog,
                             ; +2 digit puluhan cache, +3 satuan,
                             ; +4 jumlah cache, +5 cooldown tombol

INCLUDE "mod_bersama.inc"
IF DEF(FITUR_KAMBING)
SECTION "fitur_flag_kambing", ROM0[$00F6]
    db 1
ENDC
IF DEF(FITUR_TAS)
SECTION "fitur_flag_tas", ROM0[$00F7]
    db 1
ENDC
IF DEF(FITUR_FESTIVAL)
SECTION "fitur_flag_festival", ROM0[$00F8]
    db 1
ENDC
IF DEF(FITUR_SNAPSHOT)
SECTION "fitur_flag_snapshot", ROM0[$00F9]
    db 1
ENDC

; Encoding dialog game untuk db teks di bawah (font tile):
; A-Z $00-$19, a-z $1A-$33, 0-9 $34-$3D, spasi $EF, ! $40,
; ? $41, . $4C. Font tidak punya koma, teks tanpa koma.
CHARMAP "A", $00
CHARMAP "B", $01
CHARMAP "C", $02
CHARMAP "D", $03
CHARMAP "E", $04
CHARMAP "F", $05
CHARMAP "G", $06
CHARMAP "H", $07
CHARMAP "I", $08
CHARMAP "J", $09
CHARMAP "K", $0A
CHARMAP "L", $0B
CHARMAP "M", $0C
CHARMAP "N", $0D
CHARMAP "O", $0E
CHARMAP "P", $0F
CHARMAP "Q", $10
CHARMAP "R", $11
CHARMAP "S", $12
CHARMAP "T", $13
CHARMAP "U", $14
CHARMAP "V", $15
CHARMAP "W", $16
CHARMAP "X", $17
CHARMAP "Y", $18
CHARMAP "Z", $19
CHARMAP "a", $1A
CHARMAP "b", $1B
CHARMAP "c", $1C
CHARMAP "d", $1D
CHARMAP "e", $1E
CHARMAP "f", $1F
CHARMAP "g", $20
CHARMAP "h", $21
CHARMAP "i", $22
CHARMAP "j", $23
CHARMAP "k", $24
CHARMAP "l", $25
CHARMAP "m", $26
CHARMAP "n", $27
CHARMAP "o", $28
CHARMAP "p", $29
CHARMAP "q", $2A
CHARMAP "r", $2B
CHARMAP "s", $2C
CHARMAP "t", $2D
CHARMAP "u", $2E
CHARMAP "v", $2F
CHARMAP "w", $30
CHARMAP "x", $31
CHARMAP "y", $32
CHARMAP "z", $33
CHARMAP "0", $34
CHARMAP "1", $35
CHARMAP "2", $36
CHARMAP "3", $37
CHARMAP "4", $38
CHARMAP "5", $39
CHARMAP "6", $3A
CHARMAP "7", $3B
CHARMAP "8", $3C
CHARMAP "9", $3D
CHARMAP " ", $EF
CHARMAP "!", $40
CHARMAP "?", $41
CHARMAP ".", $4C

; Satu halaman dialog 43 byte: header 10 (callback sebank
; halaman), 2 baris x 16 karakter, penutup $FE/$FF.
; Argumen: baris1, baris2, penutup, callback.
MACRO HalamanDialog
    ASSERT STRLEN(\1) == 16, "baris dialog harus 16 karakter"
    ASSERT STRLEN(\2) == 16, "baris dialog harus 16 karakter"
    db $00, $00, $00, $00, $00, $00
    dw \4
    db $00, $00
    db \1
    db \2
    db \3
ENDM

; =====================================================================
; Fitur 1: kambing di atas mesin sapi (bank 4 padding $7DD8).
; =====================================================================
IF DEF(FITUR_KAMBING)
SECTION "fitur_kambing_pesan", ROM0[$3421 + 100 * 3]
    dw HalamanKambing
    db BANK(HalamanKambing)

SECTION "fitur_kambing", ROMX[$7DD8], BANK[4]
    jp KambingAppend
    jp KambingVBlank

; Append: ikon tanduk di pojok kiri atas kandang (mode 3)
; bila ada record kambing (mesin sapi) yang tidak kosong.
KambingAppend:
    push af
    push bc
    push de
    push hl
    ld a, [MODE_GAME]
    cp 3
    jr nz, .selesai
    ld a, $0A
    ld [$0000], a           ; RAM enable MBC3
    xor a
    ld [$4000], a           ; SRAM bank 0
    ld hl, $B949            ; record 0, stride 22, $FF kosong
    ld b, 4
.cek_record:
    ld a, [hl]
    cp $FF
    jr nz, .ada
    ld de, 22
    add hl, de
    dec b
    jr nz, .cek_record
    jr .selesai
.ada:
    ldh a, [OAM_TERPAKAI]
    cp 160 - 4 + 1
    jr nc, .selesai
    ld l, a
    ld h, HIGH(SHADOW_OAM)
    ld a, 18                ; OAM y (layar y 2)
    ld [hl+], a
    ld a, 16                ; OAM x (layar x 8)
    ld [hl+], a
    ld a, [FLAG_CGB]
    or a
    ld a, $80               ; DMG tile celah $80
    jr z, .tile
    ld a, $DA               ; CGB tile bank 1 $DA
.tile:
    ld [hl+], a
    ld a, [FLAG_CGB]
    or a
    ld a, $00               ; DMG OBP0
    jr z, .attr
    ld a, $0E               ; CGB palet OBJ 6 + VRAM bank 1
.attr:
    ld [hl+], a
    ldh a, [OAM_TERPAKAI]
    add a, 4
    ldh [OAM_TERPAKAI], a
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; VBlank: refresh tile tanduk (slot idle 29/31), palet
; kandang abu-cokelat (CGB), dialog sambutan sekali sehari
; sesudah masuk kandang (tunda 30 frame dari transisi mode).
KambingVBlank:
    push af
    push bc
    push de
    push hl
    call RefreshTileTanduk
    ld a, [MODE_GAME]
    cp 3
    jr nz, .catat_mode
    ld a, [FLAG_CGB]
    or a
    call nz, PaletKandangKambing
    ; Baru masuk kandang? Pasang tunda dialog.
    ld a, [SESI_FITUR]
    cp 3
    jr z, .cek_tunda
    ld a, 30
    ld [SESI_FITUR + 1], a
.cek_tunda:
    ld a, [SESI_FITUR + 1]
    or a
    jr z, .catat_mode
    dec a
    ld [SESI_FITUR + 1], a
    jr nz, .catat_mode
    call DialogKandangKambing
.catat_mode:
    ld a, [MODE_GAME]
    ld [SESI_FITUR], a
    pop hl
    pop de
    pop bc
    pop af
    ret

; Palet OBJ 4/5 dipakai sprite kambing di kandang (atribut
; $34/$35 teramati emulator): ganti jadi abu-cokelat kambing.
; Hanya di mode 3, mode lain palet game sendiri yang menulis.
PaletKandangKambing:
    ld hl, TabelPaletKambing
    ld a, $A0               ; palet OBJ 4 + auto-increment
    ldh [$FF6A], a
    ld b, 16                ; palet 4 + 5
.salin:
    ld a, [hl+]
    ldh [$FF6B], a
    dec b
    jr nz, .salin
    ret
TabelPaletKambing:
    dw $0000, $294A, $7FFF, $4210   ; palet 4: abu, putih, cokelat
    dw $0000, $1CE7, $7FFF, $4210   ; palet 5: krem, putih, cokelat

; Dialog kandang sekali sehari (cap $BA8E-$BA90): varian ada
; kambing dewasa / belum ada kambing sama sekali.
DialogKandangKambing:
    ld a, [DIALOG_ID]
    cp $FF
    ret nz
    ld a, [DIALOG_AKTIF]
    or a
    ret nz
    ld a, $0A
    ld [$0000], a
    xor a
    ld [$4000], a
    ld a, [TANGGAL_SRAM]
    inc a                   ; cap disimpan +1 (0 = belum pernah)
    ld b, a
    ld a, [$BA8E]
    cp b
    jr nz, .baru
    ld a, [MUSIM_SRAM]
    inc a
    ld b, a
    ld a, [$BA8F]
    cp b
    jr nz, .baru
    ld a, [TAHUN_SRAM]
    inc a
    ld b, a
    ld a, [$BA90]
    cp b
    ret z                   ; hari ini sudah disambut
.baru:
    ld a, [TANGGAL_SRAM]
    inc a
    ld [$BA8E], a
    ld a, [MUSIM_SRAM]
    inc a
    ld [$BA8F], a
    ld a, [TAHUN_SRAM]
    inc a
    ld [$BA90], a
    ld hl, $B949
    ld b, 4
    ld de, 0                ; D = ada record, E = ada dewasa
.cek:
    ld a, [hl]
    cp $FF
    jr z, .lanjut
    ld d, 1
    cp 2
    jr c, .lanjut
    ld e, 1
.lanjut:
    push de
    ld de, 22
    add hl, de
    pop de
    dec b
    jr nz, .cek
    ld a, d
    or a
    ld de, 2 * 86           ; satuan 2: belum ada kambing
    jr z, .tampil
    ld a, e
    or a
    ld de, 0                ; satuan 0: ada dewasa, siap perah
    jr nz, .tampil
    ld de, 1 * 86           ; satuan 1: masih muda
.tampil:
    ld a, e
    ld [DIALOG_OFFSET], a
    ld a, d
    ld [DIALOG_OFFSET + 1], a
    xor a
    ld [DIALOG_POS], a
    ld a, 100
    call $3F52              ; ShowMessage(id 100)
    ld a, $00
    call $1658              ; pola interaksi sesudah dialog
    ret

; Refresh tile tanduk 8 byte pada frame ganjil 29/31 (idle:
; NPC farm berhenti di potongan 13, tahap 6 hanya di kota).
RefreshTileTanduk:
    ld a, [FRAME_CTR]
    and 63
    cp 29
    jr z, .potongan0
    cp 31
    ret nz
    ld c, 8
    jr .salin
.potongan0:
    ld c, 0
.salin:
    ld hl, TileTanduk
    ld a, c
    rst $38                 ; hl += a
    ld a, [FLAG_CGB]
    or a
    jr z, .dmg
    ld a, c
    add a, $A0
    ld e, a
    ld d, $8D               ; $8DA0 tile $DA VRAM bank 1
    ld a, 1
    ldh [$FF4F], a
    jr .tulis
.dmg:
    ld a, c
    ld e, a
    ld d, $88               ; $8800 tile $80 DMG
.tulis:
    REPT 8
        ld a, [hl+]
        ld [de], a
        inc de
    ENDR
    xor a
    ldh [$FF4F], a
    ret
; Tanduk melengkung dua sisi, warna 3 di atas transparan.
TileTanduk:
    db %01100110, %01100110
    db %10011001, %10011001
    db %10000001, %10000001
    db %01000010, %01000010
    db %00111100, %00111100
    db %00011000, %00011000
    db %00000000, %00000000
    db %00000000, %00000000

; Halaman dialog id 100: 3 satuan x 2 halaman, di padding
; bank 19 (callback ret sebank halaman, kode tetap bank 4).
SECTION "fitur_kambing_dialog", ROMX[$7EB0], BANK[19]
HalamanKambing:
    HalamanDialog "Kandang Kambing ", "Susu kambingnya ", $FE, CallbackKambing
    HalamanDialog "siap diperah ya.", "Rawat baik ya.  ", $FF, CallbackKambing
    HalamanDialog "Kandang Kambing ", "Kambingnya masih", $FE, CallbackKambing
    HalamanDialog "muda nih. Sabar ", "ya rawat terus. ", $FF, CallbackKambing
    HalamanDialog "Kandang Kambing ", "Belum ada kambin", $FE, CallbackKambing
    HalamanDialog "di sini. Beli di", "toko hewan ya.  ", $FF, CallbackKambing
CallbackKambing:
    ret
ENDC

; =====================================================================
; Fitur 2: tas numpuk (bank 5 padding $7D2F).
; =====================================================================
IF DEF(FITUR_TAS)
SECTION "fitur_tas_pesan", ROM0[$3421 + 101 * 3]
    dw HalamanTas
    db BANK(HalamanTas)

SECTION "fitur_tas", ROMX[$7D2F], BANK[5]
    jp TasAppend
    jp TasVBlank

; Append: sprite angka jumlah slot terpilih di kanan atas.
TasAppend:
    push af
    push bc
    push de
    push hl
    ld a, [MODE_GAME]
    cp 1
    jr c, .selesai
    cp 13
    jr nc, .selesai
    ld a, [SESI_FITUR + 4]  ; jumlah cache dari VBlank
    or a
    jr z, .selesai
    ldh a, [OAM_TERPAKAI]
    cp 160 - 8 + 1
    jr nc, .selesai
    ld l, a
    ld h, HIGH(SHADOW_OAM)
    ld b, 2                 ; puluhan lalu satuan
    ld c, 144               ; OAM x digit pertama
.digit:
    ld a, 18
    ld [hl+], a
    ld a, c
    ld [hl+], a
    ld a, [FLAG_CGB]
    or a
    jr z, .tile_dmg
    ld a, b
    cp 2
    ld a, $EE
    jr z, .tile
    ld a, $EF
    jr .tile
.tile_dmg:
    ld a, b
    cp 2
    ld a, $F2
    jr z, .tile
    ld a, $F3
.tile:
    ld [hl+], a
    ld a, [FLAG_CGB]
    or a
    ld a, $00
    jr z, .attr
    ld a, $0E               ; palet OBJ 6 + VRAM bank 1
.attr:
    ld [hl+], a
    ld a, c
    add a, 8
    ld c, a
    dec b
    jr nz, .digit
    ldh a, [OAM_TERPAKAI]
    add a, 8
    ldh [OAM_TERPAKAI], a
.selesai:
    call CekDialogTas      ; dialog hanya dari append
    pop hl
    pop de
    pop bc
    pop af
    ret

; VBlank: gabung slot dobel, sinkron jumlah dari stok asli
; (batas 99), hitung digit, refresh tile angka, dialog info
; START+Kiri.
TasVBlank:
    push af
    push bc
    push de
    push hl
    ld a, $0A
    ld [$0000], a
    xor a
    ld [$4000], a
    ld a, [$BA97]
    cp $A9
    jr z, .magic_ok
    ld a, $A9
    ld [$BA97], a
    xor a
    ld [$BA94], a
    ld [$BA95], a
    ld [$BA96], a
.magic_ok:
    call GabungSlotDobel
    ld b, 0                 ; indeks slot 0..2
.slot:
    ld hl, INV_SLOT
    ld a, b
    rst $38
    ld a, [hl]
    call StokItem           ; HL = alamat stok, carry = bukan konsumabel
    jr c, .jumlah_nol
    ld a, [hl]
    cp 100
    jr c, .jumlah_ok
    ld a, 99                ; batas numpuk 99, stok ikut dijepit
    ld [hl], a
    jr .jumlah_ok
.jumlah_nol:
    xor a
.jumlah_ok:
    ld hl, $BA94
    push af
    ld a, b
    rst $38
    pop af
    ld [hl], a
    inc b
    ld a, b
    cp 3
    jr nz, .slot
    ; Jumlah slot terpilih -> cache + digit puluhan/satuan.
    xor a
    ld [SESI_FITUR + 4], a
    ld a, [INV_PILIH]
    cp 3
    jr nc, .digit_selesai
    ld hl, $BA94
    rst $38
    ld a, [hl]
    ld [SESI_FITUR + 4], a
    ld b, 0
.puluhan:
    cp 10
    jr c, .satuan
    sub 10
    inc b
    jr .puluhan
.satuan:
    ld [SESI_FITUR + 3], a
    ld a, b
    ld [SESI_FITUR + 2], a
.digit_selesai:
    call RefreshTileAngka
    pop hl
    pop de
    pop bc
    pop af
    ret

; Slot dobel item konsumabel yang sama digabung: slot sesudah
; yang pertama dikosongkan, jumlahnya tetap di stok bersama.
GabungSlotDobel:
    ld a, [INV_SLOT]
    cp $FF
    jr z, .cek_12
    ld b, a
    ld a, [INV_SLOT + 1]
    cp b
    jr nz, .cek_02
    ld a, b
    call StokItem
    jr c, .cek_02
    ld a, $FF
    ld [INV_SLOT + 1], a
.cek_02:
    ld a, [INV_SLOT + 2]
    cp b
    jr nz, .cek_12
    ld a, b
    call StokItem
    jr c, .cek_12
    ld a, $FF
    ld [INV_SLOT + 2], a
.cek_12:
    ld a, [INV_SLOT + 1]
    cp $FF
    ret z
    ld b, a
    ld a, [INV_SLOT + 2]
    cp b
    ret nz
    ld a, b
    call StokItem
    ret c
    ld a, $FF
    ld [INV_SLOT + 2], a
    ret

; A = id item -> HL alamat stok konsumabel, carry bila alat
; atau item tunggal. Benih $03-$07/$4E-$51 stok $B8D2-$B8DA,
; pakan $10/$11 stok $B946/$B947 (sisa pakai, awal 12).
StokItem:
    cp $03
    jr z, .rumput
    cp $04
    jr c, .bukan
    cp $08
    jr c, .benih_awal       ; $04-$07 -> $B8D2 + (id-$04)
    cp $10
    jr z, .pakan_sapi
    cp $11
    jr z, .pakan_ayam
    cp $4E
    jr c, .bukan
    cp $52
    jr nc, .bukan
    sub $4E - 4             ; $4E-$51 -> indeks 4..7
    jr .benih
.benih_awal:
    sub $04
.benih:
    ld hl, $B8D2
    rst $38
    or a                    ; carry bersih
    ret
.rumput:
    ld hl, $B8DA
    or a
    ret
.pakan_sapi:
    ld hl, $B946
    or a
    ret
.pakan_ayam:
    ld hl, $B947
    or a
    ret
.bukan:
    scf
    ret

; Refresh tile angka puluhan/satuan 8 byte pada frame genap
; 56/58/60/62 (HUD istirahat di slot itu).
RefreshTileAngka:
    ld a, [FRAME_CTR]
    and 63
    cp 56
    ret c
    bit 0, a
    ret nz
    sub 56
    srl a                   ; potongan 0..3 (56/58/60/62)
    ld c, a
    cp 2
    jr c, .puluhan
    ld a, [SESI_FITUR + 3]
    jr .sumber
.puluhan:
    ld a, [SESI_FITUR + 2]
.sumber:
    add a, a
    add a, a
    add a, a
    add a, a                ; digit * 16
    ld b, a
    ld a, c
    and 1
    add a, a
    add a, a
    add a, a                ; potongan dalam tile * 8
    add a, b
    ld hl, TileAngka
    rst $38
    ld a, [FLAG_CGB]
    or a
    jr z, .dmg
    ld a, c
    add a, a
    add a, a
    add a, a
    add a, $E0
    ld e, a
    ld d, $8E               ; $8EE0 tile $EE/$EF VRAM bank 1
    ld a, 1
    ldh [$FF4F], a
    jr .tulis
.dmg:
    ld a, c
    add a, a
    add a, a
    add a, a
    add a, $20
    ld e, a
    ld d, $8F               ; $8F20 tile $F2/$F3 DMG
.tulis:
    REPT 8
        ld a, [hl+]
        ld [de], a
        inc de
    ENDR
    xor a
    ldh [$FF4F], a
    ret

; START+Kiri: dialog info tas (atau penuh bila jumlah 99).
CekDialogTas:
    ld a, [MODE_GAME]
    cp 1
    ret c
    cp 13
    ret nc
    ld a, [DIALOG_ID]
    cp $FF
    ret nz
    ld a, [DIALOG_AKTIF]
    or a
    ret nz
    ldh a, [TOMBOL_BARU]
    bit 3, a                ; START baru ditekan (SELECT = status)
    ret z
    ldh a, [TOMBOL_TAHAN]
    bit 5, a                ; Kiri ditahan
    ret z
    call KembalikanSlotTas  ; START asli mengganti slot, batalkan
    ld a, [SESI_FITUR + 4]
    cp 99
    ld de, 0
    jr nz, .tampil
    ld de, 86
.tampil:
    ld a, e
    ld [DIALOG_OFFSET], a
    ld a, d
    ld [DIALOG_OFFSET + 1], a
    xor a
    ld [DIALOG_POS], a
    ld a, 101
    call $3F52
    ld a, $00
    call $1658
    ret

; Batalkan ganti slot bawaan START (slot mundur satu).
KembalikanSlotTas:
    ld a, $0A
    ld [$0000], a
    xor a
    ld [$4000], a
    ld a, [INV_PILIH]
    dec a
    cp $FF
    jr nz, .simpan_slot
    ld a, 2
.simpan_slot:
    ld [INV_PILIH], a
    ret

; Tile angka 0-9 8x8, warna 3.
TileAngka:
    db %00111100, %00111100, %01100110, %01100110
    db %01101110, %01101110, %01110110, %01110110
    db %01100110, %01100110, %01100110, %01100110
    db %00111100, %00111100, %00000000, %00000000
    db %00011000, %00011000, %00111000, %00111000
    db %00011000, %00011000, %00011000, %00011000
    db %00011000, %00011000, %00111100, %00111100
    db %00000000, %00000000, %00000000, %00000000
    db %00111100, %00111100, %01100110, %01100110
    db %00000110, %00000110, %00001100, %00001100
    db %00111000, %00111000, %01100000, %01100000
    db %01111110, %01111110, %00000000, %00000000
    db %00111100, %00111100, %01100110, %01100110
    db %00000110, %00000110, %00011100, %00011100
    db %00000110, %00000110, %01100110, %01100110
    db %00111100, %00111100, %00000000, %00000000
    db %00001100, %00001100, %00011100, %00011100
    db %00101100, %00101100, %01101100, %01101100
    db %01111110, %01111110, %00001100, %00001100
    db %00001100, %00001100, %00000000, %00000000
    db %01111110, %01111110, %01100000, %01100000
    db %01111100, %01111100, %00000110, %00000110
    db %01100110, %01100110, %00111100, %00111100
    db %00000000, %00000000, %00000000, %00000000
    db %00111100, %00111100, %01100000, %01100000
    db %01111100, %01111100, %01100110, %01100110
    db %01100110, %01100110, %00111100, %00111100
    db %00000000, %00000000, %00000000, %00000000
    db %01111110, %01111110, %00000110, %00000110
    db %00001100, %00001100, %00011000, %00011000
    db %00011000, %00011000, %00011000, %00011000
    db %00000000, %00000000, %00000000, %00000000
    db %00111100, %00111100, %01100110, %01100110
    db %01100110, %01100110, %00111100, %00111100
    db %01100110, %01100110, %01100110, %01100110
    db %00111100, %00111100, %00000000, %00000000
    db %00111100, %00111100, %01100110, %01100110
    db %01100110, %01100110, %00111110, %00111110
    db %00000110, %00000110, %01100110, %01100110
    db %00111100, %00111100, %00000000, %00000000

SECTION "fitur_tas_dialog", ROMX[$7EA8], BANK[20]
HalamanTas:
    HalamanDialog "Tas numpuk nih. ", "Angka kanan atas", $FE, CallbackTas
    HalamanDialog "itu jumlah item ", "terpilih. Maks99", $FF, CallbackTas
    HalamanDialog "Tas sudah penuh.", "Jumlahnya 99 nih", $FE, CallbackTas
    HalamanDialog "Pakai dulu aja  ", "baru beli lagi. ", $FF, CallbackTas
CallbackTas:
    ret
ENDC

; =====================================================================
; Fitur 3: Festival Bunga 15 Semi (bank 23 padding $7DD2).
; =====================================================================
IF DEF(FITUR_FESTIVAL)
SECTION "fitur_festival_pesan", ROM0[$3421 + 102 * 3]
    dw HalamanFestival
    db BANK(HalamanFestival)

SECTION "fitur_festival", ROMX[$7DD2], BANK[23]
    jp FestivalAppend
    jp FestivalVBlank

; Append: sprite bunga di titik plaza (120,120) mode 8 pada
; hari festival. Posisi layar pola NPC kota tahap 6.
FestivalAppend:
    jp FestivalSprite       ; bunga lewat shadow OAM append

FestivalSprite:
    push af
    push bc
    push de
    push hl
    call CekHariFestival
    jp nz, .selesai
    ld a, [PEMAIN_X + 1]
    or a
    jp nz, .selesai
    ld a, [PEMAIN_Y + 1]
    or a
    jp nz, .selesai
    ld a, 120
    ld b, a
    ld a, [PEMAIN_X]
    ld c, a
    ld a, b
    sub c
    ld d, a
    cp 96
    jr c, .dx_ok
    cp 160
    jr c, .selesai
.dx_ok:
    ld a, [PEMAIN_LAYAR_X]
    add a, d
    ld d, a
    cp 169
    jr nc, .selesai
    ld a, 120
    ld b, a
    ld a, [PEMAIN_Y]
    ld c, a
    ld a, b
    sub c
    ld e, a
    cp 96
    jr c, .dy_ok
    cp 160
    jr c, .selesai
.dy_ok:
    ld a, [PEMAIN_LAYAR_Y]
    sub 8
    add a, e
    ld e, a
    cp 161
    jr nc, .selesai
    ; Tulis shadow OAM sesudah sprite game/kota (append),
    ; majukan OAM_TERPAKAI supaya tidak ditimpa ClearOamTail.
    ldh a, [OAM_TERPAKAI]
    cp 149
    jr nc, .selesai         ; OAM hampir penuh
    ld l, a
    ld h, HIGH(SHADOW_OAM)
    ld b, 3                 ; tiga bunga berjajar
.bunga:
    ld a, e
    ld [hl+], a
    ld a, d
    ld [hl+], a
    ld a, [FLAG_CGB]
    or a
    jr z, .tile_dmg
    ld a, [FLAG_MOD_TAHAP6]
    cp 1
    ld a, $D7               ; tile hati tahap 6 jadi bunga
    jr z, .tile
    ld a, $DB               ; tile bunga sendiri
    jr .tile
.tile_dmg:
    ld a, [FLAG_MOD_TAHAP6]
    cp 1
    ld a, $DD
    jr z, .tile
    ld a, $81
.tile:
    ld [hl+], a
    ld a, [FLAG_CGB]
    or a
    ld a, $00
    jr z, .attr
    ld a, $0E
.attr:
    ld [hl+], a
    ld a, d
    add a, 8
    ld d, a
    dec b
    jr nz, .bunga
    ld a, l
    ldh [OAM_TERPAKAI], a
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; Z bila mode 8, musim Semi (0), tanggal 15, jam 09-17.
CekHariFestival:
    ld a, [MODE_GAME]
    cp 8
    ret nz
    push bc
    ld a, $0A
    ld [$0000], a
    xor a
    ld [$4000], a
    ld a, [MUSIM_SRAM]
    or a
    jr nz, .bukan
    ld a, [TANGGAL_SRAM]
    cp 14                   ; tanggal 15
    jr nz, .bukan
    ld a, [JAM_SRAM]
    cp 9
    jr c, .bukan
    cp 18
    jr nc, .bukan
    xor a                   ; Z = hari festival
    pop bc
    ret
.bukan:
    ld a, 1
    or a                    ; NZ
    pop bc
    ret

; VBlank: refresh tile bunga, sambutan sekali setahun saat
; masuk titik festival, A di dekat titik = hadiah benih
; lobak sekali setahun (stok $B8D2 +1, batas 99).
FestivalVBlank:
    push af
    push bc
    push de
    push hl
    call RefreshTileBunga
    call FestivalCekDialog
    pop hl
    pop de
    pop bc
    pop af
    ret

; VBlank: sambutan sekali setahun + A hadiah. Hook append
; tidak jalan tiap frame di mode 8 asli, jadi festival
; (dialog + sprite bunga) dikerjakan dari VBlank.
FestivalCekDialog:
    call CekHariFestival
    jr nz, .selesai
    ld a, [DIALOG_ID]
    cp $FF
    jr nz, .selesai
    ld a, [DIALOG_AKTIF]
    or a
    jr nz, .selesai
    ; Sambutan sekali setahun (cap tahun+1 di $BA92).
    ld a, [TAHUN_SRAM]
    inc a
    ld b, a
    ld a, [$BA92]
    cp b
    jr z, .cek_a
    ld a, b
    ld [$BA92], a
    ld de, 0
    call TampilDialogFestival
    jr .selesai
.cek_a:
    ldh a, [TOMBOL_BARU]
    bit 0, a                ; A baru ditekan
    jr z, .selesai
    call DekatTitikFestival
    jr nz, .selesai
    ld a, [TAHUN_SRAM]
    inc a
    ld b, a
    ld a, [$BA91]
    cp b
    ld de, 2 * 86           ; sudah klaim tahun ini
    jr z, .tampil
    ld a, [$B8D2]           ; stok benih lobak
    cp 99
    ld de, 3 * 86           ; stok penuh, klaim tidak hangus
    jr nc, .tampil
    inc a
    ld [$B8D2], a
    ld a, 1
    ld [$B8B5], a           ; flag punya benih lobak
    ld a, b
    ld [$BA91], a
    ld de, 1 * 86           ; hadiah diterima
.tampil:
    call TampilDialogFestival
.selesai:
    ret                     ; register pemanggil VBlank

; Z bila pemain dalam kotak 40x40 di sekitar titik (120,120).
DekatTitikFestival:
    ld a, [PEMAIN_X + 1]
    or a
    jr nz, .jauh
    ld a, [PEMAIN_Y + 1]
    or a
    jr nz, .jauh
    ld a, [PEMAIN_X]
    sub 100
    cp 41
    jr nc, .jauh
    ld a, [PEMAIN_Y]
    sub 100
    cp 41
    jr nc, .jauh
    xor a
    ret
.jauh:
    ld a, 1
    or a
    ret

TampilDialogFestival:
    ld a, e
    ld [DIALOG_OFFSET], a
    ld a, d
    ld [DIALOG_OFFSET + 1], a
    xor a
    ld [DIALOG_POS], a
    ld a, 102
    call $3F52
    ld a, $00
    call $1658
    ret

; Refresh tile bunga frame ganjil 61/63. Dilewati bila tahap
; 6 terpasang (tile hati $D7/$DD dipakai ulang, slot itu
; milik refresh hati tahap 6 di kota).
RefreshTileBunga:
    ld a, [FLAG_MOD_TAHAP6]
    cp 1
    ret z
    ld a, [FRAME_CTR]
    and 63
    cp 61
    jr z, .potongan0
    cp 63
    ret nz
    ld c, 8
    jr .salin
.potongan0:
    ld c, 0
.salin:
    ld hl, TileBunga
    ld a, c
    rst $38
    ld a, [FLAG_CGB]
    or a
    jr z, .dmg
    ld a, c
    add a, $B0
    ld e, a
    ld d, $8D               ; $8DB0 tile $DB VRAM bank 1
    ld a, 1
    ldh [$FF4F], a
    jr .tulis
.dmg:
    ld a, c
    add a, $10
    ld e, a
    ld d, $88               ; $8810 tile $81 DMG
.tulis:
    REPT 8
        ld a, [hl+]
        ld [de], a
        inc de
    ENDR
    xor a
    ldh [$FF4F], a
    ret
TileBunga:
    db %00111100, %00111100
    db %01111110, %01111110
    db %01111110, %01111110
    db %00111100, %00111100
    db %00011000, %00011000
    db %00011000, %00011000
    db %00111100, %00111100
    db %00000000, %00000000

SECTION "fitur_festival_dialog", ROMX[$7E4D], BANK[55]
HalamanFestival:
    HalamanDialog "Festival Bunga! ", "Hari ini tanggal", $FE, CallbackFestival
    HalamanDialog "15 Semi. Mampir ", "ke plaza ya.    ", $FF, CallbackFestival
    HalamanDialog "Ini hadiah buat ", "kamu. Benih     ", $FE, CallbackFestival
    HalamanDialog "lobak 1 kantong.", "Selamat ya.     ", $FF, CallbackFestival
    HalamanDialog "Hadiah tahun ini", "sudah kamu ambil", $FE, CallbackFestival
    HalamanDialog "Sampai ketemu   ", "tahun depan ya. ", $FF, CallbackFestival
    HalamanDialog "Stok lobakmu    ", "penuh nih.      ", $FE, CallbackFestival
    HalamanDialog "Kosongkan dulu  ", "baru ambil ya.  ", $FF, CallbackFestival
CallbackFestival:
    ret
ENDC

; =====================================================================
; Fitur 4: snapshot peternak (bank 27 padding $7D73).
; =====================================================================
IF DEF(FITUR_SNAPSHOT)
SECTION "fitur_snapshot_pesan", ROM0[$3421 + 103 * 3]
    dw HalamanSnapshot
    db BANK(HalamanSnapshot)

SECTION "fitur_snapshot", ROMX[$7D73], BANK[27]
    jp SnapshotAppend
    jp SnapshotVBlank

SnapshotVBlank:
    ret                     ; snapshot kerja append saja

; START+Atas simpan, START+Bawah muat, mode lokasi 1-12,
; dialog kosong. Cooldown 60 frame sesudah simpan/muat.
; Dari append: dialog + salin 512 byte tidak aman di VBlank.
SnapshotAppend:
    push af
    push bc
    push de
    push hl
    ld a, [SESI_FITUR + 5]
    or a
    jr z, .cek_tombol
    dec a
    ld [SESI_FITUR + 5], a
    jr .selesai
.cek_tombol:
    ld a, [MODE_GAME]
    cp 1
    jr c, .selesai
    cp 13
    jr nc, .selesai
    ld a, [DIALOG_ID]
    cp $FF
    jr nz, .selesai
    ld a, [DIALOG_AKTIF]
    or a
    jr nz, .selesai
    ldh a, [TOMBOL_BARU]
    bit 3, a                ; START baru ditekan (SELECT = status)
    jr z, .selesai
    ldh a, [TOMBOL_TAHAN]
    bit 6, a                ; Atas ditahan = simpan
    jr nz, .simpan
    bit 7, a                ; Bawah ditahan = muat
    jr nz, .muat
    jr .selesai
.simpan:
    call KembalikanSlotSnapshot
    call SimpanSnapshot
    ld de, 0
    jr .dialog
.muat:
    call KembalikanSlotSnapshot
    call MuatSnapshot      ; carry = gagal
    ld de, 86
    jr nc, .dialog
    ld de, 2 * 86
.dialog:
    ld a, 60
    ld [SESI_FITUR + 5], a
    ld a, e
    ld [DIALOG_OFFSET], a
    ld a, d
    ld [DIALOG_OFFSET + 1], a
    xor a
    ld [DIALOG_POS], a
    ld a, 103
    call $3F52
    ld a, $00
    call $1658
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; Batalkan ganti slot bawaan START (slot mundur satu).
KembalikanSlotSnapshot:
    ld a, $0A
    ld [$0000], a
    xor a
    ld [$4000], a
    ld a, [INV_PILIH]
    dec a
    cp $FF
    jr nz, .simpan_slot
    ld a, 2
.simpan_slot:
    ld [INV_PILIH], a
    ret

; Salin SRAM $B880-$BA97 (termasuk hati, keluarga nikah,
; cap fitur, jumlah tas) -> $BC00-$BE17, pemain $C600-$C61F
; -> $BE28-$BE47, header mode/tanggal/magic/checksum $BE48.
SimpanSnapshot:
    ld a, $0A
    ld [$0000], a
    xor a
    ld [$4000], a
    ld hl, $B880
    ld de, $BC00
    ld bc, 536
    call SalinBc
    ld hl, $C600
    ld de, $BE28
    ld bc, 32
    call SalinBc
    xor a
    ld hl, $BE18
    ld b, 16
.nolkan_celah:
    ld [hl+], a
    dec b
    jr nz, .nolkan_celah
    ld a, [MODE_GAME]
    ld [$BE48], a
    ld a, [TAHUN_SRAM]
    ld [$BE4C], a
    ld a, [MUSIM_SRAM]
    ld [$BE4D], a
    ld a, [TANGGAL_SRAM]
    ld [$BE4E], a
    call ChecksumSnapshot
    ld a, e
    ld [$BE49], a
    ld a, d
    ld [$BE4A], a
    ld a, $5A
    ld [$BE4B], a
    ret

; Muat bila magic + mode sama + checksum cocok, selain itu
; carry. Grid ladang dan entitas selain pemain tidak diubah.
MuatSnapshot:
    ld a, $0A
    ld [$0000], a
    xor a
    ld [$4000], a
    ld a, [$BE4B]
    cp $5A
    jr nz, .gagal
    ld a, [$BE48]
    ld b, a
    ld a, [MODE_GAME]
    cp b
    jr nz, .gagal
    call ChecksumSnapshot
    ld a, [$BE49]
    cp e
    jr nz, .gagal
    ld a, [$BE4A]
    cp d
    jr nz, .gagal
    ld hl, $BC00
    ld de, $B880
    ld bc, 536
    call SalinBc
    ld hl, $BE28
    ld de, $C600
    ld bc, 32
    call SalinBc
    or a                    ; carry bersih = berhasil
    ret
.gagal:
    scf
    ret

; DE = jumlah 16-bit byte snapshot $BC00-$BE47.
ChecksumSnapshot:
    ld hl, $BC00
    ld bc, 536 + 16 + 32
    ld de, 0
.loop:
    ld a, [hl+]
    add a, e
    ld e, a
    jr nc, .lanjut
    inc d
.lanjut:
    dec bc
    ld a, b
    or c
    jr nz, .loop
    ret

; Salin BC byte HL -> DE.
SalinBc:
    ld a, [hl+]
    ld [de], a
    inc de
    dec bc
    ld a, b
    or c
    jr nz, SalinBc
    ret

HalamanSnapshot:
    HalamanDialog "Snapshot        ", "tersimpan ya.   ", $FE, CallbackSnapshot
    HalamanDialog "START Bawah     ", "buat memuatnya. ", $FF, CallbackSnapshot
    HalamanDialog "Snapshot dimuat.", "Keadaan peternak", $FE, CallbackSnapshot
    HalamanDialog "balik seperti   ", "saat disimpan.  ", $FF, CallbackSnapshot
    HalamanDialog "Snapshot gagal. ", "Belum ada data  ", $FE, CallbackSnapshot
    HalamanDialog "atau beda tempat", "Coba di sini ya.", $FF, CallbackSnapshot
CallbackSnapshot:
    ret
ENDC


; =====================================================================
; Readable berikutnya (fondasi byte-identical, bukan mod):
; dua fungsi traversal yang sebelumnya masih db di blok
; bernama tahap 5. Byte hasil rakitan identik ROM asli, jadi
; bagian ini tidak mengubah IPS fitur sama sekali. Integrasi
; nanti memindahkannya ke banks_readable.asm. Label bank 0
; di bawah hanya EQU alamat, bukan salinan kode.
; =====================================================================
DEF WaitVramSafeD EQU $0da9
DEF GetFarTablePtr3D EQU $0a47
DEF LcdOffWaitVBlankD EQU $225a
DEF ApplyLcdcD EQU $2273
DEF MemsetZeroD EQU $2282
DEF SgbSendPacketD EQU $23e9
DEF DelayLoopD EQU $2424
DEF SgbLoadBorderD EQU $24ea

; Langkah fade palet: hitung mundur [$cb4e], tabel kecerahan $70d4-$714b ke [$c0a3-$c0a5] (DMG) atau palet CGB $dd02/$dd42 (CGB).
SECTION "readable_d_b15_714c", ROMX[$714c], BANK[15]
FadePaletteStep:
    ld a, [$cd23]                ; 15:$714c
    or a                         ; 15:$714f
    jr z, .L7159                 ; 15:$7150
    ld a, [$c0bb]                ; 15:$7152
    or a                         ; 15:$7155
    jp nz, .L71cf                ; 15:$7156
.L7159:
    ld a, [$dd00]                ; 15:$7159
    ld b, a                      ; 15:$715c
    ld a, [$cb4e]                ; 15:$715d
    or a                         ; 15:$7160
    ret z                        ; 15:$7161
    bit 0, b                     ; 15:$7162
    jr z, .L716f                 ; 15:$7164
    cp $1d                       ; 15:$7166
    jr nz, .L716f                ; 15:$7168
    ld a, $0d                    ; 15:$716a
    ld [$cb4e], a                ; 15:$716c
.L716f:
    ld a, [$c0a7]                ; 15:$716f
    cp $01                       ; 15:$7172
    jr nz, .L7197                ; 15:$7174
    ld a, [$b882]                ; 15:$7176
    cp $06                       ; 15:$7179
    jr c, .L7184                 ; 15:$717b
    ld a, [$b882]                ; 15:$717d
    cp $12                       ; 15:$7180
    jr c, .L7197                 ; 15:$7182
.L7184:
    ld hl, $712e                 ; 15:$7184
    ld a, [$cb4e]                ; 15:$7187
    add a, l                     ; 15:$718a
    ld l, a                      ; 15:$718b
    ld a, $00                    ; 15:$718c
    adc a, h                     ; 15:$718e
    ld h, a                      ; 15:$718f
    ld a, [hl]                   ; 15:$7190
    ld hl, $c0a3                 ; 15:$7191
    ld [hl], a                   ; 15:$7194
    jr .L71a8                    ; 15:$7195
.L7197:
    ld hl, $70d4                 ; 15:$7197
    ld a, [$cb4e]                ; 15:$719a
    add a, l                     ; 15:$719d
    ld l, a                      ; 15:$719e
    ld a, $00                    ; 15:$719f
    adc a, h                     ; 15:$71a1
    ld h, a                      ; 15:$71a2
    ld a, [hl]                   ; 15:$71a3
    ld hl, $c0a3                 ; 15:$71a4
    ld [hl], a                   ; 15:$71a7
.L71a8:
    ld hl, $70f2                 ; 15:$71a8
    ld a, [$cb4e]                ; 15:$71ab
    add a, l                     ; 15:$71ae
    ld l, a                      ; 15:$71af
    ld a, $00                    ; 15:$71b0
    adc a, h                     ; 15:$71b2
    ld h, a                      ; 15:$71b3
    ld a, [hl]                   ; 15:$71b4
    ld hl, $c0a4                 ; 15:$71b5
    ld [hl], a                   ; 15:$71b8
    ld hl, $7110                 ; 15:$71b9
    ld a, [$cb4e]                ; 15:$71bc
    add a, l                     ; 15:$71bf
    ld l, a                      ; 15:$71c0
    ld a, $00                    ; 15:$71c1
    adc a, h                     ; 15:$71c3
    ld h, a                      ; 15:$71c4
    ld a, [hl]                   ; 15:$71c5
    ld hl, $c0a5                 ; 15:$71c6
    ld [hl], a                   ; 15:$71c9
    ld hl, $cb4e                 ; 15:$71ca
    dec [hl]                     ; 15:$71cd
    ret                          ; 15:$71ce
.L71cf:
    ld a, [$cb4e]                ; 15:$71cf
    or a                         ; 15:$71d2
    ret z                        ; 15:$71d3
    cp $09                       ; 15:$71d4
    jr c, .L71e1                 ; 15:$71d6
    ld a, $08                    ; 15:$71d8
    ld [$cb4e], a                ; 15:$71da
    xor a                        ; 15:$71dd
    ld [$cd22], a                ; 15:$71de
.L71e1:
    ld a, [$cd22]                ; 15:$71e1
    inc a                        ; 15:$71e4
    ld [$cd22], a                ; 15:$71e5
    cp $04                       ; 15:$71e8
    ret c                        ; 15:$71ea
    xor a                        ; 15:$71eb
    ld [$cd22], a                ; 15:$71ec
    ld a, [$cb4e]                ; 15:$71ef
    dec a                        ; 15:$71f2
    ld [$cb4e], a                ; 15:$71f3
    jr z, .L7259                 ; 15:$71f6
    add a, a                     ; 15:$71f8
    add a, a                     ; 15:$71f9
    ld c, a                      ; 15:$71fa
    ld b, $00                    ; 15:$71fb
    sla c                        ; 15:$71fd
    rl b                         ; 15:$71ff
    sla c                        ; 15:$7201
    rl b                         ; 15:$7203
    sla c                        ; 15:$7205
    rl b                         ; 15:$7207
    sla c                        ; 15:$7209
    rl b                         ; 15:$720b
    sla c                        ; 15:$720d
    rl b                         ; 15:$720f
    push af                      ; 15:$7211
    sla a                        ; 15:$7212
    sla a                        ; 15:$7214
    or b                         ; 15:$7216
    ld b, a                      ; 15:$7217
    pop af                       ; 15:$7218
    or c                         ; 15:$7219
    ld c, a                      ; 15:$721a
    ld hl, $dd02                 ; 15:$721b
    push bc                      ; 15:$721e
    pop de                       ; 15:$721f
    di                           ; 15:$7220
    call WaitVramSafeD           ; 15:$7221
    ld c, $68                    ; 15:$7224
    ld a, $80                    ; 15:$7226
    ldh [c], a                   ; 15:$7228
    ei                           ; 15:$7229
    ld b, $20                    ; 15:$722a
    inc c                        ; 15:$722c
.L722d:
    di                           ; 15:$722d
    call WaitVramSafeD           ; 15:$722e
    ld a, [hl+]                  ; 15:$7231
    or e                         ; 15:$7232
    ldh [c], a                   ; 15:$7233
    ld a, [hl+]                  ; 15:$7234
    or d                         ; 15:$7235
    ldh [c], a                   ; 15:$7236
    ei                           ; 15:$7237
    dec b                        ; 15:$7238
    jr nz, .L722d                ; 15:$7239
    inc c                        ; 15:$723b
    ld hl, $dd42                 ; 15:$723c
    di                           ; 15:$723f
    call WaitVramSafeD           ; 15:$7240
    ld a, $80                    ; 15:$7243
    ldh [c], a                   ; 15:$7245
    ei                           ; 15:$7246
    ld b, $20                    ; 15:$7247
    inc c                        ; 15:$7249
.L724a:
    di                           ; 15:$724a
    call WaitVramSafeD           ; 15:$724b
    ld a, [hl+]                  ; 15:$724e
    or e                         ; 15:$724f
    ldh [c], a                   ; 15:$7250
    ld a, [hl+]                  ; 15:$7251
    or d                         ; 15:$7252
    ldh [c], a                   ; 15:$7253
    ei                           ; 15:$7254
    dec b                        ; 15:$7255
    jr nz, .L724a                ; 15:$7256
    ret                          ; 15:$7258
.L7259:
    ld hl, $dd02                 ; 15:$7259
    call $039b                   ; 15:$725c
    ld hl, $dd42                 ; 15:$725f
    call $03ab                   ; 15:$7262
    ret                          ; 15:$7265

; Refresh border SGB: bila [$dd00], nolkan palet, bersihkan tilemap, muat data border $79f9/$7ad9 menurut mode.
SECTION "readable_d_b07_787a", ROMX[$787a], BANK[7]
SgbBorderRefresh:
    ld a, [$dd00]                ; 07:$787a
    or a                         ; 07:$787d
    ret z                        ; 07:$787e
    xor a                        ; 07:$787f
    ldh [$ff47], a               ; 07:$7880
    ldh [$ff48], a               ; 07:$7882
    ldh [$ff49], a               ; 07:$7884
    ld hl, $9000                 ; 07:$7886
    ld bc, $0010                 ; 07:$7889
    call MemsetZeroD             ; 07:$788c
    ld hl, $9800                 ; 07:$788f
    ld bc, $0400                 ; 07:$7892
    ld a, $83                    ; 07:$7895
    ld [$c0a2], a                ; 07:$7897
    call MemsetZeroD             ; 07:$789a
    call ApplyLcdcD                   ; 07:$789d
    call DelayLoopD              ; 07:$78a0
    call LcdOffWaitVBlankD                   ; 07:$78a3
    ld hl, $79f9                 ; 07:$78a6
    call SgbSendPacketD                   ; 07:$78a9
    call DelayLoopD              ; 07:$78ac
    ld hl, $7ad9                 ; 07:$78af
    ld a, [$c0a7]                ; 07:$78b2
    cp $01                       ; 07:$78b5
    jr z, .L78c5                 ; 07:$78b7
    cp $07                       ; 07:$78b9
    jr z, .L78c5                 ; 07:$78bb
    cp $0f                       ; 07:$78bd
    jr z, .L78c5                 ; 07:$78bf
    cp $25                       ; 07:$78c1
    jr nz, .L78cb                ; 07:$78c3
.L78c5:
    ld hl, $7bd5                 ; 07:$78c5
    ld a, [$b884]                ; 07:$78c8
.L78cb:
    ld c, l                      ; 07:$78cb
    ld b, h                      ; 07:$78cc
    ld l, a                      ; 07:$78cd
    ld h, $00                    ; 07:$78ce
    add hl, hl                   ; 07:$78d0
    ld d, h                      ; 07:$78d1
    ld e, l                      ; 07:$78d2
    add hl, hl                   ; 07:$78d3
    add hl, de                   ; 07:$78d4
    add hl, bc                   ; 07:$78d5
    ld de, $c0aa                 ; 07:$78d6
    ld a, $51                    ; 07:$78d9
    ld [de], a                   ; 07:$78db
    inc de                       ; 07:$78dc
    ld b, $04                    ; 07:$78dd
.L78df:
    ld a, [hl+]                  ; 07:$78df
    ld [de], a                   ; 07:$78e0
    inc de                       ; 07:$78e1
    xor a                        ; 07:$78e2
    ld [de], a                   ; 07:$78e3
    inc de                       ; 07:$78e4
    dec b                        ; 07:$78e5
    jr nz, .L78df                ; 07:$78e6
    ld a, [hl+]                  ; 07:$78e8
    set 7, a                     ; 07:$78e9
    ld [de], a                   ; 07:$78eb
    inc de                       ; 07:$78ec
    ld b, $06                    ; 07:$78ed
    xor a                        ; 07:$78ef
.L78f0:
    ld [de], a                   ; 07:$78f0
    inc de                       ; 07:$78f1
    dec b                        ; 07:$78f2
    jr nz, .L78f0                ; 07:$78f3
    push hl                      ; 07:$78f5
    ld hl, $c0aa                 ; 07:$78f6
    call SgbSendPacketD                   ; 07:$78f9
    call DelayLoopD              ; 07:$78fc
    pop hl                       ; 07:$78ff
    ld a, [$c0a7]                ; 07:$7900
    cp $20                       ; 07:$7903
    jr z, .L7983                 ; 07:$7905
    ld a, [$cb50]                ; 07:$7907
    cp $20                       ; 07:$790a
    jr z, .L7983                 ; 07:$790c
    ld b, [hl]                   ; 07:$790e
    ld a, [$dd01]                ; 07:$790f
    cp b                         ; 07:$7912
    jp z, .L79cc                 ; 07:$7913
    ld a, b                      ; 07:$7916
    ld [$dd01], a                ; 07:$7917
    push af                      ; 07:$791a
    push bc                      ; 07:$791b
    xor a                        ; 07:$791c
    ldh [$ff47], a               ; 07:$791d
    ldh [$ff48], a               ; 07:$791f
    ldh [$ff49], a               ; 07:$7921
    ld hl, $9000                 ; 07:$7923
    ld bc, $0010                 ; 07:$7926
    call MemsetZeroD             ; 07:$7929
    ld hl, $9800                 ; 07:$792c
    ld bc, $0400                 ; 07:$792f
    ld a, $83                    ; 07:$7932
    ld [$c0a2], a                ; 07:$7934
    call MemsetZeroD             ; 07:$7937
    call ApplyLcdcD                   ; 07:$793a
    call DelayLoopD              ; 07:$793d
    call LcdOffWaitVBlankD                   ; 07:$7940
    ld hl, $79f9                 ; 07:$7943
    call SgbSendPacketD                   ; 07:$7946
    call DelayLoopD              ; 07:$7949
    pop bc                       ; 07:$794c
    pop af                       ; 07:$794d
    add a, a                     ; 07:$794e
    add a, b                     ; 07:$794f
    ld hl, $7bed                 ; 07:$7950
    call GetFarTablePtr3D                   ; 07:$7953
    ld de, $7a29                 ; 07:$7956
    call SgbLoadBorderD                   ; 07:$7959
    ld a, [$dd01]                ; 07:$795c
    ld b, a                      ; 07:$795f
    add a, a                     ; 07:$7960
    add a, b                     ; 07:$7961
    inc a                        ; 07:$7962
    ld hl, $7bed                 ; 07:$7963
    call GetFarTablePtr3D                   ; 07:$7966
    ld de, $7a39                 ; 07:$7969
    call SgbLoadBorderD                   ; 07:$796c
    ld a, [$dd01]                ; 07:$796f
    ld b, a                      ; 07:$7972
    add a, a                     ; 07:$7973
    add a, b                     ; 07:$7974
    inc a                        ; 07:$7975
    inc a                        ; 07:$7976
    ld hl, $7bed                 ; 07:$7977
    call GetFarTablePtr3D                   ; 07:$797a
    ld de, $7a49                 ; 07:$797d
    call SgbLoadBorderD                   ; 07:$7980
.L7983:
    call LcdOffWaitVBlankD                   ; 07:$7983
    ld hl, $9000                 ; 07:$7986
    ld bc, $0010                 ; 07:$7989
    call MemsetZeroD             ; 07:$798c
    ld hl, $9800                 ; 07:$798f
    ld bc, $0400                 ; 07:$7992
    call MemsetZeroD             ; 07:$7995
    xor a                        ; 07:$7998
    ldh [$ff47], a               ; 07:$7999
    ldh [$ff48], a               ; 07:$799b
    ldh [$ff49], a               ; 07:$799d
    call ApplyLcdcD                   ; 07:$799f
    call DelayLoopD              ; 07:$79a2
    call LcdOffWaitVBlankD                   ; 07:$79a5
    ld hl, $7a19                 ; 07:$79a8
    call SgbSendPacketD                   ; 07:$79ab
    call DelayLoopD              ; 07:$79ae
    call DelayLoopD              ; 07:$79b1
    call DelayLoopD              ; 07:$79b4
    call DelayLoopD              ; 07:$79b7
    ld hl, $79f9                 ; 07:$79ba
    call SgbSendPacketD                   ; 07:$79bd
    call DelayLoopD              ; 07:$79c0
    call DelayLoopD              ; 07:$79c3
    call DelayLoopD              ; 07:$79c6
    call DelayLoopD              ; 07:$79c9
.L79cc:
    ret                          ; 07:$79cc

