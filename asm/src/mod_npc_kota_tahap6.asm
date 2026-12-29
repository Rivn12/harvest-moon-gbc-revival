; Mod NPC kota tahap 6/7 jalur C — Sari + Raka, HM GBC (USA).
;
; Lapisan NPC di atas kota jalan bebas. Integrasi final:
; builder menggabungkan file ini + mod_kota_uji.asm jadi satu
; IPS kota tahap 6 (dispatcher superset di sini yang menang
; atas HUD/NPC farm/kota, pola yang sama seperti kota
; terhadap HUD/NPC farm):
; 1. Sari penjaga kedai: hati SRAM, ngobrol/hadiah/dialog level,
;    jadwal pagi kedai mode 12 (168,104) + jualan benih wortel
;    200G pilihan YA/TIDAK, siang plaza pusat mode 8 (120,120),
;    Minggu district barat mode 11 (120,120), malam pulang.
; 2. Raka penjaga kios pakan: hati/jadwal/hadiah, pagi district
;    utara mode 10 (ngobrol lagi membuka toko hewan asli mode
;    25), siang barat mode 11, Minggu plaza pusat mode 8, malam
;    pulang. Sari dan Raka tidak pernah satu mode slot sama.
; 3. Tahap 7 mesin jalan kota: Sari/Raka ikut state/rute/
;    slot tile dinamis mod_kota_uji.asm — jalan 4 arah seperti
;    pemain (depan/belakang/kiri/kanan, fase langkah), rute
;    persegi plaza/district, Sari kedai ke plaza siang dan
;    Raka utara-pusat-barat siang jalan kaki menyusuri rute,
;    solid sel grid dipulihkan persis. Hati di atas kepala
;    (tile $D7/$DD palet 6) refresh 8 byte frame ganjil slot
;    14 saja; sprite badan slot mesin kota, frame genap HUD,
;    total tulis VRAM tetap 8 byte/frame semua toggle.
;
; Integrasi final (sudah dikerjakan, bukan lagi catatan):
; - Dispatcher bank 9 $7600 versi superset v2 di file ini
;   menggantikan dispatcher kota; flag tahap 6 $00F4. Urutan
;   VBlank tahap 6 SEBELUM kota supaya dialog Sari/Raka yang
;   baru dibuka membuat dialog kota melewati frame itu
;   (dialog tidak tumpang tindih).
; - Jadwal Sari kedai pagi wajib sub-area 0: mode 12 dipakai
;   bersama 4 interior, tanpa cek sub-area Sari ikut tampil/
;   bisa diajak ngobrol di interior Rani/Dimas/Bimo pagi hari
;   (bug integrasi, ketemu tes dialog Dimas membuka id 92).
; - Append kota TIDAK lagi digerbang ret (gerbang percobaan
;   jalur C yang mematikan Tia/Rani/Dimas/Bimo sudah dicabut).
;   Sebagai gantinya mod_kota_uji.asm menggerbang gambar/
;   dialog/palet sub-area kedai saja, dan Tia digeser ke
;   jalur selatan plaza y 152 supaya tidak bentrok Sari
;   siang / Raka Minggu di (120,120).
; - Entri tabel pesan 84 (Sari A), 91 (Raka A), 92 (Sari B),
;   93 (Raka B); 91..93 placeholder kosong (84..90 dipakai
;   dialog NPC kota jalur B tahap 6, 84 dialihkan ke Sari
;   berhati di sini).
; - Kode utama bank 32 $7700 (sesudah tile HUD berakhir
;   $764B), dialog bank 31/28/38/6 padding bebas. Audit overlap
;   IPS di tools/tes_tahap6_npc_kota.py.
; - Hati SRAM kandidat bebas: Sari $BA6B-$BA73, Raka
;   $BA74-$BA7C (farm $BA60-$BA6A, sisa guard $BA7D-$BA7F).
;   Per NPC: poin, level, cap tgl/musim/tahun, flag harian,
;   total ngobrol, total hadiah, magic. Backup save dulu.
; - Sesi WRAM $CF10-$CF18 dengan magic + validasi mode/posisi
;   di append, supaya warp/jadwal tidak menggambar NPC basi.
;
; Kontrol di dekat NPC: A ngobrol (pertama hari itu +5 dan
; dialog jadwal; di kedai pagi berikutnya tawaran beli;
; selain itu dialog level hati), B tanpa arah hadiah item slot
; terpilih sekali sehari (favorit +15, benih +10, pakan +5,
; rumput +3 dikonsumsi + stok ikut berkurang; obat ditolak -3
; sekali sehari; alat ditolak). Favorit Sari benih tomat/
; jagung, favorit Raka pakan sapi/ayam.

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
DEF PILIHAN_DIALOG EQU $CB72  ; 0 kiri (YA), 1 kanan (TIDAK)
DEF TOMBOL_TAHAN EQU $FF8A
DEF TOMBOL_BARU  EQU $FF8B
DEF JAM_SRAM     EQU $B882
DEF TANGGAL_SRAM EQU $B883
DEF MUSIM_SRAM   EQU $B884
DEF TAHUN_SRAM   EQU $B885
DEF UANG_SRAM    EQU $B8EF   ; 24-bit LE, maks 99999
DEF INV_SLOT     EQU $B8F8
DEF INV_PILIH    EQU $B8FB
DEF STOK_WORTEL  EQU $B8D8
DEF FLAG_WORTEL  EQU $B8BB
DEF HATI_SARI    EQU $BA6B
DEF HATI_RAKA    EQU $BA74
DEF SESI         EQU $CF10   ; +0 magic $C6, +1 mode, +2 npc
                             ; (0 Sari 1 Raka $FF tidak ada),
                             ; +3 slot jadwal, +4 x, +5 y,
                             ; +6 level, +7 indeks tile,
                             ; +8 hitung ngobrol sesi
