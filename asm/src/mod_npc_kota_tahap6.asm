; Mod NPC kota tahap 6 jalur C — Sari + Raka, Harvest Moon GBC (USA).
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
; 2. Raka penjaga kios pakan (NPC kota berikutnya): hati/jadwal/
;    hadiah dasar, pagi district utara mode 10, siang barat
;    mode 11, Minggu plaza pusat mode 8, malam pulang. Sari dan
;    Raka tidak pernah satu mode pada slot yang sama.; 3. Sprite bentuk redesain pemilik yang sama, palet beda
;    (Sari OBJ 3 teal, Raka OBJ 2 oranye), sprite hati
;    di atas kepala (tile CGB $D7 / DMG $DD, palet OBJ 6 merah).
;    Refresh tile hati hanya potongan frame ganjil indeks 14/15:
;    slot itu idle di HUD (genap), NPC farm (0..13) dan kota
;    (0..11), jadi total tulis VRAM tetap 8 byte/frame di semua
;    kombinasi toggle (pelajaran LY144 tahap 3).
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
DEF FLAG_MOD_HUD EQU $00F1
DEF FLAG_MOD_NPC EQU $00F2
DEF FLAG_MOD_KOTA EQU $00F3
DEF FLAG_MOD_TAHAP6 EQU $00F4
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
DEF HARGA_WORTEL EQU 200
DEF ITEM_WORTEL  EQU $50

; --- Flag tahap 6 ---
SECTION "tahap6_flag", ROM0[$00F4]
    db 1

; --- Hook + trampoline (pola sama HUD/NPC/kota; alamat label
; dispatcher di file ini, karena trampoline kota menunjuk
; dispatcher VBlank kota di $762C yang beda posisi) ---
SECTION "tahap6_hook_append", ROM0[$0529]
    call ModTrampolineAppend6
SECTION "tahap6_hook_vblank", ROM0[$04F6]
    call ModTrampolineVBlank6
SECTION "tahap6_trampoline_append", ROM0[$00E4]
ModTrampolineAppend6:
    call $056C              ; ModeVBlankDispatch asli
    ld hl, ModDispatcherAppend
    ld a, BANK(ModDispatcherAppend)
    jp $217F
SECTION "tahap6_trampoline_vblank", ROM0[$3FE6]
ModTrampolineVBlank6:
    push hl
    ld hl, ModDispatcherVBlank
    ld a, BANK(ModDispatcherVBlank)
    call $217F
    pop hl
    jp $263A                ; SoundUpdate asli

; --- Dispatcher superset v2 bank 9 (HUD + NPC farm + kota +
; tahap 6). Menggantikan dispatcher kota bila tahap 6 terakhir.
SECTION "tahap6_dispatcher", ROMX[$7600], BANK[9]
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
    jr nz, .selesai         ; tahap 6 butuh kota (district/kedai)
    ld hl, $7900
    ld a, 15
    call $217F              ; append kota (Tia + interior 1-3)
    ld a, [FLAG_MOD_TAHAP6]
    cp 1
    ret nz
    ld hl, $7700
    ld a, 32
    jp $217F
.selesai:
    ret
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
    jr nz, .selesai
    ld a, [FLAG_MOD_TAHAP6]
    cp 1
    jr nz, .kota_saja
    ld hl, $7900
    ld a, 32
    call $217F              ; tahap 6 dulu: dialog baru dibuka
                            ; membuat dialog kota lama skip
.kota_saja:
    ld hl, $7A00
    ld a, 15
    jp $217F                ; refresh tile + palet Sari kota
.selesai:
    ret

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

; --- Append sprite NPC kota terjadwal (bank 32 $7700) ---
SECTION "tahap6_append", ROMX[$7700], BANK[32]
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
    jr nz, .selesai         ; sesi basi sesudah warp
    ld a, [SESI + 2]
    cp 2
    jr nc, .selesai         ; tidak ada NPC / nilai sampah
    ; Validasi posisi hanya dua titik jadwal yang sah.
    ld a, [SESI + 4]
    cp 120
    jr z, .x_ok
    cp 168
    jr nz, .selesai
