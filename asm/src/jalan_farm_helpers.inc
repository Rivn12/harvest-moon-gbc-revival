; Arah hadap ke pemain bila dekat (diam di pos jadwal).
MenolehPemainFarm:
    ld a, [PEMAIN_X + 1]
    or a
    ret nz
    ld a, [PEMAIN_Y + 1]
    cp 1
    ret nz
    ld a, [PEMAIN_X]
    ld b, a
    ld a, [NPC_X_SESI]
    sub b                   ; A = dx NPC-pemain
    ld c, a
    jr nc, .dx_pos
    cpl
    inc a
.dx_pos:
    ld d, a                 ; |dx|
    ld a, [PEMAIN_Y]
    ld b, a
    ld a, [NPC_Y_SESI]
    sub b
    ld e, a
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
    jr c, .vertikal         ; |dx| < |dy|? e=dy bertanda...
    ; horizontal dominan: pemain di kiri bila dx positif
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
    ld [JALAN_ARAH], a
.jauh:
    ret

; Mulai muat set tile arah hadap bila beda dari set aktif.
MuatSetFarm:
    ld a, [JALAN_ARAH]
    cp 3
    jr c, .set_ok
    xor a
    ld [JALAN_ARAH], a
.set_ok:
    ; arah 0 depan->set0, 1/2 samping->set2, 3 belakang->set1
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
    ld b, a
    ld a, [JALAN_MUAT]
    cp $FF
    jr nz, .sedang_muat
    ld a, [JALAN_SET]
    cp b
    ret z
    ld a, b
    swap a
    ld [JALAN_MUAT], a      ; set tujuan, potongan 0
    ret
.sedang_muat:
    swap a
    and $0F
    cp b
    ret z                   ; sudah memuat set yang benar
    ld a, b
    swap a
    ld [JALAN_MUAT], a      ; arah berubah: muat ulang
    ret

; A=1 bila pemain tepat di depan NPC arah gerak.
PemainMenghalangiFarm:
    ld a, [PEMAIN_X + 1]
    or a
    jr nz, .bebas
    ld a, [PEMAIN_Y + 1]
    cp 1
    jr nz, .bebas
    ld a, [PEMAIN_X]
    ld b, a
    ld a, [NPC_X_SESI]
    sub b
    add a, 16
    cp 32
    jr nc, .bebas
    ld a, [PEMAIN_Y]
    ld b, a
    ld a, [NPC_Y_SESI]
    sub b
    add a, 8
    cp 32
    jr nc, .bebas
    ld b, 1                 ; hasil lewat B (A ditimpa FarCall)
    ret
.bebas:
    ld b, 0
    ret

; Badan solid: dorong pemain keluar kotak kaki NPC 1px/frame.
DorongPemainFarm:
    ld a, [PEMAIN_X + 1]
    or a
    ret nz
    ld a, [PEMAIN_Y + 1]
    cp 1
    ret nz
    ld a, [PEMAIN_X]
    ld b, a
    ld a, [NPC_X_SESI]
    sub b                   ; dx NPC-pemain
    add a, 10
    cp 20
    ret nc                  ; |dx| >= 10
    ld a, [PEMAIN_Y]
    ld b, a
    ld a, [NPC_Y_SESI]
    sub b
    add a, 6
    cp 20
    ret nc                  ; dy di luar -6..13
    ; Dorong horizontal menjauhi NPC.
    ld a, [PEMAIN_X]
    ld b, a
    ld a, [NPC_X_SESI]
    cp b
    jr c, .dorong_kanan
    jr z, .dorong_kiri
    ; NPC di kanan pemain: pemain ke kiri
.dorong_kiri:
    ld hl, PEMAIN_X
    ld a, [hl]
    or a
    ret z
    dec a
    ld [hl], a
    ret
.dorong_kanan:
    ld hl, PEMAIN_X
    inc [hl]
    ret
