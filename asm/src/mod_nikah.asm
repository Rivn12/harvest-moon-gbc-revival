; Mod nikah + anak — Harvest Moon GBC (USA), tahap 7 jalur B.
;
; Lapisan di atas fondasi NPC farm (gadis bandana merah hasil
; redesain pemilik, hati/event/jadwal/hadiah tahap 5) dan kota
; tahap 6. IPS ini diterapkan TERAKHIR sesudah HUD + teks
; Indonesia + NPC farm + kota tahap 6: dispatcher bank 9 $7600
; di file ini adalah superset v3 (HUD, NPC farm, kota, tahap 6,
; nikah), pola yang sama seperti dispatcher kota/tahap 6
; terhadap mod sebelumnya. Flag nikah $00F5.
;
; Fitur:
; 1. Lamaran: berdiri di dekat NPC farm, pilih slot inventaris
;    kosong, tekan B tanpa arah. Dialog pilihan YA/TIDAK mesin
;    asli. Syarat diterima: poin hati >= 90 (level 4). Di bawah
;    itu lamaran ditolak sopan dan tidak ada hukuman. Memilih
;    TIDAK membatalkan tanpa perubahan apa pun.
; 2. Upacara sederhana: dialog 4 halaman sesudah lamaran
;    diterima, status nikah + tanggal nikah disimpan di SRAM
;    keluarga $BA80-$BA8D (blok kandidat bebas audit tahap 3,
;    sesudah hati farm/Sari/Raka $BA60-$BA7C dan guard
;    $BA7D-$BA7F). Selama dialog upacara NPC masih tampil di
;    farm; sesudah dialog tutup ia pindah ke rumah pemain dan
;    tidak lagi muncul di jadwal farm.
; 3. Pasangan tinggal di rumah (mode 2): pagi dekat perapian,
;    siang di ruang tengah, malam di samping kasur. Ngobrol
;    pertama hari itu +5 hati dan dialognya menurut waktu,
;    ngobrol berikutnya dialog pasangan. Hadiah tombol B item
;    slot terpilih sama seperti di farm (favorit +15, benih
;    sayur +10, pakan +5, rumput +3 dikonsumsi sekali sehari;
;    obat ditolak -3 sekali sehari; alat ditolak). Hati tetap
;    jalan sesudah nikah, poin jenuh 100.
; 4. Anak: 2 hari sesudah nikah pasangan hamil (diumumkan saat
;    ngobrol berikutnya), 3 hari kemudian anak lahir dan
;    tinggal di rumah, bisa diajak ngobrol. Umur 7 hari anak
;    masuk tahap besar: posisinya bergeser menurut waktu.
;    Semua hitungan hari diproses dari cap tanggal/musim/tahun,
;    jadi utuh melewati tidur, simpan, dan reboot CONTINUE.
;
; Teknis tile: pasangan memakai tile redesain yang sama. CGB
; tile VRAM bank 1 $D0-$D6 palet OBJ 6, anak $D8-$DB. DMG tile
; $80-$8A (celah bebas di rumah; tile farm $CA-$DC dipakai
; latar rumah, jadi tidak bisa dipakai ulang di mode 2).
; Refresh tile hanya di slot frame idle (CGB: frame genap
; potongan HUD 28-31 + frame ganjil potongan 14-15 di luar
; kota; DMG: frame ganjil di rumah), total tulis VRAM hook
; tetap 8 byte/frame seperti pola aman tahap 3.
;
; Ruang ROM padding $FF: kode gambar/refresh bank 41 $7C99
; (sesudah kode NPC farm), kode interaksi bank 5 $7D2F, dialog
; id 94 bank 6 $7D0B dan id 95 bank 27 $7D73 (id 94/95 isi
; aslinya placeholder kosong). Nama NPC masih placeholder
; "NPC UJI" dari fondasi; dialog pasangan memakai label
; "PASANGAN" supaya tidak mengarang nama.

