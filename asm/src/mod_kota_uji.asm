; Mod kota uji tahap 5 jalur B — Harvest Moon GBC (USA).
;
; Isi kode patch Kota Uji (data tilemap/grid ada di builder
; tools/build_patch_kota_uji.py):
; 1. Hook/trampoline sama persis mod HUD/NPC (pelajaran LY144:
;    append sprite sesudah ModeVBlankDispatch, kerja VRAM/dialog
;    di hook SoundUpdate sesudah DMA + upload game). Dispatcher
;    bank 9 versi superset: HUD (flag $00F1), NPC farm ($00F2),
;    kota ($00F3). Launcher menerapkan kota TERAKHIR, jadi
;    dispatcher superset ini yang menang; IPS manual juga harus
;    kota terakhir supaya NPC kota tidak mati tertimpa
;    dispatcher lama HUD/NPC.
; 2. District barat mode 11 + interior kedai mode 12 dibuka:
;    panggilan soil ladang Peri (grid $67F8/$6793 dan cap
;    tilemap $750A/$74A5, sisi CGB bank 14 + DMG bank 46) di-NOP
;    di setup kedua mode. Tanpa ini sel bebas jadi tanah solid
;    dan pemain terkunci (hambatan tahap 4).
; 3. Spawn balik pusat dari interior: asal interior memberi
;    $CC7A=4 yang tidak ada di tabel spawn/scroll mode 8 asli
;    (hanya 0..3, indeks 4 membaca sampah). Handler kecil di
;    bekas fungsi soil yang sudah mati menambah spawn di depan
;    pintu kedai (72,72); asal lain memakai tabel asli persis.
; 4. NPC kota pertama: Sari, diam di interior kedai mode 12
;    (168,104), 6 sprite 16x24 bentuk sprite redesain pemilik
;    dengan palet OBJ 5 teal (bentuk sama NPC farm, warna beda;
;    sprite unik menyusul). Dialog Indonesia 2 varian bergilir
;    lewat id pesan 84 (entri placeholder kosong di tabel pesan,
;    tidak bentrok id 11 NPC farm). Tanpa hati/jadwal dulu.
;
; Tile sprite: CGB VRAM bank 1 $D0-$D5 palet OBJ 5 (sama tile
; NPC farm; refresh kota dilewati bila mod NPC farm terpasang
; karena mod itu sudah menyegarkannya di semua mode CGB, supaya
; total tulis VRAM tetap 8 byte/frame). DMG tile celah
; $CA-$CD/$DA-$DB seperti NPC farm, refresh hanya mode kota.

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
DEF TOMBOL_BARU  EQU $FF8B
DEF FLAG_MOD_HUD EQU $00F1
DEF FLAG_MOD_NPC EQU $00F2
DEF FLAG_MOD_KOTA EQU $00F3
DEF PESAN_KOTA   EQU 84      ; entri placeholder kosong tabel pesan
DEF SARI_X       EQU 168
DEF SARI_Y       EQU 104
DEF MAGIC_KOTA   EQU $CEF3   ; WRAM: magic penghitung dialog kota
DEF HITUNG_KOTA  EQU $CEF4   ; WRAM: penghitung interaksi kota
DEF TILE_IDX_KOTA EQU $CEF5  ; WRAM: indeks tile sprite kota

; --- Hook + trampoline (identik mod HUD/NPC) ---
SECTION "kota_hook_append", ROM0[$0529]
    call ModTrampolineAppend
SECTION "kota_hook_vblank", ROM0[$04F6]
    call ModTrampolineVBlank
SECTION "kota_trampoline_append", ROM0[$00E4]
ModTrampolineAppend:
    call $056C              ; ModeVBlankDispatch asli
    ld hl, ModDispatcherAppend
    ld a, BANK(ModDispatcherAppend)
    jp $217F
SECTION "kota_trampoline_vblank", ROM0[$3FE6]
ModTrampolineVBlank:
    push hl
    ld hl, ModDispatcherVBlank
    ld a, BANK(ModDispatcherVBlank)
    call $217F
    pop hl
    jp $263A                ; SoundUpdate asli
SECTION "kota_flag", ROM0[$00F3]
    db 1                    ; FLAG_MOD_KOTA

; --- Dispatcher superset bank 9 (HUD + NPC farm + kota) ---
SECTION "kota_dispatcher", ROMX[$7600], BANK[9]
ModDispatcherAppend:
    ld a, [FLAG_MOD_HUD]
    cp 1
    jr nz, .cek_npc
    ld hl, $7200
    ld a, 32
    call $217F
