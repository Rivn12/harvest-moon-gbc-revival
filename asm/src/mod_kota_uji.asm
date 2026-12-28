; Mod kota tahap 6 final (integrasi jalur B + C) — HM GBC (USA).
; File ini lapisan kota jalan bebas; Sari berhati/jadwal/jualan
; dan Raka ada di mod_npc_kota_tahap6.asm. Builder
; tools/build_patch_kota_uji.py menggabungkan keduanya jadi
; SATU IPS final, jadi gerbang kedai di bawah aman: gambar/
; dialog sub-area 0 memang diserahkan ke lapisan tahap 6
; (Sari tidak dobel, dan tidak ada dialog hantu saat Sari
; sedang di plaza/barat/pulang).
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
; 4. Empat interior pusat memakai ulang mode 12 (sub-area
;    $CEF6 dipilih dari posisi pemain saat mendekati pintu):
;    kedai NPC kota, toko bunga Rani, toko alat Dimas, restoran
;    Bimo. NPC diam 6 sprite bentuk redesain pemilik, palet
;    OBJ 5 warna beda per NPC, dialog Indonesia 2 varian
;    bergilir id pesan 84-86 + 90 (placeholder kosong).
; 5. Layanan asli: ngobrol Rani/Dimas membuka toko bunga
;    mode 20 / toko alat mode 23 asli sesudah dialog tutup
;    (keluar toko balik kota node mode 19, perilaku asli).
;    Bimo jual makan 100G: uang SRAM $B8EF berkurang dan
;    stamina +30 lewat AddStamina asli; uang kurang/kenyang
;    tidak dipotong (id 87/88/89).
; 6. NPC plaza Tia berkeliaran horizontal di jalur selatan
;    plaza pusat (x 88..152, y 152, berhenti saat dialog),
;    dialog id 90. Jalur digeser dari y 120 (jalur B) supaya
;    tidak menabrak Sari siang / Raka Minggu yang diam di
;    (120,120): Tia lewat di depan mereka, ketiganya hidup.
;    Ngobrol di zona tumpang tindih dimenangkan tahap 6
;    (VBlank-nya jalan duluan, dialog kota skip frame itu).
;    Tanpa collision badan NPC (bisa ditembus, dicatat jujur).
; 7. Perbaikan bug shipping asli: Exit kota jam 16.00 dulu
;    mengoleksi shipping (09:431D) lalu event farm jam 17
;    mengoleksi ulang akumulator kosong dan menimpa hasilnya
;    jadi 0 (hasil shipping hilang). Koleksi di Exit di-NOP;
;    event farm jam 17 yang mengoleksi sekali + dialognya,
;    persis jalur normal kalau pemain sudah di farm.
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
DEF MAGIC_KOTA   EQU $CEF3   ; WRAM: magic penghitung dialog kota
DEF HITUNG_KOTA  EQU $CEF4   ; WRAM: penghitung interaksi kota
DEF TILE_IDX_KOTA EQU $CEF5  ; WRAM: indeks tile sprite kota
DEF SUBAREA_KOTA EQU $CEF6   ; WRAM: 0 kedai 1 bunga 2 alat 3 restoran
DEF WARP_TOKO    EQU $CEFB   ; WRAM: mode toko asli sesudah dialog
DEF TIA_X        EQU $CEFC   ; WRAM: X Tia di plaza pusat
DEF TIA_ARAH     EQU $CEFD   ; WRAM: 0 ke kanan, 1 ke kiri
DEF NPC_X_KOTA   EQU $CEFE   ; WRAM: X NPC kota aktif
DEF NPC_Y_KOTA   EQU $CEFF   ; WRAM: Y NPC kota aktif
DEF NODE_KOTA    EQU $CD2A   ; node kota mode 19 aktif
DEF WARP_MODE    EQU $CB50   ; mode tujuan warp
DEF WARP_FADE    EQU $CB4F   ; countdown fade warp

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

; --- Perbaikan shipping Exit kota jam 16 (bank 9) ---
; Asli di $42C2: call $431D (koleksi shipping) sesudah cp 16.
; Di-NOP supaya event farm jam 17 (01:7951) mengoleksi sekali
; dari akumulator yang masih utuh; tanpa ini hasil koleksi
; Exit ditimpa 0 dan shipping hari itu hilang.
SECTION "kota_perbaikan_shipping", ROMX[$42C2], BANK[9]
    nop
    nop
    nop
; Salinan DMG handler yang sama di bank 41: call $4310 di
; $42B5 sesudah cp 16 (ketemu tes shipping DMG integrator;
; tanpa NOP ini bug lama masih hidup di mode DMG).
SECTION "kota_perbaikan_shipping_dmg", ROMX[$42B5], BANK[41]
    nop
    nop
    nop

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

