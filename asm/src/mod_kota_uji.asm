; Mod kota tahap 7 jalur C — KOTA TUNTAS, HM GBC (USA).
; Lapisan kota jalan bebas; Sari/Raka berhati ada di
; mod_npc_kota_tahap6.asm. Builder tools/build_patch_kota_uji.py
; menggabungkan keduanya jadi SATU IPS kota tahap 7, diterapkan
; TERAKHIR sesudah HUD/teks/NPC farm (dispatcher superset).
;
; Isi tahap 7:
; 1. Delapan interior khas (mode 12 multiplex sub-area 0-7):
;    kedai Sari, bunga Rani, alat Dimas, restoran Bimo, bar jus
;    Lala + tukang kayu Beni (district utara mode 10), toko
;    hewan Darto + gereja Nadia (district barat mode 11).
;    Layout/prop tiap bangunan beda: data rect
;    tools/gen_interior_kota.py diekspansi saat setup mode 12
;    (hook situs soil lama) ke tilemap/atribut/grid.
; 2. Semua toko/jasa asli tersambung: ngobrol penjaga saat buka
;    membuka mode asli 20 bunga, 21 jus, 22 tukang kayu,
;    23 alat, 24 restoran, 25 hewan, 26 gereja (node kota
;    diset, keluar toko balik kota node mode 19 perilaku asli).
;    Kedai Sari jualan benih wortel + Raka kios pakan membuka
;    toko hewan asli ada di lapisan tahap 6.
; 3. MESIN JALAN NPC (permintaan pemilik, bisa dipakai ulang
;    NPC farm/pasangan/anak saat integrasi): tiap NPC punya
;    state 7 byte (kind/program, mode, x, y, arah+fase,
;    waypoint, timer). Arah sama enum pemain: 0 bawah/depan,
;    1 kiri, 2 kanan, 3 atas/belakang. Kecepatan 1px/3 frame
;    sama jalan pemain (tanpa lari), fase langkah 0 berdiri,
;    1 langkah, 2 berdiri, 3 langkah cermin (depan/belakang)
;    atau kaki rapat (samping), bob 1px saat langkah.
;    Sprite 3 set arah (depan/belakang/samping kanan, kiri
;    flip OAM) x 8 tile dari tools/gen_sprite_jalan.py.
;    NPC berkeliaran menyusuri rute persegi plaza/district,
;    penjaga mondar-mandir di belakang counter dan menoleh
;    ke pemain 4 arah. Jadwal berubah = jalan menyusuri rute
;    program (datang dari pintu, pulang ke pintu, Sari kedai
;    ke plaza siang, Raka utara-pusat-barat siang, Lala plaza
;    ke bar jus sore), bukan teleport; teleport hanya saat
;    pemain ganti area dan NPC sudah di posnya (warp area).
;    Program rute = tabel langkah (mode,x,y,flags) berurutan,
;    segmen beda mode disambung di pintu. NPC berhenti saat
;    dialog, pemain/NPC lain menghalangi, atau tile arah
;    baru belum termuat.
; 4. Slot tile dinamis: maks 3 NPC hadir bersamaan (termasuk
;    Sari/Raka) berbagi 3 slot. CGB tiap slot double-buffer
;    16 tile VRAM bank 1 ($A0/$B0/$C0): arah berikut dimuat
;    ke buffer pasif selagi jalan lurus, tukar buffer saat
;    belok tanpa morph. DMG 3 slot single-buffer tile celah
;    tersebar (lihat TabelTileSlotDmg), NPC disembunyikan
;    selagi tile arah baru dimuat. Refresh tetap 8 byte/
;    frame ganjil kecuali slot hati tahap 6 (frame genap HUD,
;    NPC farm dilewati dispatcher di mode kota).
; 5. NPC kota solid: sel grid di bawah sprite dibuat solid
;    (dua baris probe) dan dipulihkan persis saat NPC pindah/
;    hilang, jadi tidak ada collision tak terlihat dan tidak
;    ada lubang tak terlihat di counter.
; 6. Jadwal lengkap: penjaga interior jam buka (toko 08-18,
;    bar jus 18-24, gereja 08-18 termasuk Minggu), Minggu
;    libur berkeliaran dialog tutup, malam pulang jalan kaki.
;    Papan kota di kios pusat memberi info jam buka/libur.
; 7. District utara/barat berfungsi: bangunan bisa dimasuki,
;    keluar interior mendarat di depan bangunan asal district
;    itu, soil ladang Peri mode 10 juga di-NOP.
; 8. Perbaikan shipping Exit kota jam 16 tahap 6 dipertahankan.
;
; WRAM sesi kota: $CEF3-$CEFF lama + state NPC $CF20-$CF65,
; daftar hadir $CF66-$CF89, slot tile $CF8A-$CFA1, peta slot
; $CFA2-$CFAB, sel solid $CFAC-$CFBD, misc/temp $CFBE-$CFDF.
; Sari/Raka sesi tahap 6 $CF10-$CF18 disinkron mesin ini.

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
DEF MAGIC_KOTA   EQU $CEF3
DEF HITUNG_KOTA  EQU $CEF4
DEF TILE_IDX_KOTA EQU $CEF5
DEF SUBAREA_KOTA EQU $CEF6   ; 0 kedai 1 bunga 2 alat 3 restoran
                             ; 4 jus 5 kayu 6 hewan 7 gereja
DEF WARP_TOKO    EQU $CEFB   ; mode toko asli sesudah dialog
DEF NPC_X_KOTA   EQU $CEFE
DEF NPC_Y_KOTA   EQU $CEFF
DEF NODE_KOTA    EQU $CD2A
DEF WARP_MODE    EQU $CB50
DEF WARP_FADE    EQU $CB4F
DEF MENIT_SRAM   EQU $B881   ; 0..14, satuan 4 menit
DEF JAM_SRAM     EQU $B882
DEF TANGGAL_SRAM EQU $B883
DEF MUSIM_SRAM   EQU $B884
DEF SESI_TAHAP6  EQU $CF10   ; +1 mode, +2 npc (0 Sari 1 Raka)
DEF POST_TAHAP6  EQU $CF19   ; 1 Sari/Raka sudah di pos jadwal
DEF STATE_NPC    EQU $CF20   ; 10 NPC x 7: kind/prog, mode, x,
                             ; y, arah/fase, waypoint, timer
DEF HADIR        EQU $CF66   ; 3 entri x 12: idx,x,y,arah,gerak,
                             ; dialog,service,palet,slot,fase,
                             ; post,kind
DEF SLOT_NPC     EQU $CF8A   ; 3 slot x 8: npc, arah aktif,
                             ; arah buffer0, arah buffer1,
                             ; buffer aktif, arah muat,
                             ; buffer muat, potongan muat
DEF PETA_SLOT    EQU $CFA2   ; idx NPC -> slot + 1 (0 tidak ada)
DEF SOLID_SEBELUM EQU $CFAC  ; 6 sel x 3: indeks sel,id,flags
DEF HADIR_JUMLAH EQU $CFBE
DEF SOLID_JUMLAH EQU $CFBF
DEF KELUAR_SUB   EQU $CFC0   ; sub-area keluar interior + 1
DEF KELUAR_MODE  EQU $CFC1
DEF HADIR_MODE   EQU $CFC2
DEF MAGIC_ENTITY EQU $CFC3
DEF MODE_TERAKHIR EQU $CFC4
DEF MUAT_AKTIF   EQU $CFC5
DEF TEMP_IDX     EQU $CFC6
DEF TEMP_X       EQU $CFC7
DEF TEMP_Y       EQU $CFC8
DEF TEMP_TILE    EQU $CFC9
DEF TEMP_PALET   EQU $CFCA
DEF TEMP_ARAH    EQU $CFCB
DEF TEMP_GERAK   EQU $CFCC
DEF TEMP_PROG    EQU $CFCD
DEF TEMP_KIND    EQU $CFCE
DEF TEMP_RECT    EQU $CFCF
DEF TEMP_DIALOG  EQU $CFD0
DEF TEMP_SERVICE EQU $CFD1
DEF TEMP_SLOT    EQU $CFD2
DEF TEMP_STATE   EQU $CFD3   ; pointer state 16-bit
DEF TEMP_TARGET_X EQU $CFD5
DEF TEMP_TARGET_Y EQU $CFD6
DEF TEMP_FLAGS   EQU $CFD7
DEF TEMP_WAKTU   EQU $CFD8
DEF TEMP_MINGGU  EQU $CFD9
DEF TEMP_JADWAL  EQU $CFDA   ; pointer entri jadwal 16-bit
DEF SOLID_MODE   EQU $CFDC
DEF LANGKAH_RUMAH EQU $CFDF  ; 0-31 paruh tile, 32 palet, 33 beres

INCLUDE "mod_bersama.inc"
SECTION "kota_flag", ROM0[$00F3]
    db 1                    ; FLAG_MOD_KOTA

; Perbaikan shipping Exit kota jam 16 (bank 9 + DMG 41):
; koleksi di Exit di-NOP, event farm jam 17 mengoleksi sekali.
SECTION "kota_perbaikan_shipping", ROMX[$42C2], BANK[9]
    nop
    nop
    nop
SECTION "kota_perbaikan_shipping_dmg", ROMX[$42B5], BANK[41]
    nop
    nop
    nop

SECTION "kota_tabel_pesan", ROM0[$3421 + 85 * 3]
    dw DialogRani
    db BANK(DialogRani)
    dw DialogDimas
    db BANK(DialogDimas)
    dw DialogBimo
    db BANK(DialogBimo)
    dw DialogTutup
    db BANK(DialogTutup)
    dw DialogPapanKota
    db BANK(DialogPapanKota)
    dw DialogTia
    db BANK(DialogTia)
SECTION "kota_tabel_pesan_district", ROM0[$3421 + 94 * 3]
    dw DialogLala
    db BANK(DialogLala)
    dw DialogBeni
    db BANK(DialogBeni)
    dw DialogDarto
    db BANK(DialogDarto)
    dw DialogNadia
    db BANK(DialogNadia)

; --- NOP soil ladang Peri mode 10 + 11 (CGB bank 14) ---
; Mode 10: grid $67DF + cap $74F4 masih hidup tahap 6 dan
; menulis tanah ladang di district utara; sekarang di-NOP.
SECTION "kota_nop_soil10_cgb_grid", ROMX[$5BAE], BANK[14]
    nop
    nop
    nop
SECTION "kota_nop_soil10_cgb_cap", ROMX[$5BB6], BANK[14]
    nop
    nop
    nop
SECTION "kota_nop_soil11_cgb_grid", ROMX[$6260], BANK[14]
    nop
    nop
    nop
SECTION "kota_nop_soil11_cgb_cap", ROMX[$6268], BANK[14]
    nop
    nop
    nop
; Mode 12: situs soil grid diganti hook interior khas, cap NOP.
SECTION "kota_hook_interior_cgb", ROMX[$6761], BANK[14]
    ld hl, InteriorSetupCgb
    ld a, 14
    call $217F
SECTION "kota_nop_soil12_cgb_cap", ROMX[$676E], BANK[14]
    nop
    nop
    nop
; DMG bank 46 padanannya.
SECTION "kota_nop_soil10_dmg_grid", ROMX[$5B63], BANK[46]
    nop
    nop
    nop
SECTION "kota_nop_soil10_dmg_cap", ROMX[$5B6B], BANK[46]
    nop
    nop
    nop
SECTION "kota_nop_soil11_dmg_grid", ROMX[$6208], BANK[46]
    nop
    nop
    nop
SECTION "kota_nop_soil11_dmg_cap", ROMX[$6210], BANK[46]
    nop
    nop
    nop
SECTION "kota_hook_interior_dmg", ROMX[$66FC], BANK[46]
    ld hl, InteriorSetupDmg
    ld a, 46
    call $217F
SECTION "kota_nop_soil12_dmg_cap", ROMX[$6709], BANK[46]
    nop
    nop
    nop

; --- Handler pintu keluar id $21 dialihkan (district) ---
SECTION "kota_pintu_jp_cgb", ROMX[$44E6], BANK[14]
    jp PintuKeluarCgb
SECTION "kota_pintu_jp_dmg", ROMX[$44C3], BANK[46]
    jp PintuKeluarDmg

; --- Spawn/scroll balik pusat dari interior ($CC7A=4), CGB ---
SECTION "kota_spawn_jp_cgb", ROMX[$5142], BANK[14]
    jp SpawnKotaCgb
SECTION "kota_scroll_jp_cgb", ROMX[$517B], BANK[14]
    jp ScrollKotaCgb
SECTION "kota_spawn_jp_dmg", ROMX[$511F], BANK[46]
    jp SpawnKotaDmg
SECTION "kota_scroll_jp_dmg", ROMX[$5158], BANK[46]
    jp ScrollKotaDmg

; --- Area soil mati bank 14/46: spawn pusat, pintu district,
; ekspansi interior khas. Fungsi soil asli hanya dipanggil dari
; setup mode 10/11/12 dan semua panggilannya sudah di-NOP/di-
; alihkan di atas; fungsi hidup berikutnya bank 14 $7EB8,
; bank 46 $7E53, jadi wilayah ini aman dipakai kode kota. ---
MACRO PintuKeluar
PintuKeluar\1:
    ld a, [MODE_GAME]
    cp 12
    jr nz, .pusat
    ld a, [SUBAREA_KOTA]
    cp 4
    jr c, .pusat            ; interior pusat: perilaku asli
    cp 8
    jr nc, .pusat
    inc a
    ld [KELUAR_SUB], a           ; KELUAR_SUB = sub-area + 1
    ld a, [SUBAREA_KOTA]
    cp 6
    ld a, 10                ; utara
    ld b, 2                 ; CC7B asal utara
    jr c, .tujuan
    ld a, 11                ; barat
    ld b, 3
.tujuan:
    ld [KELUAR_MODE], a           ; KELUAR_MODE
    ld [$CB50], a
    ld a, b
    ld [$CC7B], a
    jp \2
.pusat:
    xor a
    ld [$CC7B], a
    ld a, 8
    ld [$CB50], a
    jp \2
ENDM

; Pola tile interior per indeks char (gen_interior_kota.py):
; tile 2x2, atribut CGB, id grid, flags grid.
MACRO PolaInterior
PolaInterior\1:
    db $E9,$E9,$F9,$F9, 0, $00,$81   ; 0 dinding
    db $E8,$E9,$F8,$F9, 1, $00,$81   ; 1 rak
    db $62,$65,$72,$75, 2, $00,$81   ; 2 counter
    db $62,$65,$F8,$FB, 2, $00,$81   ; 3 meja makan
    db $E6,$E7,$F6,$F7, 1, $00,$81   ; 4 tanaman
    db $62,$65,$72,$75, 1, $00,$81   ; 5 peti
    db $52,$53,$54,$55, 0, $00,$81   ; 6 bangku
    db $38,$38,$38,$38, 0, $00,$00   ; 7 karpet
    db $48,$49,$58,$59, 0, $21,$81   ; 8 pintu keluar
ENDM

; Ekspansi interior sub-area ke tilemap $9800, atribut CGB
; VRAM bank 1 $9800, grid WRAM $D800. Jalan saat setup mode 12
; sesudah tilemap/grid asli dimuat, sebelum LCDC dinyalakan.
MACRO InteriorSetup
InteriorSetup\1:
    push af
    push bc
    push de
    push hl
    ; Lantai + atribut kosong + grid bebas.
    ld hl, $9800
    ld bc, 1024
.isi_lantai:
    ld a, $20
    ld [hl+], a
    dec bc
    ld a, b
    or c
    jr nz, .isi_lantai
    ld a, [FLAG_CGB]
    or a
    jr z, .grid
    ld a, 1
    ldh [$FF4F], a
    ld hl, $9800
    ld bc, 1024
