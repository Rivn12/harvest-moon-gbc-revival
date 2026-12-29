; Mesin jalan pasangan + anak di rumah (integrasi tahap 7).
; Sama pola NPC farm: 1px/3 frame, fase langkah 0-3, arah
; 0 bawah/depan, 1 kiri, 2 kanan, 3 atas/belakang, set tile
; 0 depan, 1 belakang, 2 samping kanan (kiri flip OAM).
; Berhenti saat dialog, pemain menghalangi, atau tile arah
; baru belum termuat. Diam di pos: menoleh ke pemain.
; Badan solid: pemain didorong keluar kotak kaki pelan.
;
; State SESI_KEL: +3/+4 x/y pasangan, +6/+7 x/y anak,
; +10 set, +11 muat, +12 arah<<2|fase pasangan;
; +13 set, +14 muat, +15 arah<<2|fase anak.
; Target pasangan menurut slot waktu (+9): pagi perapian
; (104,96), siang tengah (96,120, bukan kolom pintu),
; malam samping kasur (80,104, di lantai bebas, bukan
; nempel lemari/tembok utara).
; Anak bayi diam (72,96) dekat perapian; anak besar berkeliaran empat
; titik berganti tiap 16 menit game.
; Jalan menyamping hanya di jalur tengah ruangan
; (y 104-120): dari pos utara/selatan NPC turun/naik
; dulu ke y=112, baru menyamping, lalu ke target.
; Ini mencegah jalan samping nempel tembok/perapian
; (y=88) atau nempel pintu/dapur (y=128).

DEF SESI_KEL_JK EQU $CFE0

; Gerak satu NPC rumah. \1 offset x, \2 offset set,
; target D/E sudah diisi pemanggil, \3 label selesai spawn.
MACRO GerakSatuRumah
    ld a, [SESI_KEL_JK + \1]
    or a
    jr nz, .sudah_init\@   ; x=0: WRAM awal, belum spawn
.spawn\@:
    ld a, d
    ld [SESI_KEL_JK + \1], a
    ld a, e
    ld [SESI_KEL_JK + \1 + 1], a
    xor a
    ld [SESI_KEL_JK + \2 + 2], a
    ld a, $FF
    ld [SESI_KEL_JK + \2], a
    xor a
    ld [SESI_KEL_JK + \2 + 1], a
    jp \3
.sudah_init\@:
    ; Helper bank 51: bersihkan arah/fase rusak, validasi
    ; posisi di dalam ruangan (B=1 -> spawn ulang), dan
    ; waypoint tengah ruangan untuk jalan menyamping.
    ld b, \1
    ld hl, $7F14
    ld a, 51
    call $217F
    ld a, b
    or a
    jp nz, .spawn\@
    push de
    ld b, \1
    ld hl, $7F11
    ld a, 16
    call $217F
    pop de
    ld a, [$CB52]           ; DIALOG_ID
    cp $FF
    jr nz, .diam\@
    ld a, [$CB56]           ; DIALOG_AKTIF
    or a
    jr nz, .diam\@
    ld a, [SESI_KEL_JK + \1]
    cp d
    jr nz, .bergerak\@
    ld a, [SESI_KEL_JK + \1 + 1]
    cp e
    jr nz, .bergerak\@
    ld b, \1
    ld hl, $7F08
    ld a, 16
    call $217F
.diam\@:
    ld a, [SESI_KEL_JK + \2 + 2]
    and $FC
    ld [SESI_KEL_JK + \2 + 2], a
    ld b, \2
    ld hl, $7F0B
    ld a, 16
    jp $217F
.bergerak\@:
    ; Arah: horizontal dulu, lalu vertikal.
    ld a, [SESI_KEL_JK + \1]
    cp d
    jr z, .vertikal\@
    jr c, .kanan\@
    ld a, 1
    jr .arah\@
.kanan\@:
    ld a, 2
    jr .arah\@
.vertikal\@:
    ld a, [SESI_KEL_JK + \1 + 1]
    cp e
    jr c, .bawah\@
    ld a, 3
    jr .arah\@
.bawah\@:
    xor a