; --- Entri tabel pesan id 84-90 dialihkan ke dialog kota ---
SECTION "kota_tabel_pesan", ROM0[$3421 + 84 * 3]
    dw DialogSari
    db BANK(DialogSari)
    dw DialogRani
    db BANK(DialogRani)
    dw DialogDimas
    db BANK(DialogDimas)
    dw DialogBimoMakan
    db BANK(DialogBimoMakan)
    dw DialogBimoKurang
    db BANK(DialogBimoKurang)
    dw DialogBimoKenyang
    db BANK(DialogBimoKenyang)
    dw DialogTia
    db BANK(DialogTia)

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
    call SubareaValid
    add a, a
    add a, a
    add a, a
    add a, a                ; sub-area x 16 byte record
    ld hl, TabelKeluarInteriorCgb
    rst $38                 ; hl += a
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
    call SubareaValid
    add a, a
    ld hl, TabelScrollInterior
    rst $38
    ld a, [hl+]
    ldh [$FF93], a          ; shadow SCX
    ld a, [hl]
    ldh [$FF91], a          ; shadow SCY
    ret
.asli:
    ld a, [$CC7A]
    rst $00
    dw $5187, $5190, $5199, $51A2
; Sub-area valid 0..3 di A (sampah WRAM -> 0 kedai).
SubareaValid:
    ld a, [SUBAREA_KOTA]
    cp 4
    ret c
    xor a
    ret
TabelScrollInterior:
    db 8, 0                 ; kedai barat laut
    db 72, 0                ; bunga timur laut
    db 8, 96                ; alat barat daya
    db 72, 96               ; restoran tenggara
TabelKeluarInteriorCgb:
    db $01, $00, $FF, $00, $00, $08
    dw 72, 72
    db 64, 72, $00, $00     ; hadap selatan
    db $01, $00
    db $01, $00, $FF, $00, $00, $08
    dw 168, 72
    db 96, 72, $00, $00
    db $01, $00
    db $01, $00, $FF, $00, $00, $08
    dw 72, 176
    db 64, 80, $00, $03     ; hadap utara, menjauhi pintu
    db $01, $00
    db $01, $00, $FF, $00, $00, $08
    dw 168, 176
    db 96, 80, $00, $03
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
    ld a, [SUBAREA_KOTA]
    cp 4
    jr c, .sub_ok
    xor a
.sub_ok:
    add a, a
    add a, a
    add a, a
    add a, a
    ld hl, TabelKeluarInteriorDmg
    rst $38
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
    ld a, [SUBAREA_KOTA]
    cp 4
    jr c, .sub_ok
    xor a
.sub_ok:
    add a, a
    ld hl, TabelScrollInteriorDmg
    rst $38
    ld a, [hl+]
    ldh [$FF93], a
    ld a, [hl]
    ldh [$FF91], a
    ret
.asli:
    ld a, [$CC7A]
    rst $00
    dw $5164, $516D, $5176, $517F
TabelScrollInteriorDmg:
    db 8, 0
    db 72, 0
    db 8, 96
    db 72, 96
TabelKeluarInteriorDmg:
    db $01, $00, $FF, $00, $00, $08
    dw 72, 72
    db 64, 72, $00, $00
    db $01, $00
    db $01, $00, $FF, $00, $00, $08
    dw 168, 72
    db 96, 72, $00, $00
    db $01, $00
    db $01, $00, $FF, $00, $00, $08
    dw 72, 176
    db 64, 80, $00, $03
    db $01, $00
    db $01, $00, $FF, $00, $00, $08
    dw 168, 176
    db 96, 80, $00, $03
    db $01, $00

; --- Append sprite NPC kota sesudah ModeVBlankDispatch ---
SECTION "kota_append", ROMX[$7900], BANK[15]
KotaAppend:
    push af
    push bc
    push de
    push hl
    ld a, [MODE_GAME]
    cp 12                   ; interior: NPC sub-area
    jr z, .interior
    cp 8                    ; pusat: Tia di plaza
    jr nz, .selesai
    jr .gambar
.interior:
    ld a, [SUBAREA_KOTA]
    cp 1
    jr c, .selesai          ; kedai: Sari digambar tahap 6
    cp 4
    jr nc, .selesai         ; sub-area sampah: tidak gambar