.isi_atribut:
    xor a
    ld [hl+], a
    dec bc
    ld a, b
    or c
    jr nz, .isi_atribut
    xor a
    ldh [$FF4F], a
.grid:
    ld hl, $D800
    ld bc, 510
.isi_grid:
    xor a
    ld [hl+], a
    dec bc
    ld a, b
    or c
    jr nz, .isi_grid
    ; Pointer rect sub-area: lewati terminator $FF sebelumnya.
    ld a, [SUBAREA_KOTA]
    cp 8
    jr c, .sub_ok
    xor a
.sub_ok:
    ld b, a
    ld hl, DataInteriorKota\1
.lewati:
    ld a, b
    or a
    jr z, .rect
.cari_akhir:
    ld a, [hl+]
    cp $FF
    jr nz, .lewati_byte
    dec b
    jr .lewati
.lewati_byte:
    inc hl
    inc hl
    jr .cari_akhir
.rect:
    ld a, [hl+]
    cp $FF
    jp z, .selesai
    ld [TEMP_IDX], a           ; indeks char
    ld a, [hl+]
    ld [TEMP_X], a           ; x | y<<4
    ld a, [hl+]
    ld [TEMP_Y], a           ; lebar | tinggi<<4
    push hl
    call GambarRect\1
    pop hl
    jr .rect
.selesai:
    xor a
    ld [HADIR_JUMLAH], a           ; daftar hadir dibangun VBlank
    ld [SOLID_JUMLAH], a           ; sel solid lama tidak berlaku
    pop hl
    pop de
    pop bc
    pop af
    ret

; Gambar satu rect TEMP_IDX/X/Y ke tilemap+atribut+grid.
GambarRect\1:
    ld a, [TEMP_Y]
    and $0F
    ld c, a                 ; C = lebar
    ld a, [TEMP_Y]
    swap a
    and $0F
    ld b, a                 ; B = tinggi
.baris:
    push bc
    ld a, [TEMP_X]
    and $0F
    ld d, a                 ; D = x berjalan
.kolom:
    push bc
    push de
    call GambarSel\1
    pop de
    pop bc
    inc d
    dec c
    jr nz, .kolom
    pop bc
    ld a, [TEMP_X]
    add a, $10              ; y + 1
    ld [TEMP_X], a
    dec b
    jr nz, .baris
    ret

; Gambar sel D=x, y dari TEMP_Y nibble atas.
GambarSel\1:
    ld a, d
    ld [TEMP_TILE], a           ; x sel (D dipakai hitung alamat)
    ; HL = pola char.
    ld a, [TEMP_IDX]
    ld b, a
    add a, a
    add a, a
    add a, a
    sub b                   ; indeks * 7
    ld hl, PolaInterior\1
    rst $38
    push hl                 ; pola
    ; DE tilemap = $9800 + (y*2)*32 + x*2.
    ld a, [TEMP_X]
    swap a
    and $0F
    add a, a
    ld e, a
    ld d, 0
    sla e
    rl d
    sla e
    rl d
    sla e
    rl d
    sla e
    rl d
    sla e
    rl d                    ; DE = y * 64
    ld a, d
    add a, $98
    ld d, a
    ld a, e
    ld b, a
    ld a, d
    ; tambah x*2 ke DE lewat HL sementara
    ld h, d
    ld l, b
    ld a, [TEMP_TILE]
    add a, a
    ld e, a
    ld d, 0
    add hl, de
    ld e, l
    ld d, h                 ; DE = tilemap sel
    pop hl                  ; pola
    ld a, [hl+]
    ld [de], a
    inc de
    ld a, [hl+]
    ld [de], a
    ld a, e
    add a, 31
    ld e, a
    jr nc, .tanpa_carry1
    inc d
.tanpa_carry1:
    ld a, [hl+]
    ld [de], a
    inc de
    ld a, [hl+]
    ld [de], a
    ; Atribut CGB empat tile sama.
    push hl
    ld a, [hl]              ; atribut pola +4
    ld b, a
    ld a, [FLAG_CGB]
    or a
    jr z, .grid_sel
    ld a, 1
    ldh [$FF4F], a
    ld a, b
    ld [de], a
    dec de
    ld [de], a
    ld a, e
    sub 32
    ld e, a
    jr nc, .tanpa_carry2
    dec d
.tanpa_carry2:
    ld a, b
    ld [de], a
    inc de
    ld [de], a
    xor a
    ldh [$FF4F], a
.grid_sel:
    pop hl
    inc hl                  ; id grid pola +5
    ; DE grid = $D800 + y*34 + x*2. D masih x sel.
    ld a, [TEMP_X]
    swap a
    and $0F
    ld e, a
    ld d, 0
    ; y*34 = y*32 + y*2
    sla e
    rl d
    push de
    sla e
    rl d
    sla e
    rl d
    sla e
    rl d
    sla e
    rl d
    pop bc
    ld a, e
    add a, c
    ld e, a
    ld a, d
    adc a, b
    ld d, a
    ld a, [TEMP_TILE]
    add a, a
    add a, e
    ld e, a
    jr nc, .tanpa_carry3
    inc d
.tanpa_carry3:
    ld a, d
    add a, $D8
    ld d, a
    ld a, [hl+]
    ld [de], a
    inc de
    ld a, [hl]
    ld [de], a
    ret
ENDM

SECTION "kota_soil_cgb", ROMX[$67F8], BANK[14]
SpawnKotaCgb:
    ld a, [$CC7A]
    cp 4
    jr nz, .asli
    call SubareaPusatValid
    add a, a
    add a, a
    add a, a
    add a, a
    ld hl, TabelKeluarInteriorCgb
    rst $38
    jp $514B
.asli:
    ld hl, $51AB
    ld a, [$CC7A]
    call $0A3E
    jp $514B
ScrollKotaCgb:
    ld a, [$CC7A]
    cp 4
    jr nz, .asli
    call SubareaPusatValid
    add a, a
    ld hl, TabelScrollInterior
    rst $38
    ld a, [hl+]
    ldh [$FF93], a
    ld a, [hl]
    ldh [$FF91], a
    ret
.asli:
    ld a, [$CC7A]
    rst $00
    dw $5187, $5190, $5199, $51A2
SubareaPusatValid:
    ld a, [SUBAREA_KOTA]
    cp 4
    ret c
    xor a
    ret
TabelScrollInterior:
    db 8, 0
    db 72, 0
    db 8, 96
    db 72, 96
TabelKeluarInteriorCgb:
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
    PintuKeluar Cgb, $4520
    PolaInterior Cgb
    InteriorSetup Cgb
INCLUDE "interior_kota_cgb.inc"

SECTION "kota_soil_dmg", ROMX[$6793], BANK[46]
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
    PintuKeluar Dmg, $44FD
    PolaInterior Dmg
    InteriorSetup Dmg
INCLUDE "interior_kota_dmg.inc"

; --- Append sprite NPC kota hadir (bank 15) ---
; --- Append sprite NPC kota hadir (bank 15) ---
SECTION "kota_append", ROMX[$78AE], BANK[15]
KotaAppend:
    push af
    push bc
    push de
    push hl
    ; Bangun ulang daftar hadir dari state: logika game mode
    ; kota bisa menimpa byte jumlah di antara VBlank/append.
    ld a, [MODE_GAME]
    cp 8
    jr z, .bangun
    cp 10
    jr z, .bangun
    cp 11
    jr z, .bangun
    cp 12
    jr nz, .cek_mode
.bangun:
    ld hl, BuatHadirKota
    ld a, 14
    call $217F
.cek_mode:
    ld a, [HADIR_MODE]
    ld b, a
    ld a, [MODE_GAME]
    cp b
    jr nz, .selesai
    ld a, [HADIR_JUMLAH]
    or a
    jr z, .selesai
    cp 4
    jr c, .jumlah_ok
    ld a, 3
.jumlah_ok:
    ld b, a
    ld hl, HADIR
.loop:
    push bc
    push hl
    ld a, [hl]
    cp 8
    jr nc, .lewati          ; Sari/Raka digambar tahap 6
    call GambarEntityKota
.lewati:
    pop hl
    ld de, 12
    add hl, de
    pop bc
    dec b
    jr nz, .loop
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; Gambar entity HL: idx,x,y,arah,gerak,dialog,service,palet,
; slot,fase,post,kind. Tile dari slot dinamis mesin jalan.
GambarEntityKota:
    ld a, [hl+]
    ld [TEMP_IDX], a
    ld a, [hl+]
    ld [NPC_X_KOTA], a
    ld a, [hl+]
    ld [NPC_Y_KOTA], a
    ld a, [hl+]
    ld [TEMP_ARAH], a
    ld a, [hl+]
    ld [TEMP_GERAK], a
    inc hl
    inc hl
    ld a, [hl+]
    ld [TEMP_PALET], a
    ld a, [hl+]
    ld [TEMP_SLOT], a
    ld a, [hl]
    ld [TEMP_FLAGS], a      ; fase jalan 0..3
    ; Slot harus milik NPC ini dan buffer aktif berisi arah
    ; yang diminta (CGB boleh arah lama selagi arah baru
    ; dimuat ke buffer pasif; DMG sembunyi sampai siap).
    ld a, [TEMP_SLOT]
    cp 3
    ret nc
    add a, a
    add a, a
    add a, a
    ld hl, SLOT_NPC
    rst $38
    ld a, [hl]
    ld b, a
    ld a, [TEMP_IDX]
    cp b
    ret nz
    inc hl
    inc hl
    inc hl
    inc hl
    ld a, [hl]              ; buffer aktif
    ld b, a
    dec hl
    dec hl
    ld a, b
    or a
    jr z, .buffer_ok
    inc hl
.buffer_ok:
    ld a, [hl]              ; arah set buffer aktif
    cp 3
    ret nc                  ; belum ada tile siap
    ld [TEMP_TILE], a       ; arah set tampil 0/1/2
    ld a, [FLAG_CGB]
    or a
    jr nz, .siap
    ; DMG: arah tampil harus sama arah gerak.
    ld a, [TEMP_ARAH]
    call ArahSetAppend
    ld b, a
    ld a, [TEMP_TILE]
    cp b
    ret nz
.siap:
    ldh a, [OAM_TERPAKAI]
    cp 160 - 24 + 1
    ret nc
    ld a, [PEMAIN_X + 1]
    or a
    ret nz
    ld a, [PEMAIN_Y + 1]
    or a
    ret nz
    ld a, [NPC_X_KOTA]
    ld b, a
    ld a, [PEMAIN_X]
    ld c, a
    ld a, b
    sub c
    ld d, a
    cp 96
    jr c, .dx_ok
    cp 160
    ret c
.dx_ok:
    ld a, [PEMAIN_LAYAR_X]
    add a, d
    ld d, a
    cp 169
    ret nc
    ld a, [NPC_Y_KOTA]
    ld b, a
    ld a, [PEMAIN_Y]
    ld c, a
    ld a, b
    sub c
    ld e, a
    cp 96
    jr c, .dy_ok
    cp 160
    ret c
.dy_ok:
    ld a, [PEMAIN_LAYAR_Y]
    sub 8
    add a, e
    ld e, a
    ; Bob 1px pada fase langkah, seperti ayunan jalan pemain.
    ld a, [TEMP_FLAGS]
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
    call TulisTileAttrEntity
    ld a, e
    cp 161
    jr c, .y_kanan_ok
    xor a
.y_kanan_ok:
    ld [hl+], a
    ld a, d
    add a, 8
    ld [hl+], a
    call TulisTileAttrEntity
    ld a, e
    sub 8
    ld e, a
    dec c
    jr nz, .baris
    ldh a, [OAM_TERPAKAI]
    add a, 24
    ldh [OAM_TERPAKAI], a
    ret

; Arah gerak A -> arah set sprite: bawah 0, atas 1, samping 2.
ArahSetAppend:
    or a
    ret z
    cp 3
    ld a, 1
    ret z
    ld a, 2
    ret

; Tile + atribut sprite berikutnya entity. Urutan gambar
; bawah, tengah, atas. Fase 1 kaki langkah, fase 3 langkah
; cermin depan/belakang (tukar kiri/kanan + flip) atau kaki
; rapat samping. Arah kiri flip samping kanan.
TulisTileAttrEntity:
    push bc
    push de
    ld a, [TILE_IDX_KOTA]
    inc a
    ld [TILE_IDX_KOTA], a
    dec a
    ld b, a                 ; indeks sprite 0..5
    ; Cermin utuh: fase 3 depan/belakang, dan arah kiri
    ; (set samping kanan dibalik: tukar tile + flip OAM).
    xor a
    ld [TEMP_GERAK], a      ; flag cermin sementara
    ld a, [TEMP_TILE]
    cp 2
    jr nz, .cek_fase_cermin
    ld a, [TEMP_ARAH]
    cp 1
    jr nz, .tanpa_cermin
    jr .cermin
.cek_fase_cermin:
    ld a, [TEMP_FLAGS]
    cp 3
    jr nz, .tanpa_cermin
.cermin:
    ld a, 1
    ld [TEMP_GERAK], a
.tanpa_cermin:
    ld a, b
    and 1
    ld c, a                 ; sisi
    ld a, [TEMP_GERAK]
    xor c
    ld c, a
    ld a, b
    and $FE                 ; baris * 2
    add a, c
    ld b, a                 ; offset tile dalam set
    ; Kaki langkah baris bawah fase ganjil, kecuali fase 3
    ; samping (kaki rapat).
    ld a, b
    cp 2
    jr nc, .offset_ok
    ld a, [TEMP_FLAGS]
    and 1
    jr z, .offset_ok
    ld a, [TEMP_FLAGS]
    cp 3
    jr nz, .langkah
    ld a, [TEMP_TILE]
    cp 2
    jr z, .offset_ok
.langkah:
    ld a, b
    add a, 6
    ld b, a
.offset_ok:
    ld a, [FLAG_CGB]
    or a
    jr z, .dmg
    ; Tile dasar slot: $A0 + slot*16 + buffer aktif*8.
    push hl
    ld a, [TEMP_SLOT]
    add a, a
    add a, a
    add a, a
    ld hl, SLOT_NPC + 4
    rst $38
    ld a, [hl]
    add a, a
    add a, a
    add a, a
    ld c, a
    ld a, [TEMP_SLOT]
    swap a
    add a, c
    add a, $A0
    add a, b
    pop hl
    ld [hl+], a
    ld a, [TEMP_PALET]
    add a, $08              ; VRAM bank 1
    jr .atribut
.dmg:
    push hl
    ld a, [TEMP_SLOT]
    add a, a
    add a, a
    add a, a
    add a, b
    ld hl, TabelTileSlotDmg
    rst $38
    ld a, [hl]
    pop hl
    ld [hl+], a
    xor a
.atribut:
    ld b, a
    ld a, [TEMP_GERAK]
    or a
    jr z, .simpan_atribut
.flip:
    ld a, b
    or $20
    ld b, a
.simpan_atribut:
    ld a, b
    ld [hl+], a
    pop de
    pop bc
    ret

; Tile celah DMG per slot (bank 0, tidak dipakai tilemap/
; dialog kota): slot 0 celah lama, slot 1/2 celah kosong
; teramati pusat/interior/dialog. Hati tetap $DD.
TabelTileSlotDmg:
    db $CA, $CB, $CC, $CD, $DA, $DB, $CE, $CF
    db $B8, $B9, $BA, $BD, $BE, $BF, $C8, $C9
    db $D8, $D9, $DE, $F0, $F1, $08, $09, $15