.cek_npc:
    ld a, [FLAG_MOD_NPC]
    cp 1
    jr nz, .cek_kota
    ld hl, $7600
    ld a, 41
    call $217F
.cek_kota:
    ld a, [FLAG_MOD_KOTA]
    cp 1
    ret nz
    ld hl, $7900
    ld a, 15
    jp $217F
ModDispatcherVBlank:
    ld a, [FLAG_MOD_HUD]
    cp 1
    jr nz, .cek_npc
    ld hl, $7400
    ld a, 32
    call $217F
.cek_npc:
    ld a, [FLAG_MOD_NPC]
    cp 1
    jr nz, .cek_kota
    ld hl, $7700
    ld a, 41
    call $217F
.cek_kota:
    ld a, [FLAG_MOD_KOTA]
    cp 1
    ret nz
    ld hl, $7A00
    ld a, 15
    jp $217F

; --- Entri tabel pesan id 84 dialihkan ke dialog kota ---
SECTION "kota_tabel_pesan", ROM0[$3421 + 84 * 3]
    dw HalamanDialogKota
    db BANK(HalamanDialogKota)

; --- NOP panggilan soil ladang Peri, mode 11 + 12 ---
; CGB bank 14: setup mode 11 call $217F di $6260 (grid) dan
; $6268 (cap tilemap); mode 12 di $6766 dan $676E.
SECTION "kota_nop_soil11_cgb_grid", ROMX[$6260], BANK[14]
    nop
    nop
    nop
SECTION "kota_nop_soil11_cgb_cap", ROMX[$6268], BANK[14]
    nop
    nop
    nop
SECTION "kota_nop_soil12_cgb_grid", ROMX[$6766], BANK[14]
    nop
    nop
    nop
SECTION "kota_nop_soil12_cgb_cap", ROMX[$676E], BANK[14]
    nop
    nop
    nop
; DMG bank 46: mode 11 $6208/$6210, mode 12 $6701/$6709.
SECTION "kota_nop_soil11_dmg_grid", ROMX[$6208], BANK[46]
    nop
    nop
    nop
SECTION "kota_nop_soil11_dmg_cap", ROMX[$6210], BANK[46]
    nop
    nop
    nop
SECTION "kota_nop_soil12_dmg_grid", ROMX[$6701], BANK[46]
    nop
    nop
    nop
SECTION "kota_nop_soil12_dmg_cap", ROMX[$6709], BANK[46]
    nop
    nop
    nop

; --- Spawn/scroll balik pusat dari interior ($CC7A=4), CGB ---
SECTION "kota_spawn_jp_cgb", ROMX[$5142], BANK[14]
    jp SpawnKotaCgb
SECTION "kota_scroll_jp_cgb", ROMX[$517B], BANK[14]
    jp ScrollKotaCgb
SECTION "kota_spawn_handler_cgb", ROMX[$67F8], BANK[14]
SpawnKotaCgb:
    ld a, [$CC7A]
    cp 4
    jr nz, .asli
    ld hl, RecordKeluarKedaiCgb
    jp $514B                ; salin record ke struct pemain
.asli:
    ld hl, $51AB            ; tabel spawn asli mode 8
    ld a, [$CC7A]
    call $0A3E
    jp $514B
ScrollKotaCgb:
    ld a, [$CC7A]
    cp 4
    jr nz, .asli
    ld a, $08
    ldh [$FF93], a
    xor a
    ldh [$FF91], a
    ret
.asli:
    ld a, [$CC7A]
    rst $00
    dw $5187, $5190, $5199, $51A2
RecordKeluarKedaiCgb:
    db $01, $00, $FF, $00, $00, $08
    dw 72, 72               ; posisi dunia depan pintu kedai
    db 64, 72, $00, $00     ; jangkar OAM, hadap selatan
    db $01, $00

; --- Spawn/scroll balik pusat dari interior ($CC7A=4), DMG ---
SECTION "kota_spawn_jp_dmg", ROMX[$511F], BANK[46]
    jp SpawnKotaDmg
SECTION "kota_scroll_jp_dmg", ROMX[$5158], BANK[46]
    jp ScrollKotaDmg
SECTION "kota_spawn_handler_dmg", ROMX[$6793], BANK[46]
SpawnKotaDmg:
    ld a, [$CC7A]
    cp 4
    jr nz, .asli
    ld hl, RecordKeluarKedaiDmg
    jp $5128
.asli:
    ld hl, $5188
    ld a, [$CC7A]
    call $0A3E
    jp $5128
