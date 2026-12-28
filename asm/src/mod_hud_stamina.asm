; Mod HUD stamina permanen — Harvest Moon GBC (USA).
;
; Bar 6 segmen sprite 8x16 di pojok kiri atas (layar x2..49, y2..9),
; selalu terlihat selama mode lokasi (mode 1..12), berubah mengikuti
; stamina SRAM $B8ED (0..100). Warna isi: hijau >50, kuning 26..50,
; merah <=25. Di mode DMG bar tetap tampil monokrom (segmen penuh/kosong).
;
; Cara kerja (perbaikan glitch karakter, lihat mod_bersama.inc):
; - Append 6 sprite bar ke shadow OAM sesudah ModeVBlankDispatch
;   (HudAppend, bank 32 $7200), saat shadow frame berikutnya final.
;   Tidak lagi di VBlank sebelum DMA: itu menunda DMA sampai
;   LY150-151 (gabungan NPC LY153+) dan merusak upload tile pemain.
; - Palette OBJ 7 + refresh tile 8 byte/frame di VBlank sesudah
;   upload VRAM game (HudVBlank, bank 32 $7400, hook SoundUpdate).
; - Tile bar di VRAM bank 1 (CGB): game tidak memakai bank 1 di
;   gameplay. Di DMG tile penuh/kosong di $F4/$F6 bank 0.
; - Stamina dibaca dari SRAM bank 0 dengan RAM-enable dinyalakan
;   sendiri; bank 0 keadaan yang diharapkan kode game sesudahnya.

DEF MODE_MIN   EQU 1
DEF MODE_MAX   EQU 12
DEF STAMINA    EQU $B8ED
DEF MODE_GAME  EQU $C0A7
DEF FLAG_CGB   EQU $C0BB
DEF FRAME_CTR  EQU $C0A8
DEF OAM_TERPAKAI EQU $FF99
DEF SHADOW_OAM EQU $C000
DEF BAR_Y      EQU 18
DEF BAR_X      EQU 10
DEF BAR_ATTR   EQU $1F
DEF TILE_CGB   EQU $E0
DEF TILE_DMG_PENUH  EQU $F4
DEF TILE_DMG_KOSONG EQU $F6

INCLUDE "mod_bersama.inc"

SECTION "hud_flag", ROM0[$00F1]
    db 1                    ; FLAG_MOD_HUD: HUD stamina dipasang

; --- Append sprite bar sesudah ModeVBlankDispatch (padding akhir bank 32) ---
SECTION "hud_append", ROMX[$7200], BANK[32]

HudAppend:
    push af
    push bc
    push de
    push hl
    ld a, [MODE_GAME]
    cp MODE_MIN
    jp c, .selesai
    cp MODE_MAX + 1
    jp nc, .selesai
    ldh a, [OAM_TERPAKAI]
    cp 160 - 24 + 1
    jp nc, .selesai         ; slot bebas kurang dari 6 sprite
    ld a, $0A
    ld [$0000], a           ; RAM enable MBC3
    xor a
    ld [$4000], a           ; SRAM bank 0
    ld a, [STAMINA]
    cp 101
    jr c, .stamina_ok
    ld a, 100
.stamina_ok:
    ld e, a
    ld hl, TabelIsi
    rst $38                 ; hl += a
    ld a, [hl]
    ld d, a                 ; D = total isi bar 0..36 px
    push de
    ; Tambahkan 6 segmen bar ke shadow OAM sesudah sprite game.
    ldh a, [OAM_TERPAKAI]
    ld l, a
    ld h, HIGH(SHADOW_OAM)
    ld b, 6                 ; jumlah segmen
    ld c, BAR_X
.segmen:
    ld a, d                 ; isi segmen ini = min(sisa isi, 6)
    cp 7
    jr c, .isi_ok
    ld a, 6
.isi_ok:
    ld e, a                 ; E = isi segmen 0..6 px
    ld a, d
    sub e
    ld d, a                 ; sisa isi untuk segmen berikut
    ld a, [FLAG_CGB]
    or a
    jr z, .tile_dmg
    ld a, e                 ; CGB: tile varian sesuai isi persis
    add a, a
    add a, TILE_CGB
    jr .tulis_sprite