; --- VBlank kota: jadwal, gerak, solid, dialog, sprite ---
SECTION "kota_vblank", ROMX[$7B00], BANK[15]
KotaVBlank:
    push af
    push bc
    push de
    push hl
    ld a, [MODE_GAME]
    cp 8
    jr z, .mode_kota
    cp 10
    jr z, .mode_kota
    cp 11
    jr z, .mode_kota
    cp 12
    jr z, .mode_kota
    xor a
    ld [HADIR_JUMLAH], a
    ld [SOLID_JUMLAH], a
    ld [MUAT_AKTIF], a
    ld a, [MODE_GAME]
    ld [MODE_TERAKHIR], a
    jr .selesai
.mode_kota:
    call AktifkanSramKota
    call CekKeluarDistrict
    call DeteksiSubarea
    ; Refresh tile + palet dijalankan dispatcher VBlank paling
    ; awal (LY147) sebelum HUD/tahap 6: sesudah tahap 6 sudah
    ; LY1 frame berikut dan tulis VRAM sebagian diabaikan.
    ld hl, PulihkanSolidKota
    ld a, 14
    call $217F
    ld hl, BuatHadirKota
    ld a, 14
    call $217F
    ld hl, GerakEntityKota
    ld a, 14
    call $217F
    ld hl, TulisSolidKota
    ld a, 14
    call $217F
    call CekWarpToko
    call CekDialogKota
    ; Palet ditulis akhir VBlank kota sesudah dispatch mode:
    ; dispatch mode menimpa palet OBJ 5 bila ditulis lebih awal.
    call TulisPaletEntity
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

AktifkanSramKota:
    ld a, $0A
    ld [$0000], a
    xor a
    ld [$4000], a
    ret

; Mendarat depan bangunan district utara/barat sesudah keluar
; interior: posisi/layar/scroll/hadap diset sekali di frame
; pertama mode tujuan (fade masih menutup layar).
CekKeluarDistrict:
    ld a, [KELUAR_SUB]
    or a
    ret z
    ld a, [KELUAR_MODE]
    ld b, a
    ld a, [MODE_GAME]
    cp b
    ret nz
    ld a, [KELUAR_SUB]
    dec a
    sub 4                   ; sub-area 4..7 -> indeks 0..3
    add a, a
    add a, a
    add a, a               ; entri 8 byte
    ld hl, TabelKeluarDistrict
    rst $38
    ld a, [hl+]
    ld [PEMAIN_X], a
    xor a
    ld [PEMAIN_X + 1], a
    ld a, [hl+]
    ld [PEMAIN_Y], a
    xor a
    ld [PEMAIN_Y + 1], a
    ld a, [hl+]
    ld [PEMAIN_LAYAR_X], a
    ld a, [hl+]
    ld [PEMAIN_LAYAR_Y], a
    ld a, [hl+]
    ldh [$FF93], a
    ld a, [hl+]
    ldh [$FF91], a
    ld a, [hl]
    ld [$C60D], a           ; hadap selatan
    xor a
    ld [KELUAR_SUB], a
    ret

; x, y, layar x, layar y, scroll x, scroll y, hadap, cadangan.
TabelKeluarDistrict:
    db 72, 72, 64, 72, 8, 0, 0, 0     ; jus utara barat
    db 168, 72, 96, 72, 72, 0, 0, 0   ; kayu utara timur
    db 72, 72, 64, 72, 8, 0, 0, 0     ; hewan barat barat
    db 168, 72, 96, 72, 72, 0, 0, 0   ; gereja barat timur

; Sub-area dari posisi pemain dekat bangunan: pusat 0-3,
; utara 4-5, barat 6-7. Pendekatan terakhir sebelum pintu
; yang menentukan interiornya.
DeteksiSubarea:
    ld a, [MODE_GAME]
    cp 12
    ret z
    ld a, [PEMAIN_Y + 1]
    or a
    ret nz
    ld a, [PEMAIN_X + 1]
    or a
    ret nz
    ld a, [MODE_GAME]
    cp 8
    jr nz, .district
    ld a, [PEMAIN_Y]
    cp 88
    jr c, .pusat_utara
    cp 160
    ret c
    ld a, [PEMAIN_X]
    cp 120
    ld a, 2
    jr c, .simpan
    ld a, 3
    jr .simpan
.pusat_utara:
    ld a, [PEMAIN_X]
    cp 120
    ld a, 0
    jr c, .simpan
    ld a, 1
    jr .simpan
.district:
    ld a, [PEMAIN_Y]
    cp 88
    ret nc
    ld a, [MODE_GAME]
    cp 10
    ld b, 4
    jr z, .district_x
    ld b, 6
.district_x:
    ld a, [PEMAIN_X]
    cp 120
    ld a, b
    jr c, .simpan
    inc a
.simpan:
    ld [SUBAREA_KOTA], a
    ret

; Dialog/warp toko/palet di ekor bank 15 sesudah VBlank kota
; (bank 14 entity penuh oleh mesin jalan + tabel rute).
SECTION "kota_dialog_kode", ROMX[$7D00], BANK[15]
; Warp ke toko/jasa asli sesudah dialog penjaga tutup.
CekWarpToko:
    ld a, [WARP_TOKO]
    or a
    ret z
    cp 20
    jr c, .batal
    cp 27
    jr nc, .batal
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
    sub 20
    ld hl, TabelNodeToko
    rst $38
    ld a, [hl]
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

; Node kota mode 19 per service 20..26.
TabelNodeToko:
    db 1, 2, 3, 5, 6, 7, 4

; Trigger dialog NPC kota hadir terdekat di zona sekelilingnya
; (Sari/Raka lapisan tahap 6), atau papan kota kios pusat.
CekDialogKota:
    ld a, [DIALOG_ID]
    cp $FF
    ret nz
    ld a, [DIALOG_AKTIF]
    or a
    ret nz
    ldh a, [TOMBOL_BARU]
    bit 0, a
    ret z
    ld a, [PEMAIN_X + 1]
    or a
    ret nz
    ld a, [PEMAIN_Y + 1]
    or a
    ret nz
    ld a, [HADIR_JUMLAH]
    or a
    jr z, .papan
    ld b, a
    ld a, $FF
    ld [TEMP_GERAK], a      ; jarak entity terdekat
    ld hl, HADIR
.loop:
    push bc
    push hl
    ld a, [hl]
    cp 8
    jr nc, .berikut         ; Sari/Raka dialog tahap 6
    inc hl
    ld a, [hl+]
    ld [TEMP_X], a
    ld a, [hl+]
    ld [TEMP_Y], a
    inc hl
    inc hl
    ld b, [hl]
    inc hl
    ld c, [hl]
    ld a, [TEMP_X]
    ld d, a
    ld a, [PEMAIN_X]
    sub d
    ld e, a
    add a, 32
    cp 64
    jr nc, .berikut
    ld a, e
    bit 7, a
    jr z, .dx_ok
    cpl
    inc a
.dx_ok:
    ld d, a
    ld a, [TEMP_Y]
    ld e, a
    ld a, [PEMAIN_Y]
    sub e
    ld e, a
    add a, 40
    cp 80
    jr nc, .berikut
    ld a, e
    bit 7, a
    jr z, .dy_ok
    cpl
    inc a
.dy_ok:
    add a, d
    ld e, a
    ld a, [TEMP_GERAK]
    cp e
    jr c, .berikut
    jr z, .berikut
    ld a, e
    ld [TEMP_GERAK], a
    ld a, b
    ld [TEMP_IDX], a
    ld a, c
    ld [TEMP_TILE], a
.berikut:
    pop hl
    ld de, 12
    add hl, de
    pop bc
    dec b
    jr nz, .loop
    ld a, [TEMP_GERAK]
    cp $FF
    jr nz, .tampil_entity
.papan:
    ld a, [MODE_GAME]
    cp 8
    ret nz
    ld a, [PEMAIN_Y]
    sub 120
    add a, 24
    cp 48
    ret nc
    ld a, [PEMAIN_X]
    sub 56
    add a, 24
    cp 48
    jr c, .tampil_papan
    ld a, [PEMAIN_X]
    sub 184
    add a, 24
    cp 48
    ret nc
.tampil_papan:
    ld a, 89
    ld [TEMP_IDX], a
    xor a
    ld [TEMP_TILE], a
.tampil_entity:
    ld a, [TEMP_TILE]
    or a
    jr z, .tanpa_service
    ld [WARP_TOKO], a
.tanpa_service:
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
    and 1
    jr z, .offset0
    ld de, 86
    jr .tampil
.offset0:
    ld de, 0
.tampil:
    ld a, e
    ld [DIALOG_OFFSET], a
    ld a, d
    ld [DIALOG_OFFSET + 1], a
    xor a
    ld [DIALOG_POS], a
    ld a, [TEMP_IDX]
    call $3F52              ; ShowMessage(id pesan)
    xor a
    call $1658
    ret

; Palet OBJ NPC kota hadir (Sari/Raka palet tahap 6).
SECTION "kota_palet_kode", ROMX[$7E50], BANK[15]
TulisPaletEntity:
    ld a, [FLAG_CGB]
    or a
    ret z
    ld a, [HADIR_JUMLAH]
    or a
    ret z
    ld b, a
    ld hl, HADIR
.loop:
    push bc
    push hl
    ld a, [hl]
    cp 8
    jr nc, .berikut
    ld [TEMP_IDX], a
    ld de, 7
    add hl, de
    ld a, [hl]
    ld [TEMP_PALET], a
    call TulisSatuPalet
.berikut:
    pop hl
    ld de, 12
    add hl, de
    pop bc
    dec b
    jr nz, .loop
    ret

TulisSatuPalet:
    ld a, [TEMP_PALET]
    add a, a
    add a, a
    add a, a
    add a, $80
    ldh [$FF6A], a
    xor a
    ldh [$FF6B], a
    ldh [$FF6B], a
    ld a, $88
    ldh [$FF6B], a
    ld a, $08
    ldh [$FF6B], a          ; outline $0888
    ld a, [TEMP_IDX]
    add a, a
    ld hl, TabelPaletKota
    rst $38
    ld a, [hl+]
    ldh [$FF6B], a
    ld a, [hl]
    ldh [$FF6B], a
    ld a, $5F
    ldh [$FF6B], a
    ld a, $53
    ldh [$FF6B], a          ; kulit $535F
    ret

; Salinan warna khas di bank 15: TabelNpcKota ada di bank 14
; dan tidak terbaca dari kode palet bank 15.
TabelPaletKota:
    dw $495C, $7186, $121E, $6914
    dw $13FF, $1152, $294A, $7208

; --- Mesin jalan NPC kota (bank 14 area soil mati) ---
; State per NPC, jadwal program rute, gerak waypoint, solid,
; dialog, palet. Refresh tile slot di bank 46 bersama data
; sprite jalan. Pola ini yang dipakai ulang integrasi NPC
; farm/pasangan/anak: tambah entri jadwal + rute persegi/
; program, state/slot/animasi sama.
SECTION "kota_entity", ROMX[$6D00], BANK[14]
; Aktifkan SRAM bank 0 (versi bank 14; jangan panggil label
; bank 15 langsung dari sini).
AktifkanSramEntity:
    ld a, $0A
    ld [$0000], a
    xor a
    ld [$4000], a
    ret

; A=1 bila Minggu (rumus hari pekan sama NPC farm/tahap 6).
MingguKota:
    call AktifkanSramEntity
    ld a, [MUSIM_SRAM]
    ld b, a
    add a, a
    add a, a
    add a, a
    add a, a
    add a, a
    sub b
    sub b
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
    ld a, 1
    ret z
    xor a
    ret

; Tabel NPC idx: dialog, service mode. Warna khas di
; TabelPaletKota bank 15, node toko dari service.
; idx 0 Rani 1 Dimas 2 Bimo 3 Tia 4 Lala 5 Beni 6 Darto
; 7 Nadia 8 Sari 9 Raka.
TabelNpcKota:
    db 85, 20, 86, 23, 87, 24, 90, 0, 94, 21
    db 95, 22, 96, 25, 97, 26, 84, 0, 91, 0

; Rute persegi berkeliaran: x1,y1,x2,y2,mode. NPC menyusuri
; empat sudut berurutan, belok tiap sudut (4 arah terbukti).
TabelRectJalan:
    db 72, 152, 168, 168, 8     ; 0 Tia pusat
    db 88, 104, 152, 120, 8     ; 1 Sari siang pusat
    db 88, 120, 152, 136, 8     ; 2 Raka Minggu pusat
    db 64, 88, 176, 104, 8      ; 3 Rani Minggu pusat
    db 72, 88, 168, 104, 10     ; 4 Raka pagi utara
    db 64, 120, 104, 152, 10    ; 5 Lala utara
    db 72, 88, 168, 104, 10     ; 6 Beni Minggu utara
    db 120, 168, 168, 184, 10   ; 7 Bimo Minggu utara
    db 72, 88, 168, 104, 11     ; 8 Raka siang barat
    db 88, 120, 152, 136, 11    ; 9 Sari Minggu barat
    db 72, 88, 168, 104, 11     ; 10 Dimas Minggu barat
    db 72, 152, 168, 168, 11    ; 11 Darto Minggu barat

; Pos penjaga interior: sub-area, x1, x2, y. Mondar-mandir
; x1..x2 di belakang counter, menoleh ke pemain.
TabelPenjagaJalan:
    db 0, 104, 136, 72          ; Sari kedai
    db 1, 56, 88, 72            ; Rani bunga
    db 2, 152, 184, 72          ; Dimas alat
    db 3, 104, 136, 72          ; Bimo restoran
    db 4, 152, 184, 72          ; Lala bar jus
    db 5, 56, 88, 72            ; Beni tukang kayu
    db 6, 104, 136, 72          ; Darto toko hewan
    db 7, 104, 136, 56          ; Nadia gereja

; Jadwal per NPC: hari (0 weekday 1 Minggu 2 tiap hari),
; mulai, selesai (jam*4 + menit/4, satuan 15 menit), kind
; (0 pulang 1 rute persegi 2 penjaga 3 program rute), mode,
; rect/penjaga/program, dialog override (0 tabel), service
; override ($FF tabel). Transisi 30 menit sebelum/sesudah
; jam pos supaya NPC jalan kaki masuk/keluar, bukan teleport.
TabelJadwalNpc:
    dw JadwalRani, JadwalDimas, JadwalBimo, JadwalTia
    dw JadwalLala, JadwalBeni, JadwalDarto, JadwalNadia
    dw JadwalSari, JadwalRaka
JadwalRani:
    db 0, 30, 32, 3, 8, 0, 88, 0
    db 0, 32, 72, 2, 12, 1, 0, $FF
    db 0, 72, 74, 3, 12, 1, 88, 0
    db 1, 22, 24, 3, 8, 22, 88, 0
    db 1, 24, 72, 1, 8, 3, 88, 0
    db 1, 72, 74, 3, 8, 23, 88, 0
    db $FF
JadwalDimas:
    db 0, 30, 32, 3, 8, 2, 88, 0
    db 0, 32, 72, 2, 12, 2, 0, $FF
    db 0, 72, 74, 3, 12, 3, 88, 0
    db 1, 22, 24, 3, 11, 28, 88, 0
    db 1, 24, 72, 1, 11, 10, 88, 0
    db 1, 72, 74, 3, 11, 29, 88, 0
    db $FF
JadwalBimo:
    db 0, 30, 32, 3, 8, 4, 88, 0
    db 0, 32, 72, 2, 12, 3, 0, $FF
    db 0, 72, 74, 3, 12, 5, 88, 0
    db 1, 22, 24, 3, 10, 26, 88, 0
    db 1, 24, 72, 1, 10, 7, 88, 0
    db 1, 72, 74, 3, 10, 27, 88, 0
    db $FF