DEF POST_TAHAP6  EQU $CF19   ; diisi mesin kota: 1 sudah di pos
DEF REFRESH6_POTONG EQU $CF1A ; potongan tile hati 0/1
DEF DEKAT6       EQU $CF1B   ; hasil KotaLebihDekat6
DEF JARAK6       EQU $CF1C
DEF TEMP6_IDX    EQU $CF1D
DEF TEMP6_ARAH   EQU $CF1E
DEF TEMP6_SLOT   EQU $CF1F
DEF TEMP6_FASE   EQU $CFC6  ; temp kota transient, bukan state farm
DEF TEMP6_BUFFER EQU $CFC7
DEF TEMP6_SET    EQU $CFC8
DEF TEMP6_CERMIN EQU $CFC9
DEF HARGA_WORTEL EQU 200
DEF ITEM_WORTEL  EQU $50

; --- Flag tahap 6 ---
INCLUDE "mod_bersama.inc"
SECTION "tahap6_flag", ROM0[$00F4]
    db 1

; --- Entri tabel pesan 84, 91, 92, 93 ---
SECTION "tahap6_pesan_sari_a", ROM0[$3421 + 84 * 3]
    dw HalamanSariA
    db BANK(HalamanSariA)
SECTION "tahap6_pesan_raka_a", ROM0[$3421 + 91 * 3]
    dw HalamanRakaA
    db BANK(HalamanRakaA)
SECTION "tahap6_pesan_sari_b", ROM0[$3421 + 92 * 3]
    dw HalamanSariB
    db BANK(HalamanSariB)
SECTION "tahap6_pesan_raka_b", ROM0[$3421 + 93 * 3]
    dw HalamanRakaB
    db BANK(HalamanRakaB)

; --- Halaman dialog (tools/dialog_kota_tahap6.py) ---
; Callback harus sebank halaman (mesin dialog far-call callback
; di bank pesan yang sedang terpetakan).
SECTION "tahap6_dialog_sari_a", ROMX[$7932], BANK[31]
HalamanSariA:
INCLUDE "dialog_kota_tahap6_sari_a.inc"
CallbackSariA:
    ret
SECTION "tahap6_dialog_sari_b", ROMX[$7ACD], BANK[28]
HalamanSariB:
INCLUDE "dialog_kota_tahap6_sari_b.inc"
CallbackSariB:
    ret
CallbackSariBeli:
    ld hl, BeliSariCallback
    ld a, 32
    jp $217F
SECTION "tahap6_dialog_raka_a", ROMX[$7A63], BANK[38]
HalamanRakaA:
INCLUDE "dialog_kota_tahap6_raka_a.inc"
CallbackRakaA:
    ret
SECTION "tahap6_dialog_raka_b", ROMX[$7B06], BANK[6]
HalamanRakaB:
INCLUDE "dialog_kota_tahap6_raka_b.inc"
CallbackRakaB:
    ret

; --- Append sprite Sari/Raka mesin jalan (bank 32 $7660,
; sesudah tile HUD berakhir $764B) ---
; Posisi/arah/fase/slot dari daftar hadir mesin kota; hati
; di atas kepala. Tile slot dinamis sama NPC kota lain.
SECTION "tahap6_append", ROMX[$7660], BANK[32]
NpcKota6Append:
    push af
    push bc
    push de
    push hl
    ld a, [SESI]
    cp $C6
    jr nz, .selesai
    ld a, [SESI + 1]
    ld b, a
    ld a, [MODE_GAME]
    cp b
    jr nz, .selesai
    ld a, [SESI + 2]
    cp 2
    jr nc, .selesai
    add a, 8
    ld [TEMP6_IDX], a
    ; Cari entri hadir Sari/Raka.
    ld a, [$CFBE]           ; HADIR_JUMLAH mesin kota
    or a
    jr z, .selesai
    ld b, a
    ld hl, $CF66            ; HADIR mesin kota
.cari:
    ld a, [TEMP6_IDX]
    cp [hl]
    jr z, .ketemu
    ld de, 12
    add hl, de
    dec b
    jr nz, .cari
    jr .selesai
.ketemu:
    inc hl
    ld a, [hl+]
    ld [SESI + 4], a
    ld a, [hl+]
    ld [SESI + 5], a
    ld a, [hl]
    ld [TEMP6_ARAH], a
    ld de, 5
    add hl, de
    ld a, [hl+]
    ld [TEMP6_SLOT], a
    ld a, [hl]
    ld [TEMP6_FASE], a
    call GambarNpcKota6
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; Gambar 6 sprite badan + 1 hati dari slot mesin jalan.
GambarNpcKota6:
    ld a, [TEMP6_SLOT]
    cp 3
    ret nc
    add a, a
    add a, a
    add a, a
    ld hl, $CF8A            ; SLOT_NPC mesin kota
    rst $38
    ld a, [hl]
    ld b, a
    ld a, [TEMP6_IDX]
    cp b
    ret nz
    inc hl
    inc hl
    inc hl
    inc hl
    ld a, [hl]
    ld [TEMP6_BUFFER], a
    dec hl
    dec hl
    ld a, [TEMP6_BUFFER]
    or a
    jr z, .buffer_ok
    inc hl