ScrollKotaDmg:
    ld a, [$CC7A]
    cp 4
    jr nz, .asli
    ld a, $08
    ldh [$FF93], a
    xor a
    ldh [$FF91], a
    ret
.asli:
    ld a, [$CC7A]
    rst $00
    dw $5164, $516D, $5176, $517F
RecordKeluarKedaiDmg:
    db $01, $00, $FF, $00, $00, $08
    dw 72, 72
    db 64, 72, $00, $00
    db $01, $00

; --- Append sprite Sari sesudah ModeVBlankDispatch (bank 15) ---
SECTION "kota_append", ROMX[$7900], BANK[15]
KotaAppend:
    push af
    push bc
    push de
    push hl
    ld a, [MODE_GAME]
    cp 12                   ; interior kedai saja
    jr nz, .selesai
    call GambarSari
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; --- Dialog + palette + refresh tile di VBlank (bank 15) ---
SECTION "kota_vblank", ROMX[$7A00], BANK[15]
KotaVBlank:
    push af
    push bc
    push de
    push hl
    ld a, [MODE_GAME]
    cp 8
    jr z, .mode_kota
    cp 11
    jr z, .mode_kota
    cp 12
    jr nz, .selesai
.mode_kota:
    call RefreshTileSari
    ld a, [MODE_GAME]
    cp 12
    jr nz, .selesai
    call CekDialogSari
    ld a, [FLAG_CGB]
    or a
    jr z, .selesai
    call TulisPaletSari
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; Trigger dialog: A baru, tidak ada dialog aktif, pemain di
; sekeliling Sari (x 136..199, y 72..127). Varian bergilir
; penghitung sesi kota.
CekDialogSari:
    ld a, [DIALOG_ID]
    cp $FF
    ret nz
    ld a, [DIALOG_AKTIF]
    or a
    ret nz
    ld a, [PEMAIN_X + 1]
    or a
    ret nz
    ld a, [PEMAIN_X]
    cp 136
    ret c
    cp 200
    ret nc
    ld a, [PEMAIN_Y + 1]
    or a
    ret nz
    ld a, [PEMAIN_Y]
    cp 72
    ret c
    cp 128
    ret nc
    ldh a, [TOMBOL_BARU]
    bit 0, a
    ret z
    ld a, [MAGIC_KOTA]
    cp $A6
    jr z, .hitung_ok
    ld a, $A6
    ld [MAGIC_KOTA], a
    xor a
    ld [HITUNG_KOTA], a
.hitung_ok:
    ld a, [HITUNG_KOTA]
    inc a
    ld [HITUNG_KOTA], a
    dec a
    and 1                   ; varian 0/1
    jr z, .varian0
    ld de, 86
    jr .tampil
.varian0:
    ld de, 0
.tampil:
    ld a, e
    ld [DIALOG_OFFSET], a
    ld a, d
    ld [DIALOG_OFFSET + 1], a
    xor a
    ld [DIALOG_POS], a
    ld a, PESAN_KOTA
    call $3F52              ; ShowMessage(id pesan)
    xor a
    call $1658              ; pola interaksi sesudah dialog
    ret

; Tambahkan 6 sprite Sari sesudah sprite game. Pola sama
; GambarNpc farm tanpa sprite hati.
GambarSari:
    ldh a, [OAM_TERPAKAI]
    cp 160 - 24 + 1
    ret nc
    ld hl, PEMAIN_X
    ld a, SARI_X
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
    ld d, a                 ; D = OAM x kiri Sari
    cp 169
    ret nc
    ld hl, PEMAIN_Y
    ld a, SARI_Y
    sub [hl]
    ld e, a
    ld a, 0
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
    ld e, a                 ; E = OAM y baris bawah Sari
    cp 161
    ret nc
    ldh a, [OAM_TERPAKAI]
    ld l, a
    ld h, HIGH(SHADOW_OAM)
    xor a
    ld [TILE_IDX_KOTA], a
    ld c, 3
.baris:
    ld a, e
    cp 161
    jr c, .y_kiri_ok
    xor a
.y_kiri_ok:
    ld [hl+], a
    ld a, d
    ld [hl+], a
    call TulisTileAttrSari
    ld a, e
    cp 161
    jr c, .y_kanan_ok
    xor a
.y_kanan_ok:
    ld [hl+], a
    ld a, d
    add a, 8
    ld [hl+], a
    call TulisTileAttrSari
    ld a, e
    sub 8
    ld e, a
    dec c
    jr nz, .baris
    ldh a, [OAM_TERPAKAI]
    add a, 24
    ldh [OAM_TERPAKAI], a
    ret