.gambar:
    call PosisiNpcKota
    call GambarNpcKota
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; Posisi NPC aktif ke NPC_X/Y_KOTA. Mode 8: Tia (x dinamis,
; y 152 jalur selatan plaza). Mode 12: tabel per sub-area.
PosisiNpcKota:
    ld a, [MODE_GAME]
    cp 8
    jr nz, .interior
    call TiaXValid
    ld [NPC_X_KOTA], a
    ld a, 152
    ld [NPC_Y_KOTA], a
    ret
.interior:
    ld a, [SUBAREA_KOTA]
    cp 4
    jr c, .sub_ok
    xor a
.sub_ok:
    add a, a
    add a, a                ; entri tabel 4 byte
    ld hl, TabelNpcInterior
    rst $38
    ld a, [hl+]
    ld [NPC_X_KOTA], a
    ld a, [hl]
    ld [NPC_Y_KOTA], a
    ret

; X Tia valid 88..152 di A (sampah WRAM -> 88).
TiaXValid:
    ld a, [TIA_X]
    cp 88
    jr c, .awal
    cp 153
    ret c
.awal:
    ld a, 88
    ld [TIA_X], a
    xor a
    ld [TIA_ARAH], a
    ld a, 88
    ret

; Tabel NPC interior: x, y, warna palet OBJ 5 (RGB555).
TabelNpcInterior:
    db 168, 104
    dw $4E42                ; NPC kota teal
    db 72, 104
    dw $495C                ; Rani pink
    db 168, 136
    dw $7186                ; Dimas biru
    db 72, 136
    dw $121E                ; Bimo oranye

; --- Dialog + palette + refresh tile di VBlank (bank 15) ---
SECTION "kota_vblank", ROMX[$7A00], BANK[15]
KotaVBlank:
    push af
    push bc
    push de
    push hl
    ld a, [MODE_GAME]
    cp 8
    jr z, .pusat
    cp 11
    jr z, .refresh_saja
    cp 12
    jr nz, .selesai
    call RefreshTileNpcKota
    call CekWarpToko
    call CekDialogKota
    call PaletInterior
    jr .selesai
.pusat:
    call DeteksiSubarea
    call GerakTia
    call RefreshTileNpcKota
    call CekDialogKota
    ld de, $6914            ; Tia ungu
    call TulisPaletNpcKota
    jr .selesai
.refresh_saja:
    call RefreshTileNpcKota
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; Sub-area dari posisi pemain di pusat: dekat bangunan utara
; (y<88) kedai/bunga, dekat bangunan selatan (y>=160)
; alat/restoran, barat/timur dari x 120. Pendekatan terakhir
; sebelum masuk pintu yang menentukan interiornya.
DeteksiSubarea:
    ld a, [PEMAIN_Y + 1]
    or a
    ret nz
    ld a, [PEMAIN_X + 1]
    or a
    ret nz
    ld a, [PEMAIN_Y]
    cp 88
    jr c, .utara
    cp 160
    ret c                   ; plaza/jalan tengah: tidak berubah
    ld a, [PEMAIN_X]
    cp 120
    ld a, 2
    jr c, .simpan
    ld a, 3
    jr .simpan
.utara:
    ld a, [PEMAIN_X]
    cp 120
    ld a, 0                 ; ld tidak mengubah carry cp
    jr c, .simpan
    ld a, 1
.simpan:
    ld [SUBAREA_KOTA], a
    ret

; Tia jalan horizontal plaza 1 px per 4 frame, ping-pong
; x 88..152. Berhenti selama dialog aktif.
GerakTia:
    ld a, [DIALOG_ID]
    cp $FF
    ret nz
    ld a, [FRAME_CTR]
    and 3
    ret nz
    call TiaXValid
    ld b, a
    ld a, [TIA_ARAH]
    cp 2
    jr c, .arah_ok
    xor a
    ld [TIA_ARAH], a
.arah_ok:
    or a
    jr nz, .kiri
    inc b
    ld a, b
    cp 152
    jr c, .simpan_x
    ld a, 1
    ld [TIA_ARAH], a
    jr .simpan_x
.kiri:
    dec b
    ld a, b
    cp 89
    jr nc, .simpan_x
    xor a
    ld [TIA_ARAH], a
.simpan_x:
    ld a, b
    ld [TIA_X], a
    ret

; Warp ke toko asli sesudah dialog Rani/Dimas benar-benar
; tutup (id kosong, state dialog bersih, tidak sedang fade).
CekWarpToko:
    ld a, [WARP_TOKO]
    or a
    ret z
    cp 20
    jr z, .mode_ok
    cp 23
    jr nz, .batal