.buffer_ok:
    ld a, [hl]
    cp 3
    ret nc
    ld [TEMP6_SET], a       ; arah set tampil
    ld a, [FLAG_CGB]
    or a
    jr nz, .siap
    ld a, [TEMP6_ARAH]
    call ArahSet6
    ld b, a
    ld a, [TEMP6_SET]
    cp b
    ret nz                  ; DMG sembunyi selagi muat arah
.siap:
    ldh a, [OAM_TERPAKAI]
    cp 160 - 28 + 1
    ret nc
    ld a, [PEMAIN_X + 1]
    or a
    ret nz
    ld a, [PEMAIN_Y + 1]
    or a
    ret nz
    ld a, [SESI + 4]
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
    ld a, [SESI + 5]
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
    ld a, [TEMP6_FASE]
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
    ld [SESI + 7], a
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
    call TulisTileAttr6
    ld a, e
    cp 161
    jr c, .y_kanan_ok
    xor a
.y_kanan_ok:
    ld [hl+], a
    ld a, d
    add a, 8
    ld [hl+], a
    call TulisTileAttr6
    ld a, e
    sub 8
    ld e, a
    dec c
    jr nz, .baris
    ld a, e
    cp 161
    jr c, .hati_y_ok
    xor a
.hati_y_ok:
    ld [hl+], a
    ld a, d
    add a, 4
    ld [hl+], a
    call TulisTileAttr6     ; indeks 6 = hati
    ldh a, [OAM_TERPAKAI]
    add a, 28
    ldh [OAM_TERPAKAI], a
    ret

ArahSet6:
    or a
    ret z
    cp 3
    ld a, 1
    ret z
    ld a, 2
    ret

; Tile + atribut sprite berikutnya (0..5 badan, 6 hati).
; Fase/cermin/flip sama append NPC kota.
TulisTileAttr6:
    push bc
    push de
    ld a, [SESI + 7]
    inc a
    ld [SESI + 7], a
    dec a
    ld b, a
    ld a, b
    cp 6
    jp z, .hati
    xor a
    ld [TEMP6_CERMIN], a
    ld a, [TEMP6_SET]
    cp 2
    jr nz, .cek_fase_cermin
    ld a, [TEMP6_ARAH]
    cp 1
    jr nz, .tanpa_cermin
    jr .cermin
.cek_fase_cermin:
    ld a, [TEMP6_FASE]
    cp 3
    jr nz, .tanpa_cermin
.cermin:
    ld a, 1
    ld [TEMP6_CERMIN], a
.tanpa_cermin:
    ld a, b
    and 1
    ld c, a
    ld a, [TEMP6_CERMIN]
    xor c
    ld c, a
    ld a, b
    and $FE
    add a, c
    ld b, a
    ld a, b
    cp 2
    jr nc, .offset_ok
    ld a, [TEMP6_FASE]
    and 1
    jr z, .offset_ok
    ld a, [TEMP6_FASE]
    cp 3
    jr nz, .langkah
    ld a, [TEMP6_SET]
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
    ld a, [TEMP6_SLOT]
    swap a
    ld c, a
    ld a, [TEMP6_BUFFER]
    add a, a
    add a, a
    add a, a
    add a, c
    add a, $A0
    add a, b
    ld [hl+], a
    ld a, [SESI + 2]
    or a
    ld a, $0B               ; Sari palet OBJ 3 + bank 1
    jr z, .atribut
    ld a, $0A               ; Raka palet OBJ 2 + bank 1
    jr .atribut
.dmg:
    push hl
    ld a, [TEMP6_SLOT]
    add a, a
    add a, a
    add a, a
    add a, b
    ld hl, TabelTileSlotDmg6
    rst $38
    ld a, [hl]
    pop hl
    ld [hl+], a
    xor a
    jr .atribut
.hati:
    ld a, [FLAG_CGB]
    or a
    ld a, $DD
    jr z, .hati_tile
    ld a, $D7
.hati_tile:
    ld [hl+], a
    ld a, [FLAG_CGB]
    or a
    ld a, $0E
    jr nz, .atribut
    xor a
.atribut:
    ld b, a
    ld a, [SESI + 7]
    cp 7
    jr z, .simpan_atribut   ; hati tidak flip
    ld a, [TEMP6_ARAH]
    cp 1
    jr z, .flip
    ld a, [TEMP6_CERMIN]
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

TabelTileSlotDmg6:
    db $CA, $CB, $CC, $CD, $DA, $DB, $CE, $CF
    db $B8, $B9, $BA, $BD, $BE, $BF, $C8, $C9
    db $D8, $D9, $DE, $F0, $F1, $08, $09, $15

; --- VBlank tahap 6: jadwal + hati + interaksi + palet +
; refresh hati (bank 32 $7900) ---
SECTION "tahap6_vblank", ROMX[$7900], BANK[32]
NpcKota6VBlank:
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
    ; Di luar kota sesi dibersihkan supaya append tidak
    ; menggambar NPC basi di farm/rumah/toko asli.
    ld a, $C6
    ld [SESI], a
    ld a, [MODE_GAME]
    ld [SESI + 1], a
    ld a, $FF
    ld [SESI + 2], a
    jr .selesai
