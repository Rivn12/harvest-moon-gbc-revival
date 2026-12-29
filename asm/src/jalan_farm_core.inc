; --- Mesin jalan NPC farm 4 arah (integrasi tahap 7) ---
; NPC berjalan kaki menyusuri rute jadwal (pagi timur rumah,
; siang lebih timur, Minggu selatan pagar lewat celah kolom 7,
; malam pulang ke pintu rumah lalu hilang), bukan teleport.
; Kecepatan 1px/3 frame sama jalan pemain, fase langkah
; 0 berdiri, 1 langkah, 2 berdiri, 3 langkah cermin (depan/
; belakang) atau kaki rapat (samping), bob 1px saat langkah.
; Arah enum pemain: 0 bawah/depan, 1 kiri, 2 kanan, 3 atas/
; belakang. Set tile 0 depan, 1 belakang, 2 samping kanan
; (kiri flip OAM). Saat diam di pos jadwal NPC menoleh ke
; pemain 4 arah. Berhenti saat dialog, pemain menghalangi,
; atau tile arah baru belum termuat. Badan solid: pemain yang
; menembus kotak kaki NPC didorong keluar pelan (tidak ada
; collision tak terlihat, tidak menulis grid ladang pemain).
;
; State WRAM: JALAN_SET set tile aktif ($FF belum init),
; JALAN_MUAT set tujuan<<4 | potongan muat 0-15 ($FF selesai),
; JALAN_ARAH arah hadap, JALAN_FASE fase langkah/gerak.


; Target jadwal: pagi (168,320), siang (216,320),
; Minggu (112,384), pulang (120,320). Y disimpan rendah.
TabelTargetJadwal:
    db 168, 64
    db 216, 64
    db 112, 128
    db 120, 64

; Inisialisasi/spawn + gerak satu frame. SRAM aktif.
GerakNpcFarm:
    ; Sudah nikah: NPC di rumah, gerak farm berhenti.
    ; (SRAM sudah aktif; cek inline, beda bank dari helper.)
    ld a, [$BA81]
    cp $4E
    jr nz, .gerak_ok
    ld a, [$BA80]
    cp 1
    ret z
.gerak_ok:
    ld a, [NPC_X_SESI]
    or a
    jr nz, .sudah_init      ; x=0: WRAM awal, belum spawn
.spawn:
    ; Spawn pertama di pos jadwal sekarang.
    call TargetJadwalFarm   ; D=x target, E=y target
    ld a, d
    ld [NPC_X_SESI], a
    ld a, e
    ld [NPC_Y_SESI], a
    xor a
    ld [JALAN_ARAH], a
    ld [JALAN_FASE], a
    ld a, $FF
    ld [JALAN_SET], a
    xor a                   ; muat set depan potongan 0
    ld [JALAN_MUAT], a
    ld a, [JADWAL_SESI]
    cp 3
    jr nz, .sudah_init
    xor a
    ld [NPC_ADA_SESI], a    ; spawn malam: sudah pulang
.sudah_init:
    ld a, [NPC_ADA_SESI]
    or a
    jr nz, .ada
    ld a, [JADWAL_SESI]
    cp 3
    ret z                   ; tetap pulang
    ld a, 1                 ; pagi: keluar rumah, jalan ke pos
    ld [NPC_ADA_SESI], a
.ada:
    call DorongPemainFarmJauh
    ; Berhenti saat dialog aktif.
    ld a, [DIALOG_ID]
    cp $FF
    jr nz, .diam
    ld a, [DIALOG_AKTIF]
    or a
    jr nz, .diam
    call WaypointFarm       ; D/E waypoint berikut
    ld a, [NPC_X_SESI]
    cp d
    jr nz, .bergerak
    ld a, [NPC_Y_SESI]
    cp e
    jr nz, .bergerak
    ; Sampai waypoint akhir?
    call TargetJadwalFarm
    ld a, [NPC_X_SESI]
    cp d
    jr nz, .bergerak
    ld a, [NPC_Y_SESI]
    cp e
    jr nz, .bergerak
    ld a, [JADWAL_SESI]
    cp 3
    jr nz, .menoleh
    xor a
    ld [NPC_ADA_SESI], a    ; sampai rumah: hilang
    jr .diam
.menoleh:
    call MenolehPemainFarmJauh
.diam:
    xor a
    ld [JALAN_FASE], a
    jp MuatSetFarmJauh
.bergerak:
    call WaypointFarm
    ; Arah gerak: horizontal dulu, lalu vertikal.
    ld a, [NPC_X_SESI]
    cp d
    jr z, .vertikal
    jr c, .ke_kanan
    ld a, 1
    jr .arah_ok
.ke_kanan:
    ld a, 2
    jr .arah_ok
.vertikal:
    ld a, [NPC_Y_SESI]
    cp e
    jr c, .ke_bawah
    ld a, 3
    jr .arah_ok
.ke_bawah:
    xor a
.arah_ok:
    ld [JALAN_ARAH], a
    call MuatSetFarmJauh
    ld a, [JALAN_MUAT]
    cp $FF
    ret nz                  ; tile arah baru belum termuat
    call PemainMenghalangiFarmJauh
    ld a, b
    or a
    jr nz, .diam
    ; Fase langkah dari frame; gerak 1px tiap 3 frame.
    ld a, [FRAME_CTR]
    srl a
    srl a
    srl a
    and 3
    ld [JALAN_FASE], a
    ld a, [FRAME_CTR]
    and 3
    cp 3
    ret z                   ; istirahat 1 dari 4 frame
    call WaypointFarm
    ld a, [NPC_X_SESI]
    cp d
    jr z, .gerak_y
    jr c, .gerak_kanan
    dec a
    ld [NPC_X_SESI], a
    ret
.gerak_kanan:
    inc a
    ld [NPC_X_SESI], a
    ret
.gerak_y:
    ld a, [NPC_Y_SESI]
    cp e
    jr c, .gerak_bawah
    dec a
    ld [NPC_Y_SESI], a
    ret
.gerak_bawah:
    inc a
    ld [NPC_Y_SESI], a
    ret

; D/E = target jadwal sekarang.
TargetJadwalFarm:
    ld a, [JADWAL_SESI]
    add a, a
    ld hl, TabelTargetJadwal
    rst $38
    ld a, [hl+]
    ld d, a
    ld a, [hl]
    ld e, a
    ret

; D/E = waypoint berikut. Rute Minggu melewati celah pagar
; kolom 7 (x 112): horizontal di y 320 dulu, lalu vertikal.
WaypointFarm:
    call TargetJadwalFarm
    ld a, [NPC_Y_SESI]
    cp e
    ret z                   ; y sama: langsung horizontal
    ld a, [NPC_X_SESI]
    cp 112
    jr z, .vertikal
    ld a, [NPC_Y_SESI]
    cp 64
    jr nz, .ke_celah
    ld d, 112               ; horizontal ke celah di y 320
    ld e, 64
    ret
.ke_celah:
    ld d, 112               ; dari selatan: ke celah dulu
    ret
.vertikal:
    ld d, 112
    ret


; Stub far-call helper jalan bank 44 (tabel lompat $7EA8).
MenolehPemainFarmJauh:
    ld hl, $7EA8
    ld a, 44
    jp $217F
MuatSetFarmJauh:
    ld hl, $7EAB
    ld a, 44
    jp $217F
PemainMenghalangiFarmJauh:
    ld hl, $7EAE
    ld a, 44
    jp $217F
DorongPemainFarmJauh:
    ld hl, $7EB1
    ld a, 44
    jp $217F