.mode_ok:
    ld a, [DIALOG_ID]
    cp $FF
    ret nz
    ld a, [DIALOG_AKTIF]
    or a
    ret nz
    ld a, [WARP_FADE]
    or a
    ret nz
    ld a, [WARP_TOKO]
    ld [WARP_MODE], a
    cp 20
    ld a, 1                 ; node Toko Bunga
    jr z, .node
    ld a, 5                 ; node Toko Alat
.node:
    ld [NODE_KOTA], a
    xor a
    ld [WARP_TOKO], a
    ld a, $1D
    ld [WARP_FADE], a
    ret
.batal:
    xor a
    ld [WARP_TOKO], a
    ret

; Trigger dialog: A baru, tidak ada dialog aktif, pemain di
; sekeliling NPC aktif (dx -32..31, dy -32..23). Layanan per
; NPC: Rani/Dimas antre warp toko asli, Bimo transaksi makan,
; NPC kota/Tia dialog saja. Varian bergilir penghitung sesi kota.
CekDialogKota:
    ld a, [MODE_GAME]
    cp 12
    jr nz, .cek_dialog      ; mode 8: Tia
    ld a, [SUBAREA_KOTA]
    cp 1
    ret c                   ; kedai: dialog Sari tahap 6
    cp 4
    ret nc                  ; sub-area sampah: tidak dialog
.cek_dialog:
    ld a, [DIALOG_ID]
    cp $FF
    ret nz
    ld a, [DIALOG_AKTIF]
    or a
    ret nz
    ldh a, [TOMBOL_BARU]
    bit 0, a
    ret z
    call PosisiNpcKota
    ld a, [PEMAIN_X + 1]
    or a
    ret nz
    ld a, [PEMAIN_Y + 1]
    or a
    ret nz
    ld a, [NPC_X_KOTA]
    ld b, a
    ld a, [PEMAIN_X]
    sub b
    add a, 32
    cp 64
    ret nc
    ld a, [NPC_Y_KOTA]
    ld b, a
    ld a, [PEMAIN_Y]
    sub b
    add a, 32
    cp 56
    ret nc
    ld a, [MAGIC_KOTA]
    cp $A6
    jr z, .hitung_ok
    ld a, $A6
    ld [MAGIC_KOTA], a
    xor a
    ld [HITUNG_KOTA], a
    ld [WARP_TOKO], a
.hitung_ok:
    ld a, [MODE_GAME]
    cp 8
    ld a, 90                ; Tia
    jr z, .varian
    ld a, [SUBAREA_KOTA]
    cp 1
    jr z, .rani
    cp 2
    jr z, .dimas
    cp 3
    jr z, .bimo
    ld a, 84                ; tak tercapai (kedai digerbang)
    jr .varian
.rani:
    ld a, 20
    ld [WARP_TOKO], a
    ld a, 85
    jr .varian
.dimas:
    ld a, 23
    ld [WARP_TOKO], a
    ld a, 86
.varian:
    ld c, a                 ; C = id pesan
    ld a, [HITUNG_KOTA]
    inc a
    ld [HITUNG_KOTA], a
    dec a
    and 1
    jr z, .offset0
    ld de, 86
    jr .tampil
.bimo:
    call TransaksiBimo      ; A = id 87/88/89
    ld c, a
.offset0:
    ld de, 0
.tampil:
    ld a, e
    ld [DIALOG_OFFSET], a
    ld a, d
    ld [DIALOG_OFFSET + 1], a
    xor a
    ld [DIALOG_POS], a
    ld a, c
    call $3F52              ; ShowMessage(id pesan)
    xor a
    call $1658              ; pola interaksi sesudah dialog
    ret

; Makan di restoran Bimo: 100G -> stamina +30 (AddStamina
; asli $1AE6, clamp maks). Kenyang/uang kurang tidak dipotong.
; Keluar A = id dialog hasil. SRAM bank 0 di-enable sendiri
; seperti mod HUD (keadaan yang diharapkan kode sesudahnya).
TransaksiBimo:
    ld a, $0A
    ld [$0000], a           ; RAM enable MBC3
    xor a
    ld [$4000], a           ; SRAM bank 0
    ld a, [$B8EE]           ; stamina maks
    ld b, a
    ld a, [$B8ED]           ; stamina sekarang
    cp b
    jr nc, .kenyang
    ld a, [$B8F1]
    or a
    jr nz, .cukup
    ld a, [$B8F0]
    or a
    jr nz, .cukup
    ld a, [$B8EF]
    cp 100
    jr c, .kurang
.cukup:
    ld a, [$B8EF]
    sub 100
    ld [$B8EF], a
    jr nc, .bayar_selesai
    ld hl, $B8F0
    dec [hl]
    ld a, [hl]
    cp $FF
    jr nz, .bayar_selesai
    ld hl, $B8F1
    dec [hl]