.mode_kota:
    call AktifkanSram6
    call InisialisasiHati6  ; kedua blok, level diperbarui
    call HitungJadwal6      ; sesi NPC/slot/level; posisi+gerak
                            ; +solid mesin jalan kota sesudah ini
    call RefreshSprite6     ; hati frame ganjil slot 14 saja
    call CekInteraksi6
    ld a, [FLAG_CGB]
    or a
    jr z, .selesai
    call TulisPalet6
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

AktifkanSram6:
    ld a, $0A
    ld [$0000], a
    xor a
    ld [$4000], a
    ret

; Blok hati HL, magic B: nolkan bila magic belum ada, jepit
; poin, hitung level ke +1.
InisialisasiSatuHati:
    ld a, [hl]
    push hl
    ld de, 8
    add hl, de
    ld a, [hl]
    cp b
    pop hl
    jr z, .sudah
    push hl
    push bc
    ld b, 8
    xor a
.nolkan:
    ld [hl+], a
    dec b
    jr nz, .nolkan
    pop bc
    ld a, b
    ld [hl], a              ; magic di +8
    pop hl
.sudah:
    ld a, [hl]
    cp 101
    jr c, .poin_ok
    ld a, 100
    ld [hl], a
.poin_ok:
    call HitungLevel6
    inc hl
    ld [hl], a
    dec hl
    ret

InisialisasiHati6:
    ld hl, HATI_SARI
    ld b, $A8
    call InisialisasiSatuHati
    ld hl, HATI_RAKA
    ld b, $A9
    jp InisialisasiSatuHati

HitungLevel6:
    cp 90
    jr nc, .l4
    cp 60
    jr nc, .l3
    cp 30
    jr nc, .l2
    cp 10
    jr nc, .l1
    xor a
    ret
.l1:
    ld a, 1
    ret
.l2:
    ld a, 2
    ret
.l3:
    ld a, 3
    ret
.l4:
    ld a, 4
    ret

; HL = blok hati NPC sesi.
BlokHatiSesi:
    ld a, [SESI + 2]
    or a
    ld hl, HATI_SARI
    ret z
    ld hl, HATI_RAKA
    ret

; Jadwal sesi dari jam + hari pekan. Posisi/gerak/solid milik
; mesin jalan kota (state idx 8 Sari, 9 Raka); di sini hanya
; NPC sesi, slot dialog, level hati. Jendela transisi 30
; menit ikut supaya dialog jalan saat NPC datang/pulang.
; Slot 0 pagi, 1 siang, 2 Minggu, 3 pulang.
HitungJadwal6:
    ld a, $C6
    ld [SESI], a
    ld a, [MODE_GAME]
    ld [SESI + 1], a
    ld a, $FF
    ld [SESI + 2], a
    ld a, [JAM_SRAM]
    add a, a
    add a, a
    ld b, a
    ld a, [$B881]           ; menit satuan 4 menit
    srl a
    srl a
    add a, b
    ld b, a                 ; waktu satuan 15 menit
    cp 22
    jp c, .pulang
    cp 74
    jp nc, .pulang
    ld a, [MUSIM_SRAM]
    ld c, a
    add a, a
    add a, a
    add a, a
    add a, a
    add a, a
    sub c
    sub c
    ld c, a
    ld a, [TANGGAL_SRAM]
    add a, c
.mod7:
    cp 7
    jr c, .hari_ok
    sub 7
    jr .mod7
.hari_ok:
    cp 6
    jr z, .minggu
    ld a, b
    cp 48
    jr nc, .siang
    xor a
    ld [SESI + 3], a
    ld a, [MODE_GAME]
    cp 12
    jr z, .sari_kedai
    cp 8
    jr nz, .pagi_utara
    ld a, b
    cp 24
    jr c, .sari_sesi        ; Sari melintas pusat sebelum 06
    ret
.pagi_utara:
    ld a, [MODE_GAME]
    cp 10
    jr z, .raka_sesi
    ret
.sari_kedai:
    ld a, [$CEF6]
    or a
    ret nz
.sari_sesi:
    xor a
    ld [SESI + 2], a
    jr .level_sesi
.raka_sesi:
    ld a, 1
    ld [SESI + 2], a
    jr .level_sesi
.siang:
    ld a, 1
    ld [SESI + 3], a
    ld a, [MODE_GAME]
    cp 8
    jr z, .siang_pusat
    cp 12
    jr z, .sari_kedai
    cp 10
    jr z, .raka_sesi
    cp 11
    jr z, .raka_sesi
    ret
.siang_pusat:
    ld a, b
    cp 50
    jr c, .raka_sesi        ; Raka melintas pusat 12.00-12.30
    jr .sari_sesi
.minggu:
    ld a, 2
    ld [SESI + 3], a
    ld a, [MODE_GAME]
    cp 11
    jr z, .sari_sesi
    cp 8
    jr z, .raka_sesi
    ret
.level_sesi:
    call BlokHatiSesi
    inc hl
    ld a, [hl]
    ld [SESI + 6], a
    ret
.pulang:
    ld a, 3
    ld [SESI + 3], a
    ret