.tile_dmg:
    ld a, e                 ; DMG: hanya penuh/kosong, bulat di >= 3 px
    cp 3
    ld a, TILE_DMG_KOSONG
    jr c, .tulis_sprite
    ld a, TILE_DMG_PENUH
.tulis_sprite:
    ld e, a                 ; E = nomor tile
    ld a, BAR_Y
    ld [hl+], a
    ld a, c
    ld [hl+], a
    ld a, e
    ld [hl+], a
    ld a, BAR_ATTR
    ld [hl+], a
    ld a, c
    add a, 8
    ld c, a                 ; segmen berikut 8 px ke kanan
    dec b
    jr nz, .segmen

    ; Majukan penanda OAM supaya sprite mod NPC (dispatcher memanggil
    ; HUD dulu, lalu NPC) menempel sesudah bar, bukan menimpanya.
    ; Game mereset $FF99 ke 0 sesudah DMA, jadi ini aman.
    ldh a, [OAM_TERPAKAI]
    add a, 24
    ldh [OAM_TERPAKAI], a

    pop de
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; --- Palette + refresh tile di VBlank sesudah upload game ---
SECTION "hud_vblank", ROMX[$7400], BANK[32]

HudVBlank:
    push af
    push bc
    push de
    push hl
    ld a, [FLAG_CGB]
    or a
    jr z, .cek_mode
    call RefreshTileCgb     ; frame genap, 8 byte (NPC frame ganjil)
.cek_mode:
    ld a, [MODE_GAME]
    cp MODE_MIN
    jp c, .selesai
    cp MODE_MAX + 1
    jp nc, .selesai
    ld a, [FLAG_CGB]
    or a
    jr z, .tile_dmg
    ; Palette OBJ 7: outline hitam, isi sesuai stamina, kosong abu.
    ld a, $0A
    ld [$0000], a
    xor a
    ld [$4000], a
    ld a, [STAMINA]
    ld e, a
    ld a, $B8
    ldh [$FF6A], a
    xor a
    ld b, 4
.hitam:
    ldh [$FF6B], a
    dec b
    jr nz, .hitam
    ld a, e
    cp 51
    jr nc, .hijau
    cp 26
    jr nc, .kuning
    ld hl, WarnaMerah
    jr .tulis_warna
.kuning:
    ld hl, WarnaKuning
    jr .tulis_warna
.hijau:
    ld hl, WarnaHijau
.tulis_warna:
    ld a, [hl+]
    ldh [$FF6B], a
    ld a, [hl]
    ldh [$FF6B], a
    ld a, $29
    ldh [$FF6B], a
    ld a, $25
    ldh [$FF6B], a
    jr .selesai
.tile_dmg:
    ld a, [FRAME_CTR]
    and 7
    cp 4
    jr c, .refresh_kosong
    sub 4
    add a, a
    add a, a
    add a, a
    ld c, a
    ld hl, TabelTile + 6 * 32
    rst $38
    ld a, c
    add a, $40
    ld e, a
    ld d, $8F
    jr .salin8
.refresh_kosong:
    add a, a
    add a, a
    add a, a
    ld c, a
    ld hl, TabelTile
    rst $38
    ld a, c
    add a, $60
    ld e, a
    ld d, $8F
.salin8:
    call SalinTile8
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; Segarkan 8 byte tile bar CGB bergilir: potongan 0..27 dari
; TabelTile (224 byte) ke VRAM bank 1 $8E00.., 4 frame istirahat.
; Sumber dan tujuan sama-sama berurutan, jadi satu offset cukup.
RefreshTileCgb:
    ; Selang-seling dengan refresh tile NPC: HUD frame genap, NPC
    ; frame ganjil, supaya total tulis VRAM di hook tetap 8 byte/
    ; frame seperti mod tunggal yang terbukti aman. Menulis 16 byte
    ; sekaligus (dua mod) terbukti menggeser penulisan tile sprite
    ; game saat dialog membuka (sprite pemain + teks rusak).
    ld a, [FRAME_CTR]
    and 1
    ret nz
    ld a, [FRAME_CTR]
    srl a
    and 31
    cp 28
    ret nc
    add a, a
    add a, a
    add a, a                   ; A = potongan * 8
    ld c, a
    ld hl, TabelTile
    rst $38                     ; sumber = TabelTile + offset
    ld e, c
    ld d, $8E                   ; tujuan = $8E00 + offset (bank 1)
    ; lanjut ke SalinTile8