.x_ok:
    ld a, [SESI + 5]
    cp 104
    jr z, .posisi_ok
    cp 120
    jr nz, .selesai
.posisi_ok:
    call GambarNpcKota6
.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; Gambar 6 sprite badan + 1 hati. Pola clipping sama NPC farm:
; dx/dy -96..95, baris di luar layar disembunyikan per baris.
GambarNpcKota6:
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
    sub c                   ; dx bertanda dalam byte
    ld d, a
    cp 96
    jr c, .dx_ok            ; 0..95
    cp 160
    ret c                   ; 96..159 di luar
    ; 160..255 = -96..-1
.dx_ok:
    ld a, [PEMAIN_LAYAR_X]
    add a, d
    ld d, a                 ; D = OAM x kiri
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
    ld e, a                 ; E = OAM y baris bawah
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
    ; Hati di atas kepala.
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

; Tile + atribut sprite berikutnya (indeks SESI+7: 0..5 badan,
; 6 hati). CGB badan $D0-$D5 bank 1 palet Sari 3 / Raka 2,
; hati $D7 palet 6. DMG badan celah kota, hati $DD, OBP0.
TulisTileAttr6:
    push bc
    push de
    ld a, [FLAG_CGB]
    or a
    ld de, TabelTileId6Dmg
    jr z, .pilih
    ld de, TabelTileId6Cgb
.pilih:
    ld a, [SESI + 7]
    inc a
    ld [SESI + 7], a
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
    ld a, [SESI + 7]
    cp 7
    ld a, $0E               ; hati palet OBJ 6 + bank 1
    jr z, .atribut
    ld a, [SESI + 2]
    or a
    ld a, $0B               ; Sari palet OBJ 3 + bank 1
    jr z, .atribut
    ld a, $0A               ; Raka palet OBJ 2 + bank 1
.atribut:
    ld [hl+], a
    pop de
    pop bc
    ret

TabelTileId6Cgb:
    db $D0, $D1, $D2, $D3, $D4, $D5, $D7
TabelTileId6Dmg:
    db $CA, $CB, $CC, $CD, $DA, $DB, $DD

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
    call HitungJadwal6      ; sesi NPC/posisi/slot/level
    call RefreshTileHati6   ; hanya slot frame idle 14/15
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

; Jadwal dari jam + hari pekan (rumus sama NPC farm).
; Slot 0 pagi, 1 siang, 2 Minggu, 3 pulang.
HitungJadwal6:
    ld a, $C6
    ld [SESI], a
    ld a, [MODE_GAME]
    ld [SESI + 1], a
    ld a, $FF
    ld [SESI + 2], a
    ld a, [JAM_SRAM]
    cp 6
    jp c, .pulang
    cp 18
    jp nc, .pulang
    ld a, [MUSIM_SRAM]
    ld b, a
    add a, a
    add a, a
    add a, a
    add a, a
    add a, a
    sub b
    sub b                   ; musim * 30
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
    jr z, .minggu
    ld a, [JAM_SRAM]
    cp 12
    jr nc, .siang
    xor a                   ; slot 0 pagi
    jr .slot_ok
.siang:
    ld a, 1
    jr .slot_ok
.minggu:
    ld a, 2
.slot_ok:
    ld [SESI + 3], a
    ; Tentukan NPC dari (slot, mode).
    ld b, a
    ld a, [MODE_GAME]
    ld c, a
    ld a, b
    or a
    jr z, .pagi
    cp 1
    jr z, .siang_mode
    ; Minggu: Sari barat 11, Raka pusat 8
    ld a, c
    cp 11
    jr z, .sari_plaza
    cp 8
    jr z, .raka_plaza
    ret