DEF MODE_GAME    EQU $C0A7   ; 1 farm, 2 rumah
DEF FLAG_CGB     EQU $C0BB
DEF FRAME_CTR    EQU $C0A8
DEF OAM_TERPAKAI EQU $FF99
DEF SHADOW_OAM   EQU $C000
DEF PEMAIN_X     EQU $C606
DEF PEMAIN_Y     EQU $C608
DEF PEMAIN_LAYAR_X EQU $C60A
DEF PEMAIN_LAYAR_Y EQU $C60B
DEF DIALOG_ID    EQU $CB52   ; $FF = tidak ada dialog
DEF DIALOG_AKTIF EQU $CB56
DEF DIALOG_OFFSET EQU $CB53
DEF DIALOG_POS   EQU $CB55
DEF PILIHAN_DIALOG EQU $CB72 ; 0 kiri (YA), 1 kanan (TIDAK)
DEF TOMBOL_TAHAN EQU $FF8A
DEF TOMBOL_BARU  EQU $FF8B   ; bit 0 A, bit 1 B baru ditekan
DEF JAM_SRAM     EQU $B882
DEF TANGGAL_SRAM EQU $B883   ; tanggal-1
DEF MUSIM_SRAM   EQU $B884
DEF TAHUN_SRAM   EQU $B885
DEF INV_SLOT     EQU $B8F8
DEF INV_PILIH    EQU $B8FB
; Hati NPC farm (fondasi tahap 5).
DEF HATI_POIN    EQU $BA60
DEF HATI_LEVEL   EQU $BA61
DEF HATI_TGL     EQU $BA62
DEF HATI_MUSIM   EQU $BA63
DEF HATI_TAHUN   EQU $BA64
DEF HATI_FLAG    EQU $BA65   ; bit0 ngobrol, bit1 hadiah, bit2 obat
DEF HATI_NGOBROL EQU $BA66
DEF HATI_HADIAH  EQU $BA67
DEF HATI_MAGIC   EQU $BA68   ; $A7
DEF HATI_KATEGORI EQU $BA6A
; Sesi jadwal NPC farm (fondasi): x, y rendah, ada.
DEF NPC_FARM_X   EQU $CEF7
DEF NPC_FARM_Y   EQU $CEF8
DEF NPC_FARM_ADA EQU $CEF9
; Blok keluarga SRAM $BA80-$BA8D.
DEF KEL_STATUS   EQU $BA80   ; 0 belum nikah, 1 nikah
DEF KEL_MAGIC    EQU $BA81   ; $4E
DEF KEL_NIKAH_TGL EQU $BA82
DEF KEL_NIKAH_MUSIM EQU $BA83
DEF KEL_NIKAH_TAHUN EQU $BA84
DEF KEL_HARI_NIKAH EQU $BA85 ; hari sejak nikah (jenuh 255)
DEF KEL_HAMIL    EQU $BA86
DEF KEL_HARI_HAMIL EQU $BA87
DEF KEL_ANAK     EQU $BA88   ; 0 belum, 1 bayi, 2 besar
DEF KEL_UMUR_ANAK EQU $BA89  ; hari sejak lahir (jenuh 255)
DEF KEL_CAP_TGL  EQU $BA8A   ; cap proses harian terakhir
DEF KEL_CAP_MUSIM EQU $BA8B
DEF KEL_CAP_TAHUN EQU $BA8C
DEF KEL_UMUMKAN  EQU $BA8D   ; bit0 hamil, bit1 lahir
; Sesi WRAM keluarga: magic, mode, pasangan ada/x/y,
; anak ada/x/y, potongan refresh, slot waktu 0/1/2.
DEF SESI_KEL     EQU $CFE0
DEF BARIS_KEL    EQU $CFDE  ; temp baris append, bukan refresh
DEF SYARAT_HATI  EQU 90      ; poin minimum lamaran diterima
DEF PESAN_NIKAH_A EQU 104
DEF PESAN_NIKAH_B EQU 105

; --- Flag + hook + trampoline (pola sama mod sebelumnya) ---
INCLUDE "mod_bersama.inc"
SECTION "nikah_flag", ROM0[$00F5]
    db 1

; --- Entri tabel pesan id 94/95 (placeholder kosong asli) ---
SECTION "nikah_tabel_pesan_a", ROM0[$3421 + 104 * 3]
    dw HalamanNikahA
    db BANK(HalamanNikahA)
SECTION "nikah_tabel_pesan_b", ROM0[$3421 + 105 * 3]
    dw HalamanNikahB
    db BANK(HalamanNikahB)

; --- Halaman dialog (tools/build_patch_nikah.py) ---
; Callback harus sebank halaman; callback lamaran stub
; far-call ke kode interaksi bank 5.
SECTION "nikah_dialog_a", ROMX[$7D0B], BANK[6]
HalamanNikahA:
INCLUDE "dialog_nikah_a.inc"
CallbackNikahA:
    ret
CallbackLamaranStub:
    ld hl, $7D94            ; CallbackLamaran bank 31
    ld a, 31
    jp $217F
SECTION "nikah_dialog_b", ROMX[$7D73], BANK[59]
HalamanNikahB:
INCLUDE "dialog_nikah_b.inc"
CallbackNikahB:
    ret

; ============================================================
; Kode gambar + refresh tile, bank 41 sesudah kode NPC farm.
; Tabel lompat di alamat tetap yang ditunjuk dispatcher.
; ============================================================
SECTION "nikah_gambar", ROMX[$7C99], BANK[41]
    jp NikahAppend
    jp NikahRefresh         ; $7C9C
    jp GerakPasanganRumahJauh ; $7C9F
    jp GerakAnakRumahJauh   ; $7CA2

; Append sprite pasangan + anak di rumah dari sesi WRAM.
; Tile bawah berganti kaki langkah fase 1/3, arah kiri flip
; OAM, fase 3 depan/belakang kaki cermin.
NikahAppend:
    push af
    push bc
    push de
    push hl
    ld a, [SESI_KEL]
    cp $4E
    jp nz, .selesai
    ld a, [MODE_GAME]
    cp 2
    jp nz, .selesai
    ld a, [SESI_KEL + 1]
    cp 2
    jp nz, .selesai
    ld a, [SESI_KEL + 2]
    cp 1
    jp nz, .selesai
    ld a, [SESI_KEL + 10]
    cp 3
    jp nc, .selesai         ; tile pasangan belum termuat
    ld b, 28
    ld a, [SESI_KEL + 5]
    cp 1
    jr nz, .cek_slot
    ld a, [SESI_KEL + 13]
    cp 3
    jr nc, .tanpa_anak
    ld b, 44
    jr .cek_slot
.tanpa_anak:
    xor a
    ld [SESI_KEL + 5], a
.cek_slot:
    ldh a, [OAM_TERPAKAI]
    add a, b
    cp 161
    jp nc, .selesai
    ldh a, [OAM_TERPAKAI]
    ld l, a
    ld h, HIGH(SHADOW_OAM)
    push hl
    ; Pasangan tile CGB $D0 / DMG $80, hati $D8/$88.
    ld a, [FLAG_CGB]
    or a
    ld b, $80
    jr z, .tile_pasangan
    ld b, $D0
.tile_pasangan:
    ld a, [SESI_KEL + 3]
    ld d, a
    ld a, [SESI_KEL + 4]
    ld e, a
    call PosisiLayarKeluarga
    ld a, [SESI_KEL + 12]
    ld c, 3
    call GambarBadanKeluarga
    ld a, e
    ld [hl+], a
    ld a, d
    add a, 4
    ld [hl+], a
    ld a, [FLAG_CGB]
    or a
    ld a, $88
    jr z, .hati_tile
    ld a, $D8