JadwalTia:
    db 2, 22, 24, 3, 8, 6, 0, 0
    db 2, 24, 72, 1, 8, 0, 0, 0
    db 2, 72, 74, 3, 8, 7, 0, 0
    db $FF
JadwalLala:
    db 2, 0, 2, 3, 12, 9, 88, 0
    db 2, 22, 24, 3, 10, 36, 0, 0
    db 2, 24, 70, 1, 10, 5, 0, 0
    db 2, 70, 72, 3, 10, 8, 0, 0
    db 2, 72, 96, 2, 12, 4, 0, $FF
    db $FF
JadwalBeni:
    db 0, 30, 32, 3, 10, 10, 88, 0
    db 0, 32, 72, 2, 12, 5, 0, $FF
    db 0, 72, 74, 3, 12, 11, 88, 0
    db 1, 22, 24, 3, 10, 24, 88, 0
    db 1, 24, 72, 1, 10, 6, 88, 0
    db 1, 72, 74, 3, 10, 25, 88, 0
    db $FF
JadwalDarto:
    db 0, 30, 32, 3, 11, 12, 88, 0
    db 0, 32, 72, 2, 12, 6, 0, $FF
    db 0, 72, 74, 3, 12, 13, 88, 0
    db 1, 22, 24, 3, 11, 30, 88, 0
    db 1, 24, 72, 1, 11, 11, 88, 0
    db 1, 72, 74, 3, 11, 31, 88, 0
    db $FF
JadwalNadia:
    db 2, 30, 32, 3, 11, 14, 88, 0
    db 2, 32, 72, 2, 12, 7, 0, $FF
    db 2, 72, 74, 3, 12, 15, 88, 0
    db $FF
JadwalSari:
    db 0, 22, 24, 3, 8, 16, 0, 0
    db 0, 24, 48, 2, 12, 0, 0, 0
    db 0, 48, 50, 3, 12, 17, 0, 0
    db 0, 50, 72, 1, 8, 1, 0, 0
    db 0, 72, 74, 3, 8, 18, 0, 0
    db 1, 22, 24, 3, 11, 32, 0, 0
    db 1, 24, 72, 1, 11, 9, 0, 0
    db 1, 72, 74, 3, 11, 33, 0, 0
    db $FF
JadwalRaka:
    db 0, 22, 24, 3, 10, 19, 0, 0
    db 0, 24, 48, 1, 10, 4, 0, 0
    db 0, 48, 50, 3, 10, 20, 0, 0
    db 0, 50, 72, 1, 11, 8, 0, 0
    db 0, 72, 74, 3, 11, 21, 0, 0
    db 1, 22, 24, 3, 8, 34, 0, 0
    db 1, 24, 72, 1, 8, 2, 0, 0
    db 1, 72, 74, 3, 8, 35, 0, 0
    db $FF

; Program rute transisi jadwal. Header: tipe (0 datang spawn
; di pintu segmen, 1 pulang dari posisi sekarang segmen
; pertama), kind akhir, rect/penjaga akhir, waypoint akhir.
; Langkah: mode,x,y,flags (bit0 vertikal dulu, bit1 akhir
; pulang, bit2 akhir pos, bit3 pintu segmen berikut).
TabelProgramJalan:
    dw ProgRaniDatang, ProgRaniPulang, ProgDimasDatang
    dw ProgDimasPulang, ProgBimoDatang, ProgBimoPulang
    dw ProgTiaDatang, ProgTiaPulang, ProgLalaBar
    dw ProgLalaPulang, ProgBeniDatang, ProgBeniPulang
    dw ProgDartoDatang, ProgDartoPulang, ProgNadiaDatang
    dw ProgNadiaPulang, ProgSariDatang, ProgSariSiang
    dw ProgSariPulang, ProgRakaDatang, ProgRakaSiang
    dw ProgRakaPulang, ProgRaniMingguDatang
    dw ProgRaniMingguPulang, ProgBeniMingguDatang
    dw ProgBeniMingguPulang, ProgBimoMingguDatang
    dw ProgBimoMingguPulang, ProgDimasMingguDatang
    dw ProgDimasMingguPulang, ProgDartoMingguDatang
    dw ProgDartoMingguPulang, ProgSariMingguDatang
    dw ProgSariMingguPulang, ProgRakaMingguDatang
    dw ProgRakaMingguPulang, ProgLalaDatang
ProgRaniDatang:
    db 0, 2, 1, 0
    db 8, 120, 208, 1, 8, 120, 104, 0, 8, 168, 104, 1
    db 8, 168, 72, 8, 12, 120, 208, 1, 12, 120, 72, 0
    db 12, 72, 72, 4, $FF
ProgRaniPulang:
    db 1, 0, 0, 0
    db 12, 120, 72, 1, 12, 120, 208, 8, 8, 168, 72, 1
    db 8, 168, 104, 0, 8, 120, 104, 1, 8, 120, 208, 2, $FF
ProgDimasDatang:
    db 0, 2, 2, 0
    db 8, 120, 208, 1, 8, 120, 176, 0, 8, 72, 176, 8
    db 12, 120, 208, 1, 12, 120, 72, 0, 12, 168, 72, 4, $FF
ProgDimasPulang:
    db 1, 0, 0, 0
    db 12, 120, 72, 1, 12, 120, 208, 8, 8, 72, 176, 1
    db 8, 120, 176, 0, 8, 120, 208, 2, $FF
ProgBimoDatang:
    db 0, 2, 3, 0
    db 8, 120, 208, 1, 8, 120, 176, 0, 8, 168, 176, 8
    db 12, 104, 208, 1, 12, 104, 72, 0, 12, 120, 72, 4, $FF
ProgBimoPulang:
    db 1, 0, 0, 0
    db 12, 120, 72, 1, 12, 104, 72, 0, 12, 104, 208, 8
    db 8, 168, 176, 1, 8, 120, 176, 0, 8, 120, 208, 2, $FF
ProgTiaDatang:
    db 0, 1, 0, 0
    db 8, 120, 208, 1, 8, 120, 168, 0, 8, 72, 168, 4, $FF
ProgTiaPulang:
    db 1, 0, 0, 0
    db 8, 120, 168, 1, 8, 120, 208, 2, $FF
ProgLalaBar:
    db 1, 2, 4, 0
    db 10, 88, 104, 0, 10, 72, 104, 1, 10, 72, 72, 8
    db 12, 120, 208, 0, 12, 72, 208, 1, 12, 72, 120, 0
    db 12, 120, 120, 1, 12, 120, 72, 0, 12, 168, 72, 4, $FF
ProgLalaPulang:
    db 1, 0, 0, 0
    db 12, 120, 72, 1, 12, 120, 120, 0, 12, 72, 120, 1
    db 12, 72, 208, 0, 12, 120, 208, 8, 10, 72, 72, 1
    db 10, 72, 104, 0, 10, 88, 104, 1, 10, 88, 176, 0
    db 10, 120, 176, 0, 10, 120, 192, 2, $FF
ProgBeniDatang:
    db 0, 2, 5, 0
    db 10, 120, 192, 1, 10, 120, 176, 0, 10, 88, 176, 1, 10, 88, 104, 0
    db 10, 168, 104, 1, 10, 168, 72, 8, 12, 120, 208, 0
    db 12, 96, 208, 1, 12, 96, 72, 0, 12, 72, 72, 4, $FF
ProgBeniPulang:
    db 1, 0, 0, 0
    db 12, 96, 72, 1, 12, 96, 208, 0, 12, 120, 208, 8
    db 10, 168, 72, 1, 10, 168, 104, 0, 10, 88, 104, 1
    db 10, 88, 176, 0, 10, 120, 176, 0, 10, 120, 192, 2, $FF
ProgDartoDatang:
    db 0, 2, 6, 0
    db 11, 208, 208, 1, 11, 208, 192, 0, 11, 72, 192, 1
    db 11, 72, 72, 8, 12, 120, 208, 1, 12, 120, 72, 4, $FF
ProgDartoPulang:
    db 1, 0, 0, 0
    db 12, 120, 208, 8, 11, 72, 72, 1, 11, 72, 192, 0
    db 11, 208, 192, 1, 11, 208, 208, 2, $FF
ProgNadiaDatang:
    db 0, 2, 7, 0
    db 11, 208, 208, 1, 11, 208, 192, 0, 11, 168, 192, 1
    db 11, 168, 72, 8, 12, 120, 208, 0, 12, 88, 208, 1
    db 12, 88, 56, 0, 12, 120, 56, 4, $FF
ProgNadiaPulang:
    db 1, 0, 0, 0
    db 12, 80, 56, 1, 12, 80, 208, 0, 12, 120, 208, 8
    db 11, 168, 72, 1, 11, 168, 192, 0, 11, 208, 192, 1
    db 11, 208, 208, 2, $FF
ProgSariDatang:
    db 0, 2, 0, 0
    db 8, 120, 208, 1, 8, 120, 104, 0, 8, 72, 104, 1
    db 8, 72, 72, 8, 12, 120, 208, 1, 12, 120, 72, 4, $FF
ProgSariSiang:
    db 1, 1, 1, 0
    db 12, 120, 208, 8, 8, 72, 72, 1, 8, 72, 104, 0
    db 8, 88, 104, 4, $FF
ProgSariPulang:
    db 1, 0, 0, 0
    db 8, 120, 168, 1, 8, 120, 208, 2, $FF
ProgRakaDatang:
    db 0, 1, 4, 0
    db 10, 120, 192, 1, 10, 120, 176, 0, 10, 88, 176, 1, 10, 88, 104, 0
    db 10, 72, 104, 4, $FF
ProgRakaSiang:
    db 1, 1, 8, 3
    db 10, 88, 104, 1, 10, 88, 176, 0, 10, 120, 176, 0, 10, 120, 192, 8
    db 8, 120, 48, 1, 8, 120, 176, 0, 8, 32, 176, 8
    db 11, 208, 208, 1, 11, 208, 192, 0, 11, 168, 192, 1
    db 11, 168, 104, 4, $FF
ProgRakaPulang:
    db 1, 0, 0, 0
    db 11, 168, 192, 0, 11, 208, 192, 1, 11, 208, 208, 2, $FF
ProgRaniMingguDatang:
    db 0, 1, 3, 0
    db 8, 120, 208, 1, 8, 120, 104, 0, 8, 64, 104, 4, $FF
ProgRaniMingguPulang:
    db 1, 0, 0, 0
    db 8, 120, 168, 1, 8, 120, 208, 2, $FF
ProgBeniMingguDatang:
    db 0, 1, 6, 0
    db 10, 120, 192, 1, 10, 120, 176, 0, 10, 88, 176, 1, 10, 88, 104, 0
    db 10, 72, 104, 4, $FF
ProgBeniMingguPulang:
    db 1, 0, 0, 0
    db 10, 88, 104, 1, 10, 88, 176, 0, 10, 120, 176, 0, 10, 120, 192, 2, $FF
ProgBimoMingguDatang:
    db 0, 1, 7, 0
    db 10, 120, 192, 1, 10, 120, 184, 4, $FF
ProgBimoMingguPulang:
    db 1, 0, 0, 0
    db 10, 120, 176, 0, 10, 120, 192, 2, $FF
ProgDimasMingguDatang:
    db 0, 1, 10, 3
    db 11, 208, 208, 1, 11, 208, 192, 0, 11, 168, 192, 1
    db 11, 168, 104, 4, $FF
ProgDimasMingguPulang:
    db 1, 0, 0, 0
    db 11, 168, 192, 0, 11, 208, 192, 1, 11, 208, 208, 2, $FF
ProgDartoMingguDatang:
    db 0, 1, 11, 3
    db 11, 208, 208, 1, 11, 208, 192, 0, 11, 168, 192, 1
    db 11, 168, 168, 4, $FF
ProgDartoMingguPulang:
    db 1, 0, 0, 0
    db 11, 168, 192, 0, 11, 208, 192, 1, 11, 208, 208, 2, $FF
ProgSariMingguDatang:
    db 0, 1, 9, 3
    db 11, 208, 208, 1, 11, 208, 192, 0, 11, 168, 192, 1
    db 11, 168, 136, 0, 11, 152, 136, 4, $FF
ProgSariMingguPulang:
    db 1, 0, 0, 0
    db 11, 168, 192, 0, 11, 208, 192, 1, 11, 208, 208, 2, $FF
ProgRakaMingguDatang:
    db 0, 1, 2, 0
    db 8, 120, 208, 1, 8, 120, 136, 0, 8, 88, 136, 4, $FF
ProgRakaMingguPulang:
    db 1, 0, 0, 0
    db 8, 120, 168, 1, 8, 120, 208, 2, $FF
ProgLalaDatang:
    db 0, 1, 5, 3
    db 10, 120, 192, 1, 10, 120, 176, 0, 10, 88, 176, 1, 10, 88, 152, 4, $FF

; Pointer state NPC TEMP_IDX -> HL.
StatePtrKota:
    ld a, [TEMP_IDX]
    ld b, a
    add a, a
    add a, a
    add a, a
    sub b                   ; idx * 7
    ld hl, STATE_NPC
    rst $38
    ret

; Pointer header program A -> HL.
ProgramPtrKota:
    add a, a
    ld hl, TabelProgramJalan
    rst $38
    ld a, [hl+]
    ld h, [hl]
    ld l, a
    ret

; Cari entri jadwal TEMP_IDX untuk waktu/hari sekarang.
; Hasil TEMP_JADWAL pointer atau 0, field disalin ke
; TEMP_KIND (kind), TEMP_RECT (rect/program), TEMP_DIALOG,
; TEMP_SERVICE. Mode jadwal di TEMP_FLAGS.
CariJadwalKota:
    xor a
    ld [TEMP_JADWAL], a
    ld [TEMP_JADWAL + 1], a
    ld [TEMP_KIND], a
    ld a, [TEMP_IDX]
    add a, a
    ld hl, TabelJadwalNpc
    rst $38
    ld a, [hl+]
    ld h, [hl]
    ld l, a
.loop:
    ld a, [hl]
    cp $FF
    ret z
    cp 2
    jr z, .hari_ok
    ld b, a
    ld a, [TEMP_MINGGU]
    cp b
    jr nz, .berikut
.hari_ok:
    inc hl
    ld a, [TEMP_WAKTU]
    cp [hl]
    jr c, .berikut_mulai
    inc hl
    cp [hl]
    jr nc, .berikut_selesai
    dec hl
    dec hl
    ld a, l
    ld [TEMP_JADWAL], a
    ld a, h
    ld [TEMP_JADWAL + 1], a
    ld de, 3
    add hl, de
    ld a, [hl+]
    ld [TEMP_KIND], a
    ld a, [hl+]
    ld [TEMP_FLAGS], a      ; mode jadwal
    ld a, [hl+]
    ld [TEMP_RECT], a
    ld a, [hl+]
    ld [TEMP_DIALOG], a
    ld a, [hl]
    ld [TEMP_SERVICE], a
    ret
.berikut:
    ld de, 8
    add hl, de
    jr .loop
.berikut_mulai:
    dec hl
    jr .berikut
.berikut_selesai:
    dec hl
    dec hl
    jr .berikut

; Bangun daftar NPC hadir menurut jadwal + state rute.
BuatHadirKota:
    ld a, [MAGIC_ENTITY]
    cp $A7
    jr z, .magic_ok
    ld a, $A7
    ld [MAGIC_ENTITY], a
    ld hl, STATE_NPC
    ld b, 70
    xor a
.bersihkan_state:
    ld [hl+], a
    dec b
    jr nz, .bersihkan_state
    ld hl, SLOT_NPC
    ld b, 3