.bayar_selesai:
    call $1056              ; ClampFormatMoney asli
    ld b, 30
    call $1AE6              ; AddStamina asli
    ld a, 87
    ret
.kurang:
    ld a, 88
    ret
.kenyang:
    ld a, 89
    ret

; Tambahkan 6 sprite NPC kota sesudah sprite game. Pola sama
; GambarNpc farm tanpa sprite hati.
GambarNpcKota:
    ldh a, [OAM_TERPAKAI]
    cp 160 - 24 + 1
    ret nc
    ld hl, PEMAIN_X
    ld a, [NPC_X_KOTA]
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
    ld d, a                 ; D = OAM x kiri NPC kota
    cp 169
    ret nc
    ld hl, PEMAIN_Y
    ld a, [NPC_Y_KOTA]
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
    ld e, a                 ; E = OAM y baris bawah NPC kota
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
    call TulisTileAttrNpcKota
    ld a, e
    cp 161
    jr c, .y_kanan_ok
    xor a
.y_kanan_ok:
    ld [hl+], a
    ld a, d
    add a, 8
    ld [hl+], a
    call TulisTileAttrNpcKota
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
TulisTileAttrNpcKota:
    push bc
    push de
    ld a, [FLAG_CGB]
    or a
    ld de, TabelTileIdNpcKotaDmg
    jr z, .pilih
    ld de, TabelTileIdNpcKotaCgb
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

TabelTileIdNpcKotaCgb:
    db $D0, $D1, $D2, $D3, $D4, $D5
TabelTileIdNpcKotaDmg:
    db $CA, $CB, $CC, $CD, $DA, $DB

; Palet OBJ 5 interior per sub-area (CGB saja).
PaletInterior:
    ld a, [FLAG_CGB]
    or a
    ret z
    ld a, [SUBAREA_KOTA]
    cp 1
    ret c                   ; kedai: palet Sari tahap 6 (OBJ 3)
    cp 4
    ret nc
.sub_ok:
    add a, a
    add a, a
    add a, 2                ; lewati x,y ke warna
    ld hl, TabelNpcInterior
    rst $38
    ld a, [hl+]
    ld e, a
    ld a, [hl]
    ld d, a
    ; jatuh ke TulisPaletNpcKota

; Palet OBJ 5: transparan, outline cokelat, warna NPC (DE),
; kulit. CGB saja; pemanggil DMG melewati lewat FLAG_CGB di
; PaletInterior, Tia dicek di sini.
TulisPaletNpcKota:
    ld a, [FLAG_CGB]
    or a
    ret z
    ld a, $A8               ; indeks palet OBJ 5 + auto-increment
    ldh [$FF6A], a
    xor a
    ldh [$FF6B], a
    ldh [$FF6B], a
    ld a, $88
    ldh [$FF6B], a
    ld a, $08
    ldh [$FF6B], a          ; warna 1 $0888 outline
    ld a, e
    ldh [$FF6B], a
    ld a, d
    ldh [$FF6B], a          ; warna 2 NPC
    ld a, $5F
    ldh [$FF6B], a
    ld a, $53
    ldh [$FF6B], a          ; warna 3 $535F kulit
    ret

; Segarkan tile NPC kota 8 byte/frame ganjil (HUD genap; NPC farm
; ganjil juga, jadi CGB dilewati bila mod NPC farm terpasang
; karena tile $D0-$D5 yang sama sudah disegarkannya).
RefreshTileNpcKota:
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
    ld hl, TabelTileNpcKota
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
    ld hl, TabelTujuanNpcKotaDmg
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

TabelTujuanNpcKotaDmg:
    dw $8CA0, $8CA8, $8CB0, $8CB8, $8CC0, $8CC8, $8CD0, $8CD8
    dw $8DA0, $8DA8, $8DB0, $8DB8

; Tile sprite bentuk redesain pemilik (sama NPC farm, palet
; warna membedakan NPC kota). Urutan bawah, tengah, atas.
TabelTileNpcKota:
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

; Halaman dialog NPC kota di padding bank 11 $7C17 (946 byte,
; muat run $FF 1001 byte). Dulu di bank 9 $7700, tapi itu
; menimpa dialog level/hadiah NPC farm yang juga di sana
; (bug laten gabungan: dialog jadwal farm selamat karena
; offsetnya di luar jangkauan, dialog level tidak). Bank 15
; tidak muat dialog 7 id, bank 11 bebas di semua mod lain.
SECTION "kota_dialog", ROMX[$7C17], BANK[11]
INCLUDE "dialog_kota.inc"
CallbackDialogKota:
    ret