.hati_tile:
    call TulisTileKeluargaA
    ; Anak tile CGB $DC / DMG $89, kaki $D9/$8D.
    ld a, [SESI_KEL + 5]
    cp 1
    jr nz, .majukan_oam
    ld a, [FLAG_CGB]
    or a
    ld b, $89
    jr z, .tile_anak
    ld b, $DC
.tile_anak:
    ld a, [SESI_KEL + 6]
    ld d, a
    ld a, [SESI_KEL + 7]
    ld e, a
    call PosisiLayarKeluarga
    ld a, [SESI_KEL + 15]
    ld c, 2
    call GambarBadanKeluarga
.majukan_oam:
    pop de
    ld a, l
    sub e
    ld b, a
    ldh a, [OAM_TERPAKAI]
    add a, b
    ldh [OAM_TERPAKAI], a
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; D/E dunia -> D/E OAM. Rumah satu layar tanpa scroll.
PosisiLayarKeluarga:
    ld a, [PEMAIN_X]
    ld c, a
    ld a, d
    sub c
    ld d, a
    ld a, [PEMAIN_LAYAR_X]
    add a, d
    ld d, a
    ld a, [PEMAIN_Y]
    ld c, a
    ld a, e
    sub c
    ld e, a
    ld a, [PEMAIN_LAYAR_Y]
    sub 8
    add a, e
    ld e, a
    ret

; Gambar C baris (3 pasangan, 2 anak) mulai tile badan B di
; (D,E), A = arah<<2|fase. HL maju, E berakhir y atas - 8.
; Temp append di $CEFE flip / $CEFF arah-fase (state jalan
; farm dihitung ulang saat kembali ke farm).
GambarBadanKeluarga:
    ld [$CEFF], a
    and 1
    jr z, .tanpa_bob
    dec e
.tanpa_bob:
    push bc                 ; B tile awal, C baris total
    xor a
    ld [BARIS_KEL], a    ; baris sekarang (temp, dipulihkan
                            ; refresh dari siklusnya sendiri)
.baris:
    xor a
    ld [$CEFE], a           ; flip baris ini
    ; Tile kiri baris ini -> B (dari tile awal di stack).
    pop bc
    push bc
    ld a, [BARIS_KEL]
    or a
    jr nz, .bukan_bawah
    ld a, [$CEFF]
    and 1
    jr z, .bukan_bawah
    ; Kaki langkah: pasangan B+6, anak $D9/$8D.
    ld a, c
    cp 3
    jr z, .kaki_pasangan
    ld a, b
    cp $DC
    ld b, $D9
    jr z, .flip_cek
    ld b, $8D
    jr .flip_cek
.kaki_pasangan:
    ld a, b
    add a, 6
    ld b, a
    jr .flip_cek
.bukan_bawah:
    ld a, [BARIS_KEL]
    add a, a
    add a, b
    ld b, a
.flip_cek:
    ld a, [$CEFF]
    srl a
    srl a
    cp 1
    jr z, .flip
    ld a, [BARIS_KEL]
    or a
    jr nz, .tanpa_flip
    ld a, [$CEFF]
    and 3
    cp 3
    jr nz, .tanpa_flip
    ld a, [$CEFF]
    srl a
    srl a
    cp 1
    jr z, .tanpa_flip
    cp 2
    jr z, .tanpa_flip
.flip:
    ld a, $20
    ld [$CEFE], a
    inc b
.tanpa_flip:
    ld a, e
    ld [hl+], a
    ld a, d
    ld [hl+], a
    ld a, b
    call TulisTileKeluargaA
    ld a, [$CEFE]
    or a
    jr z, .kanan_biasa
    dec b
    jr .kanan_ok
.kanan_biasa:
    inc b
.kanan_ok:
    ld a, e
    ld [hl+], a
    ld a, d
    add a, 8
    ld [hl+], a
    ld a, b
    call TulisTileKeluargaA
    ld a, e
    sub 8
    ld e, a
    ld a, [BARIS_KEL]
    inc a
    ld [BARIS_KEL], a
    pop bc
    push bc
    cp c
    jp nz, .baris
    pop bc
    ret

; Tulis tile A + atribut (flip $CEFE) ke OAM HL.
TulisTileKeluargaA:
    ld [hl+], a
    ld a, [FLAG_CGB]
    or a
    ld a, $00
    jr z, .atribut
    ld a, $0E
.atribut:
    push hl
    ld hl, $CEFE
    or [hl]
    pop hl
    ld [hl+], a
    ret

; Refresh tile keluarga. Di rumah frame ganjil (NPC farm
; dilewati dispatcher di mode 2): muat set arah baru 2
; potongan/frame, selain itu rawat bergilir 30 potongan
; (pasangan 16, hati 2, anak 12). Di luar rumah CGB slot
; idle lama (genap HUD 28-31, ganjil 14-15 luar kota)
; rawat 1 potongan supaya tile siap saat masuk rumah.
NikahRefresh:
    push af
    push bc
    push de
    push hl
    ld a, [SESI_KEL]
    cp $4E
    jr z, .sesi_ok
    ld a, $4E
    ld [SESI_KEL], a
    xor a
    ld [SESI_KEL + 8], a
    ld a, $FF
    ld [SESI_KEL + 10], a
    ld [SESI_KEL + 13], a
    xor a
    ld [SESI_KEL + 11], a
    ld [SESI_KEL + 14], a
.sesi_ok:
    ld a, [MODE_GAME]
    cp 2
    jr z, .rumah
    ld a, [FLAG_CGB]
    or a
    jp z, .palet_rumah
    ld a, [FRAME_CTR]
    and 1
    jr nz, .ganjil_cgb
    ld a, [FRAME_CTR]
    srl a
    and 31
    cp 28
    jp c, .palet_rumah
    jp .rawat