.bersihkan_slot:
    ld a, $FF
    ld [hl+], a             ; npc kosong
    xor a
    ld [hl+], a             ; arah aktif
    ld a, $FF
    ld [hl+], a             ; buffer0 belum siap
    ld [hl+], a             ; buffer1 belum siap
    xor a
    ld [hl+], a             ; buffer aktif
    ld a, $FF
    ld [hl+], a             ; tidak ada muatan
    xor a
    ld [hl+], a
    ld [hl+], a
    dec b
    jr nz, .bersihkan_slot
    ld hl, PETA_SLOT
    ld b, 10
    xor a
.bersihkan_peta:
    ld [hl+], a
    dec b
    jr nz, .bersihkan_peta
    ld [HADIR_JUMLAH], a
    ld [SOLID_JUMLAH], a
    ld [KELUAR_SUB], a
    ld a, $FF
    ld [MODE_TERAKHIR], a
.magic_ok:
    ; Masuk kota dari farm/toko: tile slot mungkin tertimpa
    ; grafis mode lain, tandai buffer belum siap.
    ld a, [MODE_TERAKHIR]
    cp 8
    jr z, .tile_ok
    cp 10
    jr z, .tile_ok
    cp 11
    jr z, .tile_ok
    cp 12
    jr z, .tile_ok
    ld hl, SLOT_NPC + 2
    ld b, 3
.tile_kotor:
    ld a, $FF
    ld [hl+], a             ; buffer0 belum siap
    ld [hl+], a             ; buffer1 belum siap
    inc hl                  ; lewati buffer aktif
    ld [hl], a              ; batalkan muatan lama
    ld de, 5
    add hl, de              ; slot berikut +2
    dec b
    jr nz, .tile_kotor
.tile_ok:
    xor a
    ld [HADIR_JUMLAH], a
    ld a, [MODE_GAME]
    ld [HADIR_MODE], a
    ld [MODE_TERAKHIR], a
    ld a, $FF
    ld [SESI_TAHAP6 + 2], a
    xor a
    ld [POST_TAHAP6], a
    ; Waktu satuan 15 menit + Minggu.
    call AktifkanSramEntity
    ld a, [JAM_SRAM]
    add a, a
    add a, a
    ld b, a
    ld a, [MENIT_SRAM]
    srl a
    srl a
    add a, b
    ld [TEMP_WAKTU], a
    call MingguKota
    ld [TEMP_MINGGU], a
    ld b, 0
.loop_npc:
    push bc
    ld a, b
    ld [TEMP_IDX], a
    call ProsesJadwalNpc
    pop bc
    inc b
    ld a, b
    cp 10
    jr nz, .loop_npc
    call TetapkanSlotKota
    jp SinkronSesiKota

; Satu NPC: tentukan state dari jadwal, tambah hadir bila
; state berada di mode pemain.
ProsesJadwalNpc:
    call StatePtrKota
    ld a, [hl]
    and 3
    cp 4
    jr c, .kind_ok
    xor a
    ld [hl], a
.kind_ok:
    call CariJadwalKota
    ld a, [TEMP_JADWAL]
    ld b, a
    ld a, [TEMP_JADWAL + 1]
    or b
    jr nz, .ada_jadwal
    ; Di luar jadwal: program pulang yang belum selesai tetap
    ; jalan sampai pintu, selain itu NPC pulang.
    call StatePtrKota
    ld a, [hl]
    and 3
    cp 3
    jr nz, .absen
    inc hl
    ld a, [MODE_GAME]
    cp [hl]
    jr nz, .absen
    ld a, 88
    ld [TEMP_DIALOG], a
    xor a
    ld [TEMP_SERVICE], a
    jp TambahHadirKota
.absen:
    call StatePtrKota
    xor a
    ld [hl], a
    ret
.ada_jadwal:
    ld a, [TEMP_KIND]
    cp 3
    jr z, .jadwal_program
    or a
    jr z, .absen
    ; Jadwal pos rute/penjaga.
    call StatePtrKota
    ld a, [hl]
    and 3
    cp 3
    jr nz, .pos_biasa
    ; Program transisi belum selesai menuju pos ini: lanjut.
    call ProgramSesuaiPos
    or a
    jr z, .pos_biasa
    call StatePtrKota
    inc hl
    ld a, [MODE_GAME]
    cp [hl]
    jr z, .hadir_program
    call StatePtrKota
    ld a, [hl]
    srl a
    srl a
    ld [TEMP_RECT], a
    jp MulaiProgramKota     ; pemain mendahului ke segmen pos
.hadir_program:
    jp TambahHadirKota
.pos_biasa:
    ld a, [TEMP_FLAGS]
    ld b, a
    ld a, [MODE_GAME]
    cp b
    jr nz, .pos_di_luar
    ld a, [TEMP_KIND]
    cp 2
    jr nz, .pos_hadir
    ; Penjaga hanya di interior sub-area miliknya.
    ld a, [TEMP_RECT]
    add a, a
    add a, a
    ld hl, TabelPenjagaJalan
    rst $38
    ld a, [SUBAREA_KOTA]
    cp [hl]
    jr nz, .pos_di_luar
.pos_hadir:
    call StatePtrKota
    ld a, [hl]
    and 3
    ld b, a
    ld a, [TEMP_KIND]
    cp b
    jr nz, .spawn_pos
    inc hl
    ld a, [MODE_GAME]
    cp [hl]
    jr nz, .spawn_pos
    jp TambahHadirKota
.spawn_pos:
    call SpawnPosKota
    jp TambahHadirKota
.pos_di_luar:
    call StatePtrKota
    ld a, [TEMP_KIND]
    ld [hl+], a
    ld a, $FF
    ld [hl], a              ; spawn segar saat pemain masuk
    ret
.jadwal_program:
    ; Program yang sudah selesai ke pos di mode pemain jangan
    ; dimulai ulang selama jendela transisi jadwal masih aktif
    ; (Sari sampai plaza 12.05 lalu spawn pintu lagi).
    call StatePtrKota
    ld a, [hl]
    and 3
    or a
    jr z, .cek_program_state
    cp 3
    jr z, .cek_program_state
    ld b, a                 ; kind pos sekarang
    ld a, [TEMP_RECT]
    call ProgramPtrKota
    inc hl
    ld a, [hl+]
    cp b
    jr nz, .cek_program_state
    ; Mode tujuan pos harus sama mode state/pemain, supaya
    ; program pindah district (Raka utara->barat, rect sama
    ; koordinat) tidak dianggap selesai di pos asal.
    ld a, b
    cp 2
    jr z, .tujuan_interior
    ld a, [hl]
    ld b, a
    add a, a
    add a, a
    add a, b
    add a, 4               ; rect * 5 + mode
    ld hl, TabelRectJalan
    rst $38
    ld a, [hl]
    jr .cek_mode_tujuan
.tujuan_interior:
    ld a, 12
.cek_mode_tujuan:
    ld [TEMP_FLAGS], a      ; StatePtr menimpa B
    call StatePtrKota
    inc hl
    ld a, [TEMP_FLAGS]
    cp [hl]
    jr nz, .cek_program_state
    ld b, a
    ld a, [MODE_GAME]
    cp b
    jp z, TambahHadirKota
.cek_program_state:
    call StatePtrKota
    ld a, [hl]
    ld b, a
    and 3
    cp 3
    jr nz, .mulai_program
    ld a, b
    srl a
    srl a
    ld b, a
    ld a, [TEMP_RECT]
    cp b
    jr nz, .mulai_program
    call StatePtrKota
    inc hl
    ld a, [MODE_GAME]
    cp [hl]
    jr z, .hadir_program2
    jp MulaiProgramKota     ; lompat segmen mode pemain
.hadir_program2:
    jp TambahHadirKota
.mulai_program:
    jp MulaiProgramKota

; A=1 bila program state berakhir di pos jadwal sekarang.
ProgramSesuaiPos:
    call StatePtrKota
    ld a, [hl]
    srl a
    srl a
    call ProgramPtrKota
    inc hl
    ld a, [TEMP_KIND]
    cp [hl]
    jr nz, .tidak
    inc hl
    ld a, [TEMP_RECT]
    cp [hl]
    jr nz, .tidak
    ld a, 1
    ret
.tidak:
    xor a
    ret

; Spawn NPC di pos rute persegi/penjaga jadwal.
SpawnPosKota:
    call StatePtrKota
    ld a, [TEMP_KIND]
    ld [hl+], a
    ld a, [MODE_GAME]
    ld [hl+], a
    push hl                 ; x state
    ld a, [TEMP_KIND]
    cp 2
    jr z, .penjaga
    ld a, [TEMP_RECT]
    ld b, a
    add a, a
    add a, a
    add a, b                ; rect * 5
    ld hl, TabelRectJalan
    rst $38
    ld a, [hl+]
    ld b, a                 ; x1
    ld a, [hl]
    ld c, a                 ; y1
    ld a, 2                 ; arah kanan, fase 0
    jr .tulis_pos
.penjaga:
    ld a, [TEMP_RECT]
    add a, a
    add a, a
    ld hl, TabelPenjagaJalan
    rst $38
    inc hl
    ld a, [hl+]
    ld b, a                 ; x1
    ld a, [hl+]
    add a, b
    srl a
    ld b, a                 ; x tengah
    ld a, [hl]
    ld c, a                 ; y
    xor a                   ; arah bawah
.tulis_pos:
    ld d, a
    pop hl
    ld a, b
    ld [hl+], a
    ld a, c
    ld [hl+], a
    ld a, d
    ld [hl+], a
    ld a, 1                 ; waypoint berikut
    ld [hl+], a
    xor a
    ld [hl], a
    ret

; Mulai/lanjut program TEMP_RECT di segmen mode pemain.
; Program pulang segmen pertama mulai dari posisi NPC sekarang
; bila NPC sedang di pos mode itu; segmen lain spawn di pintu.
MulaiProgramKota:
    ld a, [TEMP_RECT]
    ld [TEMP_PROG], a
    call ProgramPtrKota
    ld a, [hl]
    ld [TEMP_FLAGS], a      ; tipe program
    ld de, 4
    add hl, de
    ld c, 0                 ; indeks langkah
    ld b, 1                 ; segmen pertama
.cari_segmen:
    ld a, [hl]
    cp $FF
    jp z, .tidak_ada
    ld a, b
    or a
    jr nz, .cek_segmen
    ; Bukan awal segmen: lewati langkah ini.
    push hl
    ld de, 3
    add hl, de
    ld a, [hl]
    pop hl
    ld de, 4
    add hl, de
    inc c
    bit 3, a
    jr z, .cari_segmen
    ld b, 1
    jr .cari_segmen
.cek_segmen:
    ld a, [MODE_GAME]
    cp [hl]
    jr z, .segmen_ketemu
    ld b, 0
    jr .cari_segmen
.segmen_ketemu:
    ; HL langkah awal segmen, C indeksnya. NPC program yang
    ; sudah melewati segmen pemain (mis. masuk interior)
    ; absen, jangan direset ke segmen pemain.
    push hl
    push bc
    call StatePtrKota
    ld a, [hl]
    ld d, a
    and 3
    cp 3
    jr nz, .segmen_lanjut
    ld a, d
    srl a
    srl a
    ld b, a
    ld a, [TEMP_PROG]
    cp b
    jr nz, .segmen_lanjut
    ld de, 5
    add hl, de
    ld a, [hl]              ; waypoint state
    pop bc
    cp c
    jr z, .segmen_lanjut2
    jr c, .segmen_lanjut2
    pop hl
    ret                     ; NPC di segmen berikut, absen
.segmen_lanjut2:
    push bc
.segmen_lanjut:
    call StatePtrKota
    ld a, [hl]
    and 3
    ld d, a                 ; kind lama
    inc hl
    ld a, [hl]
    ld e, a                 ; mode lama
    pop bc
    pop hl
    ld a, [TEMP_FLAGS]
    or a
    jr z, .spawn_segmen
    ld a, c
    or a
    jr nz, .spawn_segmen
    ld a, d
    cp 1
    jr z, .dari_posisi
    cp 2
    jr nz, .spawn_segmen
.dari_posisi:
    ld a, [MODE_GAME]
    cp e
    jr nz, .spawn_segmen
    ; Pulang dari pos sekarang: target langkah pertama.
    call StatePtrKota
    ld a, [TEMP_PROG]
    add a, a
    add a, a
    add a, 3
    ld [hl+], a
    ld a, [MODE_GAME]
    ld [hl+], a
    inc hl
    inc hl
    ld a, [hl]
    and $03
    ld [hl+], a
    xor a
    ld [hl+], a             ; waypoint langkah 0
    ld [hl], a
    jp TambahHadirKota
.spawn_segmen:
    push hl
    push bc
    call StatePtrKota
    ld a, [TEMP_PROG]
    add a, a
    add a, a
    add a, 3
    ld [hl+], a
    ld a, [MODE_GAME]
    ld [hl+], a
    pop bc
    pop hl
    inc hl
    ld a, [hl+]
    ld d, a                 ; x pintu
    ld a, [hl]
    ld e, a                 ; y pintu
    push de
    push bc
    call StatePtrKota
    inc hl
    inc hl
    pop bc
    pop de
    ld a, d
    ld [hl+], a
    ld a, e
    ld [hl+], a
    xor a
    ld [hl+], a             ; arah bawah, fase 0
    ld a, c
    inc a
    ld [hl+], a             ; waypoint langkah berikut
    xor a
    ld [hl], a
    jp TambahHadirKota
.tidak_ada:
    call StatePtrKota
    ld a, [TEMP_PROG]
    add a, a
    add a, a
    add a, 3
    ld [hl+], a
    ld a, $FF
    ld [hl], a
    ret

; Tambah state TEMP_IDX ke daftar hadir (maks 3).
TambahHadirKota:
    ld a, [HADIR_JUMLAH]
    cp 3
    ret nc
    add a, a
    add a, a
    ld b, a
    add a, a
    add a, b                ; jumlah * 12
    ld hl, HADIR
    rst $38
    push hl
    call StatePtrKota
    ld a, [hl]
    and 3
    ld [TEMP_KIND], a
    inc hl
    inc hl
    ld a, [hl+]
    ld [TEMP_X], a
    ld a, [hl+]
    ld [TEMP_Y], a
    ld a, [hl]
    ld [TEMP_ARAH], a       ; arah/fase mentah
    pop hl
    ld a, [TEMP_IDX]
    ld [hl+], a
    ld a, [TEMP_X]
    ld [hl+], a
    ld a, [TEMP_Y]
    ld [hl+], a
    ld a, [TEMP_ARAH]
    and 3
    ld [hl+], a
    ld a, [TEMP_KIND]
    or a
    ld a, 1
    jr nz, .gerak_ok
    xor a
.gerak_ok:
    ld [hl+], a
    ; Dialog: override jadwal atau tabel NPC.
    ld a, [TEMP_DIALOG]
    or a
    jr nz, .dialog_ok
    push hl
    ld a, [TEMP_IDX]
    add a, a
    ld hl, TabelNpcKota
    rst $38
    ld a, [hl]
    pop hl
.dialog_ok:
    ld [hl+], a
    ; Service hanya di pos penjaga, bukan transisi.
    ld a, [TEMP_KIND]
    cp 2
    jr nz, .tanpa_service
    ld a, [TEMP_SERVICE]
    cp $FF
    jr nz, .service_ok
    push hl
    ld a, [TEMP_IDX]
    add a, a
    inc a
    ld hl, TabelNpcKota
    rst $38
    ld a, [hl]
    pop hl
    jr .service_ok
.tanpa_service:
    xor a
