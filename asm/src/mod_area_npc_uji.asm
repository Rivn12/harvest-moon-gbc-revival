; Patch uji area + NPC diam — Harvest Moon GBC (USA), tahap 2 jalur C.
;
; Isi patch (terpisah dari HUD stamina dan launcher):
; 1. Area uji kecil di template farm awal (bank 17): pagar metatile
;    $0F/$01 di baris 22 kolom 5, 6, 8, 9 dengan celah jalan di
;    kolom 7, tepat di selatan rumah. Karena grid farm digambar
;    ulang dari SRAM, pagar ini sekaligus visual dan collision.
;    Sel NPC (baris 20-21, kolom 10) dibuat solid tak terlihat
;    ($00/$01) supaya pemain tidak menembus sprite NPC. Dua baris
;    perlu karena probe gerak timur-barat memakai baris
;    (y+2)/16 sedangkan probe utara-selatan memakai (y+16)/16.
;    Catatan: template hanya disalin saat new game, jadi area uji
;    muncul di save baru, bukan save lama.
; 2. NPC uji diam di farm (mode 1) pada koordinat dunia
;    (168, 320): 6 sprite 8x8 (16x24) tile buatan sendiri di VRAM
;    bank 1 $8D00 (tile $D0-$D5), palet OBJ 7, ditambahkan sesudah
;    sprite game di shadow OAM seperti pola HUD stamina. Posisi
;    layar dihitung dari jangkar layar pemain $C60A/$C60B ditambah
;    selisih koordinat dunia NPC-pemain.
; 3. Dialog: tombol A baru ditekan saat pemain di barat NPC
;    (x 136-159, y 304-335) memanggil mesin dialog asli $3F52
;    dengan pesan lama id 49 ("I know ranch work is difficult but
;    keep up the good work."). Teks tidak diubah; ini fondasi
;    trigger, bukan NPC nikah.
;
; Hanya CGB: di DMG patch ini tidak menampilkan NPC dan tidak
; memicu dialog (tile VRAM bank 1 tidak ada di DMG). Pagar area
; uji tetap berlaku karena berasal dari template farm.
;
; Hook sama seperti HUD: call DMA OAM di VBlankHandler $04DA
; diganti call trampoline padding bank 0 $00E4, trampoline
; far-call rutin di padding akhir bank 41 ($7600), lalu lompat ke
; DMA asli $FF80. Karena hook dan trampoline sama, patch ini
; TIDAK bisa digabung mentah dengan patch HUD stamina; gabungan
; harus memanggil kedua rutin dari satu trampoline (belum dibuat).

DEF MODE_GAME    EQU $C0A7   ; indeks mode game (1 = farm)
DEF FLAG_CGB     EQU $C0BB   ; 1 = CGB, 0 = DMG
DEF FRAME_CTR    EQU $C0A8   ; penghitung frame VBlank
DEF OAM_TERPAKAI EQU $FF99   ; HRAM: byte shadow OAM terpakai
DEF SHADOW_OAM   EQU $C000
DEF PEMAIN_X     EQU $C606   ; posisi dunia pemain X (LE)
DEF PEMAIN_Y     EQU $C608   ; posisi dunia pemain Y (LE)
DEF PEMAIN_LAYAR_X EQU $C60A ; jangkar OAM kiri pemain
DEF PEMAIN_LAYAR_Y EQU $C60B ; jangkar OAM tengah pemain
DEF DIALOG_ID    EQU $CB52   ; $FF = tidak ada dialog
DEF DIALOG_AKTIF EQU $CB56
DEF TOMBOL_BARU  EQU $FF8B   ; bit 0 = A baru ditekan
DEF NPC_X        EQU 168     ; koordinat dunia NPC (kolom 10)
DEF NPC_Y        EQU 320     ; koordinat dunia NPC (baris 21)
DEF NPC_ATTR     EQU $0F     ; palet OBJ 7 + tile VRAM bank 1
DEF TILE_NPC     EQU $D0     ; tile bawah-kiri; urutan seperti pemain
DEF PESAN_NPC    EQU 49      ; pesan dialog lama, teks tidak diubah

; --- Hook: ganti call DMA OAM di VBlankHandler ---
SECTION "uji_hook_dma", ROM0[$04DA]
    call UjiTrampoline      ; aslinya: call $FF80

; --- Trampoline di padding $FF bank 0 ($00E4..$00F0) ---
SECTION "uji_trampoline", ROM0[$00E4]
UjiTrampoline:
    push hl
    ld hl, NpcUji
    ld a, BANK(NpcUji)
    call $217F              ; FarCall: call hl di bank a
    pop hl
    jp $FF80                ; DMA OAM asli

; --- Area uji: sel template farm bank 17 ---
; Template blok kolom 0-15 mulai $5001, sel (baris, kolom) di
; $5001 + (baris*16 + kolom)*2. Pagar baris 22 kolom 5/6/8/9,
; celah kolom 7 tetap jalan $10/$00 seperti aslinya.
SECTION "uji_pagar_5", ROMX[$52CB], BANK[17]
    db $0F, $01             ; baris 22, kolom 5
SECTION "uji_pagar_6", ROMX[$52CD], BANK[17]
    db $0F, $01             ; baris 22, kolom 6
SECTION "uji_pagar_8", ROMX[$52D1], BANK[17]
    db $0F, $01             ; baris 22, kolom 8
SECTION "uji_pagar_9", ROMX[$52D3], BANK[17]
    db $0F, $01             ; baris 22, kolom 9
SECTION "uji_sel_npc_atas", ROMX[$5295], BANK[17]
    db $00, $01             ; baris 20, kolom 10: solid tak terlihat
SECTION "uji_sel_npc", ROMX[$52B5], BANK[17]
    db $00, $01             ; baris 21, kolom 10: solid tak terlihat

; --- Rutin NPC di padding $FF akhir bank 41 ---
SECTION "npc_uji", ROMX[$7600], BANK[41]

NpcUji:
    push af
    push bc
    push de
    push hl

    ; CGB saja.
    ld a, [FLAG_CGB]
    or a
    jp z, .selesai
    call RefreshTileNpc

    ; Hanya di farm.
    ld a, [MODE_GAME]
    cp 1
    jp nz, .selesai

    call CekDialogNpc
    call GambarNpc

.selesai:
    pop hl
    pop de
    pop bc
    pop af
    ret

; Trigger dialog: A baru ditekan, tidak ada dialog aktif, dan
; pemain berdiri di barat NPC. Mesin dialog asli yang menggambar
; window dan menunggu tombol A berikutnya.
CekDialogNpc:
    ld a, [DIALOG_ID]
    cp $FF
    ret nz
    ld a, [DIALOG_AKTIF]
    or a
    ret nz
    ldh a, [TOMBOL_BARU]
    and $01
    ret z
    ; Pemain x harus 136..159 (NPC x 168, sel NPC solid di 160).
    ld a, [PEMAIN_X + 1]
    or a
    ret nz
    ld a, [PEMAIN_X]
    cp 136
    ret c
    cp 160
    ret nc
    ; Pemain y harus 304..335 (NPC y 320).
    ld a, [PEMAIN_Y + 1]
    cp 1
    ret nz
    ld a, [PEMAIN_Y]
    cp 48                   ; 304 - 256
    ret c
    cp 80                   ; 336 - 256
    ret nc
    ld a, PESAN_NPC
    call $3F52              ; DialogStart(id pesan)
    ld a, $00
    call $1658              ; pola interaksi objek rumah sesudah dialog
    ret

; Tambahkan 6 sprite NPC sesudah sprite game bila NPC di layar.
; D = OAM x kiri, E = OAM y atas.
GambarNpc:
    ldh a, [OAM_TERPAKAI]
    cp 160 - 24 + 1
    ret nc                  ; slot bebas kurang dari 6 sprite

    ; dx = NPC_X - pemain_x; hanya terima -96..95.
    ld hl, PEMAIN_X
    ld a, NPC_X
    sub [hl]
    ld d, a
    ld a, 0
    inc hl
    sbc a, [hl]             ; A = byte tinggi dx
    or a
    jr z, .dx_positif
    cp $FF
    ret nz
    ld a, d
    cp 160                  ; dx >= -96
    ret c
    jr .dx_ok
.dx_positif:
    ld a, d
    cp 96
    ret nc
.dx_ok:
    ld a, [PEMAIN_LAYAR_X]
    add a, d
    ld d, a                 ; D = OAM x kiri NPC
    cp 8
    ret c                   ; terlalu kiri
    cp 169
    ret nc                  ; terlalu kanan

    ; dy = NPC_Y - pemain_y; hanya terima -96..95.
    ld hl, PEMAIN_Y
    ld a, LOW(NPC_Y)
    sub [hl]
    ld e, a
    ld a, HIGH(NPC_Y)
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
    sub 8                   ; OAM y atas pemain
    add a, e
    ld e, a                 ; E = OAM y atas NPC
    cp 16
    ret c                   ; terlalu atas
    cp 161
    ret nc                  ; terlalu bawah

    ; Palet OBJ 7: transparan, outline cokelat gelap, pink, kulit.
    ld a, $B8               ; indeks palet OBJ 7 + auto-increment
    ldh [$FF6A], a
    xor a
    ldh [$FF6B], a
    ldh [$FF6B], a          ; warna 0 transparan
    ld a, $88
    ldh [$FF6B], a
    ld a, $08
    ldh [$FF6B], a          ; warna 1 $0888
    ld a, $1F
    ldh [$FF6B], a
    ld a, $49
    ldh [$FF6B], a          ; warna 2 $491F
    ld a, $FF
    ldh [$FF6B], a
    ld a, $3E
    ldh [$FF6B], a          ; warna 3 $3EFF

    ; Tulis 6 sprite: baris bawah, tengah, atas (seperti pemain).
    ldh a, [OAM_TERPAKAI]
    ld l, a
    ld h, HIGH(SHADOW_OAM)
    ld b, TILE_NPC
    ld c, 3                 ; tiga baris sprite
.baris:
    ; sprite kiri baris ini: y = E + (3-c)*8, x = D, tile = B
    ld a, e
    ld [hl+], a
    ld a, d
    ld [hl+], a
    ld a, b
    ld [hl+], a
    ld a, NPC_ATTR
    ld [hl+], a
    inc b
    ; sprite kanan: x = D + 8
    ld a, e
    ld [hl+], a
    ld a, d
    add a, 8
    ld [hl+], a
    ld a, b
    ld [hl+], a
    ld a, NPC_ATTR
    ld [hl+], a
    inc b
    ld a, e
    sub 8                   ; baris berikut lebih atas
    ld e, a
    dec c
    jr nz, .baris
    ret

; Segarkan tile NPC 8 byte per frame bergilir (96 byte, siklus
; 16 frame) ke VRAM bank 1 $8D00. Potongan kecil mengikuti pola
; HUD yang terbukti tidak menggeser penulisan tile game.
RefreshTileNpc:
    ld a, [FRAME_CTR]
    and 15
    cp 12
    ret nc
    add a, a
    add a, a
    add a, a                ; A = potongan * 8
    ld c, a
    ld hl, TabelTileNpc
    rst $38                 ; hl += a (rutin bawaan game)
    ld e, c
    ld d, $8D               ; tujuan $8D00 + offset, VRAM bank 1
    ld a, 1
    ldh [$FF4F], a
    REPT 8
        ld a, [hl+]
        ld [de], a
        inc de
    ENDR
    xor a
    ldh [$FF4F], a
    ret

; Tile NPC 16x24: rambut pink, wajah kulit, gaun pink.
; Urutan tile bawah-kiri, bawah-kanan, tengah-kiri, tengah-kanan,
; atas-kiri, atas-kanan (sama seperti susunan sprite pemain).
TabelTileNpc:
    ; tile $D0 bawah-kiri
    db $08, $07, $10, $0f, $20, $1f, $20, $1f
    db $3f, $00, $0e, $0e, $0e, $00, $1e, $00
    ; tile $D1 bawah-kanan
    db $08, $f0, $04, $f8, $02, $fc, $02, $fc
    db $fe, $00, $70, $70, $70, $00, $78, $00
    ; tile $D2 tengah-kiri
    db $0f, $3f, $03, $1f, $0f, $00, $38, $07
    db $78, $37, $78, $37, $78, $37, $38, $37
    ; tile $D3 tengah-kanan
    db $f0, $fc, $c0, $f8, $f0, $00, $1c, $e0
    db $0f, $f6, $0f, $f6, $0f, $f6, $0e, $f6
    ; tile $D4 atas-kiri
    db $07, $00, $18, $07, $20, $1f, $40, $3f
    db $4f, $3f, $5f, $37, $5f, $3f, $1f, $3f
    ; tile $D5 atas-kanan
    db $e0, $00, $18, $e0, $04, $f8, $02, $fc
    db $f2, $fc, $fa, $d4, $fa, $fc, $f8, $fc