; Refresh tile hati 8 byte frame ganjil slot 14 saja (slot
; lain mesin jalan kota, frame genap HUD).
RefreshSprite6:
    ld a, [FRAME_CTR]
    and 1
    ret z
    ld a, [FRAME_CTR]
    srl a
    and 15
    cp 14
    ret nz
    ld a, [REFRESH6_POTONG]
    cp 2
    jr c, .potong_ok
    xor a
    ld [REFRESH6_POTONG], a
.potong_ok:
    ld b, a
    ld a, [SESI + 6]
    cp 5
    jr c, .level_ok
    ld a, 4
.level_ok:
    add a, a
    add a, a
    add a, a
    add a, a
    ld e, a
    ld a, b
    add a, a
    add a, a
    add a, a
    add a, e
    ld hl, TabelTileHati6
    rst $38
    ld a, b
    add a, a
    add a, a
    add a, a
    ld e, a
    ld a, [FLAG_CGB]
    or a
    jr z, .tujuan_dmg
    ld a, e
    add a, $70
    ld e, a
    ld d, $8D               ; tile $D7 VRAM bank 1
    ld a, 1
    ldh [$FF4F], a
    jr .salin
.tujuan_dmg:
    ld a, e
    add a, $D0
    ld e, a
    ld d, $8D               ; tile $DD
.salin:
    REPT 8
        ld a, [hl+]
        ld [de], a
        inc de
    ENDR
    xor a
    ldh [$FF4F], a
    ld a, [REFRESH6_POTONG]
    inc a
    and 1
    ld [REFRESH6_POTONG], a
    ret

; Palet OBJ 2 Raka oranye, 3 Sari teal, 6 hati merah.
; Palet 4 entitas game district, 5 NPC kota, 7 HUD: jangan
; ditimpa. (Bug integrasi: versi percobaan menulis 24 byte
; berurutan dari palet 2, jadi blok hati mendarat di palet 4
; dan hati palet 6 tidak pernah ditulis; sekarang indeks
; dilompatkan ke palet 6 sebelum blok hati.)
TulisPalet6:
    ld hl, TabelPalet6
    ld a, $90               ; palet OBJ 2 (offset 16) + auto-increment
    ldh [$FF6A], a
    ld b, 16                ; palet 2 + 3
.salin:
    ld a, [hl+]
    ldh [$FF6B], a
    dec b
    jr nz, .salin
    ld a, $B0               ; palet OBJ 6 (offset 48) + auto-increment
    ldh [$FF6A], a
    ld b, 8                 ; palet 6 hati
.salin_hati:
    ld a, [hl+]
    ldh [$FF6B], a
    dec b
    jr nz, .salin_hati
    ret

TabelPalet6:
    dw $0000, $0888, $09DC, $535F   ; 2 Raka
    dw $0000, $0888, $4E42, $535F   ; 3 Sari
    dw $0000, $0888, $14FD, $535F   ; 6 hati

; Interaksi: A ngobrol, B tanpa arah hadiah. Zona sekeliling
; NPC sama pola farm; dialog aktif mengunci keduanya.
CekInteraksi6:
    ; Kedai kosong saat Sari tidak terjadwal aman tanpa shim:
    ; daftar hadir kota sub-area 0 memang kosong tahap 7.
.cek_npc:
    ld a, [SESI + 2]
    cp 2
    ret nc
    ld a, [DIALOG_ID]
    cp $FF
    ret nz
    ld a, [DIALOG_AKTIF]
    or a
    ret nz
    ld a, [PEMAIN_X + 1]
    or a
    ret nz
    ld a, [PEMAIN_Y + 1]
    or a
    ret nz
    ld a, [SESI + 4]
    ld b, a
    ld a, [PEMAIN_X]
    sub b
    add a, 32
    cp 64
    ret nc
    ld a, [SESI + 5]
    ld b, a
    ld a, [PEMAIN_Y]
    sub b
    add a, 40
    cp 80
    ret nc
    ldh a, [TOMBOL_BARU]
    bit 0, a
    jr z, .cek_hadiah
    ld hl, KotaLebihDekat6
    ld a, 10
    call $217F              ; hasil di $CF8E (far-call menimpa A)
    ld a, [DEKAT6]
    or a
    ret nz                  ; entity kota terdekat yang dialog
    jp Ngobrol6
.cek_hadiah:
    ldh a, [TOMBOL_BARU]
    bit 1, a
    ret z
    ldh a, [TOMBOL_TAHAN]
    and $F0
    ret nz                  ; B + arah = lari
    jp Hadiah6

; Hari baru per blok HL: cap berubah -> flag harian reset.
CekHariBaru6:
    push hl
    inc hl
    inc hl                  ; +2 cap tanggal
    ld a, [TANGGAL_SRAM]
    cp [hl]
    jr nz, .baru
    inc hl
    ld a, [MUSIM_SRAM]
    cp [hl]
    jr nz, .baru
    inc hl
    ld a, [TAHUN_SRAM]
    cp [hl]
    jr nz, .baru
    pop hl
    ret
.baru:
    pop hl
    push hl
    inc hl
    inc hl
    ld a, [TANGGAL_SRAM]
    ld [hl+], a
    ld a, [MUSIM_SRAM]
    ld [hl+], a
    ld a, [TAHUN_SRAM]
    ld [hl+], a
    xor a
    ld [hl], a              ; +5 flag harian
    pop hl
    ret

