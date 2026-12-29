; Bagian bersama semua mod tahap 7 — Harvest Moon GBC (USA).
;
; Hook, trampoline, dan dispatcher v4 IDENTIK byte-per-byte di
; setiap IPS mod (HUD, NPC farm, kota, nikah, empat fitur);
; tiap IPS hanya menyet flag-nya sendiri ($00F1-$00F9, padding
; $FF bank 0). Mod yang tidak dipasang flag-nya tetap $FF dan
; dispatcher melewatinya, jadi IPS boleh dipasang urutan apa
; pun sesudah teks Indonesia (label kambing harus sesudah teks
; supaya menang atas label "sapi"). Overlap antar-IPS hanya
; byte identik ini + global checksum.
;
; Arsitektur anti-glitch tahap 3 (jangan dipindah):
; - Append sprite (shadow OAM, aman kapan pun) sesudah
;   ModeVBlankDispatch di VBlankHandler (hook $0529): upload
;   VRAM game sudah lewat, sprite tampil frame berikutnya,
;   ClearOamShadowTail menghormati $FF99 yang dimajukan mod.
; - Palette + refresh tile + trigger dialog di VBlank sesudah
;   DMA + upload VRAM game: hook call SoundUpdate ($04F6,
;   LY~147), masih di VBlank dan tidak menunda DMA.
; - Refresh tile kota jalan paling awal VBlank mode kota
;   (sesudah HUD/tahap 6 sudah lewat VBlank, tile korup).
; - Nikah-pre sebelum NPC farm (lamaran slot kosong tidak
;   keburu dialog hadiah), nikah-post sesudahnya (sembunyikan
;   NPC farm sesudah nikah + sesi rumah). Tahap 6 sebelum
;   kota (dialog Sari/Raka menang atas dialog kota). Fitur
;   paling akhir (dialog fitur hanya bila dialog kosong).
;
; Dispatcher di ekor bank 9 $7EBB (sesudah dialog NPC farm
; $7700-$7EBA), bukan $7600 lagi: v4 tidak muat sebelum
; dialog farm. File ini di-INCLUDE semua mod.

DEF FLAG_MOD_HUD     EQU $00F1
DEF FLAG_MOD_NPC     EQU $00F2
DEF FLAG_MOD_KOTA    EQU $00F3
DEF FLAG_MOD_TAHAP6  EQU $00F4
DEF FLAG_MOD_NIKAH   EQU $00F5
DEF FLAG_KAMBING     EQU $00F6
DEF FLAG_TAS         EQU $00F7
DEF FLAG_FESTIVAL    EQU $00F8
DEF FLAG_SNAPSHOT    EQU $00F9
DEF MODE_GAME_BERSAMA EQU $C0A7
DEF SESI_FITUR_BERSAMA EQU $CFF0
DEF MAGIC_FITUR_BERSAMA EQU $CFFF

SECTION "mod_hook_append", ROM0[$0529]
    call ModTrampolineAppend
SECTION "mod_hook_vblank", ROM0[$04F6]
    call ModTrampolineVBlank
SECTION "mod_trampoline_append", ROM0[$00E4]
ModTrampolineAppend:
    call $056C              ; ModeVBlankDispatch asli
    ld hl, ModDispatcherAppend
    ld a, BANK(ModDispatcherAppend)
    jp $217F                ; FarCall, ret ke VBlankHandler
SECTION "mod_trampoline_vblank", ROM0[$3FE6]
ModTrampolineVBlank:
    push hl
    ld hl, ModDispatcherVBlank
    ld a, BANK(ModDispatcherVBlank)
    call $217F
    pop hl
    jp $263A                ; SoundUpdate asli

SECTION "mod_dispatcher", ROMX[$7EBB], BANK[9]
; Tabel rutin: indeks flag ($00F1+indeks), alamat, bank,
; syarat (0 selalu, 1 hanya mode kota, 2 lewati mode kota/rumah
; bila kota terpasang, 3 hanya bila kota terpasang).
ModDispatcherAppend:
    ld a, [MAGIC_FITUR_BERSAMA]
    cp $D7
    jr z, .sesi_ok
    ld a, $D7
    ld [MAGIC_FITUR_BERSAMA], a
    xor a
    ld hl, SESI_FITUR_BERSAMA
    ld b, 15