.ganjil_cgb:
    ld a, [FRAME_CTR]
    srl a
    and 15
    cp 14
    jp c, .palet_rumah
    ld a, [MODE_GAME]
    cp 8
    jp z, .palet_rumah
    cp 10
    jp z, .palet_rumah
    cp 11
    jp z, .palet_rumah
    cp 12
    jp z, .palet_rumah
    jp .rawat
.rumah:
    ld a, [FRAME_CTR]
    and 1
    jp z, .palet_rumah
    ; Muat pasangan dulu, lalu anak: 2 potongan/frame.
    ld a, [SESI_KEL + 11]
    cp $FF
    jr nz, .muat_pasangan
    ld a, [SESI_KEL + 14]
    cp $FF
    jr nz, .muat_anak
    jp .rawat
.muat_pasangan:
    ld b, a
    and $0F
    ld c, a
    ld a, b
    swap a
    and $0F
    ld b, a
    push bc
    call SalinChunkPasanganJauh
    pop bc
    inc c
    ld a, c
    cp 16
    jr nc, .muat_pasangan_selesai
    push bc
    call SalinChunkPasanganJauh
    pop bc
    inc c
    ld a, c
    cp 16
    jr nc, .muat_pasangan_selesai
    ld a, b
    swap a
    or c
    ld [SESI_KEL + 11], a
    jp .palet_rumah
.muat_pasangan_selesai:
    ld a, b
    ld [SESI_KEL + 10], a
    ld a, $FF
    ld [SESI_KEL + 11], a
    jp .palet_rumah
.muat_anak:
    ld b, a
    and $0F
    ld c, a
    ld a, b
    swap a
    and $0F
    ld b, a
    push bc
    call SalinChunkAnakJauh
    pop bc
    inc c
    ld a, c
    cp 12
    jr nc, .muat_anak_selesai
    push bc
    call SalinChunkAnakJauh
    pop bc
    inc c
    ld a, c
    cp 12
    jr nc, .muat_anak_selesai
    ld a, b
    swap a
    or c
    ld [SESI_KEL + 14], a
    jp .palet_rumah
.muat_anak_selesai:
    ld a, b
    ld [SESI_KEL + 13], a
    ld a, $FF
    ld [SESI_KEL + 14], a
    jp .palet_rumah
.rawat:
    ld a, [SESI_KEL + 8]
    cp 30
    jr c, .potongan_ok
    xor a
.potongan_ok:
    ld c, a
    inc a
    cp 30
    jr c, .simpan_potongan
    xor a
.simpan_potongan:
    ld [SESI_KEL + 8], a
    ld a, c
    cp 16
    jr c, .rawat_pasangan
    cp 18
    jr c, .rawat_hati
    sub 18
    ld c, a
    ld a, [SESI_KEL + 13]
    cp 3
    jp nc, .palet_rumah
    ld b, a
    call SalinChunkAnakJauh
    jp .palet_rumah
.rawat_pasangan:
    ld a, [SESI_KEL + 10]
    cp 3
    jp nc, .palet_rumah
    ld b, a
    call SalinChunkPasanganJauh
    jp .palet_rumah
.rawat_hati:
    ld a, c
    sub 16
    ld c, a
    ld hl, $7DE6            ; SalinHatiKeluarga bank 61
    ld a, 61
    call $217F
.palet_rumah:
    ld a, [FLAG_CGB]
    or a
    jr z, .selesai
    ld a, [MODE_GAME]
    cp 2
    jp nz, .selesai
    ld a, [SESI_KEL + 2]
    cp 1
    jp nz, .selesai
    ld a, $B0
    ldh [$FF6A], a
    xor a
    ldh [$FF6B], a
    ldh [$FF6B], a
    ld a, $88
    ldh [$FF6B], a
    ld a, $08
    ldh [$FF6B], a
    ld a, $FD
    ldh [$FF6B], a
    ld a, $14
    ldh [$FF6B], a
    ld a, $5F
    ldh [$FF6B], a
    ld a, $53
    ldh [$FF6B], a
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; Stub far-call gerak + salin keluarga.
GerakPasanganRumahJauh:
    ld hl, $7EEC
    ld a, 7
    jp $217F
GerakAnakRumahJauh:
    ld hl, $7EC2
    ld a, 52
    jp $217F
MenolehPemainRumahJauh:
    ld hl, $7F08
    ld a, 16
    jp $217F
MuatSetRumahJauh:
    ld hl, $7F0B
    ld a, 16
    jp $217F
PemainMenghalangiRumahJauh:
    ld hl, $7F0E
    ld a, 16
    jp $217F
DorongPemainRumahJauh:
    ld hl, $7F11
    ld a, 16
    jp $217F
SalinChunkPasanganJauh:
    ld hl, $7DE3
    ld a, 61
    jp $217F
SalinChunkAnakJauh:
    ld hl, $7E5B
    ld a, 37
    jp $217F

INCLUDE "jalan_keluarga.inc"

; Data + salin sprite jalan pasangan, bank 61 padding.
; Depan persis redesain pemilik (bandana merah).
SECTION "nikah_sprite_pasangan", ROMX[$7DE3], BANK[61]
    jp SalinChunkPasangan
    jp SalinHatiKeluarga    ; $7DE6
SalinChunkPasangan:
    push bc
    ld a, b
    add a, a
    add a, a
    add a, a
    add a, a
    add a, a
    add a, a
    add a, a               ; set * 128 byte rendah
    ld l, a
    ld a, b
    srl a                  ; set 2 -> byte tinggi 1
    ld h, a                ; (tanpa ini samping = depan)
    ld a, c
    add a, a
    add a, a
    add a, a
    ld e, a
    ld d, 0
    add hl, de
    ld de, TabelSpriteJalanPasangan
    add hl, de
    ld a, c
    add a, a
    add a, a
    add a, a
    ld e, a
    ld a, [$C0BB]
    or a
    ld d, $88               ; DMG tile $80..
    jr z, .salin
    ld d, $8D               ; CGB tile $D0..
    ld a, 1
    ldh [$FF4F], a