; Tambah poin A ke blok HL, jenuh 100, level + sesi diperbarui.
TambahPoin6:
    ld b, a
    ld a, [hl]
    add a, b
    cp 101
    jr c, .ok
    ld a, 100
.ok:
    ld [hl], a
    call HitungLevel6
    inc hl
    ld [hl], a
    ld [SESI + 6], a
    dec hl
    ret

KurangiPoin6:
    ld b, a
    ld a, [hl]
    sub b
    jr nc, .ok
    xor a
.ok:
    ld [hl], a
    call HitungLevel6
    inc hl
    ld [hl], a
    ld [SESI + 6], a
    dec hl
    ret

NaikkanJenuh6:
    ld a, [hl]
    cp 255
    ret z
    inc a
    ld [hl], a
    ret

Ngobrol6:
    call AktifkanSram6
    call BlokHatiSesi
    call CekHariBaru6
    ld a, [SESI + 8]
    inc a
    ld [SESI + 8], a
    push hl
    ld de, 5
    add hl, de              ; +5 flag
    ld a, [hl]
    bit 0, a
    jr nz, .sudah_hari_ini
    or $01
    ld [hl], a
    pop hl
    push hl
    ld de, 6
    add hl, de              ; +6 total ngobrol
    call NaikkanJenuh6
    pop hl
    ld a, 5
    call TambahPoin6
    ld a, [SESI + 3]
    add a, 10               ; dialog jadwal grup A
    ld b, 0
    jp TampilkanDialog6
.sudah_hari_ini:
    pop hl
    ; Di kedai pagi ngobrol berikutnya = tawaran beli.
    ld a, [SESI + 2]
    or a
    jr nz, .dialog_level
    ld a, [SESI + 3]
    or a
    jr nz, .dialog_level
    ld a, [POST_TAHAP6]
    or a
    jr z, .dialog_level
    ld a, [MODE_GAME]
    cp 12
    jr nz, .dialog_level
    ld a, 6                 ; tawaran beli grup B
    ld b, 1
    jp TampilkanDialog6
.dialog_level:
    ; Raka pagi di utara: kios pakan membuka toko hewan asli.
    ld a, [SESI + 2]
    cp 1
    jr nz, .level_biasa
    ld a, [SESI + 3]
    or a
    jr nz, .level_biasa
    ld a, [POST_TAHAP6]
    or a
    jr z, .level_biasa
    ld a, [MODE_GAME]
    cp 10
    jr nz, .level_biasa
    ld a, 25
    ld [$CEFB], a           ; WARP_TOKO lapisan kota
.level_biasa:
    ld a, [TANGGAL_SRAM]
    ld b, a
    ld a, [SESI + 8]
    add a, b
    and 1
    ld b, a
    ld a, [SESI + 6]
    add a, a
    add a, b                ; indeks level grup A
    ld b, 0
    jp TampilkanDialog6

; Hadiah item slot terpilih. Indeks dialog grup B di C,
; poin di B saat diterima.
Hadiah6:
    call AktifkanSram6
    call BlokHatiSesi
    call CekHariBaru6
    push hl
    ld de, 5
    add hl, de
    ld a, [hl]
    pop hl
    bit 1, a
    ld a, 5                 ; sudah hadiah hari ini
    ld b, 1
    jp nz, TampilkanDialog6
    ld a, [INV_PILIH]
    cp 3
    ld a, 4                 ; pilih item dulu
    ld b, 1
    jp nc, TampilkanDialog6
    ld a, [INV_PILIH]
    ld hl, INV_SLOT
    rst $38
    ld a, [hl]
    cp $FF
    ld a, 4
    ld b, 1
    jp z, TampilkanDialog6
    ld a, [hl]              ; A = id item, HL = slot
    cp $00
    jp z, .obat
    cp $01
    jp z, .obat
    cp $52
    jp z, .obat
    ; Favorit per NPC.
    ld b, a
    ld a, [SESI + 2]
    or a
    jr nz, .favorit_raka
    ld a, b
    cp $06                  ; tomat
    jr z, .favorit
    cp $07                  ; jagung
    jr z, .favorit
    jr .kategori_umum
.favorit_raka:
    ld a, b
    cp $10                  ; pakan sapi
    jr z, .favorit
    cp $11                  ; pakan ayam
    jr z, .favorit
.kategori_umum:
    ld a, b
    cp $03
    jr z, .rumput
    cp $08
    jr c, .biasa            ; $04-$07 benih sayur
    cp $10
    jp c, .alat
    cp $12
    jr c, .pakan            ; $10-$11
    cp $4E
    jp c, .alat
    cp $52
    jr c, .biasa            ; $4E-$51 benih
    jp .alat
.favorit:
    ld b, 15
    ld c, 0
    jr .diterima
.biasa:
    ld b, 10
    ld c, 1
    jr .diterima
.pakan:
    ld b, 5
    ld c, 1
    jr .diterima
.rumput:
    ld b, 3
    ld c, 1