; Tile + atribut sprite berikutnya. CGB tile $D0-$D5 bank 1
; palet OBJ 5 ($0D); DMG tile celah $CA-$CD/$DA-$DB OBP0.
TulisTileAttrSari:
    push bc
    push de
    ld a, [FLAG_CGB]
    or a
    ld de, TabelTileIdSariDmg
    jr z, .pilih
    ld de, TabelTileIdSariCgb
.pilih:
    ld a, [TILE_IDX_KOTA]
    inc a
    ld [TILE_IDX_KOTA], a
    dec a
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
    ld a, $0D               ; palet OBJ 5 + VRAM bank 1
.atribut:
    ld [hl+], a
    pop de
    pop bc
    ret

TabelTileIdSariCgb:
    db $D0, $D1, $D2, $D3, $D4, $D5
TabelTileIdSariDmg:
    db $CA, $CB, $CC, $CD, $DA, $DB

; Palet OBJ 5: transparan, outline cokelat, teal, kulit.
TulisPaletSari:
    ld a, $A8               ; indeks palet OBJ 5 + auto-increment
    ldh [$FF6A], a
    xor a
    ldh [$FF6B], a
    ldh [$FF6B], a
    ld a, $88
    ldh [$FF6B], a
    ld a, $08
    ldh [$FF6B], a          ; warna 1 $0888 outline
    ld a, $42
    ldh [$FF6B], a
    ld a, $4E
    ldh [$FF6B], a          ; warna 2 $4E42 teal
    ld a, $5F
    ldh [$FF6B], a
    ld a, $53
    ldh [$FF6B], a          ; warna 3 $535F kulit
    ret

; Segarkan tile Sari 8 byte/frame ganjil (HUD genap; NPC farm
; ganjil juga, jadi CGB dilewati bila mod NPC farm terpasang
; karena tile $D0-$D5 yang sama sudah disegarkannya).
RefreshTileSari:
    ld a, [FRAME_CTR]
    and 1
    ret z
    ld a, [FRAME_CTR]
    srl a
    and 15
    cp 12
    ret nc                  ; 12 potongan x 8 byte = 96 byte
    ld c, a
    add a, a
    add a, a
    add a, a
    ld hl, TabelTileSari
    rst $38                 ; hl += a
    ld a, [FLAG_CGB]
    or a
    jr z, .tujuan_dmg
    ld a, [FLAG_MOD_NPC]
    cp 1
    ret z                   ; NPC farm sudah menyegarkan tile ini
    ld a, c
    add a, a
    add a, a
    add a, a
    ld e, a
    ld d, $8D               ; $8D00 + potongan*8, VRAM bank 1
    ld a, 1
    ldh [$FF4F], a
    jr .salin
.tujuan_dmg:
    ld a, c
    add a, a
    push hl
    ld hl, TabelTujuanSariDmg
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
    ret

TabelTujuanSariDmg:
    dw $8CA0, $8CA8, $8CB0, $8CB8, $8CC0, $8CC8, $8CD0, $8CD8
    dw $8DA0, $8DA8, $8DB0, $8DB8

; Tile sprite bentuk redesain pemilik (sama NPC farm, palet
; teal membedakan Sari). Urutan bawah, tengah, atas.
TabelTileSari:
    db $68, $37, $78, $37, $7f, $07, $17, $0f
    db $27, $1f, $3f, $00, $0f, $06, $1f, $00
    db $16, $ec, $1e, $ec, $fe, $e0, $e8, $f0
    db $e4, $f8, $fc, $00, $f0, $60, $f8, $00
    db $7f, $1f, $ff, $1b, $ff, $1b, $ef, $1f
    db $77, $0f, $6f, $00, $79, $07, $28, $17
    db $fe, $f8, $ff, $d8, $ff, $d8, $f7, $f8
    db $ee, $f0, $f6, $00, $9e, $e0, $14, $e8
    db $00, $00, $07, $00, $18, $07, $20, $1f
    db $24, $1f, $40, $3f, $7f, $00, $7f, $03
    db $00, $00, $e0, $00, $18, $e0, $04, $f8
    db $24, $f8, $02, $fc, $fe, $00, $fe, $c0

; Halaman dialog Sari (tools/gen_dialog_kota.py).
HalamanDialogKota:
INCLUDE "dialog_kota.inc"
CallbackDialogKota:
    ret