.salin:
    REPT 8
        ld a, [hl+]
        ld [de], a
        inc de
    ENDR
    xor a
    ldh [$FF4F], a
    pop bc
    ret
; C = potongan hati 0/1, tile $D8 CGB / $88 DMG.
SalinHatiKeluarga:
    ld a, c
    add a, a
    add a, a
    add a, a
    ld hl, TabelTileHatiKeluarga
    rst $38
    ld a, c
    add a, a
    add a, a
    add a, a
    add a, $80
    ld e, a
    ld a, [$C0BB]
    or a
    ld d, $88
    jr z, .hati_salin
    ld d, $8D
    ld a, 1
    ldh [$FF4F], a
.hati_salin:
    REPT 8
        ld a, [hl+]
        ld [de], a
        inc de
    ENDR
    xor a
    ldh [$FF4F], a
    ret
TabelTileHatiKeluarga:
    db $00, $66, $60, $FF, $00, $FF, $00, $FF
    db $00, $7E, $00, $3C, $00, $18, $00, $00
INCLUDE "sprite_jalan_pasangan.inc"

; Data + salin sprite jalan anak, bank 37 padding.
SECTION "nikah_sprite_anak", ROMX[$7E5B], BANK[37]
    jp SalinChunkAnak
SalinChunkAnak:
    push bc
    ld a, b
    add a, a
    add a, a
    add a, a
    add a, a
    add a, a
    add a, a               ; set * 96
    ld l, a
    ld h, 0
    ld a, c
    add a, a
    add a, a
    add a, a
    ld e, a
    ld d, 0
    add hl, de
    ld de, TabelSpriteJalanAnak
    add hl, de
    ld a, [$C0BB]
    or a
    jr z, .tujuan_dmg
    ld a, c
    add a, a
    push hl
    ld hl, TabelTujuanAnakCgb
    rst $38
    ld a, [hl+]
    ld e, a
    ld a, [hl]
    ld d, a
    pop hl
    ld a, 1
    ldh [$FF4F], a
    jr .salin
.tujuan_dmg:
    ld a, c
    add a, a
    add a, a
    add a, a
    add a, $90              ; tile $89..
    ld e, a
    ld d, $88
.salin:
    REPT 8
        ld a, [hl+]
        ld [de], a
        inc de
    ENDR
    xor a
    ldh [$FF4F], a
    pop bc
    ret
; Tujuan CGB anak: badan $DC-$DF, kaki $D9-$DA.
TabelTujuanAnakCgb:
    dw $8DC0, $8DC8, $8DD0, $8DD8, $8DE0, $8DE8
    dw $8DF0, $8DF8, $8D90, $8D98, $8DA0, $8DA8
INCLUDE "sprite_jalan_anak.inc"

; ============================================================
; Kode interaksi, bank 5 padding. Tabel lompat alamat tetap.
; ============================================================
SECTION "nikah_interaksi", ROMX[$7D75], BANK[63]
    jp NikahPre
    jp NikahPost            ; $7D78
    jp TampilkanDialogNikahAJauh ; $7D7B

AktifkanSramNikah:
    ld a, $0A
    ld [$0000], a
    xor a
    ld [$4000], a
    ret

; Inisialisasi blok keluarga + hati bila magic belum ada
; (save lama wilayah ini 0 dari game asli). SRAM harus aktif.
InisialisasiKeluarga:
    ld a, [KEL_MAGIC]
    cp $4E
    jr z, .hati
    ld hl, KEL_STATUS
    ld b, 14
    xor a
.nolkan_kel:
    ld [hl+], a
    dec b
    jr nz, .nolkan_kel
    ld a, $4E
    ld [KEL_MAGIC], a
.hati:
    ld a, [HATI_MAGIC]
    cp $A7
    ret z
    ld hl, HATI_POIN
    ld b, 11
    xor a
.nolkan_hati:
    ld [hl+], a
    dec b
    jr nz, .nolkan_hati
    ld a, $A7
    ld [HATI_MAGIC], a
    ret