.service_ok:
    ld [hl+], a
    push hl
    call PilihPaletEntity
    pop hl
    ld [hl+], a
    ld a, $FF
    ld [hl+], a             ; slot diisi TetapkanSlotKota
    ld a, [TEMP_ARAH]
    srl a
    srl a
    and 3
    ld [hl+], a             ; fase
    ld a, [TEMP_KIND]
    cp 3
    ld a, 1
    jr nz, .post_ok
    xor a
.post_ok:
    ld [hl+], a
    ld a, [TEMP_KIND]
    ld [hl], a
    ld a, [HADIR_JUMLAH]
    inc a
    ld [HADIR_JUMLAH], a
    ret

; Palet OBJ entity baru: Sari 3, Raka 2, kota pool 5,3,2
; hindari palet entity hadir sebelumnya.
PilihPaletEntity:
    ld a, [TEMP_IDX]
    cp 8
    ld a, 3
    ret z
    cp 9
    ld a, 2
    ret z
    ld b, 5
    call PaletBebas
    or a
    ld a, 5
    ret nz
    ld b, 3
    call PaletBebas
    or a
    ld a, 3
    ret nz
    ld a, 2
    ret

; A=1 bila palet B bebas di daftar hadir.
PaletBebas:
    ld a, [HADIR_JUMLAH]
    or a
    jr z, .bebas
    ld c, a
    ld hl, HADIR + 7
.loop:
    ld a, [hl]
    cp b
    jr z, .terpakai
    ld de, 12
    add hl, de
    dec c
    jr nz, .loop
.bebas:
    ld a, 1
    ret
.terpakai:
    xor a
    ret

; Tetapkan slot tile ke NPC hadir, pertahankan slot NPC yang
; sama supaya buffer arah tidak dimuat ulang tiap frame.
TetapkanSlotKota:
    ld hl, PETA_SLOT
    ld b, 10
    xor a
.bersihkan_peta:
    ld [hl+], a
    dec b
    jr nz, .bersihkan_peta
    xor a
    ld [TEMP_FLAGS], a      ; mask slot terpakai
    ld a, [HADIR_JUMLAH]
    or a
    ret z
    ld b, a
    ld hl, HADIR
.loop_hadir:
    push bc
    push hl
    ld a, [hl]
    ld [TEMP_IDX], a
    call CariSlotNpc
    pop hl
    push hl
    ld de, 8
    add hl, de
    ld a, [TEMP_SLOT]
    ld [hl], a
    pop hl
    ld de, 12
    add hl, de
    pop bc
    dec b
    jr nz, .loop_hadir
    ret

; TEMP_IDX -> TEMP_SLOT, tandai terpakai + peta slot.
CariSlotNpc:
    ld b, 0
.cek_milik:
    ld a, b
    add a, a
    add a, a
    add a, a
    ld hl, SLOT_NPC
    rst $38
    ld a, [TEMP_IDX]
    cp [hl]
    jr z, .ketemu
    inc b
    ld a, b
    cp 3
    jr nz, .cek_milik
    ld b, 0
.cek_bebas:
    ld c, 1
    ld d, b
.geser:
    ld a, d
    or a
    jr z, .mask_ok
    ld a, c
    add a, a
    ld c, a
    dec d
    jr .geser
.mask_ok:
    ld a, [TEMP_FLAGS]
    and c
    jr z, .ketemu_baru
    inc b
    ld a, b
    cp 3
    jr nz, .cek_bebas
    ld b, 0                 ; tidak mungkin: maks 3 hadir
.ketemu_baru:
    ld a, b
    add a, a
    add a, a
    add a, a
    ld hl, SLOT_NPC
    rst $38
    ld a, [TEMP_IDX]
    ld [hl+], a
    xor a
    ld [hl+], a
    ld a, $FF
    ld [hl+], a
    ld [hl+], a
    xor a
    ld [hl+], a
    ld a, $FF
    ld [hl+], a
    xor a
    ld [hl+], a
    ld [hl], a
.ketemu:
    ld a, b
    ld [TEMP_SLOT], a
    ld c, 1
    ld d, b
.mask:
    ld a, d
    or a
    jr z, .mask_siap
    ld a, c
    add a, a
    ld c, a
    dec d
    jr .mask
.mask_siap:
    ld a, [TEMP_FLAGS]
    or c
    ld [TEMP_FLAGS], a
    ld a, [TEMP_IDX]
    ld hl, PETA_SLOT
    rst $38
    ld a, [TEMP_SLOT]
    inc a
    ld [hl], a
    ret

; Sinkron sesi Sari/Raka tahap 6 dari daftar hadir.
SinkronSesiKota:
    ld a, [HADIR_JUMLAH]
    or a
    ret z
    ld b, a
    ld hl, HADIR
.loop:
    push bc
    push hl
    ld a, [hl]
    cp 8
    jr c, .berikut
    sub 8
    ld [SESI_TAHAP6 + 2], a
    ld a, [MODE_GAME]
    ld [SESI_TAHAP6 + 1], a
    pop hl
    push hl
    inc hl
    ld a, [hl+]
    ld [SESI_TAHAP6 + 4], a
    ld a, [hl]
    ld [SESI_TAHAP6 + 5], a
    pop hl
    push hl
    ld de, 10
    add hl, de
    ld a, [hl]
    ld [POST_TAHAP6], a
.berikut:
    pop hl
    ld de, 12
    add hl, de
    pop bc
    dec b
    jr nz, .loop
    ret

; Gerak semua NPC hadir menyusuri rute/pos/program.
GerakEntityKota:
    ld a, [HADIR_JUMLAH]
    or a
    ret z
    ld b, a
    ld hl, HADIR
.loop:
    push bc
    push hl
    ld a, [hl]
    ld [TEMP_IDX], a
    call GerakSatuEntity
    pop hl
    push hl
    call SinkronHadirState
    pop hl
    ld de, 12
    add hl, de
    pop bc
    dec b
    jr nz, .loop
    ret

; Salin x/y/arah/fase state TEMP_IDX ke entri hadir HL.
SinkronHadirState:
    push hl
    call StatePtrKota
    inc hl
    inc hl
    ld a, [hl+]
    ld [TEMP_X], a
    ld a, [hl+]
    ld [TEMP_Y], a
    ld a, [hl]
    ld [TEMP_ARAH], a
    pop hl
    inc hl
    ld a, [TEMP_X]
    ld [hl+], a
    ld a, [TEMP_Y]
    ld [hl+], a
    ld a, [TEMP_ARAH]
    and 3
    ld [hl+], a
    inc hl
    inc hl
    inc hl
    inc hl
    inc hl
    ld a, [TEMP_ARAH]
    srl a
    srl a
    and 3
    ld [hl], a
    ret

; Arah set sprite dari arah gerak A: bawah 0, atas 1, samping 2.
ArahSetKota:
    or a
    ret z
    cp 3
    ld a, 1
    ret z
    ld a, 2
    ret

; Hadapkan NPC TEMP_IDX ke pemain (dialog/penjaga diam).
HadapiPemainKota:
    call StatePtrKota
    inc hl
    inc hl
    ld a, [hl+]
    ld b, a                 ; x NPC
    ld a, [hl]
    ld c, a                 ; y NPC
    ld a, [PEMAIN_X]
    sub b
    ld d, a                 ; dx bertanda
    bit 7, a
    jr z, .dx_ok
    cpl
    inc a
.dx_ok:
    ld e, a                 ; |dx|
    ld a, [PEMAIN_Y]
    sub c
    ld b, a                 ; dy bertanda
    bit 7, a
    jr z, .dy_ok
    cpl
    inc a
.dy_ok:
    cp e
    jr nc, .vertikal
    ld a, d
    bit 7, a
    ld a, 2                 ; kanan
    jr z, .simpan
    ld a, 1                 ; kiri
    jr .simpan
.vertikal:
    ld a, b
    bit 7, a
    ld a, 0                 ; bawah
    jr z, .simpan
    ld a, 3                 ; atas
.simpan:
    ld [TEMP_ARAH], a
    call StatePtrKota
    ld de, 4
    add hl, de
    ld a, [TEMP_ARAH]
    ld [hl], a              ; arah baru, fase berdiri
    ret

; Rect/penjaga state sekarang -> TEMP_RECT. Dari jadwal pos,
; atau header program bila transisi baru selesai ke pos.
RectStateKota:
    call CariJadwalKota
    ld a, [TEMP_KIND]
    cp 1
    jr z, .ok
    cp 2
    jr z, .ok
    call StatePtrKota
    ld a, [hl]
    and 3
    cp 3
    jr z, .dari_program
    ; Pos selesai tapi jadwal masih program transisi.
    ld a, [TEMP_RECT]
    call ProgramPtrKota
    inc hl
    inc hl
    ld a, [hl]
    ld [TEMP_RECT], a
    ret
.dari_program:
    call StatePtrKota
    ld a, [hl]
    srl a
    srl a
    call ProgramPtrKota
    inc hl
    inc hl
    ld a, [hl]
    ld [TEMP_RECT], a
.ok:
    ret

; Target gerak state -> TEMP_TARGET_X/Y + TEMP_FLAGS bit0
; vertikal dulu. A=1 bila sudah sampai target.
TargetGerakKota:
    call StatePtrKota
    ld a, [hl]
    and 3
    ld [TEMP_KIND], a
    cp 3
    jp z, .program
    cp 2
    jp z, .penjaga
    ; Rute persegi: waypoint sudut 0..3.
    call RectStateKota
    ld a, [TEMP_RECT]
    ld b, a
    add a, a
    add a, a
    add a, b
    ld hl, TabelRectJalan
    rst $38
    push hl
    call StatePtrKota
    ld de, 5
    add hl, de
    ld a, [hl]
    and 3
    ld [TEMP_FLAGS], a      ; waypoint sementara
    pop hl
    ld a, [TEMP_FLAGS]
    or a
    jr z, .sudut0
    cp 1
    jr z, .sudut1
    cp 2
    jr z, .sudut2
    ; Sudut 3: x1,y2.
    ld a, [hl]
    ld [TEMP_TARGET_X], a
    inc hl
    inc hl
    inc hl
    ld a, [hl]
    ld [TEMP_TARGET_Y], a
    xor a
    ld [TEMP_FLAGS], a
    jp .cek_sampai
.sudut0:
    ld a, [hl+]
    ld [TEMP_TARGET_X], a
    ld a, [hl]
    ld [TEMP_TARGET_Y], a
    xor a
    ld [TEMP_FLAGS], a
    jp .cek_sampai
.sudut1:
    inc hl
    inc hl
    ld a, [hl]
    ld [TEMP_TARGET_X], a
    dec hl
    dec hl
    inc hl
    ld a, [hl]
    ld [TEMP_TARGET_Y], a
    xor a
    ld [TEMP_FLAGS], a
    jp .cek_sampai
.sudut2:
    inc hl
    inc hl
    ld a, [hl+]
    ld [TEMP_TARGET_X], a
    ld a, [hl]
    ld [TEMP_TARGET_Y], a
    xor a
    ld [TEMP_FLAGS], a
    jp .cek_sampai
.penjaga:
    call RectStateKota
    ld a, [TEMP_RECT]
    add a, a
    add a, a
    ld hl, TabelPenjagaJalan
    rst $38
    inc hl
    push hl
    call StatePtrKota
    ld de, 5
    add hl, de
    ld a, [hl]
    and 1
    ld [TEMP_FLAGS], a
    pop hl
    ld a, [TEMP_FLAGS]
    or a
    jr z, .penjaga_x
    inc hl
.penjaga_x:
    ld a, [hl]
    ld [TEMP_TARGET_X], a
    ld a, [TEMP_FLAGS]
    or a
    jr z, .penjaga_y
    dec hl
.penjaga_y:
    inc hl
    inc hl
    ld a, [hl]
    ld [TEMP_TARGET_Y], a
    xor a
    ld [TEMP_FLAGS], a
    jr .cek_sampai
.program:
    call StatePtrKota
    ld a, [hl]
    srl a
    srl a
    ld [TEMP_PROG], a
    call ProgramPtrKota
    ld de, 4
    add hl, de
    push hl
    call StatePtrKota
    ld de, 5
    add hl, de
    ld a, [hl]
    ld b, a                 ; indeks langkah
    pop hl
.langkah:
    ld a, b
    or a
    jr z, .langkah_ok
    ld de, 4
    add hl, de
    dec b
    jr .langkah
.langkah_ok:
    ld a, [hl]
    cp $FF
    jr z, .program_selesai
    ld b, a
    ld a, [MODE_GAME]
    cp b
    jr nz, .program_selesai
    inc hl
    ld a, [hl+]
    ld [TEMP_TARGET_X], a
    ld a, [hl+]
    ld [TEMP_TARGET_Y], a
    ld a, [hl]
    ld [TEMP_FLAGS], a
    jr .cek_sampai
.program_selesai:
    call SelesaiProgramKota
    ld a, 1
    ret
.cek_sampai:
    call StatePtrKota
    inc hl
    inc hl
    ld a, [TEMP_TARGET_X]
    cp [hl]
    jr nz, .belum
    inc hl
    ld a, [TEMP_TARGET_Y]
    cp [hl]
    jr nz, .belum
    ld a, 1
    ret
.belum:
    xor a
    ret

; Sampai target: lanjut waypoint/program berikutnya.
SampaiTargetKota:
    call StatePtrKota
    ld a, [hl]
    and 3
    cp 3
    jr z, .program
    cp 2
    jr z, .penjaga
    ; Sudut rute: waypoint berikut + jeda belok.
    ld de, 5
    add hl, de
    ld a, [hl]
    inc a
    and 3
    ld [hl+], a
    ld a, 12
    ld [hl], a
    ret
.penjaga:
    ld de, 5
    add hl, de
    ld a, [hl]
    xor 1
    ld [hl+], a
    ld a, 90
    ld [hl], a
    call HadapiPemainKota
    ret
.program:
    ; Langkah program yang baru dicapai.
    call StatePtrKota
    ld a, [hl]
    srl a
    srl a
    ld [TEMP_PROG], a
    call ProgramPtrKota
    push hl                 ; header
    ld de, 4
    add hl, de
    push hl
    call StatePtrKota
    ld de, 5
    add hl, de
    ld a, [hl]
    ld b, a
    pop hl
.langkah:
    ld a, b
    or a
    jr z, .langkah_ok
    ld de, 4
    add hl, de
    dec b
    jr .langkah
.langkah_ok:
    ld de, 3
    add hl, de
    ld a, [hl]
    ld [TEMP_FLAGS], a
    pop hl                  ; header
    ld a, [TEMP_FLAGS]
    bit 1, a
    jr nz, .akhir_pulang
    bit 2, a
    jr nz, .akhir_pos
    bit 3, a
    jr nz, .pintu
    ; Langkah biasa berikutnya.
    call StatePtrKota
    ld de, 5
    add hl, de
    inc [hl]
    inc hl
    xor a
    ld [hl], a
    ret
.pintu:
    ; Spawn segmen berikut di pintu mode tujuan.
    push hl
    call StatePtrKota
    ld de, 5
    add hl, de
    ld a, [hl]
    inc a
    ld [hl], a
    ld b, a
    pop hl
    ld de, 4
    add hl, de
.langkah_pintu:
    ld a, b
    or a
    jr z, .pintu_ok
    ld de, 4
    add hl, de
    dec b
    jr .langkah_pintu
.pintu_ok:
    ld a, [hl]
    cp $FF
    jr z, .akhir_pulang
    ld [TEMP_FLAGS], a      ; mode tujuan
    inc hl
    ld a, [hl+]
    ld [TEMP_TARGET_X], a
    ld a, [hl]
    ld [TEMP_TARGET_Y], a
    call StatePtrKota
    inc hl
    ld a, [TEMP_FLAGS]
    ld [hl+], a
    ld a, [TEMP_TARGET_X]
    ld [hl+], a
    ld a, [TEMP_TARGET_Y]
    ld [hl+], a
    xor a
    ld [hl+], a
    inc hl
    ld a, 6
    ld [hl], a
    ret
