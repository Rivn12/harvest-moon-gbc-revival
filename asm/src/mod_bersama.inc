; Bagian bersama mod HUD stamina + fondasi NPC uji — Harvest Moon GBC (USA).
;
; Perbaikan glitch karakter pemain (tahap 3): hook lama menunda DMA
; OAM di awal VBlankHandler. HUD saja menggeser DMA ke LY150-151,
; NPC saja LY148-149, gabungan LY153+ (VBlank habis), sehingga
; upload tile sprite game sesudah DMA kena mode 3 PPU dan sebagian
; byte tile pemain tidak tertulis (karakter rusak, terbukti PyBoy;
; di HP pengguna dengan kombinasi/rute lain bisa tampak bersih).
;
; Arsitektur baru, kerja mod dipisah dari jendela VRAM game:
; - Append sprite (shadow OAM, aman kapan pun) sesudah
;   ModeVBlankDispatch di VBlankHandler (hook $0529): upload VRAM
;   game sudah lewat (LY~26+), sprite tampil frame berikutnya,
;   dan ClearOamShadowTail sesudahnya menghormati $FF99 yang
;   dimajukan mod. (WaitFrameFlag main-loop ternyata hampir tidak
;   pernah tercapai per frame — loop frame ada di mode handler.)
; - Palette + refresh tile + trigger dialog NPC di VBlank, tetapi
;   sesudah DMA + upload tile/tilemap game: hook call SoundUpdate
;   ($04F6, LY~147), masih di VBlank dan tidak menunda DMA.
; - Hook, trampoline, dan dispatcher IDENTIK byte-per-byte di kedua
;   patch; tiap patch menyet flag-nya sendiri (HUD $00F1, NPC $00F2,
;   flag mod yang tidak dipasang tetap $FF). Urutan patch apa pun
;   hanya menimpa byte yang sama persis.
; - Tiap rutin append memajukan $FF99 sesudah sprite-nya, jadi sprite
;   mod kedua menempel sesudah mod pertama. Palet OBJ dipisah:
;   HUD palet 7, NPC palet 6.
;
; File ini di-INCLUDE oleh mod_hud_stamina.asm dan mod_fondasi_npc.asm.
; Flag masing-masing ditulis di file mod-nya sendiri.

DEF FLAG_MOD_HUD EQU $00F1  ; 1 = HUD stamina dipasang, $FF = tidak
DEF FLAG_MOD_NPC EQU $00F2  ; 1 = fondasi NPC uji dipasang, $FF = tidak
DEF ALAMAT_HUD_APPEND   EQU $7200
DEF ALAMAT_HUD_VBLANK EQU $7400
DEF BANK_RUTIN_HUD    EQU 32
DEF ALAMAT_NPC_APPEND   EQU $7600
DEF ALAMAT_NPC_VBLANK EQU $7700
DEF BANK_RUTIN_NPC    EQU 41

; --- Hook append: call ModeVBlankDispatch ($0529) ---
; Dispatcher mode asli jalan dulu (membangun sprite game), baru
; sprite mod ditempel sesudahnya di shadow OAM.
SECTION "mod_hook_append", ROM0[$0529]
    call ModTrampolineAppend

; --- Hook VBlank: call SoundUpdate ($04F6) diganti trampoline ---
; DMA ($04DA) dan upload VRAM game ($04DE-$04F0) sudah lewat.
SECTION "mod_hook_vblank", ROM0[$04F6]
    call ModTrampolineVBlank

; --- Trampoline append di padding $FF bank 0 ($00E4..$00EE) ---
; HL/A memang ditimpa ModeVBlankDispatch asli juga; handler
; sesudah hook tidak memakai HL lama (langsung call RtcRead).
SECTION "mod_trampoline_append", ROM0[$00E4]
ModTrampolineAppend:
    call $056C              ; ModeVBlankDispatch asli
    ld hl, ModDispatcherAppend
    ld a, BANK(ModDispatcherAppend)
    jp $217F                ; FarCall, ret kembali ke VBlankHandler

; --- Trampoline VBlank di padding $FF akhir bank 0 ($3FE6) ---
SECTION "mod_trampoline_vblank", ROM0[$3FE6]
ModTrampolineVBlank:
    push hl
    ld hl, ModDispatcherVBlank
    ld a, BANK(ModDispatcherVBlank)
    call $217F
    pop hl
    jp $263A                ; SoundUpdate asli, ret kembali ke handler

; --- Dispatcher di padding $FF akhir bank 9 ---
; Bank 9 dipilih karena padding-nya besar ($7597, 2665 byte) dan tidak
; disentuh mod teks Indonesia maupun kedua rutin mod.
SECTION "mod_dispatcher", ROMX[$7600], BANK[9]
ModDispatcherAppend:
    ld a, [FLAG_MOD_HUD]
    cp 1
    jr nz, .cek_npc
    ld hl, ALAMAT_HUD_APPEND
    ld a, BANK_RUTIN_HUD
    call $217F              ; FarCall bersarang: bank 9 dipulihkan
.cek_npc:
    ld a, [FLAG_MOD_NPC]
    cp 1
    ret nz
    ld hl, ALAMAT_NPC_APPEND
    ld a, BANK_RUTIN_NPC
    jp $217F                ; tail-call: ret FarCall kembali ke trampoline

ModDispatcherVBlank:
    ld a, [FLAG_MOD_HUD]
    cp 1
    jr nz, .cek_npc
    ld hl, ALAMAT_HUD_VBLANK
    ld a, BANK_RUTIN_HUD
    call $217F
.cek_npc:
    ld a, [FLAG_MOD_NPC]
    cp 1
    ret nz
    ld hl, ALAMAT_NPC_VBLANK
    ld a, BANK_RUTIN_NPC
    jp $217F