; NikahPre: trigger lamaran di farm, sebelum NPC farm membuka
; dialog hadiah "pilih item dulu" untuk slot kosong.
NikahPre:
    push af
    push bc
    push de
    push hl
    ld a, [MODE_GAME]
    cp 1
    jp nz, .selesai
    call AktifkanSramNikah
    call InisialisasiKeluarga
    ld a, [KEL_STATUS]
    cp 1
    jr z, .selesai          ; sudah nikah
    ld a, [DIALOG_ID]
    cp $FF
    jp nz, .selesai
    ld a, [DIALOG_AKTIF]
    or a
    jp nz, .selesai
    ldh a, [TOMBOL_BARU]
    bit 1, a
    jr z, .selesai
    ldh a, [TOMBOL_TAHAN]
    and $F0
    jp nz, .selesai         ; B + arah = lari
    ; Slot terpilih harus kosong (slot berisi = hadiah biasa).
    ld a, [INV_PILIH]
    cp 3
    jp nc, .selesai
    ld hl, INV_SLOT
    rst $38
    ld a, [hl]
    cp $FF
    jp nz, .selesai
    ; NPC farm tampil menurut jadwal sesi fondasi.
    ld a, [NPC_FARM_ADA]
    cp 1
    jp nz, .selesai
    ld a, [PEMAIN_X + 1]
    or a
    jp nz, .selesai
    ld a, [NPC_FARM_X]
    ld b, a
    ld a, [PEMAIN_X]
    sub b
    add a, 32
    cp 64
    jp nc, .selesai
    ld a, [PEMAIN_Y + 1]
    cp 1
    jp nz, .selesai
    ld a, [NPC_FARM_Y]
    ld b, a
    ld a, [PEMAIN_Y]
    sub b
    add a, 16
    cp 56
    jp nc, .selesai
    xor a                   ; satuan 0 grup A: lamaran YA/TIDAK
    call TampilkanDialogNikahAJauh
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; NikahPost: proses harian keluarga, sembunyikan NPC farm
; sesudah nikah, sesi + interaksi rumah, refresh tile.
NikahPost:
    push af
    push bc
    push de
    push hl
    call AktifkanSramNikah
    call InisialisasiKeluarga
    call ProsesHarianKeluarga
    ; Sesi rumah dibersihkan dulu, diisi lagi bila di rumah.
    ld a, $4E
    ld [SESI_KEL], a
    ld a, [MODE_GAME]
    ld [SESI_KEL + 1], a
    xor a
    ld [SESI_KEL + 2], a
    ld [SESI_KEL + 5], a
    ld a, [KEL_STATUS]
    cp 1
    jr nz, .refresh
    ld a, [MODE_GAME]
    cp 1
    jr nz, .cek_rumah
    ; Di farm sesudah nikah NPC tidak tampil lagi, kecuali
    ; dialog upacara masih jalan supaya ia terlihat di sana.
    ld a, [DIALOG_ID]
    cp $FF
    jr nz, .refresh
    xor a
    ld [NPC_FARM_ADA], a
    jr .refresh
.cek_rumah:
    cp 2
    jr nz, .refresh
    call IsiSesiRumah
    ld hl, $7C99 + 6        ; stub GerakPasanganRumahJauh
    ld a, 41
    call $217F
    ld a, [SESI_KEL + 5]
    cp 1
    jr nz, .refresh
    ld hl, $7C99 + 9        ; stub GerakAnakRumahJauh
    ld a, 41
    call $217F
.refresh:
    ld hl, $7C9C            ; NikahRefresh bank 41
    ld a, 41
    call $217F
    ld a, [MODE_GAME]
    cp 2
    jp nz, .selesai
    ld a, [SESI_KEL + 2]
    cp 1
    jp nz, .selesai
    ld hl, $7D91            ; CekInteraksiRumah bank 31
    ld a, 31
    call $217F
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; Proses perubahan keluarga sekali per hari baru: hari nikah,
; hamil sesudah 2 hari, lahir sesudah hamil 3 hari, anak
; besar umur 7 hari. Cap tanggal/musim/tahun di SRAM.
ProsesHarianKeluarga:
    ld a, [KEL_STATUS]
    cp 1
    ret nz
    ld a, [TANGGAL_SRAM]
    ld b, a
    ld a, [KEL_CAP_TGL]
    cp b
    jr nz, .hari_baru
    ld a, [MUSIM_SRAM]
    ld b, a
    ld a, [KEL_CAP_MUSIM]
    cp b
    jr nz, .hari_baru
    ld a, [TAHUN_SRAM]
    ld b, a
    ld a, [KEL_CAP_TAHUN]
    cp b
    ret z
.hari_baru:
    ld a, [TANGGAL_SRAM]
    ld [KEL_CAP_TGL], a
    ld a, [MUSIM_SRAM]
    ld [KEL_CAP_MUSIM], a
    ld a, [TAHUN_SRAM]
    ld [KEL_CAP_TAHUN], a
    ld hl, KEL_HARI_NIKAH
    call NaikkanJenuhNikah
    ld a, [KEL_ANAK]
    or a
    jr nz, .anak_tumbuh
    ld a, [KEL_HAMIL]
    or a
    jr nz, .hamil_berjalan
    ld a, [KEL_HARI_NIKAH]
    cp 2
    ret c
    ld a, 1
    ld [KEL_HAMIL], a
    xor a
    ld [KEL_HARI_HAMIL], a
    ld a, [KEL_UMUMKAN]
    or $01
    ld [KEL_UMUMKAN], a
    ret
.hamil_berjalan:
    ld hl, KEL_HARI_HAMIL
    call NaikkanJenuhNikah
    ld a, [KEL_HARI_HAMIL]
    cp 3
    ret c
    xor a
    ld [KEL_HAMIL], a
    ld [KEL_UMUR_ANAK], a
    ld a, 1
    ld [KEL_ANAK], a
    ld a, [KEL_UMUMKAN]
    or $02
    ld [KEL_UMUMKAN], a
    ret
.anak_tumbuh:
    ld hl, KEL_UMUR_ANAK
    call NaikkanJenuhNikah
    ld a, [KEL_UMUR_ANAK]
    cp 7
    ret c
    ld a, 2
    ld [KEL_ANAK], a
    ret

NaikkanJenuhNikah:
    ld a, [hl]
    cp 255
    ret z
    inc a
    ld [hl], a
    ret

; Isi sesi rumah: pasangan ada, slot waktu, anak ada.
; Posisi aktual diurus mesin jalan keluarga (jalan kaki ke
; target slot waktu / berkeliaran), bukan teleport.
IsiSesiRumah:
    ld a, 1
    ld [SESI_KEL + 2], a
    ld a, [JAM_SRAM]
    cp 6
    jr c, .malam
    cp 12
    jr c, .pagi
    cp 18
    jr c, .siang
.malam:
    ld a, 2
    jr .simpan_slot
.pagi:
    xor a
    jr .simpan_slot
.siang:
    ld a, 1
.simpan_slot:
    ld [SESI_KEL + 9], a
    ld a, [KEL_ANAK]
    or a
    ret z
    ld a, 1
    ld [SESI_KEL + 5], a
    ret