.diterima:
    ; HL masih slot inventaris; item dikonsumsi dan stoknya
    ; ikut berkurang (tidak underflow bila stok sudah 0).
    push bc
    ld a, [hl]
    push af
    ld a, $FF
    ld [hl], a
    pop af
    ld hl, KurangiStok6
    ld a, 31
    call $217F
    call BlokHatiSesi
    push hl
    ld de, 5
    add hl, de
    ld a, [hl]
    or $02
    ld [hl], a
    pop hl
    push hl
    ld de, 7
    add hl, de              ; +7 total hadiah
    call NaikkanJenuh6
    pop hl
    pop bc
    ld a, b
    push bc
    call TambahPoin6
    pop bc
    ld a, c
    ld b, 1
    jp TampilkanDialog6
.obat:
    call BlokHatiSesi
    push hl
    ld de, 5
    add hl, de
    ld a, [hl]
    bit 2, a
    jr nz, .obat_sudah
    or $04
    ld [hl], a
    pop hl
    ld a, 3
    call KurangiPoin6
    ld a, 2
    ld b, 1
    jp TampilkanDialog6
.obat_sudah:
    pop hl
    ld a, 2
    ld b, 1
    jp TampilkanDialog6
.alat:
    ld a, 3
    ld b, 1
    jp TampilkanDialog6

; Tampilkan dialog NPC sesi: A indeks satuan, B grup (0 A, 1 B).
; Id pesan dari tabel: Sari A 84, Raka A 91, Sari B 92,
; Raka B 93 (85..90 dialog NPC kota jalur B).
TampilkanDialog6:
    push bc
    add a, a
    ld hl, TabelOffset6
    rst $38
    ld a, [hl+]
    ld e, a
    ld a, [hl]
    ld d, a
    pop bc
    ld a, e
    ld [DIALOG_OFFSET], a
    ld a, d
    ld [DIALOG_OFFSET + 1], a
    xor a
    ld [DIALOG_POS], a
    ld a, b
    add a, a
    ld c, a
    ld a, [SESI + 2]
    add a, c
    ld hl, TabelIdDialog6
    rst $38
    ld a, [hl]
    call $3F52              ; ShowMessage
    xor a
    call $1658
    ret

TabelIdDialog6:
    db 84, 91, 92, 93

TabelOffset6:
    dw 0*86, 1*86, 2*86, 3*86, 4*86, 5*86, 6*86
    dw 7*86, 8*86, 9*86, 10*86, 11*86, 12*86

; Callback pilihan beli (dari stub bank 28). CB72 0=YA 1=TIDAK.
; Semua cek sebelum uang dipotong: stok penuh, tas penuh tanpa
; wortel terbawa, uang kurang. Sukses: uang -200 + format uang
; asli $1056, stok wortel +1, flag punya, item ke slot kosong
; pertama bila belum terbawa. Hasil dialihkan ke satuan dialog
; grup B 7 sukses / 8 uang / 9 penuh / 10 batal.
BeliSariCallback:
    ld a, [PILIHAN_DIALOG]
    or a
    ld a, 10
    jp nz, .hasil           ; TIDAK
    call AktifkanSram6
    ld a, [STOK_WORTEL]
    cp 99
    ld a, 9
    jr nc, .hasil
    ; Cari wortel terbawa (C=1) dan slot kosong pertama (B).
    ld hl, INV_SLOT
    ld b, $FF
    ld c, 0
    ld d, 0
.cari_slot:
    ld a, [hl]
    cp ITEM_WORTEL
    jr nz, .cek_kosong
    ld c, 1
.cek_kosong:
    cp $FF
    jr nz, .slot_berikut
    ld a, b
    cp $FF
    jr nz, .slot_berikut
    ld b, d
.slot_berikut:
    inc hl
    inc d
    ld a, d
    cp 3
    jr c, .cari_slot
    ld a, c
    or a
    jr nz, .cek_uang
    ld a, b
    cp $FF
    ld a, 9
    jr z, .hasil            ; tas penuh, wortel tidak terbawa
.cek_uang:
    push bc
    ; Uang 24-bit >= 200?
    ld a, [UANG_SRAM + 2]
    or a
    jr nz, .uang_cukup
    ld a, [UANG_SRAM + 1]
    or a
    jr nz, .uang_cukup
    ld a, [UANG_SRAM]
    cp HARGA_WORTEL
    jr nc, .uang_cukup
    pop bc
    ld a, 8
    jr .hasil
.uang_cukup:
    ld a, [UANG_SRAM]
    sub HARGA_WORTEL
    ld [UANG_SRAM], a
    ld a, [UANG_SRAM + 1]
    sbc a, 0
    ld [UANG_SRAM + 1], a
    ld a, [UANG_SRAM + 2]
    sbc a, 0
    ld [UANG_SRAM + 2], a
    call $1056              ; ClampFormatMoney asli
    ld a, [STOK_WORTEL]
    inc a
    ld [STOK_WORTEL], a
    ld a, 1
    ld [FLAG_WORTEL], a
    pop bc
    ld a, c
    or a
    jr nz, .sukses          ; sudah terbawa, stok saja naik
    ld a, b
    ld hl, INV_SLOT
    rst $38
    ld a, ITEM_WORTEL
    ld [hl], a
.sukses:
    ld a, 7
.hasil:
    add a, a
    ld hl, TabelOffset6
    rst $38
    ld a, [hl+]
    ld [DIALOG_OFFSET], a
    ld a, [hl]
    ld [DIALOG_OFFSET + 1], a
    xor a
    ld [DIALOG_POS], a
    jp $3A18                ; ClearDialogWindow asli