; Salin 8 byte hl -> de di VRAM bank 1 (diabaikan hardware DMG,
; jadi di DMG salinan mendarat di bank 0 sesuai alamat tujuan).
SalinTile8:
    ld a, 1
    ldh [$FF4F], a
    REPT 8
        ld a, [hl+]
        ld [de], a
        inc de
    ENDR
    xor a
    ldh [$FF4F], a              ; kembali ke VRAM bank 0
    ret


SECTION "hud_tabel", ROMX[$7500], BANK[32]

; Warna isi BGR555 little-endian.
WarnaHijau:  dw $1384       ; hijau terang
WarnaKuning: dw $0B1F       ; kuning
WarnaMerah:  dw $0CBF       ; merah

; Total isi bar (px) untuk stamina 0..100: round(stamina * 36 / 100).
; 36 px = 6 segmen x 6 px interior, jadi bar bergerak hampir tiap ayunan.
TabelIsi:
    db 0, 0, 1, 1, 1, 2, 2, 3, 3, 3       ; stamina 0-9
    db 4, 4, 4, 5, 5, 5, 6, 6, 6, 7       ; stamina 10-19
    db 7, 8, 8, 8, 9, 9, 9, 10, 10, 10    ; stamina 20-29
    db 11, 11, 12, 12, 12, 13, 13, 13, 14, 14 ; stamina 30-39
    db 14, 15, 15, 15, 16, 16, 17, 17, 17, 18 ; stamina 40-49
    db 18, 18, 19, 19, 19, 20, 20, 21, 21, 21 ; stamina 50-59
    db 22, 22, 22, 23, 23, 23, 24, 24, 24, 25 ; stamina 60-69
    db 25, 26, 26, 26, 27, 27, 27, 28, 28, 28 ; stamina 70-79
    db 29, 29, 30, 30, 30, 31, 31, 31, 32, 32 ; stamina 80-89
    db 32, 33, 33, 33, 34, 34, 35, 35, 35, 36 ; stamina 90-99
    db 36                                  ; stamina 100

; Tile varian isi 0..6 px. Tiap varian sepasang tile 8x16: tile atas
; bar setinggi 8 px (outline warna 1, isi warna 2, kosong warna 3),
; tile bawah transparan semua.
TabelTile:
    ; varian isi 0 px
    db $ff, $00, $ff, $7e, $ff, $7e, $ff, $7e, $ff, $7e, $ff, $7e, $ff, $7e, $ff, $00
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    ; varian isi 1 px
    db $ff, $00, $bf, $7e, $bf, $7e, $bf, $7e, $bf, $7e, $bf, $7e, $bf, $7e, $ff, $00
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    ; varian isi 2 px
    db $ff, $00, $9f, $7e, $9f, $7e, $9f, $7e, $9f, $7e, $9f, $7e, $9f, $7e, $ff, $00
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    ; varian isi 3 px
    db $ff, $00, $8f, $7e, $8f, $7e, $8f, $7e, $8f, $7e, $8f, $7e, $8f, $7e, $ff, $00
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    ; varian isi 4 px
    db $ff, $00, $87, $7e, $87, $7e, $87, $7e, $87, $7e, $87, $7e, $87, $7e, $ff, $00
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    ; varian isi 5 px
    db $ff, $00, $83, $7e, $83, $7e, $83, $7e, $83, $7e, $83, $7e, $83, $7e, $ff, $00
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
    ; varian isi 6 px (penuh)
    db $ff, $00, $81, $7e, $81, $7e, $81, $7e, $81, $7e, $81, $7e, $81, $7e, $ff, $00
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00