.nolkan_sesi:
    ld [hl+], a
    dec b
    jr nz, .nolkan_sesi
.sesi_ok:
    ld hl, TabelAppendBersama
    jr JalankanTabelBersama
ModDispatcherVBlank:
    ld hl, TabelVBlankBersama
    ; jatuh ke JalankanTabelBersama
JalankanTabelBersama:
    ld a, [hl]
    cp $FF
    ret z
    push hl
    ; flag mod terpasang?
    ld e, a
    ld d, 0
    ld hl, $00F1
    add hl, de
    ld a, [hl]
    cp 1
    jr nz, .berikut
    pop hl
    push hl
    ld de, 4
    add hl, de
    ld a, [hl]              ; syarat
    or a
    jr z, .panggil
    cp 3
    jr z, .syarat_kota
    ; syarat 1/2 butuh tahu mode kota + flag kota
    ld a, [FLAG_MOD_KOTA]
    cp 1
    jr nz, .bukan_kota
    ld a, [MODE_GAME_BERSAMA]
    cp 2
    jr z, .mode_kota        ; rumah: tile keluarga yang menang
    sub 8
    cp 5
    jr c, .mode_kota
.bukan_kota:
    pop hl
    push hl
    ld de, 4
    add hl, de
    ld a, [hl]
    cp 1
    jr z, .berikut          ; syarat 1 gagal
    jr .panggil             ; syarat 2 lolos
.mode_kota:
    pop hl
    push hl
    ld de, 4
    add hl, de
    ld a, [hl]
    cp 2
    jr z, .berikut          ; syarat 2 gagal
    jr .panggil             ; syarat 1 lolos
.syarat_kota:
    ld a, [FLAG_MOD_KOTA]
    cp 1
    jr nz, .berikut
.panggil:
    pop hl
    push hl
    inc hl
    ld a, [hl+]
    ld e, a
    ld a, [hl+]
    ld d, a
    ld a, [hl]              ; bank
    ld l, e
    ld h, d
    call $217F
.berikut:
    pop hl
    ld de, 5
    add hl, de
    jr JalankanTabelBersama

TabelAppendBersama:
    db 0
    dw $7200
    db 32, 0                ; HUD
    db 1
    dw $7600
    db 41, 0                ; NPC farm
    db 2
    dw $78AE
    db 15, 0                ; kota entity hadir
    db 3
    dw $7660
    db 32, 3                ; Sari/Raka (butuh kota)
    db 4
    dw $7C99
    db 41, 0                ; pasangan/anak
    db 5
    dw $7DD8
    db 4, 0                 ; kambing
    db 6
    dw $7D2F
    db 5, 0                 ; tas
    db 7
    dw $7DD2
    db 23, 0                ; festival
    db 8
    dw $7D73
    db 27, 0                ; snapshot
    db $FF
TabelVBlankBersama:
    db 2
    dw $7B00
    db 46, 1                ; refresh jalan kota, awal
    db 0
    dw $7400
    db 32, 0                ; HUD
    db 4
    dw $7D75
    db 63, 0                ; nikah-pre (lamaran)
    db 1
    dw $7700
    db 41, 2                ; NPC farm, lewati mode kota
    db 4
    dw $7D78
    db 63, 0                ; nikah-post (rumah)
    db 3
    dw $7900
    db 32, 3                ; tahap 6 dialog/hati
    db 2
    dw $7B00
    db 15, 0                ; kota dialog/refresh
    db 5
    dw $7DDB
    db 4, 0                 ; kambing
    db 6
    dw $7D32
    db 5, 0                 ; tas
    db 7
    dw $7DD5
    db 23, 0                ; festival
    db 8
    dw $7D76
    db 27, 0                ; snapshot
    db $FF