; Tile hati per level (sama bentuk NPC farm).
TabelTileHati6:
    db $00,$66, $00,$99, $00,$81, $00,$81
    db $00,$42, $00,$24, $00,$18, $00,$00
    db $00,$66, $00,$99, $00,$81, $00,$81
    db $00,$42, $00,$3C, $00,$18, $00,$00
    db $00,$66, $00,$99, $00,$81, $00,$81
    db $00,$42, $00,$3C, $00,$18, $00,$00
    db $00,$66, $00,$99, $00,$FF, $00,$FF
    db $00,$7E, $00,$3C, $00,$18, $00,$00
    db $00,$66, $60,$FF, $00,$FF, $00,$FF
    db $00,$7E, $00,$3C, $00,$18, $00,$00

; Stok + dialog terdekat bank 10 (dipindah integrasi tahap 7:
; bank 31 $7D91 dipakai interaksi rumah nikah; far-call VBlank bank 32). Gerak/solid/sprite
; Sari/Raka sekarang mesin jalan kota.
SECTION "tahap6_gerak", ROMX[$7E7D], BANK[10]
; Kurangi stok item A (benih/pakan) + flag punya bila habis.
; Pemetaan dari dispatch pakai item bank 1 $5F37.
KurangiStok6:
    ld c, a                 ; C = id item
    ld hl, TabelStok6
.cari:
    ld a, [hl]
    cp $FF
    ret z                   ; tidak ada stok untuk item ini
    cp c
    jr z, .ketemu
    ld de, 5
    add hl, de
    jr .cari
.ketemu:
    inc hl
    ld e, [hl]
    inc hl
    ld d, [hl]              ; DE = alamat stok
    inc hl
    push hl                 ; alamat flag punya di tabel
    ld a, [de]
    or a
    jr z, .selesai          ; stok 0: jangan underflow
    dec a
    ld [de], a
    jr nz, .selesai
    pop hl
    ld e, [hl]
    inc hl
    ld d, [hl]
    xor a
    ld [de], a              ; flag punya mati saat stok habis
    ret
.selesai:
    pop hl
    ret

; id item, alamat stok, alamat flag punya.
TabelStok6:
    db $03
    dw $B8DA, $B8B4         ; rumput
    db $04
    dw $B8D2, $B8B5         ; turnip
    db $05
    dw $B8D3, $B8B6         ; kentang
    db $06
    dw $B8D4, $B8B7         ; tomat
    db $07
    dw $B8D5, $B8B8         ; jagung
    db $4E
    dw $B8D6, $B8B9         ; terong
    db $4F
    dw $B8D7, $B8BA         ; kacang
    db $50
    dw $B8D8, $B8BB         ; wortel
    db $51
    dw $B8D9, $B8BC         ; brokoli
    db $10
    dw $B946, $B8C0         ; pakan sapi
    db $11
    dw $B947, $B8C1         ; pakan ayam
    db $FF


; Hasil DEKAT6=1 bila entity kota hadir lebih dekat daripada
; Sari/Raka sesi (jarak Manhattan), supaya dialog A memilih
; NPC terdekat saat jalur berkeliaran berdekatan.
KotaLebihDekat6:
    push bc
    push de
    push hl
    ld a, [SESI + 4]
    ld b, a
    ld a, [PEMAIN_X]
    sub b
    jr nc, .dx6_ok
    cpl
    inc a
.dx6_ok:
    ld d, a
    ld a, [SESI + 5]
    ld b, a
    ld a, [PEMAIN_Y]
    sub b
    jr nc, .dy6_ok
    cpl
    inc a
.dy6_ok:
    add a, d
    ld [JARAK6], a           ; jarak Sari/Raka
    xor a
    ld [DEKAT6], a
    ld a, [$CFC2]            ; HADIR_MODE mesin kota
    ld b, a
    ld a, [MODE_GAME]
    cp b
    jp nz, .selesai          ; entri hadir basi area lain
    ; Byte jumlah hadir bisa ditimpa game sebelum VBlank kota
    ; membangunnya lagi; pindai 3 entri mentah yang valid.
    ld b, 3
    ld hl, $CF66            ; entri hadir pertama
.loop:
    push bc
    push hl
    ld a, [hl]
    cp 8
    jr nc, .jauh            ; Sari/Raka sendiri bukan pesaing
    push hl
    ld de, 11
    add hl, de
    ld a, [hl]
    pop hl
    or a
    jr z, .jauh
    cp 4
    jr nc, .jauh
    inc hl
    ld a, [hl]
    ld c, a
    ld a, [PEMAIN_X]
    sub c
    jr nc, .dx_ok
    cpl
    inc a
.dx_ok:
    cp 48
    jr nc, .jauh
    ld d, a
    inc hl
    ld a, [hl]
    ld c, a
    ld a, [PEMAIN_Y]
    sub c
    jr nc, .dy_ok
    cpl
    inc a
.dy_ok:
    cp 48
    jr nc, .jauh
    add a, d
    ld c, a
    ld a, [JARAK6]
    cp c
    jr c, .jauh
    jr z, .jauh
    pop hl
    pop bc
    ld a, 1
    ld [DEKAT6], a
    jr .selesai
.jauh:
    pop hl
    ld de, 12
    add hl, de
    pop bc
    dec b
    jr nz, .loop
.tidak:
    xor a
.selesai:
    pop hl
    pop de
    pop bc
    ret