; Tampilkan dialog grup A dari bank 5 lewat far-call.
; Satuan dilewatkan di B karena A dipakai nomor bank FarCall.
TampilkanDialogNikahAJauh:
    ld b, a
    ld hl, $7D9A            ; TampilkanDialogNikahADariB bank 31
    ld a, 31
    jp $217F

; ============================================================
; Interaksi rumah + callback lamaran, bank 31 padding.
; Tabel lompat alamat tetap.
; ============================================================
SECTION "nikah_rumah", ROMX[$7D91], BANK[31]
    jp CekInteraksiRumah
    jp CallbackLamaran      ; $7D94
    jp TampilkanDialogNikahA ; $7D97
    jp TampilkanDialogNikahADariB ; $7D9A

; Callback pilihan lamaran (dari stub dialog bank 6).
; TIDAK = batal, YA + hati kurang = ditolak, YA + hati
; >= 90 = upacara + status nikah disimpan.
CallbackLamaran:
    ld a, [PILIHAN_DIALOG]
    or a
    ld a, 1                 ; satuan batal
    jp nz, AlihkanDialogNikahA
    ld a, $0A               ; SRAM bank 0 (init jalan di Pre/Post)
    ld [$0000], a
    xor a
    ld [$4000], a
    ld a, [HATI_POIN]
    cp SYARAT_HATI
    ld a, 2                 ; satuan ditolak
    jp c, AlihkanDialogNikahA
    ; Diterima: simpan status + tanggal nikah, cap proses
    ; harian mulai hari ini, hati penuh.
    ld a, 1
    ld [KEL_STATUS], a
    ld a, [TANGGAL_SRAM]
    ld [KEL_NIKAH_TGL], a
    ld [KEL_CAP_TGL], a
    ld a, [MUSIM_SRAM]
    ld [KEL_NIKAH_MUSIM], a
    ld [KEL_CAP_MUSIM], a
    ld a, [TAHUN_SRAM]
    ld [KEL_NIKAH_TAHUN], a
    ld [KEL_CAP_TAHUN], a
    ld hl, KEL_HARI_NIKAH   ; nolkan hitungan keluarga
    ld b, 9
    xor a
.nolkan:
    ld [hl+], a
    dec b
    jr nz, .nolkan
    ld a, [HATI_FLAG]       ; ngobrol pasangan pertama dihitung baru
    and $FE
    ld [HATI_FLAG], a
    ld a, 100
    ld [HATI_POIN], a
    ld a, 4
    ld [HATI_LEVEL], a
    ld a, 3                 ; satuan upacara (4 halaman)
    jp AlihkanDialogNikahA

; Alihkan dialog yang sedang jalan ke satuan A grup A
; (pola callback beli Sari tahap 6, berbagi pemuat offset
; TampilkanDialogNikah dengan penanda B=$FF).
AlihkanDialogNikahA:
    ld b, $FF
    jp TampilkanDialogNikah

; Pemain di sekeliling titik sesi (B=x, C=y rumah): dx
; -32..31, dy -16..39. Carry = dekat.
DekatTitikRumah:
    ; Rumah satu layar: koordinat pemain selalu < 256.
    ld a, [PEMAIN_X]
    sub b
    add a, 20
    cp 40
    jr nc, .jauh
    ld a, [PEMAIN_Y]
    sub c
    add a, 12
    cp 40
    jr nc, .jauh
    scf
    ret
.jauh:
    or a
    ret

; Interaksi rumah: A ngobrol anak/pasangan, B tanpa arah
; hadiah untuk pasangan.
CekInteraksiRumah:
    ld a, [DIALOG_ID]
    cp $FF
    ret nz
    ld a, [DIALOG_AKTIF]
    or a
    ret nz
    ldh a, [TOMBOL_BARU]
    bit 0, a
    jr nz, NgobrolRumah
    bit 1, a
    ret z
    ldh a, [TOMBOL_TAHAN]
    and $F0
    ret nz
    jr HadiahPasangan

NgobrolRumah:
    ; Anak didahulukan bila pemain dekat anak.
    ld a, [SESI_KEL + 5]
    cp 1
    jr nz, .pasangan
    ld a, [SESI_KEL + 6]
    ld b, a
    ld a, [SESI_KEL + 7]
    ld c, a
    call DekatTitikRumah
    jr nc, .pasangan
    ld a, 6                 ; satuan anak grup B
    jp TampilkanDialogNikahB
.pasangan:
    ld a, [SESI_KEL + 3]
    ld b, a
    ld a, [SESI_KEL + 4]
    ld c, a
    call DekatTitikRumah
    ret nc
    call CekHariBaruHati
    ld c, 0                 ; C=1 ngobrol pertama hari ini
    ld a, [HATI_FLAG]
    bit 0, a
    jr nz, .sudah_hari_ini
    or $01
    ld [HATI_FLAG], a
    ld hl, HATI_NGOBROL
    call NaikkanJenuhRumah
    ld a, 5
    call TambahPoinPasangan
    ld c, 1
.sudah_hari_ini:
    ; Pengumuman hamil/lahir mengalahkan dialog biasa sekali.
    ld hl, KEL_UMUMKAN
    bit 1, [hl]
    jr z, .cek_hamil
    res 1, [hl]
    ld a, 5                 ; satuan lahir grup B
    jp TampilkanDialogNikahB
.cek_hamil:
    bit 0, [hl]
    jr z, .dialog_biasa
    res 0, [hl]
    ld a, 4                 ; satuan hamil grup B
    jp TampilkanDialogNikahB
.dialog_biasa:
    ld a, c
    or a
    jr z, .varian
    ld a, [SESI_KEL + 9]
    add a, 5                ; satuan waktu 5..7 grup A
    jp TampilkanDialogNikahA