.arah\@:
    add a, a
    add a, a
    ld b, a
    ld a, [SESI_KEL_JK + \2 + 2]
    and 3
    or b
    ld [SESI_KEL_JK + \2 + 2], a
    push de
    ld b, \2
    ld hl, $7F0B
    ld a, 16
    call $217F
    pop de
    ld a, [SESI_KEL_JK + \2 + 1]
    cp $FF
    ret nz                  ; tile arah belum termuat
    push de
    ld b, \1
    ld hl, $7F0E
    ld a, 16
    call $217F
    pop de
    ld a, b
    or a
    jr nz, .diam\@
    ld a, [$C0A8]           ; FRAME_CTR
    srl a
    srl a
    srl a
    and 3
    ld b, a
    ld a, [SESI_KEL_JK + \2 + 2]
    and $FC
    or b
    ld [SESI_KEL_JK + \2 + 2], a
    ld a, [$C0A8]
    and 3
    cp 3
    ret z
    ld a, [SESI_KEL_JK + \1]
    cp d
    jr z, .gerak_y\@
    jr c, .gerak_kanan\@
    dec a
    ld [SESI_KEL_JK + \1], a
    ret
.gerak_kanan\@:
    inc a
    ld [SESI_KEL_JK + \1], a
    ret
.gerak_y\@:
    ld a, [SESI_KEL_JK + \1 + 1]
    cp e
    jr c, .gerak_bawah\@
    dec a
    ld [SESI_KEL_JK + \1 + 1], a
    ret
.gerak_bawah\@:
    inc a
    ld [SESI_KEL_JK + \1 + 1], a
    ret
ENDM

SECTION "nikah_gerak_pasangan", ROMX[$7EEC], BANK[7]
    jp GerakPasanganRumah
TabelTargetPasangan:
    db 104, 96
    db 96, 120
    db 80, 104
GerakPasanganRumah:
    ld a, [SESI_KEL_JK + 9]
    cp 3
    jr c, .slot_ok
    xor a
.slot_ok:
    add a, a
    ld hl, TabelTargetPasangan
    rst $38
    ld a, [hl+]
    ld d, a
    ld a, [hl]
    ld e, a
    GerakSatuRumah 3, 10, .spawn_selesai
.spawn_selesai:
    ret

SECTION "nikah_gerak_anak", ROMX[$7EC2], BANK[52]
    jp GerakAnakRumah
TabelTargetAnak:
    db 72, 112
    db 104, 112
    db 104, 96
    db 80, 96
GerakAnakRumah:
    ; Anak besar berkeliaran; bayi diam dekat perapian.
    ld a, [$BA88]           ; KEL_ANAK 1 bayi, 2 besar
    cp 2
    jr z, .besar
    ld d, 72
    ld e, 96
    jr .gerak
.besar:
    ld a, [$B881]           ; menit SRAM 0-14
    srl a
    srl a
    and 3
    add a, a
    ld hl, TabelTargetAnak
    rst $38
    ld a, [hl+]
    ld d, a
    ld a, [hl]
    ld e, a
.gerak:
    GerakSatuRumah 6, 13, .spawn_selesai
.spawn_selesai:
    ret

SECTION "nikah_helper_rumah", ROMX[$7F08], BANK[16]
    jp MenolehPemainRumah16
    jp MuatSetRumah16
    jp PemainMenghalangiRumah
    jp DorongPemainRumah
; B = offset x NPC. Menoleh ke pemain bila dekat.
MenolehPemainRumah16:
    ld a, [$C607]
    or a
    ret nz
    ld a, [$C609]
    or a
    ret nz
    push bc                 ; simpan offset x
    ld hl, SESI_KEL_JK
    ld a, b
    rst $38
    ld a, [hl+]
    ld c, a                 ; x NPC
    ld a, [hl]
    ld e, a                 ; y NPC
    ld a, [$C606]
    ld d, a
    ld a, c
    sub d
    ld c, a                 ; dx NPC-pemain
    jr nc, .dx_pos
    cpl
    inc a
.dx_pos:
    ld d, a                 ; |dx|
    ld a, [$C608]
    ld b, a
    ld a, e
    sub b
    ld e, a                 ; dy NPC-pemain
    jr nc, .dy_pos
    cpl
    inc a
.dy_pos:
    ld b, a                 ; |dy|
    cp 48
    jr nc, .jauh
    ld a, d
    cp 48
    jr nc, .jauh
    cp b
    jr c, .vertikal
    ld a, c
    bit 7, a
    jr nz, .hadap_kanan
    ld a, 1
    jr .simpan
.hadap_kanan:
    ld a, 2
    jr .simpan
.vertikal:
    ld a, e
    bit 7, a
    jr nz, .hadap_bawah
    ld a, 3
    jr .simpan
.hadap_bawah:
    xor a