.akhir_pos:
    inc hl
    ld a, [hl+]
    ld [TEMP_KIND], a
    ld a, [hl+]
    ld [TEMP_RECT], a
    ld a, [hl]
    ld [TEMP_FLAGS], a      ; waypoint pos
    call StatePtrKota
    ld a, [TEMP_KIND]
    ld [hl+], a
    ld a, [MODE_GAME]
    ld [hl+], a
    inc hl
    inc hl
    ld a, [hl]
    and 3
    ld [hl+], a
    ld a, [TEMP_FLAGS]
    ld [hl+], a
    ld a, 30
    ld [hl], a
    ret
.akhir_pulang:
    call StatePtrKota
    xor a
    ld [hl], a
    ret

; Program habis/segmen mode lain: selesaikan ke pos/pulang.
SelesaiProgramKota:
    call StatePtrKota
    ld a, [hl]
    srl a
    srl a
    call ProgramPtrKota
    inc hl
    ld a, [hl]
    or a
    jr z, .pulang
    ld [TEMP_KIND], a
    inc hl
    ld a, [hl+]
    ld [TEMP_RECT], a
    ld a, [hl]
    ld [TEMP_FLAGS], a
    call StatePtrKota
    ld a, [TEMP_KIND]
    ld [hl+], a
    ld a, [MODE_GAME]
    ld [hl+], a
    inc hl
    inc hl
    ld a, [hl]
    and 3
    ld [hl+], a
    ld a, [TEMP_FLAGS]
    ld [hl+], a
    xor a
    ld [hl], a
    ret
.pulang:
    call StatePtrKota
    xor a
    ld [hl], a
    ret

; A=1 bila tile arah set A siap di slot NPC TEMP_IDX.
SlotSiapArahKota:
    ld [TEMP_ARAH], a
    ld a, [TEMP_IDX]
    ld hl, PETA_SLOT
    rst $38
    ld a, [hl]
    or a
    jr z, .tidak
    dec a
    add a, a
    add a, a
    add a, a
    ld hl, SLOT_NPC + 2
    rst $38
    ld a, [TEMP_ARAH]
    cp [hl]
    jr z, .siap
    inc hl
    cp [hl]
    jr z, .siap
.tidak:
    xor a
    ret
.siap:
    ld a, 1
    ret

; A=1 bila posisi TEMP_TARGET_X/Y terhalang pemain/NPC/prop.
; TEMP_X/Y posisi berikut yang diuji.
TerhalangKota:
    ; Pemain.
    ld a, [PEMAIN_X + 1]
    or a
    jr nz, .cek_npc
    ld a, [PEMAIN_Y + 1]
    or a
    jr nz, .cek_npc
    ld a, [TEMP_X]
    ld b, a
    ld a, [PEMAIN_X]
    sub b
    jr nc, .dx_pemain_ok
    cpl
    inc a
.dx_pemain_ok:
    cp 16
    jr nc, .cek_npc
    ld a, [TEMP_Y]
    ld b, a
    ld a, [PEMAIN_Y]
    sub b
    jr nc, .dy_pemain_ok
    cpl
    inc a
.dy_pemain_ok:
    cp 20
    jr c, .halang
.cek_npc:
    ld a, [HADIR_JUMLAH]
    or a
    jr z, .cek_grid
    ld b, a
    ld hl, HADIR
.loop_npc:
    push bc
    push hl
    ld a, [hl]
    ld c, a
    ld a, [TEMP_IDX]
    cp c
    jr z, .npc_berikut
    inc hl
    ld a, [TEMP_X]
    ld c, a
    ld a, [hl]
    sub c
    jr nc, .dx_npc_ok
    cpl
    inc a
.dx_npc_ok:
    cp 12
    jr nc, .npc_berikut
    inc hl
    ld a, [TEMP_Y]
    ld c, a
    ld a, [hl]
    sub c
    jr nc, .dy_npc_ok
    cpl
    inc a
.dy_npc_ok:
    cp 16
    jr c, .npc_halang
.npc_berikut:
    pop hl
    ld de, 12
    add hl, de
    pop bc
    dec b
    jr nz, .loop_npc
    jr .cek_grid
.npc_halang:
    pop hl
    pop bc
    jr .halang
.cek_grid:
    ; Penjaga belakang counter + rute interior hand-designed
    ; tidak diuji grid (counter solid di baris probe bawah).
    call StatePtrKota
    ld a, [hl]
    and 3
    cp 2
    jr z, .bebas
    ld a, [MODE_GAME]
    cp 12
    jr z, .bebas
    ld a, [TEMP_Y]
    srl a
    srl a
    srl a
    srl a
    ld b, a
    call SelSolidKota
    or a
    jr nz, .halang
    inc b
    call SelSolidKota
    or a
    jr nz, .halang
.bebas:
    xor a
    ret
.halang:
    ld a, 1
    ret

; A=1 bila sel kolom TEMP_X/16 baris B solid di grid.
SelSolidKota:
    ld a, b
    cp 15
    jr nc, .bebas
    ld a, [TEMP_X]
    srl a
    srl a
    srl a
    srl a
    ld c, a
    ld a, b
    add a, a
    add a, a
    add a, a
    add a, a
    add a, b
    add a, c
    ld e, a
    ld d, 0
    sla e
    rl d
    ld a, d
    add a, $D8
    ld d, a
    inc de
    ld a, [de]
    and 1
    ret
.bebas:
    xor a
    ret


; Isi arah preload slot: belokan berikut rute persegi dimuat
; ke buffer pasif selagi NPC jalan lurus menuju sudut.
SetPreloadKota:
    call StatePtrKota
    ld a, [hl]
    and 3
    cp 1
    jr nz, .tanpa_preload
    ld de, 5
    add hl, de
    ld a, [hl]
    and 3
    ld hl, TabelArahBelok
    rst $38
    ld a, [hl]
    jr .simpan_preload
.tanpa_preload:
    ld a, $FF
.simpan_preload:
    ld [TEMP_TILE], a
    ld a, [TEMP_IDX]
    ld hl, PETA_SLOT
    rst $38
    ld a, [hl]
    or a
    ret z
    dec a
    add a, a
    add a, a
    add a, a
    ld hl, SLOT_NPC + 1
    rst $38
    ld a, [TEMP_TILE]
    ld [hl], a
    ret

; Arah set belokan berikut per waypoint sudut rute persegi.
TabelArahBelok:
    db 2, 0, 2, 1

; Gerak satu NPC: target waypoint, arah 4, fase langkah,
; kecepatan 1px/3 frame sama jalan pemain.
GerakSatuEntity:
    ld a, [DIALOG_ID]
    cp $FF
    jr z, .tanpa_dialog
    jp HadapiPemainKota
.tanpa_dialog:
    call StatePtrKota
    ld de, 6
    add hl, de
    ld a, [hl]
    or a
    jr z, .tanpa_jeda
    dec [hl]
    ; Penjaga jeda menoleh ke pemain.
    call StatePtrKota
    ld a, [hl]
    and 3
    cp 2
    ret nz
    jp HadapiPemainKota
.tanpa_jeda:
    ; Penjaga berhenti mondar-mandir bila pemain dekat.
    call StatePtrKota
    ld a, [hl]
    and 3
    cp 2
    jr nz, .cek_kecepatan
    inc hl
    inc hl
    ld a, [hl+]
    ld b, a
    ld a, [hl]
    ld c, a
    ld a, [PEMAIN_X]
    sub b
    jr nc, .dx_dekat_ok
    cpl
    inc a
.dx_dekat_ok:
    cp 48
    jr nc, .cek_kecepatan
    ld a, [PEMAIN_Y]
    sub c
    jr nc, .dy_dekat_ok
    cpl
    inc a
.dy_dekat_ok:
    cp 56
    jr nc, .cek_kecepatan
    jp HadapiPemainKota
.cek_kecepatan:
    ld a, [FRAME_CTR]
    ld b, a
    ld a, [TEMP_IDX]
    add a, b
.mod3:
    cp 3
    jr c, .kecepatan_ok
    sub 3
    jr .mod3
.kecepatan_ok:
    or a
    ret nz
    call TargetGerakKota
    or a
    jr z, .menuju_target_preload
    jp SampaiTargetKota
.menuju_target_preload:
    call SetPreloadKota
.menuju_target:
    ; Tentukan sumbu gerak + arah.
    call StatePtrKota
    inc hl
    inc hl
    ld a, [hl+]
    ld [TEMP_X], a
    ld a, [hl]
    ld [TEMP_Y], a
    ld a, [TEMP_TARGET_X]
    ld b, a
    ld a, [TEMP_X]
    cp b
    jr z, .sumbu_vertikal
    ld a, [TEMP_TARGET_Y]
    ld b, a
    ld a, [TEMP_Y]
    cp b
    jr z, .sumbu_horizontal
    ld a, [TEMP_FLAGS]
    and 1
    jr nz, .sumbu_vertikal
.sumbu_horizontal:
    ld a, [TEMP_TARGET_X]
    ld b, a
    ld a, [TEMP_X]
    cp b
    jr c, .ke_kanan
    dec a
    ld [TEMP_X], a
    ld a, 1
    jr .arah_siap
.ke_kanan:
    inc a
    ld [TEMP_X], a
    ld a, 2
    jr .arah_siap
.sumbu_vertikal:
    ld a, [TEMP_TARGET_Y]
    ld b, a
    ld a, [TEMP_Y]
    cp b
    jr c, .ke_bawah
    dec a
    ld [TEMP_Y], a
    ld a, 3
    jr .arah_siap
.ke_bawah:
    inc a
    ld [TEMP_Y], a
    xor a
.arah_siap:
    ld [TEMP_ARAH], a
    ; Simpan arah dulu supaya refresh memuat tile arah baru;
    ; jangan melangkah sebelum tile siap (anti morph).
    call StatePtrKota
    ld de, 4
    add hl, de
    ld a, [hl]
    and $0C
    ld b, a
    ld a, [TEMP_ARAH]
    or b
    ld [hl], a
    ld a, [TEMP_ARAH]
    call ArahSetKota
    call SlotSiapArahKota
    or a
    ret z
    call TerhalangKota
    or a
    ret nz
    ; Langkah 1px. Fase dari frame global + offset NPC:
    ; berganti tiap 8 frame (sekitar 3px), siklus
    ; berdiri-langkah-berdiri-langkah cermin/rapat.
    ; Timer state khusus jeda, tidak dipakai counter fase
    ; (jeda menguranginya tiap frame).
    call StatePtrKota
    inc hl
    inc hl
    ld a, [TEMP_X]
    ld [hl+], a
    ld a, [TEMP_Y]
    ld [hl+], a            ; hl -> arah/fase
    ld a, [FRAME_CTR]
    ld b, a
    ld a, [TEMP_IDX]
    add a, a
    add a, b
    srl a
    srl a
    srl a
    and 3
    add a, a
    add a, a               ; fase << 2
    ld b, a
    ld a, [hl]
    and 3                  ; arah gerak tersimpan sebelum
                           ; SlotSiap menimpa TEMP_ARAH
    or b
    ld [hl], a
    ret

; Pulihkan sel solid frame sebelumnya persis (id + flags),
; urutan terbalik supaya sel tumpang tindih kembali asli.
PulihkanSolidKota:
    ld a, [SOLID_JUMLAH]
    or a
    ret z
    ld b, a
    ld a, [SOLID_MODE]
    ld c, a
    ld a, [MODE_GAME]
    cp c
    jr nz, .reset
.loop:
    ld a, b
    dec a
    add a, a
    add a, b
    dec a                   ; (jumlah-1)*3
    ld hl, SOLID_SEBELUM
    rst $38
    ld a, [hl+]
    ld e, a
    ld d, 0
    sla e
    rl d
    ld a, d
    add a, $D8
    ld d, a
    ld a, [hl+]
    ld [de], a
    inc de
    ld a, [hl]
    ld [de], a
    dec b
    jr nz, .loop
.reset:
    xor a
    ld [SOLID_JUMLAH], a
    ret

; Buat sel di bawah tiap NPC hadir solid (dua baris probe).
TulisSolidKota:
    ld a, [MODE_GAME]
    ld [SOLID_MODE], a
    xor a
    ld [SOLID_JUMLAH], a
    ld a, [HADIR_JUMLAH]
    or a
    ret z
    ld b, a
    ld hl, HADIR
.loop:
    push bc
    push hl
    inc hl
    ld a, [hl+]
    ld [TEMP_X], a
    ld a, [hl]
    ld [TEMP_Y], a
    call SolidSatuEntity
    pop hl
    ld de, 12
    add hl, de
    pop bc
    dec b
    jr nz, .loop
    ret

SolidSatuEntity:
    ld a, [TEMP_Y]
    srl a
    srl a
    srl a
    srl a
    ld b, a
    call SolidSelKota
    inc b
    jp SolidSelKota

; Sel kolom TEMP_X/16 baris B jadi solid, simpan aslinya.
SolidSelKota:
    ld a, b
    cp 15
    ret nc
    ld a, [SOLID_JUMLAH]
    cp 6
    ret nc
    ld a, [TEMP_X]
    srl a
    srl a
    srl a
    srl a
    ld c, a
    ld a, b
    add a, a
    add a, a
    add a, a
    add a, a
    add a, b
    add a, c
    ld e, a
    push de
    push bc
    ld a, [SOLID_JUMLAH]
    ld b, a
    add a, a
    add a, b
    ld hl, SOLID_SEBELUM
    rst $38
    ld a, e
    ld [hl+], a
    ld d, 0
    sla e
    rl d
    ld a, d
    add a, $D8
    ld d, a
    ld a, [de]
    ld [hl+], a
    xor a
    ld [de], a
    inc de
    ld a, [de]
    ld [hl], a
    ld a, $01
    ld [de], a
    ld a, [SOLID_JUMLAH]
    inc a
    ld [SOLID_JUMLAH], a
    pop bc
    pop de
    ret

; --- Data sprite jalan + refresh slot tile (bank 46) ---
; Area soil mati DMG; di CGB bank ini tidak dieksekusi game,
; jadi data + refresh aman diakses far-call dari VBlank kota
; bank 15 di kedua mode. Interior DMG berakhir $6B5A, fungsi
; hidup berikutnya $7E53.
SECTION "kota_sprite_jalan", ROMX[$6C00], BANK[46]
INCLUDE "sprite_jalan.inc"

SECTION "kota_refresh_jalan", ROMX[$7B00], BANK[46]
; Refresh 8 byte frame ganjil kecuali slot hati tahap 6.
; Prioritas: tile arah gerak sekarang, lalu preload arah
; belokan berikut ke buffer pasif CGB. DMG single-buffer.
RefreshSpriteJalan:
    call TanamTileRumahKota
    ld a, [FRAME_CTR]
    and 1
    ret z
    ld a, [FRAME_CTR]
    srl a
    and 15
    cp 14
    ret z                   ; slot hati tahap 6
    xor a
    ld [MUAT_AKTIF], a
    ld a, [HADIR_JUMLAH]
    or a
    ret z
    ; Lanjutkan muatan slot yang sedang berjalan.
    ld b, 0
.cek_muatan:
    ld a, b
    add a, a
    add a, a
    add a, a
    ld hl, SLOT_NPC + 5
    rst $38
    ld a, [hl]
    cp $FF
    jr nz, .muat_slot_b
    inc b
    ld a, b
    cp 3
    jr nz, .cek_muatan
    jr .cari_job
.muat_slot_b:
    ld a, b
    ld [TEMP_SLOT], a
    jp SalinChunkSlot