.pagi:
    ld a, c
    cp 12
    jr nz, .pagi_utara
    ld a, [$CEF6]           ; SUBAREA_KOTA: 0 kedai saja
    or a
    jr z, .sari_kedai
    ret                     ; interior lain: Sari tidak di sini
.pagi_utara:
    cp 10
    jr z, .raka_plaza
    ret
.siang_mode:
    ld a, c
    cp 8
    jr z, .sari_plaza
    cp 11
    jr z, .raka_plaza
    ret
.sari_kedai:
    xor a
    ld [SESI + 2], a
    ld a, 168
    ld [SESI + 4], a
    ld a, 104
    ld [SESI + 5], a
    jr .level_sesi
.sari_plaza:
    xor a
    ld [SESI + 2], a
    jr .plaza
.raka_plaza:
    ld a, 1
    ld [SESI + 2], a
.plaza:
    ld a, 120
    ld [SESI + 4], a
    ld [SESI + 5], a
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

; Refresh tile hati level NPC sesi, 8 byte hanya pada potongan
; frame ganjil 14/15 (idle di semua mod lain).
RefreshTileHati6:
    ld a, [SESI + 2]
    cp 2
    ret nc
    ld a, [FRAME_CTR]
    and 1
    ret z
    ld a, [FRAME_CTR]
    srl a
    and 15
    cp 14
    ret c
    sub 14                  ; potongan 0/1
    ld c, a
    ld a, [SESI + 6]
    cp 5
    jr c, .level_ok
    ld a, 4
.level_ok:
    add a, a
    add a, a
    add a, a
    add a, a                ; level * 16
    ld b, a
    ld a, c
    add a, a
    add a, a
    add a, a                ; potongan * 8
    add a, b
    ld hl, TabelTileHati6
    rst $38
    ld a, c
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
    ld d, $8D               ; $8D70 tile $D7 VRAM bank 1
    ld a, 1
    ldh [$FF4F], a
    jr .salin
.tujuan_dmg:
    ld a, e
    add a, $D0
    ld e, a
    ld d, $8D               ; $8DD0 tile $DD
.salin:
    REPT 8
        ld a, [hl+]
        ld [de], a
        inc de
    ENDR
    xor a
    ldh [$FF4F], a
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
    ; Pengaman kedai: dialog kota sub-area 0 sudah digerbang
    ; di mod_kota_uji.asm; shim ini tetap mengonsumsi tombol
    ; A di zona Sari saat Sari tidak terjadwal, supaya tidak
    ; ada dialog hantu dari jalur mana pun.
    ld a, [MODE_GAME]
    cp 12
    jr nz, .cek_npc
    ld a, [$CEF6]           ; SUBAREA_KOTA jalur B
    cp 1
    jr c, .subarea_kedai
    cp 4
    jr c, .cek_npc          ; sub-area lain bukan urusan Sari
.subarea_kedai:
    ld a, [SESI + 2]
    or a
    jr z, .cek_npc          ; Sari ada, interaksi normal
    ld a, [DIALOG_ID]
    cp $FF
    jr nz, .cek_npc
    ldh a, [TOMBOL_BARU]
    bit 0, a
    jr z, .cek_npc
    ld a, [PEMAIN_X]
    sub 168
    add a, 32
    cp 64
    jr nc, .cek_npc
    ld a, [PEMAIN_Y]
    sub 104
    add a, 16
    cp 56
    jr nc, .cek_npc
    ldh a, [TOMBOL_BARU]
    res 0, a
    ldh [TOMBOL_BARU], a
    ret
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
    add a, 16
    cp 56
    ret nc
    ldh a, [TOMBOL_BARU]
    bit 0, a
    jr nz, Ngobrol6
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
    ld a, [MODE_GAME]
    cp 12
    jr nz, .dialog_level
    ld a, 6                 ; tawaran beli grup B
    ld b, 1
    jp TampilkanDialog6
.dialog_level:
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
    call KurangiStok6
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