.simpan:
    add a, a
    add a, a
    pop bc                  ; B = offset x (C lama dibuang;
                            ; arah di A, jangan simpan di C
                            ; sebelum pop, ketimpa x NPC)
    ld c, a
    ld hl, SESI_KEL_JK + 9
    ld a, b
    rst $38                 ; hl = arah/fase (x+9)
    ld a, c
    ld [hl], a
    ret
.jauh:
    pop bc
    ret

; B = offset set. Mulai muat set arah hadap bila beda.
MuatSetRumah16:
    ld hl, SESI_KEL_JK + 2
    ld a, b
    rst $38                 ; hl = arah/fase (set+2)
    ld a, [hl]
    srl a
    srl a
    and 3                   ; arah
    or a
    jr z, .set0
    cp 3
    jr z, .set1
    ld a, 2
    jr .banding
.set1:
    ld a, 1
    jr .banding
.set0:
    xor a
.banding:
    ld c, a                 ; set tujuan
    dec hl                  ; muat
    ld a, [hl]
    cp $FF
    jr nz, .sedang
    dec hl                  ; set aktif
    ld a, [hl]
    cp c
    ret z
    inc hl
    ld a, c
    swap a
    ld [hl], a
    ret
.sedang:
    swap a
    and $0F
    cp c
    ret z
    ld a, c
    swap a
    ld [hl], a
    ret

; B = offset x. A=1 bila pemain menghalangi kotak NPC.
PemainMenghalangiRumah:
    ld hl, SESI_KEL_JK
    ld a, b
    rst $38
    ld a, [hl+]
    ld c, a
    ld a, [hl]
    ld e, a
    ld a, [$C606]
    ld d, a
    ld a, c
    sub d
    add a, 16
    cp 32
    jr nc, .bebas
    ld a, [$C608]
    ld d, a
    ld a, e
    sub d
    add a, 8
    cp 32
    jr nc, .bebas
    ld b, 1                 ; hasil lewat B (A ditimpa FarCall)
    ret
.bebas:
    ld b, 0
    ret

DorongPemainRumah:
    ld hl, $7F33
    ld a, 60
    jp $217F
SECTION "nikah_dorong_rumah", ROMX[$7F33], BANK[60]
    jp DorongPemainRumah51
; B = offset x. Dorong pemain keluar kotak kaki NPC.
DorongPemainRumah51:
    ld hl, SESI_KEL_JK
    ld a, b
    rst $38
    ld a, [hl+]
    ld c, a
    ld a, [hl]
    ld e, a
    ld a, [$C606]
    ld d, a
    ld a, c
    sub d
    add a, 10
    cp 20
    ret nc
    ld a, [$C608]
    ld d, a
    ld a, e
    sub d
    add a, 6
    cp 20
    ret nc
    ld a, [$C606]
    ld d, a
    ld a, c
    cp d
    jr c, .kanan
    ld hl, $C606
    ld a, [hl]
    or a
    ret z
    dec a
    ld [hl], a
    ret
.kanan:
    ld hl, $C606
    inc [hl]
    ret

SECTION "nikah_waypoint_rumah", ROMX[$7F14], BANK[51]
    jp WaypointRumah51
; B = offset x NPC (3 pasangan, 6 anak), D/E target asli.
; Keluar: D/E target efektif, B=1 bila posisi rusak dan
; NPC harus spawn ulang di target asli.
; - Arah/fase hanya 0-15; nilai rusak direset depan.
; - Posisi di luar ruangan dianggap state sisa rusak.
; - Menyamping hanya di jalur tengah y 104-120; di luar
;   itu target sementara (x sekarang, 112) supaya NPC
;   turun/naik dulu, tidak jalan samping nempel tembok
;   utara/perapian atau pintu/dapur selatan.
WaypointRumah51:
    push de
    ld hl, SESI_KEL_JK + 9
    ld a, b
    rst $38                 ; hl = arah/fase (x+9)
    ld a, [hl]
    cp 16
    jr c, .arah_ok
    xor a
    ld [hl], a
.arah_ok:
    ld hl, SESI_KEL_JK
    ld a, b
    rst $38
    ld a, [hl+]
    ld c, a                 ; x NPC
    cp 48
    jr c, .rusak
    cp 137
    jr nc, .rusak
    ld a, [hl]
    cp 64
    jr c, .rusak
    cp 145
    jr nc, .rusak
    pop de
    ld a, c
    cp d
    jr z, .bebas
    ld a, [hl]              ; y NPC
    cp 104
    jr c, .ke_tengah
    cp 121
    jr c, .bebas
.ke_tengah:
    ld d, c
    ld e, 112
.bebas:
    ld b, 0
    ret
.rusak:
    pop de
    ld b, 1
    ret