.cari_job:
    ld a, [HADIR_JUMLAH]
    ld b, a
    ld hl, HADIR
.loop_job:
    push bc
    push hl
    call JobSatuHadir
    pop hl
    or a
    jr nz, .job_ketemu
    ld de, 12
    add hl, de
    pop bc
    dec b
    jr nz, .loop_job
    jp RefreshRawatSlot
.job_ketemu:
    pop bc
    jp SalinChunkSlot

; Entri hadir HL: mulai muatan bila arah gerak/preload belum
; ada di buffer slot. A=1 bila job dimulai, TEMP_SLOT terisi.
JobSatuHadir:
    ld a, [hl]
    ld [TEMP_IDX], a
    ld de, 3
    add hl, de
    ld a, [hl]
    call ArahSetRefresh
    ld [TEMP_ARAH], a       ; arah set gerak sekarang
    ld de, 5
    add hl, de
    ld a, [hl]
    ld [TEMP_SLOT], a
    cp 3
    jr z, .tidak
    jr nc, .tidak
    call SlotPtrRefresh
    ld a, [hl]
    ld b, a
    ld a, [TEMP_IDX]
    cp b
    jr nz, .tidak
    ; Arah sekarang sudah di salah satu buffer?
    ld a, [TEMP_ARAH]
    call BufferAdaArah
    or a
    jr nz, .cek_preload
    ld a, [TEMP_ARAH]
    jp MulaiMuatSlot
.cek_preload:
    call SlotPtrRefresh
    inc hl
    ld a, [hl]
    cp $FF
    jr z, .tidak
    ld [TEMP_ARAH], a
    call BufferAdaArah
    or a
    jr nz, .tidak
    ld a, [TEMP_ARAH]
    jp MulaiMuatSlot
.tidak:
    xor a
    ret

; Pointer slot TEMP_SLOT -> HL.
SlotPtrRefresh:
    ld a, [TEMP_SLOT]
    add a, a
    add a, a
    add a, a
    ld hl, SLOT_NPC
    rst $38
    ret

; A=1 bila arah set A ada di buffer slot TEMP_SLOT.
BufferAdaArah:
    ld [TEMP_TILE], a
    call SlotPtrRefresh
    inc hl
    inc hl
    ld a, [TEMP_TILE]
    cp [hl]
    jr z, .ada
    inc hl
    cp [hl]
    jr z, .ada
    xor a
    ret
.ada:
    ld a, 1
    ret

; Mulai muat arah set A ke buffer pasif CGB / buffer aktif DMG.
MulaiMuatSlot:
    ld [TEMP_ARAH], a
    call SlotPtrRefresh
    ld de, 4
    add hl, de
    ld a, [FLAG_CGB]
    or a
    ld a, [hl]
    jr z, .buffer_ok
    xor 1                   ; buffer pasif
.buffer_ok:
    ld [TEMP_FLAGS], a
    inc hl
    ld a, [TEMP_ARAH]
    ld [hl+], a             ; arah muat
    ld a, [TEMP_FLAGS]
    ld [hl+], a             ; buffer muat
    xor a
    ld [hl], a              ; potongan 0
    ld a, 1
    ret

; Salin chunk 8 byte muatan TEMP_SLOT ke VRAM.
SalinChunkSlot:
    ld a, 1
    ld [MUAT_AKTIF], a
    call SlotPtrRefresh
    ld a, [hl]
    ld [TEMP_IDX], a
    ld de, 5
    add hl, de
    ld a, [hl+]
    ld [TEMP_ARAH], a       ; arah set muat
    ld a, [hl+]
    ld [TEMP_FLAGS], a      ; buffer muat
    ld a, [hl]
    ld [TEMP_GERAK], a      ; potongan
    call SumberChunkRefresh
    push hl
    call TujuanChunkRefresh
    pop hl
    REPT 8
        ld a, [hl+]
        ld [de], a
        inc de
    ENDR
    xor a
    ldh [$FF4F], a
    ; Potongan berikut / selesai.
    call SlotPtrRefresh
    ld de, 7
    add hl, de
    ld a, [hl]
    inc a
    ld [hl], a
    cp 16
    ret c
    xor a
    ld [hl], a
    dec hl
    dec hl
    ld a, [TEMP_ARAH]
    ld [hl], a              ; arah muat selesai sementara
    ; Tandai buffer berisi arah ini.
    call SlotPtrRefresh
    inc hl
    inc hl
    ld a, [TEMP_FLAGS]
    or a
    jr z, .buffer0
    inc hl
.buffer0:
    ld a, [TEMP_ARAH]
    ld [hl], a
    ; Aktifkan buffer bila arah ini arah gerak NPC sekarang.
    call ArahGerakNpcRefresh
    ld b, a
    ld a, [TEMP_ARAH]
    cp b
    jr nz, .selesai_muat
    call SlotPtrRefresh
    ld de, 4
    add hl, de
    ld a, [TEMP_FLAGS]
    ld [hl], a
.selesai_muat:
    call SlotPtrRefresh
    ld de, 5
    add hl, de
    ld a, $FF
    ld [hl], a
    ret

; Arah set gerak NPC TEMP_IDX dari daftar hadir, $FF bila absen.
ArahGerakNpcRefresh:
    ld a, [HADIR_JUMLAH]
    or a
    jr z, .absen
    ld b, a
    ld hl, HADIR
.loop:
    ld a, [TEMP_IDX]
    cp [hl]
    jr z, .ketemu
    ld de, 12
    add hl, de
    dec b
    jr nz, .loop
.absen:
    ld a, $FF
    ret
.ketemu:
    ld de, 3
    add hl, de
    ld a, [hl]
    jp ArahSetRefresh

; Arah gerak A -> arah set sprite.
ArahSetRefresh:
    or a
    ret z
    cp 3
    ld a, 1
    ret z
    ld a, 2
    ret

; Sumber chunk: sprite NPC*384 + arah*128 + potongan*8 -> HL.
SumberChunkRefresh:
    ld hl, TabelSpriteJalan
    ld de, 384
    ld a, [TEMP_IDX]
    or a
    jr z, .arah
.npc:
    add hl, de
    dec a
    jr nz, .npc
.arah:
    ld de, 128
    ld a, [TEMP_ARAH]
    or a
    jr z, .potongan
.arah_loop:
    add hl, de
    dec a
    jr nz, .arah_loop
.potongan:
    ld a, [TEMP_GERAK]
    add a, a
    add a, a
    add a, a
    rst $38
    ret

; Tujuan chunk VRAM -> DE. CGB bank 1 slot double-buffer,
; DMG tile celah tersebar per slot.
TujuanChunkRefresh:
    ld a, [FLAG_CGB]
    or a
    jr z, .dmg
    ld hl, $8A00
    ld de, 256
    ld a, [TEMP_SLOT]
    or a
    jr z, .buffer
.slot:
    add hl, de
    dec a
    jr nz, .slot
.buffer:
    ld a, [TEMP_FLAGS]
    or a
    jr z, .potongan
    ld de, 128
    add hl, de
.potongan:
    ld a, [TEMP_GERAK]
    add a, a
    add a, a
    add a, a
    rst $38
    ld e, l
    ld d, h
    ld a, 1
    ldh [$FF4F], a
    ret
.dmg:
    ld a, [TEMP_SLOT]
    add a, a
    add a, a
    add a, a
    ld b, a
    ld a, [TEMP_GERAK]
    srl a
    add a, b
    ld hl, TabelTileSlotDmgRefresh
    rst $38
    ld a, [hl]
    ld e, a
    ld d, 0
    sla e
    rl d
    sla e
    rl d
    sla e
    rl d
    sla e
    rl d                    ; tile * 16
    ld a, d
    add a, $80
    ld d, a
    ld a, [TEMP_GERAK]
    and 1
    jr z, .dmg_ok
    ld a, e
    add a, 8
    ld e, a
.dmg_ok:
    xor a
    ldh [$FF4F], a
    ret

TabelTileSlotDmgRefresh:
    db $CA, $CB, $CC, $CD, $DA, $DB, $CE, $CF
    db $B8, $B9, $BA, $BD, $BE, $BF, $C8, $C9
    db $D8, $D9, $DE, $F0, $F1, $08, $09, $15

; Rawat tile arah aktif bergilir bila tidak ada job, supaya
; tile yang tertimpa sprite game kota pulih sendiri.
RefreshRawatSlot:
    ld a, [FRAME_CTR]
    srl a
    srl a
    and 3
    ld b, a
    ld a, [HADIR_JUMLAH]
    cp b
    jr z, .indeks_reset
    jr nc, .indeks_ok
.indeks_reset:
    ld b, 0
.indeks_ok:
    ld hl, HADIR
.loop:
    ld a, b
    or a
    jr z, .entri_ok
    ld de, 12
    add hl, de
    dec b
    jr .loop
.entri_ok:
    ld a, [hl]
    ld [TEMP_IDX], a
    ld de, 8
    add hl, de
    ld a, [hl]
    ld [TEMP_SLOT], a
    cp 3
    ret nc
    call SlotPtrRefresh
    ld a, [hl]
    ld b, a
    ld a, [TEMP_IDX]
    cp b
    ret nz
    ; Rawat bergantian buffer aktif dan preload: salinan chunk
    ; yang sebagian terabaikan VRAM diperbaiki sebelum belok.
    ld a, [FRAME_CTR]
    srl a
    srl a
    srl a
    and 1
    ld [TEMP_FLAGS], a
    inc hl
    inc hl
    ld a, [TEMP_FLAGS]
    or a
    jr z, .buffer_pilih
    inc hl
.buffer_pilih:
    ld a, [hl]
    cp 3
    jr c, .buffer_ok
    ; Buffer pilihan belum siap: rawat buffer aktif.
    call SlotPtrRefresh
    ld de, 4
    add hl, de
    ld a, [hl]
    ld [TEMP_FLAGS], a
    dec hl
    dec hl
    or a
    jr z, .buffer_ok
    inc hl
.buffer_ok:
    ld a, [hl]
    cp 3
    ret nc
    ld [TEMP_ARAH], a
    call SlotPtrRefresh
    ld de, 7
    add hl, de
    ld a, [hl]
    cp 16
    jr c, .potong_ok
    xor a
    ld [hl], a
.potong_ok:
    ld [TEMP_GERAK], a
    inc a
    ld [hl], a
    call SumberChunkRefresh
    push hl
    call TujuanChunkRefresh
    pop hl
    REPT 8
        ld a, [hl+]
        ld [de], a
        inc de
    ENDR
    xor a
    ldh [$FF4F], a
    ret

; District luar (mode 8/10/11): bangunan memakai tile rumah
; farm asli. Setup mode memuat tile tebing/gerbang asli ke
; slot 62-65/72-75/E8-EB/F8-FB; sekali per masuk district
; (tanda byte pertama slot 62) tile rumah ditanam + palet
; atap/dinding farm. Interior mode 12 memuat ulang tile
; asli sendiri, jadi rak/meja interior tidak berubah.
TanamTileRumahKota:
    ld a, [FRAME_CTR]
    and 1
    ret nz                  ; frame ganjil milik refresh NPC
    ld a, [MODE_GAME]
    cp 8
    jr z, .luar
    cp 10
    jr z, .luar
    cp 11
    jr z, .luar
    ; Interior/kolam: pulihkan palet kota asli sekali.
    ld a, [LANGKAH_RUMAH]
    cp 34
    ret z
    ld a, 34
    ld [LANGKAH_RUMAH], a
    ld a, [FLAG_CGB]
    or a
    ret z
    ld hl, PaletKotaAsli
    ld a, $80
    ldh [$FF68], a
    ld b, 8
.pulih0:
    ld a, [hl+]
    ldh [$FF69], a
    dec b
    jr nz, .pulih0
    ld a, $90
    ldh [$FF68], a
    ld b, 8
.pulih2:
    ld a, [hl+]
    ldh [$FF69], a
    dec b
    jr nz, .pulih2
    ret
.luar:
    xor a
    ldh [$FF4F], a
    ld a, [LANGKAH_RUMAH]
    cp 33
    jr c, .langkah
    ; Sudah beres: setup district/interior memuat ulang tile
    ; asli, tanda slot 62 hilang -> mulai lagi dari tile 0.
    ld a, [$9620]
    cp $BF
    jr nz, .tanam_ulang
    ld a, [$9624]
    cp $EA
    jr nz, .tanam_ulang
    ld a, [$9744]
    cp $BF
    jr nz, .tanam_ulang
    ld a, [$8EA4]
    cp $2F
    jr nz, .tanam_ulang
    ld a, [$8F84]
    cp $FE
    ret z
.tanam_ulang:
    xor a
    ld [LANGKAH_RUMAH], a
.langkah:
    ld a, [LANGKAH_RUMAH]
    inc a
    ld [LANGKAH_RUMAH], a
    dec a
    cp 32
    jr z, .palet
    ; Setengah tile (8 byte) per frame: tulis VRAM VBlank
    ; aman bersama refresh NPC/HUD. Sumber data berurutan,
    ; tujuan slot bangunan dari tabel + paruh kedua.
    ld c, a
    srl a
    add a, a
    ld hl, TujuanTileRumahKota
    rst $38
    ld a, [hl+]
    ld e, a
    ld a, [hl]
    ld d, a
    ld a, c
    and 1
    jr z, .paruh_ok
    ld a, e
    add a, 8
    ld e, a
.paruh_ok:
    ld a, c
    add a, a
    add a, a
    add a, a
    ld hl, TileRumahKota_atap
    rst $38
    ld b, 8
.salin:
    ld a, [hl+]
    ld [de], a
    inc de
    dec b
    jr nz, .salin
    ret
.palet:
    ld a, [FLAG_CGB]
    or a
    ret z
    ; Palet BG0 dinding/tanah farm, BG2 atap merah farm.
    ld hl, PaletRumahKota
    ld a, $80
    ldh [$FF68], a
    ld b, 8
.palet0:
    ld a, [hl+]
    ldh [$FF69], a
    dec b
    jr nz, .palet0
    ld a, $90
    ldh [$FF68], a
    ld b, 8
.palet2:
    ld a, [hl+]
    ldh [$FF69], a
    dec b
    jr nz, .palet2
    ret

TujuanTileRumahKota:
    dw $9620, $9630, $9640, $9650
    dw $9720, $9730, $9740, $9750
    dw $8E80, $8E90, $8EA0, $8EB0
    dw $8F80, $8F90, $8FA0, $8FB0

PaletRumahKota:
    db $3F, $1F, $44, $00, $4F, $05, $17, $12
    db $3F, $1F, $26, $04, $97, $00, $D7, $21
PaletKotaAsli:
    db $BF, $4B, $86, $00, $CF, $25, $98, $2E
    db $E4, $7E, $86, $00, $CF, $25, $00, $40

SECTION "kota_tile_rumah", ROMX[$7F00], BANK[46]
INCLUDE "tile_rumah_kota.inc"

SECTION "kota_dialog", ROMX[$7C17], BANK[11]
INCLUDE "dialog_kota.inc"
CallbackDialogKota:
    ret
SECTION "kota_dialog_papan", ROMX[$7E88], BANK[28]
INCLUDE "dialog_kota_papan.inc"
CallbackDialogPapan:
    ret

; Dialog NPC district bank 36 (dipindah integrasi tahap 7:
; bank 6 $7D0B dipakai dialog nikah A); callback sebank halaman.
SECTION "kota_dialog_district", ROMX[$7E2B], BANK[36]
INCLUDE "dialog_kota_district.inc"
CallbackDialogDistrict:
    ret
SECTION "kota_dialog_district_b", ROMX[$7E4A], BANK[62]
INCLUDE "dialog_kota_district_b.inc"
CallbackDialogDistrictB:
    ret