.varian:
    xor a                   ; satuan varian grup B
    jp TampilkanDialogNikahB

; Hadiah pasangan: kategori sama NPC farm, dialog ringkas
; grup B (1 favorit, 2 diterima, 3 ditolak/sudah cukup).
HadiahPasangan:
    ld a, [SESI_KEL + 3]
    ld b, a
    ld a, [SESI_KEL + 4]
    ld c, a
    call DekatTitikRumah
    ret nc
    call CekHariBaruHati
    ld a, [HATI_FLAG]
    bit 1, a
    ld a, 3
    jp nz, TampilkanDialogNikahB
    ld a, [INV_PILIH]
    ld b, a
    cp 3
    ld a, 3
    jp nc, TampilkanDialogNikahB
    ld a, b
    ld hl, INV_SLOT
    rst $38
    ld a, [hl]
    cp $FF
    ld a, 3
    jp z, TampilkanDialogNikahB
    ld a, [hl]
    cp $02
    jp c, .obat
    cp $03
    jp c, .alat
    jr z, .rumput
    cp $08
    jr c, .biasa
    cp $10
    jp c, .alat
    cp $12
    jr c, .pakan
    cp $4E
    jp c, .alat
    cp $50
    jr c, .biasa
    cp $52
    jr c, .favorit
    cp $53
    jp c, .obat
    jp .alat
.favorit:
    ld b, 15
    ld c, 1
    ld d, 1
    jr .diterima
.biasa:
    ld b, 10
    ld c, 2
    ld d, 2
    jr .diterima
.pakan:
    ld b, 5
    ld c, 2
    ld d, 4
    jr .diterima
.rumput:
    ld b, 3
    ld c, 2
    ld d, 3
.diterima:
    ld a, d
    ld [HATI_KATEGORI], a
    ld a, $FF
    ld [hl], a              ; item dikonsumsi
    ld a, [HATI_FLAG]
    or $02
    ld [HATI_FLAG], a
    push bc
    ld hl, HATI_HADIAH
    call NaikkanJenuhRumah
    pop bc
    ld a, b
    call TambahPoinPasangan
    ld a, c
    jp TampilkanDialogNikahB
.obat:
    ld a, 5
    ld [HATI_KATEGORI], a
    ld a, [HATI_FLAG]
    bit 2, a
    ld a, 3
    jp nz, TampilkanDialogNikahB
    ld a, [HATI_FLAG]
    or $04
    ld [HATI_FLAG], a
    ld a, 3
    call KurangiPoinPasangan
    ld a, 3
    jp TampilkanDialogNikahB
.alat:
    ld a, 6
    ld [HATI_KATEGORI], a
    ld a, 3
    jp TampilkanDialogNikahB

; Hari baru hati: cap + flag harian sama fondasi farm.
; Cap $BA62-$BA64 dan tanggal/musim/tahun $B883-$B885
; sama-sama berurutan, jadi dibandingkan disalin loop 3 byte.
CekHariBaruHati:
    ld hl, HATI_TGL
    ld de, TANGGAL_SRAM
    ld b, 3
.cek:
    ld a, [de]
    cp [hl]
    jr nz, .baru
    inc hl
    inc de
    dec b
    jr nz, .cek
    ret
.baru:
    ld hl, HATI_TGL
    ld de, TANGGAL_SRAM
    ld b, 3
.salin:
    ld a, [de]
    ld [hl+], a
    inc de
    dec b
    jr nz, .salin
    xor a
    ld [HATI_FLAG], a
    ret

TambahPoinPasangan:
    ld b, a
    ld a, [HATI_POIN]
    add a, b
    cp 101
    jr c, .ok
    ld a, 100
.ok:
    ld [HATI_POIN], a
    jr HitungLevelPasangan

KurangiPoinPasangan:
    ld b, a
    ld a, [HATI_POIN]
    sub b
    jr nc, .ok
    xor a
.ok:
    ld [HATI_POIN], a
    ; lanjut HitungLevelPasangan

; Level dari poin A, simpan cache. Ambang sama fondasi.
HitungLevelPasangan:
    ld b, 4
    cp 90
    jr nc, .simpan
    dec b
    cp 60
    jr nc, .simpan
    dec b
    cp 30
    jr nc, .simpan
    dec b
    cp 10
    jr nc, .simpan
    dec b
.simpan:
    ld a, b
    ld [HATI_LEVEL], a
    ret

TampilkanDialogNikahADariB:
    ld a, b
    ; lanjut ke TampilkanDialogNikahA

; Tampilkan satuan A grup A/B lewat mesin dialog asli.
; Offset satuan*86 dihitung dari tabel dw di bawah.
TampilkanDialogNikahA:
    ld b, PESAN_NIKAH_A
    jr TampilkanDialogNikah
TampilkanDialogNikahB:
    ld b, PESAN_NIKAH_B
TampilkanDialogNikah:
    add a, a
    ld hl, TabelOffsetNikah
    rst $38
    ld a, [hl+]
    ld [DIALOG_OFFSET], a
    ld a, [hl]
    ld [DIALOG_OFFSET + 1], a
    xor a
    ld [DIALOG_POS], a
    ld a, b
    cp $FF
    jp z, $3A18             ; alihkan saja: ClearDialogWindow
    call $3F52              ; ShowMessage(id pesan)
    xor a
    call $1658              ; pola interaksi objek rumah
    ret

TabelOffsetNikah:
    dw 0*86, 1*86, 2*86, 3*86, 4*86, 5*86, 6*86, 7*86

; Naikkan penghitung jenuh 255 di HL (salinan bank 31;
; versi bank 5 tidak bisa di-call langsung antar-bank).
NaikkanJenuhRumah:
    ld a, [hl]
    cp 255
    ret z
    inc a
    ld [hl], a
    ret
