; Fungsi bank 0 yang sudah dinamai — Harvest Moon GBC (USA).
; Dihasilkan tools/make_readable.py dari ROM user lokal; byte hasil
; rakitan diverifikasi identik dengan ROM asli per rentang SECTION.
; Komentar Indonesia; nama fungsi dari bukti perilaku instruksi.

SECTION "readable_0000", ROM0[$0000]

; rst $00 -> dispatcher tabel lompat 2 byte/entri
Rst00_JumpTable:
    jp JumpTableDispatch           ; $0000
    db $ff, $ff, $ff, $ff, $ff ; $0003 data/tabel

; rst $08 -> dispatcher far-call tabel 3 byte/entri
Rst08_FarCallTable:
    jp FarCallTableDispatch        ; $0008
    db $c9, $ff, $ff, $ff, $ff ; $000b data/tabel

; tidak dipakai: ret
Rst10_Ret:
    ret                            ; $0010
    db $ff, $ff, $ff, $ff, $ff, $ff, $ff ; $0011 data/tabel

; tidak dipakai: ret
Rst18_Ret:
    ret                            ; $0018
    db $ff, $ff, $ff, $ff, $ff, $ff, $ff ; $0019 data/tabel

; tidak dipakai: ret
Rst20_Ret:
    ret                            ; $0020
    db $ff, $ff, $ff, $ff, $ff, $ff, $ff ; $0021 data/tabel

; tidak dipakai: ret
Rst28_Ret:
    ret                            ; $0028
    db $ff, $ff, $ff, $ff, $ff, $ff, $ff ; $0029 data/tabel

; tidak dipakai: ret (dipakai sebagai padding? lihat $0935)
Rst30_Ret:
    ret                            ; $0030
    db $ff, $ff, $ff, $ff, $ff, $ff, $ff ; $0031 data/tabel

; hl += a (byte $ff padding = rst $38 ke sini)
Rst38_AddHlA:
    add a, l                       ; $0038
    ld l, a                        ; $0039
    ld a, $00                      ; $003a
    adc a, h                       ; $003c
    ld h, a                        ; $003d
    ret                            ; $003e
    db $ff ; $003f data/tabel

; interrupt VBlank -> VBlankHandler
VBlankVector:
    call VBlankHandler             ; $0040
    reti                           ; $0043
    db $ff, $ff, $ff, $ff ; $0044 data/tabel

; interrupt LCD STAT -> StatHandler
StatVector:
    jp StatHandler                 ; $0048
    db $ff, $ff, $ff, $ff, $ff ; $004b data/tabel

; interrupt Timer -> TimerHandler
TimerVector:
    jp TimerHandler                ; $0050
    db $ff, $ff, $ff, $ff, $ff ; $0053 data/tabel

; interrupt Serial -> SerialHandler
SerialVector:
    jp SerialHandler               ; $0058
    db $ff, $ff, $ff, $ff, $ff ; $005b data/tabel

; interrupt Joypad: reti saja
JoypadVector:
    reti                           ; $0060

; a = mode [$c0a7]; far-call tabel di $0066 (musik per mode)
ModeSoundDispatch:
    ld a, [$c0a7]                  ; $0061
    or a                           ; $0064
    rst $08                        ; $0065

SECTION "readable_0066", ROM0[$0066]
    db $df, $3f, $00, $ce, $0e, $00, $ce, $0e, $00, $ce, $0e, $00 ; $0066 data/tabel
    db $ce, $0e, $00, $ce, $0e, $00, $ba, $3f, $00, $be, $3f, $00 ; $0072 data/tabel
    db $c2, $3f, $00, $c2, $3f, $00, $c2, $3f, $00, $c2, $3f, $00 ; $007e data/tabel
    db $c2, $3f, $00, $df, $3f, $00, $df, $3f, $00, $c6, $3f, $00 ; $008a data/tabel
    db $ca, $3f, $00, $ca, $3f, $00, $ce, $3f, $00, $d2, $3f, $00 ; $0096 data/tabel
    db $d2, $3f, $00, $d2, $3f, $00, $d2, $3f, $00, $d2, $3f, $00 ; $00a2 data/tabel
    db $d2, $3f, $00, $d2, $3f, $00, $d2, $3f, $00, $ba, $3f, $00 ; $00ae data/tabel
    db $ce, $3f, $00, $ce, $3f, $00, $ba, $3f, $00, $ba, $3f, $00 ; $00ba data/tabel
    db $df, $3f, $00, $df, $3f, $00, $ba, $3f, $00, $ce, $3f, $00 ; $00c6 data/tabel
    db $df, $3f, $00, $da, $3f, $00, $e0, $3f, $00, $e0, $3f, $00 ; $00d2 data/tabel
    db $df, $3f, $00, $e0, $3f, $00 ; $00de data/tabel

SECTION "readable_0100", ROM0[$0100]

; nop; jp Reset — header Nintendo di $0104-$014f jadi db
EntryPoint:
    nop                            ; $0100
    jp Reset                       ; $0101
    db $ce, $ed, $66, $66, $cc, $0d, $00, $0b, $03, $73, $00, $83 ; $0104 data/tabel
    db $00, $0c, $00, $0d, $00, $08, $11, $1f, $88, $89, $00, $0e ; $0110 data/tabel
    db $dc, $cc, $6e, $e6, $dd, $dd, $d9, $99, $bb, $bb, $67, $63 ; $011c data/tabel
    db $6e, $0e, $ec, $cc, $dd, $dc, $99, $9f, $bb, $b9, $33, $3e ; $0128 data/tabel
    db $48, $41, $52, $56, $45, $53, $54, $2d, $4d, $4f, $4f, $4e ; $0134 data/tabel
    db $20, $47, $42, $80, $45, $39, $03, $10, $05, $02, $01, $33 ; $0140 data/tabel
    db $00, $6f, $83, $4c ; $014c data/tabel

SECTION "readable_0150", ROM0[$0150]

; simpan A boot, bank ROM 1, SP=$dfef, bersihkan HRAM, DMA, SGB?, init
Reset:
    nop                            ; $0150
    nop                            ; $0151
    di                             ; $0152
    or a                           ; $0153
    ld [$dff7], a                  ; $0154
    xor a                          ; $0157
    ld [$4000], a                  ; $0158
    ld a, $01                      ; $015b
    ld [$2000], a                  ; $015d
    ld sp, $dfef                   ; $0160
    ld hl, $ff80                   ; $0163
    ld bc, $007f                   ; $0166
    call MemsetZero                ; $0169
    ld hl, $dd00                   ; $016c
    ld bc, $00ff                   ; $016f
    call MemsetZero                ; $0172
    call InstallOamDma             ; $0175
    xor a                          ; $0178
    ldh [$ff47], a                 ; $0179
    xor a                          ; $017b
    ldh [$ff48], a                 ; $017c
    xor a                          ; $017e
    ldh [$ff49], a                 ; $017f
    call SoundInit                 ; $0181
    ld a, $02                      ; $0184
    ldh [$ff8d], a                 ; $0186
    call LcdOffWaitVBlank          ; $0188
    xor a                          ; $018b
    ldh [$ff42], a                 ; $018c
    ldh [$ff43], a                 ; $018e
    ld a, $0a                      ; $0190
    ld [$0000], a                  ; $0192
    ld a, $01                      ; $0195
    ld [$6000], a                  ; $0197
    xor a                          ; $019a
    ld [$dd00], a                  ; $019b
    call SgbDetect                 ; $019e
    jr nc, L_01b0                  ; $01a1
    push hl                        ; $01a3
    push af                        ; $01a4
    ld l, $0b                      ; $01a5
    ld h, $78                      ; $01a7
    ld a, $07                      ; $01a9
    call FarCall                   ; $01ab
    pop af                         ; $01ae
    pop hl                         ; $01af
L_01b0:
    di                             ; $01b0

; masuk ulang dari VBlank (combo tombol): init ulang tanpa cek SGB
SoftReset:
    di                             ; $01b1
    xor a                          ; $01b2
    ldh [$ffff], a                 ; $01b3
    ld sp, $dfef                   ; $01b5
    ld hl, $ff80                   ; $01b8
    ld bc, $007f                   ; $01bb
    call MemsetZero                ; $01be
    ld a, $02                      ; $01c1
    ldh [$ff8d], a                 ; $01c3
    call LcdOffWaitVBlank          ; $01c5
    xor a                          ; $01c8
    ldh [$ff42], a                 ; $01c9
    ldh [$ff43], a                 ; $01cb
    ld hl, $8000                   ; $01cd
    ld bc, $1fff                   ; $01d0
    call MemsetZero                ; $01d3
    ld hl, $c000                   ; $01d6
    ld bc, $1cff                   ; $01d9
    call MemsetZero                ; $01dc
    call InstallOamDma             ; $01df
    xor a                          ; $01e2
    ld [$4000], a                  ; $01e3
    ld a, [$dff7]                  ; $01e6
    cp $11                         ; $01e9
    jr nz, L_01f9                  ; $01eb
    ld a, $01                      ; $01ed
    ld [$c0bb], a                  ; $01ef
    ld a, $00                      ; $01f2
    ld [$c0bc], a                  ; $01f4
    jr L_0202                      ; $01f7
L_01f9:
    xor a                          ; $01f9
    ld [$c0bb], a                  ; $01fa
    ld a, $2a                      ; $01fd
    ld [$c0bc], a                  ; $01ff
L_0202:
    ld a, $20                      ; $0202
    ld [$c0a7], a                  ; $0204
    call LcdOffWaitVBlank          ; $0207
    push hl                        ; $020a
    push af                        ; $020b
    ld l, $27                      ; $020c
    ld h, $25                      ; $020e
    ld a, $00                      ; $0210
    call FarCall                   ; $0212
    pop af                         ; $0215
    pop hl                         ; $0216

; per frame: far-call mode, tunggu flag [$c0a6] dari VBlank
MainLoop:
    di                             ; $0217
    call LcdOffWaitVBlank          ; $0218
    push hl                        ; $021b
    push af                        ; $021c
    ld l, $27                      ; $021d
    ld h, $25                      ; $021f
    ld a, $00                      ; $0221
    call FarCall                   ; $0223
    pop af                         ; $0226
    pop hl                         ; $0227
    push hl                        ; $0228
    push af                        ; $0229
    ld l, $7a                      ; $022a
    ld h, $78                      ; $022c
    ld a, $07                      ; $022e
    call FarCall                   ; $0230
    pop af                         ; $0233
    pop hl                         ; $0234
    xor a                          ; $0235
    ldh [$ff97], a                 ; $0236
    call ModeVramBankSetup         ; $0238
    push hl                        ; $023b
    push af                        ; $023c
    ld l, $27                      ; $023d
    ld h, $25                      ; $023f
    ld a, $00                      ; $0241
    call FarCall                   ; $0243
    pop af                         ; $0246
    pop hl                         ; $0247
    xor a                          ; $0248
    ld [$c0a6], a                  ; $0249
    xor a                          ; $024c
    ldh [$ff8d], a                 ; $024d
    xor a                          ; $024f
    ldh [$ff9a], a                 ; $0250
    xor a                          ; $0252
    ld [$c500], a                  ; $0253
    xor a                          ; $0256
    ldh [$ff97], a                 ; $0257
    push hl                        ; $0259
    push af                        ; $025a
    ld l, $cd                      ; $025b
    ld h, $79                      ; $025d
    ld a, $07                      ; $025f
    call FarCall                   ; $0261
    pop af                         ; $0264
    pop hl                         ; $0265
    call ModeSoundDispatch         ; $0266
    call ApplyLcdc                 ; $0269
    ei                             ; $026c

; tunggu [$c0a6] != 0 lalu jp MainLoop
WaitFrameFlag:
    ld a, [$c0a6]                  ; $026d
    or a                           ; $0270
    or a                           ; $0271
    jp z, WaitFrameFlag            ; $0272
    jp MainLoop                    ; $0275

SECTION "readable_0278", ROM0[$0278]

; CGB: VRAM bank 1 sebentar; lalu far-call mode (tabel $0297)
ModeVramBankSetup:
    ld a, [$c0bb]                  ; $0278
    or a                           ; $027b
    jr z, L_028d                   ; $027c
    ld c, $4f                      ; $027e
    ld a, $01                      ; $0280
    ldh [c], a                     ; $0282
    xor a                          ; $0283
    ldh [$ffa4], a                 ; $0284
    call FillTilemap9B             ; $0286
    ld c, $4f                      ; $0289
    xor a                          ; $028b
    ldh [c], a                     ; $028c
L_028d:
    ld a, [$c0bc]                  ; $028d
    ld b, a                        ; $0290
    ld a, [$c0a7]                  ; $0291
    or a                           ; $0294
    add a, b                       ; $0295
    rst $08                        ; $0296

SECTION "readable_04c7", ROM0[$04c7]

; DMA OAM, antrean tilemap $c500, scroll/palette, joypad, sound, soft-reset combo
VBlankHandler:
    push af                        ; $04c7
    push bc                        ; $04c8
    push de                        ; $04c9
    push hl                        ; $04ca
    ldh a, [$ff40]                 ; $04cb
    or $02                         ; $04cd
    ldh [$ff40], a                 ; $04cf
    ldh a, [$ff8d]                 ; $04d1
    or a                           ; $04d3
    jp nz, VBlankReentry           ; $04d4
    inc a                          ; $04d7
    ldh [$ff8d], a                 ; $04d8
    call $ff80                     ; $04da
    ei                             ; $04dd
    call $6e8b                     ; $04de
    ld de, $c500                   ; $04e1
    call DecodeTilemapStream       ; $04e4
    xor a                          ; $04e7
    ldh [$ff97], a                 ; $04e8
    ld [$c500], a                  ; $04ea
    call ApplyScrollWindow         ; $04ed
    call ApplyPalettes             ; $04f0
    xor a                          ; $04f3
    ldh [$ff99], a                 ; $04f4
    call SoundUpdate               ; $04f6
    ld a, [$c0a8]                  ; $04f9
    inc a                          ; $04fc
    ld [$c0a8], a                  ; $04fd
    jr nc, L_0509                  ; $0500
    ld a, [$c0a9]                  ; $0502
    inc a                          ; $0505
    ld [$c0a9], a                  ; $0506
L_0509:
    call RngNext                   ; $0509
    call JoypadRead                ; $050c
    ld hl, $c0ba                   ; $050f
    inc [hl]                       ; $0512
    ld a, [$cb5e]                  ; $0513
    ld [$cb5d], a                  ; $0516
    ld a, [$c0ba]                  ; $0519
    and $10                        ; $051c
    jr z, L_0529                   ; $051e
    ld a, [$cb5c]                  ; $0520
    ld [$cb5d], a                  ; $0523
    call GameClockTick             ; $0526
L_0529:
    call ModeVBlankDispatch        ; $0529
    call RtcRead                   ; $052c
    push hl                        ; $052f
    push af                        ; $0530
    ld l, $4c                      ; $0531
    ld h, $71                      ; $0533
    ld a, $0f                      ; $0535
    call FarCall                   ; $0537
    pop af                         ; $053a
    pop hl                         ; $053b
    push hl                        ; $053c
    push af                        ; $053d
    ld l, $de                      ; $053e
    ld h, $72                      ; $0540
    ld a, $0f                      ; $0542
    call FarCall                   ; $0544
    pop af                         ; $0547
    pop hl                         ; $0548
    ldh a, [$ff99]                 ; $0549
    ldh [$ff9a], a                 ; $054b
    call ClearOamShadowTail        ; $054d
    ldh a, [$ff8a]                 ; $0550
    and $0f                        ; $0552
    cp $0f                         ; $0554
    jp z, SoftReset                ; $0556
    xor a                          ; $0559
    ldh [$ff8d], a                 ; $055a
L_055c:
    pop hl                         ; $055c
    pop de                         ; $055d
    pop bc                         ; $055e
    pop af                         ; $055f
    ret                            ; $0560

; VBlank bersarang: hanya sound update
VBlankReentry:
    ldh a, [$ff8d]                 ; $0561
    inc a                          ; $0563
    ldh [$ff8d], a                 ; $0564
    ei                             ; $0566
    call SoundUpdate               ; $0567
    jr L_055c                      ; $056a

; far-call handler mode dari tabel $0576 (84 entri DMG+CGB)
ModeVBlankDispatch:
    ld a, [$c0bc]                  ; $056c
    ld b, a                        ; $056f
    ld a, [$c0a7]                  ; $0570
    or a                           ; $0573
    add a, b                       ; $0574
    rst $08                        ; $0575

SECTION "readable_0673", ROM0[$0673]

; jam game di SRAM: $b880 hitung 30 -> $b881 15/jam -> $b882 jam 24 -> $b883 tanggal-1 (0-29) -> $b884 musim 0-3 -> $b885 tahun (cap 98); 05:14 pasang flag $ba40
GameClockTick:
    ld a, [$cb81]                  ; $0673
    or a                           ; $0676
    ret nz                         ; $0677
    ld a, [$cb4e]                  ; $0678
    or a                           ; $067b
    ret nz                         ; $067c
    ld a, [$cb56]                  ; $067d
    or a                           ; $0680
    ret nz                         ; $0681
    ld a, [$b880]                  ; $0682
    inc a                          ; $0685
    ld [$b880], a                  ; $0686
    cp $1e                         ; $0689
    jr nc, L_068e                  ; $068b
    ret                            ; $068d
L_068e:
    xor a                          ; $068e
    ld [$b880], a                  ; $068f
    ld a, [$b881]                  ; $0692
    inc a                          ; $0695
    ld [$b881], a                  ; $0696
    cp $0f                         ; $0699
    jr nc, L_06ac                  ; $069b
    cp $0e                         ; $069d
    ret nz                         ; $069f
    ld a, [$b882]                  ; $06a0
    cp $05                         ; $06a3
    ret nz                         ; $06a5
    ld a, $01                      ; $06a6
    ld [$ba40], a                  ; $06a8
    ret                            ; $06ab
L_06ac:
    xor a                          ; $06ac
    ld [$b881], a                  ; $06ad
    ld a, [$b882]                  ; $06b0
    inc a                          ; $06b3
    ld [$b882], a                  ; $06b4
    cp $18                         ; $06b7
    jr nc, L_06c2                  ; $06b9
    call UpdateHourTiles           ; $06bb
    call UpdateHourTiles           ; $06be
    ret                            ; $06c1
L_06c2:
    xor a                          ; $06c2
    ld [$b882], a                  ; $06c3
    call UpdateHourTiles           ; $06c6
    ld a, [$b883]                  ; $06c9
    inc a                          ; $06cc
    ld [$b883], a                  ; $06cd
    cp $1e                         ; $06d0
    jr nc, L_06db                  ; $06d2
    call UpdateDayTiles            ; $06d4
    call UpdateSeasonTiles         ; $06d7
    ret                            ; $06da
L_06db:
    xor a                          ; $06db
    ld [$b883], a                  ; $06dc
    ld a, [$b884]                  ; $06df
    inc a                          ; $06e2
    ld [$b884], a                  ; $06e3
    call UpdateDayTiles            ; $06e6
    call UpdateSeasonTiles         ; $06e9
    ld a, [$b884]                  ; $06ec
    cp $04                         ; $06ef
    jr nc, L_06f4                  ; $06f1
    ret                            ; $06f3
L_06f4:
    xor a                          ; $06f4
    ld [$b884], a                  ; $06f5
    call UpdateSeasonTiles         ; $06f8
    ld a, [$b885]                  ; $06fb
    inc a                          ; $06fe
    ld [$b885], a                  ; $06ff
    cp $63                         ; $0702
    ret nz                         ; $0704
    ld a, $62                      ; $0705
    ld [$b885], a                  ; $0707
    ret                            ; $070a

; tile jam status dari tabel $0763 (24x3: flag AM/PM + 2 digit) -> $b915/$b917/$b918, antre salin tile
UpdateHourTiles:
    ld a, [$b882]                  ; $070b
    ld l, a                        ; $070e
    ld h, $00                      ; $070f
    ld e, a                        ; $0711
    ld d, $00                      ; $0712
    add hl, hl                     ; $0714
    add hl, de                     ; $0715
    ld de, $0763                   ; $0716
    add hl, de                     ; $0719
    ld a, [hl+]                    ; $071a
    ld [$b915], a                  ; $071b
    ld a, [hl+]                    ; $071e
    ld [$b917], a                  ; $071f
    ld a, [hl+]                    ; $0722
    ld [$b918], a                  ; $0723
    ld a, [$cb56]                  ; $0726
    or a                           ; $0729
    ret nz                         ; $072a
    ld a, [$b906]                  ; $072b
    or a                           ; $072e
    ret nz                         ; $072f
    ld a, [$b917]                  ; $0730
    ld c, a                        ; $0733
    ld e, $84                      ; $0734
    ld hl, $4001                   ; $0736
    ld a, $11                      ; $0739
    ld d, a                        ; $073b
    call FarQueueTileCopy8000      ; $073c
    ld a, [$b918]                  ; $073f
    ld c, a                        ; $0742
    ld e, $85                      ; $0743
    ld hl, $4001                   ; $0745
    ld a, $11                      ; $0748
    ld d, a                        ; $074a
    call FarQueueTileCopy8000      ; $074b
    ld a, [$b915]                  ; $074e
    ld c, a                        ; $0751
    ld e, $86                      ; $0752
    ld hl, $4001                   ; $0754
    ld a, $11                      ; $0757
    ld d, a                        ; $0759
    call FarQueueTileCopy8000      ; $075a
    ld a, $01                      ; $075d
    ld [$cb75], a                  ; $075f
    ret                            ; $0762
    db $00, $34, $34, $00, $34, $35, $00, $34, $36, $00, $34, $37 ; $0763 data/tabel
    db $00, $34, $38, $00, $34, $39, $00, $34, $3a, $00, $34, $3b ; $076f data/tabel
    db $00, $34, $3c, $00, $34, $3d, $00, $35, $34, $00, $35, $35 ; $077b data/tabel
    db $0f, $34, $34, $0f, $34, $35, $0f, $34, $36, $0f, $34, $37 ; $0787 data/tabel
    db $0f, $34, $38, $0f, $34, $39, $0f, $34, $3a, $0f, $34, $3b ; $0793 data/tabel
    db $0f, $34, $3c, $0f, $34, $3d, $0f, $35, $34, $0f, $35, $35 ; $079f data/tabel

; tile tanggal $087b (01-30) -> $b914/$ba53 dan hari (musim*30+tanggal)%7 tabel $085f -> $b919/$ba54
UpdateDayTiles:
    ld a, [$b883]                  ; $07ab
    ld l, a                        ; $07ae
    ld h, $00                      ; $07af
    add hl, hl                     ; $07b1
    ld de, $087b                   ; $07b2
    add hl, de                     ; $07b5
    ld a, [hl+]                    ; $07b6
    ld [$b914], a                  ; $07b7
    ld a, [hl+]                    ; $07ba
    ld [$ba53], a                  ; $07bb
    ld a, [$b884]                  ; $07be
    ld c, $1e                      ; $07c1
    call Mul8                      ; $07c3
    ld a, [$b883]                  ; $07c6
    add a, l                       ; $07c9
    ld l, a                        ; $07ca
    ld a, $00                      ; $07cb
    adc a, h                       ; $07cd
    ld h, a                        ; $07ce
    ld a, $07                      ; $07cf
    call DivMod16                  ; $07d1
    add a, a                       ; $07d4
    add a, a                       ; $07d5
    ld hl, $085f                   ; $07d6
    add a, l                       ; $07d9
    ld l, a                        ; $07da
    ld a, $00                      ; $07db
    adc a, h                       ; $07dd
    ld h, a                        ; $07de
    ld a, [hl+]                    ; $07df
    ld [$b919], a                  ; $07e0
    ld a, [hl+]                    ; $07e3
    ld [$b91a], a                  ; $07e4
    ld a, [hl+]                    ; $07e7
    ld [$ba54], a                  ; $07e8
    ld a, [hl]                     ; $07eb
    ld [$ba55], a                  ; $07ec
    ld a, [$cb56]                  ; $07ef
    or a                           ; $07f2
    ret nz                         ; $07f3
    ld a, [$b906]                  ; $07f4
    or a                           ; $07f7
    ret nz                         ; $07f8
    ld a, [$b919]                  ; $07f9
    ld c, a                        ; $07fc
    ld e, $80                      ; $07fd
    ld a, [$c0a7]                  ; $07ff
    cp $28                         ; $0802
    jr nz, L_0808                  ; $0804
    ld e, $59                      ; $0806
L_0808:
    ld hl, $4001                   ; $0808
    ld a, $11                      ; $080b
    ld d, a                        ; $080d
    call FarQueueTileCopy8000      ; $080e
    ld a, [$b91a]                  ; $0811
    ld c, a                        ; $0814
    ld e, $81                      ; $0815
    ld a, [$c0a7]                  ; $0817
    cp $28                         ; $081a
    jr nz, L_0820                  ; $081c
    ld e, $5a                      ; $081e
L_0820:
    ld hl, $4001                   ; $0820
    ld a, $11                      ; $0823
    ld d, a                        ; $0825
    call FarQueueTileCopy8000      ; $0826
    ld a, [$ba54]                  ; $0829
    ld c, a                        ; $082c
    ld e, $82                      ; $082d
    ld a, [$c0a7]                  ; $082f
    cp $28                         ; $0832
    jr nz, L_0838                  ; $0834
    ld e, $5b                      ; $0836
L_0838:
    ld hl, $4001                   ; $0838
    ld a, $11                      ; $083b
    ld d, a                        ; $083d
    call FarQueueTileCopy8000      ; $083e
    ld a, [$ba55]                  ; $0841
    ld c, a                        ; $0844
    ld e, $83                      ; $0845
    ld a, [$c0a7]                  ; $0847
    cp $28                         ; $084a
    jr nz, L_0850                  ; $084c
    ld e, $58                      ; $084e
L_0850:
    ld hl, $4001                   ; $0850
    ld a, $11                      ; $0853
    ld d, a                        ; $0855
    call FarQueueTileCopy8000      ; $0856
    ld a, $01                      ; $0859
    ld [$cb75], a                  ; $085b
    ret                            ; $085e
    db $58, $59, $5a, $57, $5b, $5c, $5d, $5e, $5f, $60, $61, $62 ; $085f data/tabel
    db $5b, $63, $64, $65, $66, $67, $68, $69, $54, $6a, $6b, $6c ; $086b data/tabel
    db $54, $55, $56, $57, $34, $35, $34, $36, $34, $37, $34, $38 ; $0877 data/tabel
    db $34, $39, $34, $3a, $34, $3b, $34, $3c, $34, $3d, $35, $34 ; $0883 data/tabel
    db $35, $35, $35, $36, $35, $37, $35, $38, $35, $39, $35, $3a ; $088f data/tabel
    db $35, $3b, $35, $3c, $35, $3d, $36, $34, $36, $35, $36, $36 ; $089b data/tabel
    db $36, $37, $36, $38, $36, $39, $36, $3a, $36, $3b, $36, $3c ; $08a7 data/tabel
    db $36, $3d, $37, $34 ; $08b3 data/tabel

; tile nama musim 6 byte tabel $08e1 -> $b912/$b913/$ba4f-$ba52
UpdateSeasonTiles:
    ld a, [$b884]                  ; $08b7
    ld l, a                        ; $08ba
    ld h, $00                      ; $08bb
    add hl, hl                     ; $08bd
    ld a, l                        ; $08be
    ld e, a                        ; $08bf
    ld a, h                        ; $08c0
    ld d, a                        ; $08c1
    add hl, hl                     ; $08c2
    add hl, de                     ; $08c3
    ld de, $08e1                   ; $08c4
    add hl, de                     ; $08c7
    ld a, [hl+]                    ; $08c8
    ld [$b912], a                  ; $08c9
    ld a, [hl+]                    ; $08cc
    ld [$b913], a                  ; $08cd
    ld a, [hl+]                    ; $08d0
    ld [$ba4f], a                  ; $08d1
    ld a, [hl+]                    ; $08d4
    ld [$ba50], a                  ; $08d5
    ld a, [hl+]                    ; $08d8
    ld [$ba51], a                  ; $08d9
    ld a, [hl]                     ; $08dc
    ld [$ba52], a                  ; $08dd
    ret                            ; $08e0
    db $6d, $6e, $6f, $70, $71, $72, $73, $74, $75, $76, $77, $78 ; $08e1 data/tabel
    db $ef, $79, $7a, $7b, $7c, $ef, $7d, $7e, $7f, $80, $81, $82 ; $08ed data/tabel

; panggil $0905 (ret) dengan register disimpan
Call0905Preserve:
    push af                        ; $08f9
    push bc                        ; $08fa
    push de                        ; $08fb
    push hl                        ; $08fc
    call RetStub0905               ; $08fd
    pop hl                         ; $0900
    pop de                         ; $0901
    pop bc                         ; $0902
    pop af                         ; $0903
    ret                            ; $0904

; ret saja
RetStub0905:
    ret                            ; $0905

SECTION "readable_0906", ROM0[$0906]

; nolkan sisa shadow OAM $c000 mulai offset [$ff99]
ClearOamShadowTail:
    ldh a, [$ff99]                 ; $0906
    ld c, a                        ; $0908
    ld b, $00                      ; $0909
    ld hl, $c000                   ; $090b
    add hl, bc                     ; $090e
    sub $a0                        ; $090f
    ret nc                         ; $0911
    cpl                            ; $0912
    inc a                          ; $0913
    ld b, a                        ; $0914
    xor a                          ; $0915
L_0916:
    ld [hl+], a                    ; $0916
    dec b                          ; $0917
    jr nz, L_0916                  ; $0918
    ret                            ; $091a

; nolkan $ffa4..$ffb7 (20 byte) lewat MemsetZero
ClearHramShadow:
    ld hl, $ffa4                   ; $091b
    ld bc, $0014                   ; $091e
    jp MemsetZero                  ; $0921

; hl = $c500 + [$ff97] (antrean perintah tilemap)
QueuePtr:
    ld hl, $c500                   ; $0924
    ldh a, [$ff97]                 ; $0927
    add a, l                       ; $0929
    ld l, a                        ; $092a
    ld a, $00                      ; $092b
    adc a, h                       ; $092d
    ld h, a                        ; $092e
    ret                            ; $092f

; de = $c500, a = [$ff97]; rst $30 di sini ret (de tidak ditambah a)
QueuePtrDe:
    ld de, $c500                   ; $0930
    ldh a, [$ff97]                 ; $0933
    rst $30                        ; $0935
    ret                            ; $0936

; QueuePush4 dengan bit7 e dipasang dulu
QueuePush4Bit7:
    set 7, e                       ; $0937
    jr QueuePush4                  ; $0939

; dorong 4 byte perintah ke antrean, [$ff97] += 4
QueuePush4:
    call QueuePtr                  ; $093b
    ld a, b                        ; $093e
    ld [hl+], a                    ; $093f
    ld a, c                        ; $0940
    ld [hl+], a                    ; $0941
    ld a, e                        ; $0942
    set 6, a                       ; $0943
    ld [hl+], a                    ; $0945
    ld a, d                        ; $0946
    ld [hl+], a                    ; $0947
    ld [hl], $00                   ; $0948
    ldh a, [$ff97]                 ; $094a
    add a, $04                     ; $094c
    ldh [$ff97], a                 ; $094e
    ret                            ; $0950

; antre tulis 1 tile a di hl (perintah antrean e=1)
QueueTileWrite:
    push de                        ; $0951
    ld d, a                        ; $0952
    ld e, $01                      ; $0953
    ld b, h                        ; $0955
    ld c, l                        ; $0956
    call QueuePush4                ; $0957
    pop de                         ; $095a
    ret                            ; $095b

; switch bank d, call $0994, pulihkan bank
FarCallD_0994:
    ld a, [$4000]                  ; $095c
    push af                        ; $095f
    ld a, d                        ; $0960
    ld [$2100], a                  ; $0961
    call QueueTileCopy8000         ; $0964
    pop af                         ; $0967
    ld [$2100], a                  ; $0968
    ret                            ; $096b

; switch bank d, call $097c, pulihkan bank
FarQueueTile9000:
    ld a, [$4000]                  ; $096c
    push af                        ; $096f
    ld a, d                        ; $0970
    ld [$2100], a                  ; $0971
    call QueueTileCopy9000         ; $0974
    pop af                         ; $0977
    ld [$2100], a                  ; $0978
    ret                            ; $097b

; antre salin tile 16 byte: sumber hl+c*16, tujuan VRAM $9000+e*16
QueueTileCopy9000:
    ld a, c                        ; $097c
    ld b, h                        ; $097d
    ld c, l                        ; $097e
    ld h, $00                      ; $097f
    ld l, a                        ; $0981
    add hl, hl                     ; $0982
    add hl, hl                     ; $0983
    add hl, hl                     ; $0984
    add hl, hl                     ; $0985
    add hl, bc                     ; $0986
    push hl                        ; $0987
    ld h, $00                      ; $0988
    ld l, e                        ; $098a
    add hl, hl                     ; $098b
    add hl, hl                     ; $098c
    add hl, hl                     ; $098d
    add hl, hl                     ; $098e
    ld de, $9000                   ; $098f
    jr L_09aa                      ; $0992

; antre salin tile 16 byte: sumber hl+c*16, tujuan VRAM $8000+e*16
QueueTileCopy8000:
    ld a, c                        ; $0994
    ld b, h                        ; $0995
    ld c, l                        ; $0996
    ld h, $00                      ; $0997
    ld l, a                        ; $0999
    add hl, hl                     ; $099a
    add hl, hl                     ; $099b
    add hl, hl                     ; $099c
    add hl, hl                     ; $099d
    add hl, bc                     ; $099e
    push hl                        ; $099f
    ld h, $00                      ; $09a0
    ld l, e                        ; $09a2
    add hl, hl                     ; $09a3
    add hl, hl                     ; $09a4
    add hl, hl                     ; $09a5
    add hl, hl                     ; $09a6
    ld de, $8000                   ; $09a7
L_09aa:
    add hl, de                     ; $09aa
    ld d, h                        ; $09ab
    ld e, l                        ; $09ac
    call QueuePtr                  ; $09ad
    ld a, d                        ; $09b0
    ld [hl+], a                    ; $09b1
    ld a, e                        ; $09b2
    ld [hl+], a                    ; $09b3
    ld a, $10                      ; $09b4
    ld [hl+], a                    ; $09b6
    pop de                         ; $09b7
    ld b, $10                      ; $09b8
L_09ba:
    ld a, [de]                     ; $09ba
    ld [hl+], a                    ; $09bb
    inc de                         ; $09bc
    dec b                          ; $09bd
    jr nz, L_09ba                  ; $09be
    ld [hl], $00                   ; $09c0
    ldh a, [$ff97]                 ; $09c2
    add a, $13                     ; $09c4
    ldh [$ff97], a                 ; $09c6
    ret                            ; $09c8

; hl / a -> l hasil bagi, a sisa (16 bit)
DivMod16:
    push de                        ; $09c9
    ld d, $10                      ; $09ca
    ld e, a                        ; $09cc
    xor a                          ; $09cd
L_09ce:
    add hl, hl                     ; $09ce
    rla                            ; $09cf
    jr c, L_09d5                   ; $09d0
    cp e                           ; $09d2
    jr c, L_09d7                   ; $09d3
L_09d5:
    sub e                          ; $09d5
    inc l                          ; $09d6
L_09d7:
    dec d                          ; $09d7
    jr nz, L_09ce                  ; $09d8
    pop de                         ; $09da
    ret                            ; $09db

; hl / a -> l hasil bagi, a sisa (8 bit)
DivMod8:
    push de                        ; $09dc
    ld d, $08                      ; $09dd
    ld e, a                        ; $09df
    xor a                          ; $09e0
L_09e1:
    add hl, hl                     ; $09e1
    rla                            ; $09e2
    jr c, L_09e8                   ; $09e3
    cp e                           ; $09e5
    jr c, L_09ea                   ; $09e6
L_09e8:
    sub e                          ; $09e8
    inc l                          ; $09e9
L_09ea:
    dec d                          ; $09ea
    jr nz, L_09e1                  ; $09eb
    pop de                         ; $09ed
    ret                            ; $09ee

; chl / a -> l hasil bagi, a sisa (24 bit)
DivMod24:
    push de                        ; $09ef
    ld d, $18                      ; $09f0
    ld e, a                        ; $09f2
    xor a                          ; $09f3
L_09f4:
    add hl, hl                     ; $09f4
    ld b, a                        ; $09f5
    ld a, c                        ; $09f6
    adc a, c                       ; $09f7
    ld c, a                        ; $09f8
    ld a, b                        ; $09f9
    rla                            ; $09fa
    jr c, L_0a00                   ; $09fb
    cp e                           ; $09fd
    jr c, L_0a02                   ; $09fe
L_0a00:
    sub e                          ; $0a00
    inc l                          ; $0a01
L_0a02:
    dec d                          ; $0a02
    jr nz, L_09f4                  ; $0a03
    pop de                         ; $0a05
    ret                            ; $0a06

; a -> [$ffa4] satuan, [$ffa5] puluhan
SplitDecimal:
    ld de, $0000                   ; $0a07
L_0a0a:
    ld e, a                        ; $0a0a
    sub $0a                        ; $0a0b
    jr c, L_0a12                   ; $0a0d
    inc d                          ; $0a0f
    jr L_0a0a                      ; $0a10
L_0a12:
    ld a, e                        ; $0a12
    ldh [$ffa4], a                 ; $0a13
    ld a, d                        ; $0a15
    ldh [$ffa5], a                 ; $0a16
    ret                            ; $0a18

; hl = a * c (8x8)
Mul8:
    push de                        ; $0a19
    ld hl, $0000                   ; $0a1a
    ld b, l                        ; $0a1d
    ld d, $08                      ; $0a1e
L_0a20:
    rrca                           ; $0a20
    jr nc, L_0a24                  ; $0a21
    add hl, bc                     ; $0a23
L_0a24:
    sla c                          ; $0a24
    rl b                           ; $0a26
    dec d                          ; $0a28
    jr nz, L_0a20                  ; $0a29
    pop de                         ; $0a2b
    ret                            ; $0a2c

SECTION "readable_0a2d", ROM0[$0a2d]

; shadow $ff91/$ff93/$ff95/$ff96 -> SCY/SCX/WY/WX
ApplyScrollWindow:
    ldh a, [$ff91]                 ; $0a2d
    ldh [$ff42], a                 ; $0a2f
    ldh a, [$ff93]                 ; $0a31
    ldh [$ff43], a                 ; $0a33
    ldh a, [$ff95]                 ; $0a35
    ldh [$ff4a], a                 ; $0a37
    ldh a, [$ff96]                 ; $0a39
    ldh [$ff4b], a                 ; $0a3b
    ret                            ; $0a3d

; hl = ptr 2 byte dari tabel hl indeks a
GetTablePtr2:
    ld c, a                        ; $0a3e
    ld b, $00                      ; $0a3f
    add hl, bc                     ; $0a41
    add hl, bc                     ; $0a42
    ld a, [hl+]                    ; $0a43
    ld h, [hl]                     ; $0a44
    ld l, a                        ; $0a45
    ret                            ; $0a46

; hl+a = ptr+bank 3 byte dari tabel hl indeks a
GetFarTablePtr3:
    ld c, a                        ; $0a47
    ld b, $00                      ; $0a48
    add hl, bc                     ; $0a4a
    add hl, bc                     ; $0a4b
    add hl, bc                     ; $0a4c
    ld c, [hl]                     ; $0a4d
    inc hl                         ; $0a4e
    ld b, [hl]                     ; $0a4f
    inc hl                         ; $0a50
    ld a, [hl]                     ; $0a51
    ld l, c                        ; $0a52
    ld h, b                        ; $0a53
    ret                            ; $0a54

; shadow $c0a3..$c0a5 -> BGP/OBP0/OBP1
ApplyPalettes:
    ld hl, $c0a3                   ; $0a55
    ld a, [hl+]                    ; $0a58
    ldh [$ff47], a                 ; $0a59
    ld a, [hl+]                    ; $0a5b
    ldh [$ff48], a                 ; $0a5c
    ld a, [hl]                     ; $0a5e
    ldh [$ff49], a                 ; $0a5f
    ret                            ; $0a61

; salin c baris x b byte, hl maju $20/baris
CopyRows:
    call L_0a69                    ; $0a62
    dec c                          ; $0a65
    jr nz, CopyRows                ; $0a66
    ret                            ; $0a68
L_0a69:
    push bc                        ; $0a69
    push hl                        ; $0a6a
L_0a6b:
    ld a, [de]                     ; $0a6b
    inc de                         ; $0a6c
    ld [hl+], a                    ; $0a6d
    dec b                          ; $0a6e
    jr nz, L_0a6b                  ; $0a6f
    pop hl                         ; $0a71
    ld bc, $0020                   ; $0a72
    add hl, bc                     ; $0a75
    pop bc                         ; $0a76
    ret                            ; $0a77

; gambar teks de ke tilemap hl sampai $ff; $43/$45 pindah baris
DrawTextFF:
    ld a, [de]                     ; $0a78
    inc de                         ; $0a79
    cp $ff                         ; $0a7a
    ret z                          ; $0a7c
    cp $45                         ; $0a7d
    jr z, L_0a88                   ; $0a7f
    cp $43                         ; $0a81
    jr z, L_0a88                   ; $0a83
    ld [hl+], a                    ; $0a85
    jr DrawTextFF                  ; $0a86
L_0a88:
    ld bc, $ffe0                   ; $0a88
    add hl, bc                     ; $0a8b
    ld [hl], a                     ; $0a8c
    ld bc, $0020                   ; $0a8d
    add hl, bc                     ; $0a90
    jr DrawTextFF                  ; $0a91

; antre gambar teks de di hl sampai $ff (lewat antrean $c500)
QueueTextFF:
    push hl                        ; $0a93
    push de                        ; $0a94
    call QueueTextLines            ; $0a95
    pop de                         ; $0a98
    pop hl                         ; $0a99
    push hl                        ; $0a9a
    call QueuePtr                  ; $0a9b
    ld a, b                        ; $0a9e
    pop bc                         ; $0a9f
    ld [hl], b                     ; $0aa0
    inc hl                         ; $0aa1
    ld [hl], c                     ; $0aa2
    inc hl                         ; $0aa3
    ld [hl+], a                    ; $0aa4
    add a, $03                     ; $0aa5
    ld b, a                        ; $0aa7
L_0aa8:
    ld a, [de]                     ; $0aa8
    cp $ff                         ; $0aa9
    jr z, L_0ab9                   ; $0aab
    inc de                         ; $0aad
    cp $45                         ; $0aae
    jr z, L_0aa8                   ; $0ab0
    cp $43                         ; $0ab2
    jr z, L_0aa8                   ; $0ab4
    ld [hl+], a                    ; $0ab6
    jr L_0aa8                      ; $0ab7
L_0ab9:
    ld [hl], $00                   ; $0ab9
    ldh a, [$ff97]                 ; $0abb
    add a, b                       ; $0abd
    ldh [$ff97], a                 ; $0abe
    ret                            ; $0ac0

; bagian QueueTextFF: hitung/queue per baris $43/$45
QueueTextLines:
    ld bc, $ffe0                   ; $0ac1
    add hl, bc                     ; $0ac4
    ld b, $00                      ; $0ac5
L_0ac7:
    ld a, [de]                     ; $0ac7
    cp $ff                         ; $0ac8
    ret z                          ; $0aca
    inc de                         ; $0acb
    cp $45                         ; $0acc
    jr z, L_0ad8                   ; $0ace
    cp $43                         ; $0ad0
    jr z, L_0ad8                   ; $0ad2
    inc b                          ; $0ad4
    inc hl                         ; $0ad5
    jr L_0ac7                      ; $0ad6
L_0ad8:
    push hl                        ; $0ad8
    push bc                        ; $0ad9
    call QueueTileWrite            ; $0ada
    pop bc                         ; $0add
    pop hl                         ; $0ade
    jr L_0ac7                      ; $0adf

; c = [hl] di bank b, bank dipulihkan
ReadByteFromBank:
    ld a, [$4000]                  ; $0ae1
    push af                        ; $0ae4
    ld a, b                        ; $0ae5
    ld [$2100], a                  ; $0ae6
    ld c, [hl]                     ; $0ae9
    pop af                         ; $0aea
    ld [$2100], a                  ; $0aeb
    ret                            ; $0aee

; daftar salin record 7 byte (src,dst,len,bank) sampai byte $ff
CopyList7:
    ld a, [hl]                     ; $0aef
    cp $ff                         ; $0af0
    ret z                          ; $0af2
    push hl                        ; $0af3
    ld a, [hl+]                    ; $0af4
    ld c, a                        ; $0af5
    ld a, [hl+]                    ; $0af6
    ld b, a                        ; $0af7
    push bc                        ; $0af8
    ld a, [hl+]                    ; $0af9
    ld c, a                        ; $0afa
    ld a, [hl+]                    ; $0afb
    ld b, a                        ; $0afc
    push bc                        ; $0afd
    ld a, [hl+]                    ; $0afe
    ld c, a                        ; $0aff
    ld a, [hl+]                    ; $0b00
    ld b, a                        ; $0b01
    ld a, [hl+]                    ; $0b02
    pop de                         ; $0b03
    pop hl                         ; $0b04
    call CopyFromBank              ; $0b05
    pop hl                         ; $0b08
    ld a, $07                      ; $0b09
    rst $38                        ; $0b0b
    jr CopyList7                   ; $0b0c

; acak LCG [$ff9c] = [$ff9c]*5+$11
RngNext:
    ldh a, [$ff9c]                 ; $0b0e
    sla a                          ; $0b10
    sla a                          ; $0b12
    ld b, a                        ; $0b14
    ldh a, [$ff9c]                 ; $0b15
    add a, b                       ; $0b17
    add a, $11                     ; $0b18
    ldh [$ff9c], a                 ; $0b1a
    ret                            ; $0b1c

; acak dari tabel permutasi $0b46, state [$ff9c]
RngTableA:
    ld hl, $0b46                   ; $0b1d
    ldh a, [$ff9c]                 ; $0b20
    add a, l                       ; $0b22
    ld l, a                        ; $0b23
    ld a, $00                      ; $0b24
    adc a, h                       ; $0b26
    ld h, a                        ; $0b27
    ld a, [hl]                     ; $0b28
    push af                        ; $0b29
    ld a, [$c0a8]                  ; $0b2a
    or $01                         ; $0b2d
    ld b, a                        ; $0b2f
    ldh a, [$ff9c]                 ; $0b30
    adc a, b                       ; $0b32
    ldh [$ff9c], a                 ; $0b33
    pop af                         ; $0b35
    ret                            ; $0b36

; acak dari tabel permutasi $0b46, state [$ff9d]
RngTableB:
    ld hl, $0b46                   ; $0b37
    ldh a, [$ff9d]                 ; $0b3a
    add a, l                       ; $0b3c
    ld l, a                        ; $0b3d
    ld a, $00                      ; $0b3e
    adc a, h                       ; $0b40
    ld h, a                        ; $0b41
    ld a, [hl]                     ; $0b42
    ldh [$ff9d], a                 ; $0b43
    ret                            ; $0b45
    db $27, $7e, $db, $cc, $30, $14, $4f, $9c, $88, $d2, $90, $72 ; $0b46 data/tabel
    db $29, $c1, $3e, $7a, $82, $2c, $44, $52, $60, $c9, $89, $05 ; $0b52 data/tabel
    db $13, $67, $0a, $b2, $e2, $c7, $68, $dd, $65, $6d, $c2, $66 ; $0b5e data/tabel
    db $83, $97, $53, $54, $32, $a7, $f0, $e0, $d1, $c8, $08, $76 ; $0b6a data/tabel
    db $24, $f6, $a3, $b7, $57, $62, $75, $fb, $5c, $81, $b6, $07 ; $0b76 data/tabel
    db $d6, $b5, $da, $a9, $ce, $dc, $39, $71, $cd, $77, $59, $ac ; $0b82 data/tabel
    db $80, $87, $49, $91, $84, $5a, $e4, $22, $d3, $1d, $4d, $c3 ; $0b8e data/tabel
    db $12, $01, $f8, $9b, $8e, $eb, $8d, $51, $61, $a0, $bb, $e1 ; $0b9a data/tabel
    db $1a, $cb, $64, $c5, $d8, $6b, $5f, $5b, $ca, $a5, $02, $18 ; $0ba6 data/tabel
    db $1f, $fd, $92, $9a, $c0, $2d, $3f, $74, $2a, $26, $3a, $af ; $0bb2 data/tabel
    db $0c, $79, $f4, $4c, $00, $47, $7f, $17, $ef, $f7, $b4, $5d ; $0bbe data/tabel
    db $b9, $25, $9f, $4a, $0f, $bc, $6e, $98, $ed, $56, $36, $ec ; $0bca data/tabel
    db $41, $23, $ba, $e8, $2b, $ea, $ee, $9d, $0d, $1e, $0e, $9e ; $0bd6 data/tabel
    db $fe, $4e, $78, $c6, $8f, $ad, $31, $2e, $1b, $2f, $f2, $f5 ; $0be2 data/tabel
    db $f1, $86, $8a, $37, $06, $4b, $94, $0b, $e6, $de, $73, $70 ; $0bee data/tabel
    db $ff, $a1, $10, $38, $e9, $96, $35, $55, $6a, $63, $fc, $7c ; $0bfa data/tabel
    db $a8, $e5, $20, $8c, $fa, $b0, $bd, $58, $11, $48, $a2, $45 ; $0c06 data/tabel
    db $28, $d9, $40, $15, $b3, $a4, $19, $e3, $5e, $e7, $43, $be ; $0c12 data/tabel
    db $04, $85, $d7, $f3, $8b, $6c, $3b, $16, $a6, $d5, $cf, $3c ; $0c1e data/tabel
    db $21, $ab, $33, $93, $7b, $03, $46, $b8, $34, $c4, $42, $b1 ; $0c2a data/tabel
    db $1c, $ae, $50, $f9, $aa, $6f, $3d, $d0, $69, $99, $bf, $d4 ; $0c36 data/tabel
    db $7d, $df, $95, $09 ; $0c42 data/tabel

; chl = a * hl bertanda, tanda di [$ffa6]
MulSigned:
    ldh [$ffa4], a                 ; $0c46
    xor a                          ; $0c48
    ldh [$ffa6], a                 ; $0c49
    bit 7, h                       ; $0c4b
    jr z, L_0c59                   ; $0c4d
    inc a                          ; $0c4f
    ldh [$ffa6], a                 ; $0c50
    ld a, l                        ; $0c52
    cpl                            ; $0c53
    ld l, a                        ; $0c54
    ld a, h                        ; $0c55
    cpl                            ; $0c56
    ld h, a                        ; $0c57
    inc hl                         ; $0c58
L_0c59:
    ld e, l                        ; $0c59
    ld d, h                        ; $0c5a
    xor a                          ; $0c5b
    ldh [$ffa5], a                 ; $0c5c
    ld c, a                        ; $0c5e
    ld h, a                        ; $0c5f
    ld l, a                        ; $0c60
    ldh a, [$ffa4]                 ; $0c61
    ld b, $08                      ; $0c63
L_0c65:
    rrca                           ; $0c65
    jr nc, L_0c72                  ; $0c66
    add hl, de                     ; $0c68
    ldh [$ffa4], a                 ; $0c69
    ldh a, [$ffa5]                 ; $0c6b
    adc a, c                       ; $0c6d
    ldh [$ffa5], a                 ; $0c6e
    ldh a, [$ffa4]                 ; $0c70
L_0c72:
    sla e                          ; $0c72
    rl d                           ; $0c74
    rl c                           ; $0c76
    dec b                          ; $0c78
    jr nz, L_0c65                  ; $0c79
    ldh a, [$ffa5]                 ; $0c7b
    ld c, a                        ; $0c7d
    ret                            ; $0c7e

; negasikan chl bila [$ffa6] != 0
NegateIfSigned:
    ldh a, [$ffa6]                 ; $0c7f
    or a                           ; $0c81
    jr z, L_0c97                   ; $0c82
    ld a, l                        ; $0c84
    cpl                            ; $0c85
    ld l, a                        ; $0c86
    ld a, h                        ; $0c87
    cpl                            ; $0c88
    ld h, a                        ; $0c89
    ld a, c                        ; $0c8a
    cpl                            ; $0c8b
    ld c, a                        ; $0c8c
    ld a, $01                      ; $0c8d
    add a, l                       ; $0c8f
    ld l, a                        ; $0c90
    xor a                          ; $0c91
    adc a, h                       ; $0c92
    ld h, a                        ; $0c93
    xor a                          ; $0c94
    adc a, c                       ; $0c95
    ld c, a                        ; $0c96
L_0c97:
    ret                            ; $0c97

; bchl = de * hl (dua MulSigned)
Mul16:
    push hl                        ; $0c98
    push de                        ; $0c99
    ld a, d                        ; $0c9a
    call MulSigned                 ; $0c9b
    ld a, l                        ; $0c9e
    ldh [$ffa6], a                 ; $0c9f
    ld a, h                        ; $0ca1
    ldh [$ffa7], a                 ; $0ca2
    ld a, c                        ; $0ca4
    ldh [$ffa8], a                 ; $0ca5
    pop de                         ; $0ca7
    pop hl                         ; $0ca8
    ld a, e                        ; $0ca9
    call MulSigned                 ; $0caa
    ldh a, [$ffa6]                 ; $0cad
    add a, h                       ; $0caf
    ld h, a                        ; $0cb0
    ldh a, [$ffa7]                 ; $0cb1
    adc a, c                       ; $0cb3
    ld c, a                        ; $0cb4
    ldh a, [$ffa8]                 ; $0cb5
    adc a, $00                     ; $0cb7
    ld b, a                        ; $0cb9
    ret                            ; $0cba

; [hl..hl+2] += bc bertanda dengan carry/borrow byte ketiga
AddBcToMem24:
    ld a, c                        ; $0cbb
    add a, [hl]                    ; $0cbc
    ld [hl+], a                    ; $0cbd
    inc bc                         ; $0cbe
    ld a, b                        ; $0cbf
    bit 7, a                       ; $0cc0
    jr nz, L_0cc9                  ; $0cc2
    adc a, [hl]                    ; $0cc4
    ld [hl+], a                    ; $0cc5
    ret nc                         ; $0cc6
    inc [hl]                       ; $0cc7
    ret                            ; $0cc8
L_0cc9:
    adc a, [hl]                    ; $0cc9
    ld [hl+], a                    ; $0cca
    ret c                          ; $0ccb
    dec [hl]                       ; $0ccc
    ret                            ; $0ccd

; [hl..hl+1] += bc (uang/jumlah 16 bit)
AddBcToMem16:
    ld a, [hl]                     ; $0cce
    add a, c                       ; $0ccf
    ld [hl+], a                    ; $0cd0
    ld a, [hl]                     ; $0cd1
    adc a, b                       ; $0cd2
    ld [hl], a                     ; $0cd3
    ret                            ; $0cd4

; nolkan register RTC $08-$0c, pilih SRAM bank 0
RtcResetZero:
    ld a, $0a                      ; $0cd5
    ld [$1fff], a                  ; $0cd7
    ld a, $01                      ; $0cda
    ld [$6000], a                  ; $0cdc
    ld a, $08                      ; $0cdf
    ld [$4000], a                  ; $0ce1
    xor a                          ; $0ce4
    ld [$a000], a                  ; $0ce5
    nop                            ; $0ce8
    nop                            ; $0ce9
    nop                            ; $0cea
    nop                            ; $0ceb
    ld a, $09                      ; $0cec
    ld [$4000], a                  ; $0cee
    xor a                          ; $0cf1
    ld [$a000], a                  ; $0cf2
    nop                            ; $0cf5
    nop                            ; $0cf6
    nop                            ; $0cf7
    nop                            ; $0cf8
    ld a, $0a                      ; $0cf9
    ld [$4000], a                  ; $0cfb
    xor a                          ; $0cfe
    ld [$a000], a                  ; $0cff
    nop                            ; $0d02
    nop                            ; $0d03
    nop                            ; $0d04
    nop                            ; $0d05
    ld a, $0b                      ; $0d06
    ld [$4000], a                  ; $0d08
    xor a                          ; $0d0b
    ld [$a000], a                  ; $0d0c
    nop                            ; $0d0f
    nop                            ; $0d10
    nop                            ; $0d11
    nop                            ; $0d12
    ld a, $0c                      ; $0d13
    ld [$4000], a                  ; $0d15
    ld a, $00                      ; $0d18
    ld [$a000], a                  ; $0d1a
    xor a                          ; $0d1d
    ld [$4000], a                  ; $0d1e
    ret                            ; $0d21

SECTION "readable_0d22", ROM0[$0d22]

; RAM enable $0a->[$1fff], latch RTC 0->1 [$6000], baca reg $08 detik/$09 menit/$0a jam/$0b hari ke $c905/$c904/$c903/$c902, pilih SRAM bank 0
RtcRead:
    ld a, $0a                      ; $0d22
    ld [$1fff], a                  ; $0d24
    xor a                          ; $0d27
    ld [$6000], a                  ; $0d28
    inc a                          ; $0d2b
    ld [$6000], a                  ; $0d2c
    ld a, $08                      ; $0d2f
    ld [$4000], a                  ; $0d31
    ld a, [$a000]                  ; $0d34
    and $3f                        ; $0d37
    ld [$c905], a                  ; $0d39
    nop                            ; $0d3c
    nop                            ; $0d3d
    nop                            ; $0d3e
    nop                            ; $0d3f
    ld a, $09                      ; $0d40
    ld [$4000], a                  ; $0d42
    ld a, [$a000]                  ; $0d45
    and $3f                        ; $0d48
    ld [$c904], a                  ; $0d4a
    nop                            ; $0d4d
    nop                            ; $0d4e
    nop                            ; $0d4f
    nop                            ; $0d50
    ld a, $0a                      ; $0d51
    ld [$4000], a                  ; $0d53
    ld a, [$a000]                  ; $0d56
    and $1f                        ; $0d59
    ld [$c903], a                  ; $0d5b
    nop                            ; $0d5e
    nop                            ; $0d5f
    nop                            ; $0d60
    nop                            ; $0d61
    ld a, $0b                      ; $0d62
    ld [$4000], a                  ; $0d64
    ld a, [$a000]                  ; $0d67
    ld [$c902], a                  ; $0d6a
    xor a                          ; $0d6d
    ld [$4000], a                  ; $0d6e
    ret                            ; $0d71

; reg kontrol $0c = $40 (halt RTC)
RtcHalt:
    ld a, $0c                      ; $0d72
    ld [$4000], a                  ; $0d74
    ld a, $40                      ; $0d77
    ld [$a000], a                  ; $0d79
    xor a                          ; $0d7c
    ld [$4000], a                  ; $0d7d
    ret                            ; $0d80

; reg kontrol $0c = $00 (RTC jalan lagi)
RtcResume:
    ld a, $0c                      ; $0d81
    ld [$4000], a                  ; $0d83
    ld a, $00                      ; $0d86
    ld [$a000], a                  ; $0d88
    xor a                          ; $0d8b
    ld [$4000], a                  ; $0d8c
    ret                            ; $0d8f

; salin $c902-$c905 ke SRAM $b886-$b889
RtcSaveTimestamp:
    ld a, [$c902]                  ; $0d90
    ld [$b886], a                  ; $0d93
    ld a, [$c903]                  ; $0d96
    ld [$b887], a                  ; $0d99
    ld a, [$c904]                  ; $0d9c
    ld [$b888], a                  ; $0d9f
    ld a, [$c905]                  ; $0da2
    ld [$b889], a                  ; $0da5
    ret                            ; $0da8

SECTION "readable_0da9", ROM0[$0da9]

; tunggu STAT mode aman untuk tulis VRAM (cek LY $66-$6b/$8f)
WaitVramSafe:
    ldh a, [$ff44]                 ; $0da9
    cp $66                         ; $0dab
    jr z, L_0dc9                   ; $0dad
    cp $67                         ; $0daf
    jr z, L_0dc9                   ; $0db1
    cp $68                         ; $0db3
    jr z, L_0dcf                   ; $0db5
    cp $69                         ; $0db7
    jr z, L_0dd5                   ; $0db9
    cp $6a                         ; $0dbb
    jr z, L_0dd5                   ; $0dbd
    cp $6b                         ; $0dbf
    jr z, L_0ddb                   ; $0dc1
    cp $8f                         ; $0dc3
    jr z, L_0dd5                   ; $0dc5
    jr L_0de1                      ; $0dc7
L_0dc9:
    ldh a, [$ff41]                 ; $0dc9
    and $02                        ; $0dcb
    jr nz, L_0dc9                  ; $0dcd
L_0dcf:
    ldh a, [$ff41]                 ; $0dcf
    and $02                        ; $0dd1
    jr nz, L_0dcf                  ; $0dd3
L_0dd5:
    ldh a, [$ff41]                 ; $0dd5
    and $02                        ; $0dd7
    jr nz, L_0dd5                  ; $0dd9
L_0ddb:
    ldh a, [$ff41]                 ; $0ddb
    and $02                        ; $0ddd
    jr nz, L_0ddb                  ; $0ddf
L_0de1:
    ldh a, [$ff41]                 ; $0de1
    and $02                        ; $0de3
    jr nz, L_0de1                  ; $0de5
    ret                            ; $0de7

; init tile status jam/tanggal/musim/uang + nolkan flag dialog
InitStatusDisplay:
    di                             ; $0de8
    xor a                          ; $0de9
    ld [$cb92], a                  ; $0dea
    call ClampFormatMoney          ; $0ded
    call UpdateHourTiles           ; $0df0
    call UpdateDayTiles            ; $0df3
    call UpdateSeasonTiles         ; $0df6
    call ClampFormatB93A           ; $0df9
    call ClampFormatB938           ; $0dfc
    ld hl, $456e                   ; $0dff
    ld a, $08                      ; $0e02
    call FarCall                   ; $0e04
    xor a                          ; $0e07
    ld [$cb14], a                  ; $0e08
    ld [$cb15], a                  ; $0e0b
    ld [$cb16], a                  ; $0e0e
    ld [$cb1c], a                  ; $0e11
    ld [$c90d], a                  ; $0e14
    ld [$c912], a                  ; $0e17
    ld [$c90e], a                  ; $0e1a
    ld [$c910], a                  ; $0e1d
    ld [$c90f], a                  ; $0e20
    ld [$c911], a                  ; $0e23
    ld [$cb56], a                  ; $0e26
    ld [$cb57], a                  ; $0e29
    ld a, $ff                      ; $0e2c
    ld [$cb52], a                  ; $0e2e
    ld [$cb4d], a                  ; $0e31
    xor a                          ; $0e34
    ld [$cb53], a                  ; $0e35
    ld [$cb54], a                  ; $0e38
    ld [$cb55], a                  ; $0e3b
    ld [$cb5f], a                  ; $0e3e
    ld a, $01                      ; $0e41
    ld [$cb81], a                  ; $0e43
    ld a, [$b883]                  ; $0e46
    cp $ff                         ; $0e49
    ret nz                         ; $0e4b
    xor a                          ; $0e4c
    ld [$b883], a                  ; $0e4d
    call UpdateDayTiles            ; $0e50
    ret                            ; $0e53

; hitung mundur [$c912]; picu animasi/suara di ambang tertentu
EntityTimerTick:
    ld a, [$c912]                  ; $0e54
    or a                           ; $0e57
    ret z                          ; $0e58
    dec a                          ; $0e59
    ld [$c912], a                  ; $0e5a
    cp $26                         ; $0e5d
    jr z, L_0e66                   ; $0e5f
    or a                           ; $0e61
    jr z, L_0e81                   ; $0e62
L_0e64:
    pop hl                         ; $0e64
    ret                            ; $0e65
L_0e66:
    ld a, [$c602]                  ; $0e66
    cp $5f                         ; $0e69
    jr z, L_0e7b                   ; $0e6b
    cp $60                         ; $0e6d
    jr z, L_0e7b                   ; $0e6f
    cp $61                         ; $0e71
    jr z, L_0e7b                   ; $0e73
    cp $62                         ; $0e75
    jr z, L_0e7b                   ; $0e77
    pop hl                         ; $0e79
    ret                            ; $0e7a
L_0e7b:
    ld a, $1c                      ; $0e7b
    call DispatchStoreB93C         ; $0e7d
    ret                            ; $0e80
L_0e81:
    ld a, [$cb91]                  ; $0e81
    or a                           ; $0e84
    jr z, L_0e64                   ; $0e85
    ld [$c912], a                  ; $0e87
    xor a                          ; $0e8a
    ld [$cb91], a                  ; $0e8b
    ld a, $b4                      ; $0e8e
    ld a, $6e                      ; $0e90
    ld a, $50                      ; $0e92
    ld a, $a0                      ; $0e94
    ld a, [$c912]                  ; $0e96
    cp $b4                         ; $0e99
    jr z, L_0ea9                   ; $0e9b
    cp $6e                         ; $0e9d
    jr z, L_0eb0                   ; $0e9f
    cp $50                         ; $0ea1
    jr z, L_0eb7                   ; $0ea3
    cp $a0                         ; $0ea5
    jr z, L_0ebe                   ; $0ea7
L_0ea9:
    ld a, $8a                      ; $0ea9
    call SetPlayerAnim             ; $0eab
    pop hl                         ; $0eae
    ret                            ; $0eaf
L_0eb0:
    ld a, $8b                      ; $0eb0
    call SetPlayerAnim             ; $0eb2
    pop hl                         ; $0eb5
    ret                            ; $0eb6
L_0eb7:
    ld a, $8c                      ; $0eb7
    call SetPlayerAnim             ; $0eb9
    pop hl                         ; $0ebc
    ret                            ; $0ebd
L_0ebe:
    ld a, $8d                      ; $0ebe
    call SetPlayerAnim             ; $0ec0
    pop hl                         ; $0ec3
    ret                            ; $0ec4

; far-call $6ba5 bank 1
FarCallBank1_6BA5:
    ld hl, $6ba5                   ; $0ec5
    ld a, $01                      ; $0ec8
    call FarCall                   ; $0eca
    ret                            ; $0ecd

; musik farm: cuaca [$b8a0]=1/3 khusus, selain itu per musim $b884
PlaySeasonMusic:
    call SoundInit                 ; $0ece
    ld a, [$b8a0]                  ; $0ed1
    cp $01                         ; $0ed4
    jr z, L_0f03                   ; $0ed6
    cp $03                         ; $0ed8
    jr z, L_0f09                   ; $0eda
    ld a, [$b884]                  ; $0edc
    cp $00                         ; $0edf
    jr z, L_0ef1                   ; $0ee1
    cp $01                         ; $0ee3
    jr z, L_0ef7                   ; $0ee5
    cp $02                         ; $0ee7
    jr z, L_0efd                   ; $0ee9
    ld a, $13                      ; $0eeb
    call SoundPlayCmd              ; $0eed
    ret                            ; $0ef0
L_0ef1:
    ld a, $08                      ; $0ef1
    call SoundPlayCmdAlt           ; $0ef3
    ret                            ; $0ef6
L_0ef7:
    ld a, $0b                      ; $0ef7
    call SoundPlayCmd              ; $0ef9
    ret                            ; $0efc
L_0efd:
    ld a, $0f                      ; $0efd
    call SoundPlayCmd              ; $0eff
    ret                            ; $0f02
L_0f03:
    ld a, $40                      ; $0f03
    call SoundStartCmd             ; $0f05
    ret                            ; $0f08
L_0f09:
    ld a, $41                      ; $0f09
    call SoundStartCmd             ; $0f0b
    ret                            ; $0f0e

; nolkan flag $cb2f-$cb42 (sebagian)
ClearCb2fFlags:
    xor a                          ; $0f0f
    ld [$cb2f], a                  ; $0f10
    ld [$cb30], a                  ; $0f13
    ld [$cb31], a                  ; $0f16
    ld [$cb32], a                  ; $0f19
    ld [$cb33], a                  ; $0f1c
    ld [$cb34], a                  ; $0f1f
    ld [$cb37], a                  ; $0f22
    ld [$cb38], a                  ; $0f25
    ld [$cb39], a                  ; $0f28
    ld [$cb3a], a                  ; $0f2b
    ld [$cb3b], a                  ; $0f2e
    ld [$cb3c], a                  ; $0f31
    ld [$cb3d], a                  ; $0f34
    ld [$cb3e], a                  ; $0f37
    ld [$cb3f], a                  ; $0f3a
    ld [$cb40], a                  ; $0f3d
    ld [$cb41], a                  ; $0f40
    ld [$cb42], a                  ; $0f43
    ret                            ; $0f46

; [$b8f2] += a bertanda, clamp 0..255
AddSignedB8F2:
    ld b, a                        ; $0f47
    and $80                        ; $0f48
    jr nz, L_0f5c                  ; $0f4a
    ld a, [$b8f2]                  ; $0f4c
    add a, b                       ; $0f4f
    jr c, L_0f56                   ; $0f50
    ld [$b8f2], a                  ; $0f52
    ret                            ; $0f55
L_0f56:
    ld a, $ff                      ; $0f56
    ld [$b8f2], a                  ; $0f58
    ret                            ; $0f5b
L_0f5c:
    ld a, b                        ; $0f5c
    bit 7, a                       ; $0f5d
    jr z, L_0f63                   ; $0f5f
    cpl                            ; $0f61
    inc a                          ; $0f62
L_0f63:
    ld b, a                        ; $0f63
    ld a, [$b8f2]                  ; $0f64
    sub b                          ; $0f67
    jr c, L_0f6e                   ; $0f68
    ld [$b8f2], a                  ; $0f6a
    ret                            ; $0f6d
L_0f6e:
    xor a                          ; $0f6e
    ld [$b8f2], a                  ; $0f6f
    ret                            ; $0f72

; clamp jumlah $b938/$b939 maks 999, digit desimal $b92d-$b92f
ClampFormatB938:
    ld a, [$b939]                  ; $0f73
    cp $ff                         ; $0f76
    jr z, L_0f9a                   ; $0f78
    ld a, [$b939]                  ; $0f7a
    cp $04                         ; $0f7d
    jr nc, L_0f8e                  ; $0f7f
    cp $03                         ; $0f81
    jr c, L_0fa1                   ; $0f83
    ld a, [$b938]                  ; $0f85
    cp $e8                         ; $0f88
    jr nc, L_0f8e                  ; $0f8a
    jr L_0fa1                      ; $0f8c
L_0f8e:
    ld a, $e7                      ; $0f8e
    ld [$b938], a                  ; $0f90
    ld a, $03                      ; $0f93
    ld [$b939], a                  ; $0f95
    jr L_0fa1                      ; $0f98
L_0f9a:
    xor a                          ; $0f9a
    ld [$b938], a                  ; $0f9b
    ld [$b939], a                  ; $0f9e
L_0fa1:
    xor a                          ; $0fa1
    ld [$cccc], a                  ; $0fa2
    ld a, [$b938]                  ; $0fa5
    ld [$ccca], a                  ; $0fa8
    ld a, [$b939]                  ; $0fab
    ld [$cccb], a                  ; $0fae
    call FormatDigitsCcca          ; $0fb1
    ld a, [$cccf]                  ; $0fb4
    ld [$b92d], a                  ; $0fb7
    ld a, [$ccd0]                  ; $0fba
    ld [$b92e], a                  ; $0fbd
    ld a, [$ccd1]                  ; $0fc0
    ld [$b92f], a                  ; $0fc3
    ret                            ; $0fc6

; tile $ba44-$ba48/$ba5b menurut flag [$b90a]
UpdateBa44Tiles:
    ld a, [$b90a]                  ; $0fc7
    cp $00                         ; $0fca
    jr z, L_0fed                   ; $0fcc
    ld a, $83                      ; $0fce
    ld [$ba44], a                  ; $0fd0
    ld a, $84                      ; $0fd3
    ld [$ba45], a                  ; $0fd5
    ld a, $85                      ; $0fd8
    ld [$ba46], a                  ; $0fda
    ld a, $86                      ; $0fdd
    ld [$ba47], a                  ; $0fdf
    ld a, $0e                      ; $0fe2
    ld [$ba48], a                  ; $0fe4
    ld a, $0d                      ; $0fe7
    ld [$ba5b], a                  ; $0fe9
    ret                            ; $0fec
L_0fed:
    ld a, $ef                      ; $0fed
    ld [$ba44], a                  ; $0fef
    ld [$ba45], a                  ; $0ff2
    ld [$ba46], a                  ; $0ff5
    ld [$ba47], a                  ; $0ff8
    ld [$ba48], a                  ; $0ffb
    ld [$ba5b], a                  ; $0ffe
    ret                            ; $1001

; clamp jumlah $b93a/$b93b maks 999, digit $b930-$b932
ClampFormatB93A:
    ld a, [$b93b]                  ; $1002
    cp $ff                         ; $1005
    jr z, L_1029                   ; $1007
    ld a, [$b93b]                  ; $1009
    cp $04                         ; $100c
    jr nc, L_101d                  ; $100e
    cp $03                         ; $1010
    jr c, L_1030                   ; $1012
    ld a, [$b93a]                  ; $1014
    cp $e8                         ; $1017
    jr nc, L_101d                  ; $1019
    jr L_1030                      ; $101b
L_101d:
    ld a, $e7                      ; $101d
    ld [$b93a], a                  ; $101f
    ld a, $03                      ; $1022
    ld [$b93b], a                  ; $1024
    jr L_1030                      ; $1027
L_1029:
    xor a                          ; $1029
    ld [$b93a], a                  ; $102a
    ld [$b93b], a                  ; $102d
L_1030:
    xor a                          ; $1030
    ld [$cccc], a                  ; $1031
    ld a, [$b93a]                  ; $1034
    ld [$ccca], a                  ; $1037
    ld a, [$b93b]                  ; $103a
    ld [$cccb], a                  ; $103d
    call FormatDigitsCcca          ; $1040
    ld a, [$cccf]                  ; $1043
    ld [$b930], a                  ; $1046
    ld a, [$ccd0]                  ; $1049
    ld [$b931], a                  ; $104c
    ld a, [$ccd1]                  ; $104f
    ld [$b932], a                  ; $1052
    ret                            ; $1055

; clamp uang 24-bit $b8ef-$b8f1 maks 99999, mirror $ccca, digit $b928-$b92c
ClampFormatMoney:
    ld a, [$b8f1]                  ; $1056
    cp $ff                         ; $1059
    jr z, L_108d                   ; $105b
    ld a, [$b8f1]                  ; $105d
    cp $02                         ; $1060
    jr nc, L_107c                  ; $1062
    cp $01                         ; $1064
    jr c, L_1097                   ; $1066
    ld a, [$b8f0]                  ; $1068
    cp $87                         ; $106b
    jr nc, L_107c                  ; $106d
    cp $86                         ; $106f
    jr c, L_1097                   ; $1071
    ld a, [$b8ef]                  ; $1073
    cp $a0                         ; $1076
    jr nc, L_107c                  ; $1078
    jr L_1097                      ; $107a
L_107c:
    ld a, $9f                      ; $107c
    ld [$b8ef], a                  ; $107e
    ld a, $86                      ; $1081
    ld [$b8f0], a                  ; $1083
    ld a, $01                      ; $1086
    ld [$b8f1], a                  ; $1088
    jr L_1097                      ; $108b
L_108d:
    xor a                          ; $108d
    ld [$b8ef], a                  ; $108e
    ld [$b8f0], a                  ; $1091
    ld [$b8f1], a                  ; $1094
L_1097:
    ld a, [$b8f1]                  ; $1097
    ld [$cccc], a                  ; $109a
    ld a, [$b8f0]                  ; $109d
    ld [$cccb], a                  ; $10a0
    ld a, [$b8ef]                  ; $10a3
    ld [$ccca], a                  ; $10a6
    call FormatDigitsCcca          ; $10a9
    ld a, [$cccd]                  ; $10ac
    ld [$b928], a                  ; $10af
    ld a, [$ccce]                  ; $10b2
    ld [$b929], a                  ; $10b5
    ld a, [$cccf]                  ; $10b8
    ld [$b92a], a                  ; $10bb
    ld a, [$ccd0]                  ; $10be
    ld [$b92b], a                  ; $10c1
    ld a, [$ccd1]                  ; $10c4
    ld [$b92c], a                  ; $10c7
    ret                            ; $10ca

; digit desimal nilai $b93d/$b93e -> $b933-$b937
FormatB93D:
    ld a, [$b93d]                  ; $10cb
    ld l, a                        ; $10ce
    ld a, [$b93e]                  ; $10cf
    ld h, a                        ; $10d2
    call FormatMoneyDigits         ; $10d3
    ld a, [$cccd]                  ; $10d6
    ld [$b933], a                  ; $10d9
    ld a, [$ccce]                  ; $10dc
    ld [$b934], a                  ; $10df
    ld a, [$cccf]                  ; $10e2
    ld [$b935], a                  ; $10e5
    ld a, [$ccd0]                  ; $10e8
    ld [$b936], a                  ; $10eb
    ld a, [$ccd1]                  ; $10ee
    ld [$b937], a                  ; $10f1
    ret                            ; $10f4

; salin potongan grid area [$b911] bank $11 ke SRAM $a688 (6 baris x 14)
CopyAreaGridChunk:
    ld a, [$4000]                  ; $10f5
    ldh [$ffa4], a                 ; $10f8
    ld a, $11                      ; $10fa
    ld [$2100], a                  ; $10fc
    ld a, [$b911]                  ; $10ff
    cp $00                         ; $1102
    jr z, L_110f                   ; $1104
    cp $01                         ; $1106
    jr z, L_1114                   ; $1108
    ld de, $6881                   ; $110a
    jr L_1119                      ; $110d
L_110f:
    ld de, $6929                   ; $110f
    jr L_1119                      ; $1112
L_1114:
    ld de, $68d5                   ; $1114
    jr L_1119                      ; $1117
L_1119:
    ld a, $0d                      ; $1119
    ld c, $80                      ; $111b
    call Mul8                      ; $111d
    ld bc, $a000                   ; $1120
    add hl, bc                     ; $1123
    ld a, $08                      ; $1124
    add a, l                       ; $1126
    ld l, a                        ; $1127
    ld a, $00                      ; $1128
    adc a, h                       ; $112a
    ld h, a                        ; $112b
    ld c, $06                      ; $112c
L_112e:
    ld b, $0e                      ; $112e
    push hl                        ; $1130
L_1131:
    ld a, [de]                     ; $1131
    inc de                         ; $1132
    ld [hl+], a                    ; $1133
    dec b                          ; $1134
    jr nz, L_1131                  ; $1135
    pop hl                         ; $1137
    push de                        ; $1138
    ld de, $0080                   ; $1139
    add hl, de                     ; $113c
    pop de                         ; $113d
    dec c                          ; $113e
    jr nz, L_112e                  ; $113f
    ldh a, [$ffa4]                 ; $1141
    ld [$2100], a                  ; $1143
    ret                            ; $1146

; nolkan 2 byte pertama 44 baris grid $a0e0 bila penanda $0e
ClearGridColumn:
    ld a, [$b90b]                  ; $1147
    or a                           ; $114a
    ret z                          ; $114b
    ld a, [$a0e0]                  ; $114c
    cp $0e                         ; $114f
    ret nz                         ; $1151
    ld hl, $a0e0                   ; $1152
    ld e, $2c                      ; $1155
L_1157:
    xor a                          ; $1157
    ld [hl+], a                    ; $1158
    ld [hl+], a                    ; $1159
    ld bc, $007e                   ; $115a
    add hl, bc                     ; $115d
    dec e                          ; $115e
    jr nz, L_1157                  ; $115f
    ret                            ; $1161

; uang kerja $ccc2-$ccc4 += bc clamp 99999, [$cbe2] += 1
AddMoneyCcc2:
    push hl                        ; $1162
    push de                        ; $1163
    ld hl, $ccc2                   ; $1164
    ld a, c                        ; $1167
    add a, [hl]                    ; $1168
    ld [hl+], a                    ; $1169
    inc bc                         ; $116a
    ld a, b                        ; $116b
    bit 7, a                       ; $116c
    jr nz, L_1177                  ; $116e
    adc a, [hl]                    ; $1170
    ld [hl+], a                    ; $1171
    jr nc, L_117c                  ; $1172
    inc [hl]                       ; $1174
    jr L_117c                      ; $1175
L_1177:
    adc a, [hl]                    ; $1177
    ld [hl+], a                    ; $1178
    jr c, L_117c                   ; $1179
    dec [hl]                       ; $117b
L_117c:
    ld hl, $cbe2                   ; $117c
    ld bc, $0001                   ; $117f
    call AddBcToMem16              ; $1182
    ld a, [$ccc4]                  ; $1185
    cp $02                         ; $1188
    jr nc, L_11a4                  ; $118a
    cp $01                         ; $118c
    jr c, L_11b3                   ; $118e
    ld a, [$ccc3]                  ; $1190
    cp $87                         ; $1193
    jr nc, L_11a4                  ; $1195
    cp $86                         ; $1197
    jr c, L_11b3                   ; $1199
    ld a, [$ccc2]                  ; $119b
    cp $a0                         ; $119e
    jr nc, L_11a4                  ; $11a0
    jr L_11b3                      ; $11a2
L_11a4:
    ld a, $9f                      ; $11a4
    ld [$ccc2], a                  ; $11a6
    ld a, $86                      ; $11a9
    ld [$ccc3], a                  ; $11ab
    ld a, $01                      ; $11ae
    ld [$ccc4], a                  ; $11b0
L_11b3:
    ld hl, $b93f                   ; $11b3
    call IncCounter24Clamp         ; $11b6
    ld hl, $ba35                   ; $11b9
    call IncCounter24Clamp         ; $11bc
    pop de                         ; $11bf
    pop hl                         ; $11c0
    ret                            ; $11c1

; muat data bank $11 menurut [$b911] ke $d800 ($154 byte)
LoadDataD800A:
    ld a, [$4000]                  ; $11c2
    ldh [$ffa4], a                 ; $11c5
    ld a, $11                      ; $11c7
    ld [$2100], a                  ; $11c9
    ld a, [$b911]                  ; $11cc
    cp $00                         ; $11cf
    jr z, L_11e5                   ; $11d1
    cp $01                         ; $11d3
    jr z, L_11f3                   ; $11d5
    ld hl, $6fa9                   ; $11d7
    ld de, $d800                   ; $11da
    ld bc, $0154                   ; $11dd
    call CopyBytesBC               ; $11e0
    jr L_11ff                      ; $11e3
L_11e5:
    ld hl, $7251                   ; $11e5
    ld de, $d800                   ; $11e8
    ld bc, $0154                   ; $11eb
    call CopyBytesBC               ; $11ee
    jr L_11ff                      ; $11f1
L_11f3:
    ld hl, $70fd                   ; $11f3
    ld de, $d800                   ; $11f6
    ld bc, $0154                   ; $11f9
    call CopyBytesBC               ; $11fc
L_11ff:
    ldh a, [$ffa4]                 ; $11ff
    ld [$2100], a                  ; $1201
    ret                            ; $1204

; muat data bank $11 $73a5 ke $d800 ($198 byte)
LoadDataD800B:
    ld a, [$4000]                  ; $1205
    ldh [$ffa4], a                 ; $1208
    ld a, $11                      ; $120a
    ld [$2100], a                  ; $120c
    ld hl, $73a5                   ; $120f
    ld de, $d800                   ; $1212
    ld bc, $0198                   ; $1215
    call CopyBytesBC               ; $1218
    ldh a, [$ffa4]                 ; $121b
    ld [$2100], a                  ; $121d
    ret                            ; $1220

; muat data bank $11 $753d ke $d800
LoadDataD800C:
    ld a, [$4000]                  ; $1221
    ldh [$ffa4], a                 ; $1224
    ld a, $11                      ; $1226
    ld [$2100], a                  ; $1228
    ld hl, $753d                   ; $122b
    ld de, $d800                   ; $122e
    ld bc, $0154                   ; $1231
    call CopyBytesBC               ; $1234
    ldh a, [$ffa4]                 ; $1237
    ld [$2100], a                  ; $1239
    ret                            ; $123c

; muat data bank $11 $76b3 ke $d800
LoadDataD800D:
    ld a, [$4000]                  ; $123d
    ldh [$ffa4], a                 ; $1240
    ld a, $11                      ; $1242
    ld [$2100], a                  ; $1244
    ld hl, $76b3                   ; $1247
    ld de, $d800                   ; $124a
    ld bc, $0154                   ; $124d
    call CopyBytesBC               ; $1250
    ldh a, [$ffa4]                 ; $1253
    ld [$2100], a                  ; $1255
    ret                            ; $1258

; muat data bank $2f $7954 ke $d800
LoadDataD800E:
    ld a, [$4000]                  ; $1259
    ldh [$ffa4], a                 ; $125c
    ld a, $2f                      ; $125e
    ld [$2100], a                  ; $1260
    ld hl, $7954                   ; $1263
    ld de, $d800                   ; $1266
    ld bc, $0176                   ; $1269
    call CopyBytesBC               ; $126c
    ldh a, [$ffa4]                 ; $126f
    ld [$2100], a                  ; $1271
    ret                            ; $1274

; muat data bank $2f $704c ke $d800
LoadDataD800F:
    ld a, [$4000]                  ; $1275
    ldh [$ffa4], a                 ; $1278
    ld a, $2f                      ; $127a
    ld [$2100], a                  ; $127c
    ld hl, $704c                   ; $127f
    ld de, $d800                   ; $1282
    ld bc, $01fe                   ; $1285
    call CopyBytesBC               ; $1288
    ldh a, [$ffa4]                 ; $128b
    ld [$2100], a                  ; $128d
    ret                            ; $1290

; muat data bank $2f $724a ke $d800
LoadDataD800G:
    ld a, [$4000]                  ; $1291
    ldh [$ffa4], a                 ; $1294
    ld a, $2f                      ; $1296
    ld [$2100], a                  ; $1298
    ld hl, $724a                   ; $129b
    ld de, $d800                   ; $129e
    ld bc, $0132                   ; $12a1
    call CopyBytesBC               ; $12a4
    ldh a, [$ffa4]                 ; $12a7
    ld [$2100], a                  ; $12a9
    ret                            ; $12ac

; muat data bank $2f $737c ke $d800
LoadDataD800H:
    ld a, [$4000]                  ; $12ad
    ldh [$ffa4], a                 ; $12b0
    ld a, $2f                      ; $12b2
    ld [$2100], a                  ; $12b4
    ld hl, $737c                   ; $12b7
    ld de, $d800                   ; $12ba
    ld bc, $01dc                   ; $12bd
    call CopyBytesBC               ; $12c0
    ldh a, [$ffa4]                 ; $12c3
    ld [$2100], a                  ; $12c5
    ret                            ; $12c8

; muat data bank $2f $7558 ke $d800
LoadDataD800I:
    ld a, [$4000]                  ; $12c9
    ldh [$ffa4], a                 ; $12cc
    ld a, $2f                      ; $12ce
    ld [$2100], a                  ; $12d0
    ld hl, $7558                   ; $12d3
    ld de, $d800                   ; $12d6
    ld bc, $01fe                   ; $12d9
    call CopyBytesBC               ; $12dc
    ldh a, [$ffa4]                 ; $12df
    ld [$2100], a                  ; $12e1
    ret                            ; $12e4

; muat data bank $2f $7756 ke $d800
LoadDataD800J:
    ld a, [$4000]                  ; $12e5
    ldh [$ffa4], a                 ; $12e8
    ld a, $2f                      ; $12ea
    ld [$2100], a                  ; $12ec
    ld hl, $7756                   ; $12ef
    ld de, $d800                   ; $12f2
    ld bc, $01fe                   ; $12f5
    call CopyBytesBC               ; $12f8
    ldh a, [$ffa4]                 ; $12fb
    ld [$2100], a                  ; $12fd
    ret                            ; $1300

; isi grid peta SRAM $a000-$b87f dari bank $11 (4 strip, 49 baris, stride $80)
InitFarmGridSram:
    ld a, [$4000]                  ; $1301
    ldh [$ffa4], a                 ; $1304
    ld a, $11                      ; $1306
    ld [$2100], a                  ; $1308
    ld hl, $a000                   ; $130b
    ld de, $5001                   ; $130e
    ld b, $31                      ; $1311
L_1313:
    push hl                        ; $1313
    ld c, $10                      ; $1314
L_1316:
    ld a, [de]                     ; $1316
    inc de                         ; $1317
    ld [hl+], a                    ; $1318
    ld a, [de]                     ; $1319
    inc de                         ; $131a
    ld [hl+], a                    ; $131b
    dec c                          ; $131c
    jr nz, L_1316                  ; $131d
    pop hl                         ; $131f
    ld a, $80                      ; $1320
    add a, l                       ; $1322
    ld l, a                        ; $1323
    ld a, $00                      ; $1324
    adc a, h                       ; $1326
    ld h, a                        ; $1327
    dec b                          ; $1328
    jr nz, L_1313                  ; $1329
    ld hl, $a020                   ; $132b
    ld de, $5621                   ; $132e
    ld b, $31                      ; $1331
L_1333:
    push hl                        ; $1333
    ld c, $10                      ; $1334
L_1336:
    ld a, [de]                     ; $1336
    inc de                         ; $1337
    ld [hl+], a                    ; $1338
    ld a, [de]                     ; $1339
    inc de                         ; $133a
    ld [hl+], a                    ; $133b
    dec c                          ; $133c
    jr nz, L_1336                  ; $133d
    pop hl                         ; $133f
    ld a, $80                      ; $1340
    add a, l                       ; $1342
    ld l, a                        ; $1343
    ld a, $00                      ; $1344
    adc a, h                       ; $1346
    ld h, a                        ; $1347
    dec b                          ; $1348
    jr nz, L_1333                  ; $1349
    ld hl, $a040                   ; $134b
    ld de, $5c41                   ; $134e
    ld b, $31                      ; $1351
L_1353:
    push hl                        ; $1353
    ld c, $10                      ; $1354
L_1356:
    ld a, [de]                     ; $1356
    inc de                         ; $1357
    ld [hl+], a                    ; $1358
    ld a, [de]                     ; $1359
    inc de                         ; $135a
    ld [hl+], a                    ; $135b
    dec c                          ; $135c
    jr nz, L_1356                  ; $135d
    pop hl                         ; $135f
    ld a, $80                      ; $1360
    add a, l                       ; $1362
    ld l, a                        ; $1363
    ld a, $00                      ; $1364
    adc a, h                       ; $1366
    ld h, a                        ; $1367
    dec b                          ; $1368
    jr nz, L_1353                  ; $1369
    ld hl, $a060                   ; $136b
    ld de, $6261                   ; $136e
    ld b, $31                      ; $1371
L_1373:
    push hl                        ; $1373
    ld c, $10                      ; $1374
L_1376:
    ld a, [de]                     ; $1376
    inc de                         ; $1377
    ld [hl+], a                    ; $1378
    ld a, [de]                     ; $1379
    inc de                         ; $137a
    ld [hl+], a                    ; $137b
    dec c                          ; $137c
    jr nz, L_1376                  ; $137d
    pop hl                         ; $137f
    ld a, $80                      ; $1380
    add a, l                       ; $1382
    ld l, a                        ; $1383
    ld a, $00                      ; $1384
    adc a, h                       ; $1386
    ld h, a                        ; $1387
    dec b                          ; $1388
    jr nz, L_1373                  ; $1389
    ldh a, [$ffa4]                 ; $138b
    ld [$2100], a                  ; $138d
    ret                            ; $1390

; gambar tile peta 2x2 dari tabel bank $11 menurut bit atas record
DrawMapTile2x2:
    push hl                        ; $1391
    push de                        ; $1392
    push bc                        ; $1393
    ld a, [hl+]                    ; $1394
    ld b, [hl]                     ; $1395
    ld l, a                        ; $1396
    ld h, $00                      ; $1397
    add hl, hl                     ; $1399
    add hl, hl                     ; $139a
    ld a, [$4000]                  ; $139b
    ldh [$ffa4], a                 ; $139e
    ld a, $11                      ; $13a0
    ld [$2100], a                  ; $13a2
    ld a, b                        ; $13a5
    and $c0                        ; $13a6
    cp $80                         ; $13a8
    jr z, L_13b2                   ; $13aa
    cp $40                         ; $13ac
    jr z, L_13b7                   ; $13ae
    jr L_13bc                      ; $13b0
L_13b2:
    ld bc, $694d                   ; $13b2
    jr L_13bf                      ; $13b5
L_13b7:
    ld bc, $6ba9                   ; $13b7
    jr L_13bf                      ; $13ba
L_13bc:
    ld bc, $697d                   ; $13bc
L_13bf:
    add hl, bc                     ; $13bf
    ld a, [hl+]                    ; $13c0
    ld [de], a                     ; $13c1
    call WriteCgbAttrFromTile      ; $13c2
    inc de                         ; $13c5
    ld a, [hl+]                    ; $13c6
    ld [de], a                     ; $13c7
    call WriteCgbAttrFromTile      ; $13c8
    ld a, $1f                      ; $13cb
    add a, e                       ; $13cd
    ld e, a                        ; $13ce
    ld a, $00                      ; $13cf
    adc a, d                       ; $13d1
    ld d, a                        ; $13d2
    ld a, [hl+]                    ; $13d3
    ld [de], a                     ; $13d4
    call WriteCgbAttrFromTile      ; $13d5
    inc de                         ; $13d8
    ld a, [hl+]                    ; $13d9
    ld [de], a                     ; $13da
    call WriteCgbAttrFromTile      ; $13db
    ldh a, [$ffa4]                 ; $13de
    ld [$2100], a                  ; $13e0
    pop bc                         ; $13e3
    pop de                         ; $13e4
    pop hl                         ; $13e5
    ret                            ; $13e6

; varian DrawMapTile2x2, kursor $cb1d maju $40
DrawMapTile2x2Down:
    push hl                        ; $13e7
    push bc                        ; $13e8
    ld a, [hl+]                    ; $13e9
    ld b, [hl]                     ; $13ea
    ld l, a                        ; $13eb
    ld h, $00                      ; $13ec
    add hl, hl                     ; $13ee
    add hl, hl                     ; $13ef
    ld a, [$4000]                  ; $13f0
    ldh [$ffa4], a                 ; $13f3
    ld a, $11                      ; $13f5
    ld [$2100], a                  ; $13f7
    ld a, b                        ; $13fa
    and $c0                        ; $13fb
    cp $80                         ; $13fd
    jr z, L_1407                   ; $13ff
    cp $40                         ; $1401
    jr z, L_140c                   ; $1403
    jr L_1411                      ; $1405
L_1407:
    ld bc, $694d                   ; $1407
    jr L_1414                      ; $140a
L_140c:
    ld bc, $6ba9                   ; $140c
    jr L_1414                      ; $140f
L_1411:
    ld bc, $697d                   ; $1411
L_1414:
    add hl, bc                     ; $1414
    ld a, [$cb1d]                  ; $1415
    ld e, a                        ; $1418
    ld a, [$cb1e]                  ; $1419
    ld d, a                        ; $141c
    push de                        ; $141d
L_141e:
    ldh a, [$ff41]                 ; $141e
    and $02                        ; $1420
    jr nz, L_141e                  ; $1422
    ld a, [hl+]                    ; $1424
    ld [de], a                     ; $1425
    call WriteCgbAttrFromTile      ; $1426
    inc de                         ; $1429
L_142a:
    ldh a, [$ff41]                 ; $142a
    and $02                        ; $142c
    jr nz, L_142a                  ; $142e
    ld a, [hl+]                    ; $1430
    ld [de], a                     ; $1431
    call WriteCgbAttrFromTile      ; $1432
    ld a, $1f                      ; $1435
    add a, e                       ; $1437
    ld e, a                        ; $1438
    ld a, $00                      ; $1439
    adc a, d                       ; $143b
    ld d, a                        ; $143c
L_143d:
    ldh a, [$ff41]                 ; $143d
    and $02                        ; $143f
    jr nz, L_143d                  ; $1441
    ld a, [hl+]                    ; $1443
    ld [de], a                     ; $1444
    call WriteCgbAttrFromTile      ; $1445
    inc de                         ; $1448
L_1449:
    ldh a, [$ff41]                 ; $1449
    and $02                        ; $144b
    jr nz, L_1449                  ; $144d
    ld a, [hl+]                    ; $144f
    ld [de], a                     ; $1450
    call WriteCgbAttrFromTile      ; $1451
    pop hl                         ; $1454
    ld de, $0040                   ; $1455
    add hl, de                     ; $1458
    ld a, h                        ; $1459
    cp $9c                         ; $145a
    jr nz, L_1461                  ; $145c
    sub $04                        ; $145e
    ld h, a                        ; $1460
L_1461:
    ld a, l                        ; $1461
    ld [$cb1d], a                  ; $1462
    ld a, h                        ; $1465
    ld [$cb1e], a                  ; $1466
    ldh a, [$ffa4]                 ; $1469
    ld [$2100], a                  ; $146b
    pop bc                         ; $146e
    pop hl                         ; $146f
    ret                            ; $1470

; varian DrawMapTile2x2, kursor $cb1d maju 2 kolom
DrawMapTile2x2Right:
    push hl                        ; $1471
    push bc                        ; $1472
    ld a, [hl+]                    ; $1473
    ld b, [hl]                     ; $1474
    ld l, a                        ; $1475
    ld h, $00                      ; $1476
    add hl, hl                     ; $1478
    add hl, hl                     ; $1479
    ld a, [$4000]                  ; $147a
    ldh [$ffa4], a                 ; $147d
    ld a, $11                      ; $147f
    ld [$2100], a                  ; $1481
    ld a, b                        ; $1484
    and $c0                        ; $1485
    cp $80                         ; $1487
    jr z, L_1491                   ; $1489
    cp $40                         ; $148b
    jr z, L_1496                   ; $148d
    jr L_149b                      ; $148f
L_1491:
    ld bc, $694d                   ; $1491
    jr L_149e                      ; $1494
L_1496:
    ld bc, $6ba9                   ; $1496
    jr L_149e                      ; $1499
L_149b:
    ld bc, $697d                   ; $149b
L_149e:
    add hl, bc                     ; $149e
    ld a, [$cb1d]                  ; $149f
    ld e, a                        ; $14a2
    ld a, [$cb1e]                  ; $14a3
    ld d, a                        ; $14a6
    push de                        ; $14a7
L_14a8:
    ldh a, [$ff41]                 ; $14a8
    and $02                        ; $14aa
    jr nz, L_14a8                  ; $14ac
    ld a, [hl+]                    ; $14ae
    ld [de], a                     ; $14af
    call WriteCgbAttrFromTile      ; $14b0
    inc de                         ; $14b3
L_14b4:
    ldh a, [$ff41]                 ; $14b4
    and $02                        ; $14b6
    jr nz, L_14b4                  ; $14b8
    ld a, [hl+]                    ; $14ba
    ld [de], a                     ; $14bb
    call WriteCgbAttrFromTile      ; $14bc
    ld a, $1f                      ; $14bf
    add a, e                       ; $14c1
    ld e, a                        ; $14c2
    ld a, $00                      ; $14c3
    adc a, d                       ; $14c5
    ld d, a                        ; $14c6
L_14c7:
    ldh a, [$ff41]                 ; $14c7
    and $02                        ; $14c9
    jr nz, L_14c7                  ; $14cb
    ld a, [hl+]                    ; $14cd
    ld [de], a                     ; $14ce
    call WriteCgbAttrFromTile      ; $14cf
    inc de                         ; $14d2
L_14d3:
    ldh a, [$ff41]                 ; $14d3
    and $02                        ; $14d5
    jr nz, L_14d3                  ; $14d7
    ld a, [hl+]                    ; $14d9
    ld [de], a                     ; $14da
    call WriteCgbAttrFromTile      ; $14db
    pop hl                         ; $14de
    ld a, l                        ; $14df
    ld b, a                        ; $14e0
    inc a                          ; $14e1
    inc a                          ; $14e2
    and $1f                        ; $14e3
    ld c, a                        ; $14e5
    ld a, b                        ; $14e6
    and $e0                        ; $14e7
    or c                           ; $14e9
    ld [$cb1d], a                  ; $14ea
    ld a, h                        ; $14ed
    ld [$cb1e], a                  ; $14ee
    ldh a, [$ffa4]                 ; $14f1
    ld [$2100], a                  ; $14f3
    pop bc                         ; $14f6
    pop hl                         ; $14f7
    ret                            ; $14f8

SECTION "readable_14f9", ROM0[$14f9]

; far-call $50c9 bank 5
FarCallBank5_50C9:
    ld hl, $50c9                   ; $14f9
    ld a, $05                      ; $14fc
    call FarCall                   ; $14fe
    ret                            ; $1501

; far-call $51a7 bank 5
FarCallBank5_51A7:
    ld hl, $51a7                   ; $1502
    ld a, $05                      ; $1505
    call FarCall                   ; $1507
    ret                            ; $150a

; far-call $52f7 bank 5
FarCallBank5_52F7:
    ld hl, $52f7                   ; $150b
    ld a, $05                      ; $150e
    call FarCall                   ; $1510
    ret                            ; $1513

; far-call $53e2 bank 5
FarCallBank5_53E2:
    ld hl, $53e2                   ; $1514
    ld a, $05                      ; $1517
    call FarCall                   ; $1519
    ret                            ; $151c

; animasi pemain [$c602]=a bila berubah, reset frame
SetPlayerAnim:
    ld hl, $c602                   ; $151d
    cp [hl]                        ; $1520
    ret z                          ; $1521
    ld [hl+], a                    ; $1522
    ld a, $ff                      ; $1523
    ld [hl+], a                    ; $1525
    inc hl                         ; $1526
    xor a                          ; $1527
    ld [hl], a                     ; $1528
    ret                            ; $1529

; animasi entitas $c800 = a, aktifkan entitas
SetEntityC800Anim:
    ld b, a                        ; $152a
    ld a, [$c800]                  ; $152b
    cp $00                         ; $152e
    jr z, L_154d                   ; $1530
    ld a, b                        ; $1532
    ld hl, $c802                   ; $1533
    cp [hl]                        ; $1536
    ret z                          ; $1537
    ld [hl+], a                    ; $1538
    ld a, $ff                      ; $1539
    ld [hl+], a                    ; $153b
    inc hl                         ; $153c
    xor a                          ; $153d
    ld [hl], a                     ; $153e
    ld [$c810], a                  ; $153f
    ld a, $01                      ; $1542
    ld [$c80e], a                  ; $1544
    ld a, $0b                      ; $1547
    ld [$c801], a                  ; $1549
    ret                            ; $154c
L_154d:
    ld a, b                        ; $154d
    ld hl, $c802                   ; $154e
    ld [hl+], a                    ; $1551
    ld a, $ff                      ; $1552
    ld [hl+], a                    ; $1554
    inc hl                         ; $1555
    xor a                          ; $1556
    ld [hl], a                     ; $1557
    ld [$c810], a                  ; $1558
    ld a, $01                      ; $155b
    ld [$c800], a                  ; $155d
    ld a, $01                      ; $1560
    ld [$c80e], a                  ; $1562
    ld a, $0b                      ; $1565
    ld [$c801], a                  ; $1567
    ret                            ; $156a

; animasi entitas $c820 = a-4, aktifkan entitas
SetEntityC820Anim:
    sub $04                        ; $156b
    ld b, a                        ; $156d
    ld a, [$c820]                  ; $156e
    cp $00                         ; $1571
    jr z, L_1590                   ; $1573
    ld a, b                        ; $1575
    ld hl, $c822                   ; $1576
    cp [hl]                        ; $1579
    ret z                          ; $157a
    ld [hl+], a                    ; $157b
    ld a, $ff                      ; $157c
    ld [hl+], a                    ; $157e
    inc hl                         ; $157f
    xor a                          ; $1580
    ld [hl], a                     ; $1581
    ld [$c830], a                  ; $1582
    ld a, $01                      ; $1585
    ld [$c82e], a                  ; $1587
    ld a, $09                      ; $158a
    ld [$c821], a                  ; $158c
    ret                            ; $158f
L_1590:
    ld a, b                        ; $1590
    ld hl, $c822                   ; $1591
    ld [hl+], a                    ; $1594
    ld a, $ff                      ; $1595
    ld [hl+], a                    ; $1597
    inc hl                         ; $1598
    xor a                          ; $1599
    ld [hl], a                     ; $159a
    ld [$c830], a                  ; $159b
    ld a, $01                      ; $159e
    ld [$c820], a                  ; $15a0
    ld a, $01                      ; $15a3
    ld [$c82e], a                  ; $15a5
    ld a, $09                      ; $15a8
    ld [$c821], a                  ; $15aa
    ret                            ; $15ad

; animasi entitas $c760 = a (varian A)
SetEntityC760AnimA:
    ld hl, $c762                   ; $15ae
    ld [hl+], a                    ; $15b1
    ld a, $ff                      ; $15b2
    ld [hl+], a                    ; $15b4
    inc hl                         ; $15b5
    xor a                          ; $15b6
    ld [hl], a                     ; $15b7
    ld hl, $c760                   ; $15b8
    ld a, $01                      ; $15bb
    ld [hl+], a                    ; $15bd
    ld a, $0a                      ; $15be
    ld [hl+], a                    ; $15c0
    ld a, $01                      ; $15c1
    ld [$c76e], a                  ; $15c3
    xor a                          ; $15c6
    ld [$c770], a                  ; $15c7
    ret                            ; $15ca

; animasi entitas $c760 = a (varian B)
SetEntityC760AnimB:
    ld hl, $c762                   ; $15cb
    ld [hl+], a                    ; $15ce
    ld a, $ff                      ; $15cf
    ld [hl+], a                    ; $15d1
    inc hl                         ; $15d2
    xor a                          ; $15d3
    ld [hl], a                     ; $15d4
    ld hl, $c760                   ; $15d5
    ld a, $01                      ; $15d8
    ld [hl+], a                    ; $15da
    ld a, $0a                      ; $15db
    ld [hl+], a                    ; $15dd
    ld a, $01                      ; $15de
    ld [$c76e], a                  ; $15e0
    ret                            ; $15e3

; animasi entitas $c760 = a (varian C, timer $18)
SetEntityC760AnimC:
    ld hl, $c762                   ; $15e4
    ld [hl+], a                    ; $15e7
    ld a, $ff                      ; $15e8
    ld [hl+], a                    ; $15ea
    inc hl                         ; $15eb
    xor a                          ; $15ec
    ld [hl], a                     ; $15ed
    ld hl, $c760                   ; $15ee
    ld a, $01                      ; $15f1
    ld [hl+], a                    ; $15f3
    ld a, $18                      ; $15f4
    ld [hl+], a                    ; $15f6
    ld a, $01                      ; $15f7
    ld [$c76e], a                  ; $15f9
    ret                            ; $15fc

; animasi $c780 = a + bonus tahap kuda [$b8ea] (2:+12, 3:+24; koreksi tahap 3: bukan level alat)
SetEntityC780AnimTool:
    ld b, a                        ; $15fd
    ld a, [$b8ea]                  ; $15fe
    cp $02                         ; $1601
    jr z, L_160c                   ; $1603
    cp $03                         ; $1605
    jr z, L_1611                   ; $1607
    ld a, b                        ; $1609
    jr L_1614                      ; $160a
L_160c:
    ld a, b                        ; $160c
    add a, $0c                     ; $160d
    jr L_1614                      ; $160f
L_1611:
    ld a, b                        ; $1611
    add a, $18                     ; $1612
L_1614:
    ld hl, $c782                   ; $1614
    cp [hl]                        ; $1617
    ret z                          ; $1618
    ld [hl+], a                    ; $1619
    ld a, $00                      ; $161a
    ld [hl+], a                    ; $161c
    ld [hl+], a                    ; $161d
    ld a, $08                      ; $161e
    ld [hl], a                     ; $1620
    ret                            ; $1621

; animasi $c7a0 = a (+$40 bila mode != 2)
SetEntityC7A0AnimA:
    push af                        ; $1622
    ld a, [$c0a7]                  ; $1623
    cp $02                         ; $1626
    jr z, L_162e                   ; $1628
    pop af                         ; $162a
    add a, $40                     ; $162b
    push af                        ; $162d
L_162e:
    pop af                         ; $162e
    ld hl, $c7a2                   ; $162f
    cp [hl]                        ; $1632
    ret z                          ; $1633
    ld [hl+], a                    ; $1634
    ld a, $00                      ; $1635
    ld [hl+], a                    ; $1637
    ld [hl+], a                    ; $1638
    ld a, $08                      ; $1639
    ld [hl], a                     ; $163b
    ret                            ; $163c

; duplikat SetEntityC7A0AnimA
SetEntityC7A0AnimB:
    push af                        ; $163d
    ld a, [$c0a7]                  ; $163e
    cp $02                         ; $1641
    jr z, L_1649                   ; $1643
    pop af                         ; $1645
    add a, $40                     ; $1646
    push af                        ; $1648
L_1649:
    pop af                         ; $1649
    ld hl, $c7a2                   ; $164a
    cp [hl]                        ; $164d
    ret z                          ; $164e
    ld [hl+], a                    ; $164f
    ld a, $00                      ; $1650
    ld [hl+], a                    ; $1652
    ld [hl+], a                    ; $1653
    ld a, $08                      ; $1654
    ld [hl], a                     ; $1656
    ret                            ; $1657

; rst $08: handler indeks a dari tabel inline sesudahnya (bank 6/7)
DispatchBank6Table:
    rst $08                        ; $1658
    db $e4, $55, $06, $30, $56, $06, $77, $56, $06, $9e, $56, $06 ; $1659 data/tabel
    db $a7, $56, $06, $ce, $56, $06, $d7, $56, $06, $e0, $56, $06 ; $1665 data/tabel
    db $e9, $56, $06, $f2, $56, $06, $fb, $56, $06, $04, $57, $06 ; $1671 data/tabel
    db $0d, $57, $06, $16, $57, $06, $1f, $57, $06, $28, $57, $06 ; $167d data/tabel
    db $31, $57, $06, $3a, $57, $06, $43, $57, $06, $4c, $57, $06 ; $1689 data/tabel
    db $55, $57, $06, $5e, $57, $06, $67, $57, $06, $70, $57, $06 ; $1695 data/tabel
    db $79, $57, $06, $82, $57, $06, $8b, $57, $06, $8b, $57, $06 ; $16a1 data/tabel
    db $8b, $57, $06, $8b, $57, $06, $8b, $57, $06, $8b, $57, $06 ; $16ad data/tabel
    db $8b, $57, $06, $94, $57, $06, $9d, $57, $06, $a3, $57, $06 ; $16b9 data/tabel
    db $a9, $57, $06, $af, $57, $06, $b5, $57, $06, $bb, $57, $06 ; $16c5 data/tabel

; simpan a ke [$b93c], rst $08 tabel handler pesan/aksi
DispatchStoreB93C:
    ld [$b93c], a                  ; $16d1
    push hl                        ; $16d4
    push af                        ; $16d5
    ld l, $8e                      ; $16d6
    ld h, $6f                      ; $16d8
    ld a, $20                      ; $16da
    call FarCall                   ; $16dc
    pop af                         ; $16df
    pop hl                         ; $16e0
    ld a, [$b93c]                  ; $16e1
    rst $08                        ; $16e4
    db $c1, $57, $06, $ed, $57, $06, $19, $58, $06, $45, $58, $06 ; $16e5 data/tabel
    db $71, $58, $06, $9d, $58, $06, $c9, $58, $06, $f5, $58, $06 ; $16f1 data/tabel
    db $21, $59, $06, $4d, $59, $06, $79, $59, $06, $a5, $59, $06 ; $16fd data/tabel
    db $d1, $59, $06, $fd, $59, $06, $29, $5a, $06, $55, $5a, $06 ; $1709 data/tabel
    db $8c, $5a, $06, $b8, $5a, $06, $e4, $5a, $06, $10, $5b, $06 ; $1715 data/tabel
    db $3c, $5b, $06, $68, $5b, $06, $94, $5b, $06, $c0, $5b, $06 ; $1721 data/tabel
    db $17, $5c, $06, $52, $5c, $06, $8d, $5c, $06, $c4, $5c, $06 ; $172d data/tabel
    db $fb, $5c, $06, $f7, $5d, $06, $75, $5e, $06, $f3, $5e, $06 ; $1739 data/tabel
    db $2a, $5f, $06, $a8, $5f, $06, $df, $5f, $06, $5d, $60, $06 ; $1745 data/tabel
    db $94, $60, $06, $12, $61, $06, $49, $61, $06, $c7, $61, $06 ; $1751 data/tabel
    db $fe, $61, $06, $7c, $62, $06, $b7, $62, $06, $35, $63, $06 ; $175d data/tabel
    db $b9, $63, $06, $4c, $64, $06, $4d, $64, $06, $4e, $64, $06 ; $1769 data/tabel
    db $4f, $64, $06, $cd, $64, $06, $4b, $65, $06, $c4, $65, $06 ; $1775 data/tabel
    db $42, $66, $06, $c0, $66, $06, $44, $67, $06, $87, $67, $06 ; $1781 data/tabel
    db $02, $68, $06, $03, $68, $06, $04, $68, $06, $05, $68, $06 ; $178d data/tabel
    db $06, $68, $06, $3d, $68, $06, $bb, $68, $06, $f2, $68, $06 ; $1799 data/tabel
    db $29, $69, $06, $60, $69, $06, $db, $69, $06, $06, $6a, $06 ; $17a5 data/tabel
    db $31, $6a, $06, $5c, $6a, $06, $5c, $6a, $06, $5c, $6a, $06 ; $17b1 data/tabel
    db $87, $6a, $06, $be, $6a, $06, $3c, $6b, $06, $3d, $6b, $06 ; $17bd data/tabel
    db $3e, $6b, $06, $b9, $6b, $06, $34, $6c, $06, $60, $6c, $06 ; $17c9 data/tabel
    db $8c, $6c, $06, $b8, $6c, $06, $e4, $6c, $06, $16, $6d, $06 ; $17d5 data/tabel
    db $42, $6d, $06, $6e, $6d, $06, $9a, $6d, $06, $15, $6e, $06 ; $17e1 data/tabel
    db $90, $6e, $06, $91, $6e, $06, $cb, $6e, $06, $47, $6f, $06 ; $17ed data/tabel
    db $c5, $6f, $06, $43, $70, $06, $c1, $70, $06, $3f, $71, $06 ; $17f9 data/tabel
    db $bd, $71, $06, $3b, $72, $06, $67, $72, $06, $93, $72, $06 ; $1805 data/tabel
    db $bf, $72, $06, $eb, $72, $06, $17, $73, $06, $79, $5d, $06 ; $1811 data/tabel
    db $43, $73, $06, $43, $73, $06, $7a, $73, $06, $b1, $73, $06 ; $181d data/tabel
    db $e8, $73, $06, $1f, $74, $06, $9d, $74, $06, $1b, $75, $06 ; $1829 data/tabel
    db $99, $75, $06, $17, $76, $06, $4e, $76, $06, $cc, $76, $06 ; $1835 data/tabel
    db $03, $77, $06, $3a, $77, $06, $18, $78, $12, $48, $78, $12 ; $1841 data/tabel
    db $78, $78, $12 ; $184d data/tabel

SECTION "readable_1ae6", ROM0[$1ae6]

; stamina [$b8ed] += b, clamp maks [$b8ee] (bukti $b8ee = stamina maks)
AddStamina:
    ld a, [$b8ed]                  ; $1ae6
    add a, b                       ; $1ae9
    jr c, L_1af7                   ; $1aea
    ld [$b8ed], a                  ; $1aec
    ld b, a                        ; $1aef
    ld a, [$b8ee]                  ; $1af0
    cp b                           ; $1af3
    jr c, L_1af7                   ; $1af4
    ret                            ; $1af6
L_1af7:
    ld a, [$b8ee]                  ; $1af7
    ld [$b8ed], a                  ; $1afa
    ret                            ; $1afd

; makan [$cb8d]: 1->+30, 3->+20, 5->+10 stamina
MealStamina:
    ld a, [$cb8d]                  ; $1afe
    cp $01                         ; $1b01
    jr z, L_1b0e                   ; $1b03
    cp $03                         ; $1b05
    jr z, L_1b14                   ; $1b07
    cp $05                         ; $1b09
    jr z, L_1b1a                   ; $1b0b
    ret                            ; $1b0d
L_1b0e:
    ld b, $1e                      ; $1b0e
    call AddStamina                ; $1b10
    ret                            ; $1b13
L_1b14:
    ld b, $14                      ; $1b14
    call AddStamina                ; $1b16
    ret                            ; $1b19
L_1b1a:
    ld b, $0a                      ; $1b1a
    call AddStamina                ; $1b1c
    ret                            ; $1b1f
    db $0b, $0c, $0d, $0e, $13, $14, $16, $15, $00, $08, $09, $0a ; $1b20 data/tabel
    db $12, $12, $52, $01, $02, $03, $04, $05, $06, $07, $4e, $4f ; $1b2c data/tabel
    db $50, $51, $53, $54, $55, $10, $11, $12, $22, $1c, $24, $25 ; $1b38 data/tabel
    db $1e, $af, $af, $af, $af, $af, $af, $af, $af, $07, $28, $1e ; $1b44 data/tabel
    db $af, $af, $af, $af, $af, $af, $af, $af, $af, $af, $af, $07 ; $1b50 data/tabel
    db $1a, $26, $26, $1e, $2b, $af, $af, $af, $af, $af, $af, $af ; $1b5c data/tabel
    db $af, $00, $31, $af, $af, $af, $af, $af, $af, $af, $af, $af ; $1b68 data/tabel
    db $af, $af, $af, $12, $2e, $29, $1e, $2b, $af, $12, $22, $1c ; $1b74 data/tabel
    db $24, $25, $1e, $af, $af, $12, $2e, $29, $1e, $2b, $af, $07 ; $1b80 data/tabel
    db $28, $1e, $af, $af, $af, $af, $af, $12, $2e, $29, $1e, $2b ; $1b8c data/tabel
    db $af, $07, $1a, $26, $26, $1e, $2b, $af, $af, $12, $2e, $29 ; $1b98 data/tabel
    db $1e, $2b, $af, $00, $31, $af, $af, $af, $af, $af, $af, $02 ; $1ba4 data/tabel
    db $28, $30, $af, $0c, $1e, $1d, $22, $1c, $22, $27, $1e, $af ; $1bb0 data/tabel
    db $af, $0c, $22, $25, $24, $1e, $2b, $af, $af, $af, $af, $af ; $1bbc data/tabel
    db $af, $af, $af, $01, $2b, $2e, $2c, $21, $af, $af, $af, $af ; $1bc8 data/tabel
    db $af, $af, $af, $af, $af, $16, $1a, $2d, $1e, $2b, $af, $02 ; $1bd4 data/tabel
    db $1a, $27, $4c, $af, $af, $af, $af, $12, $29, $2b, $22, $27 ; $1be0 data/tabel
    db $24, $25, $1e, $2b, $af, $af, $af, $af, $af, $12, $29, $2b ; $1bec data/tabel
    db $22, $27, $24, $25, $1e, $2b, $af, $af, $af, $af, $af, $0f ; $1bf8 data/tabel
    db $4c, $0c, $1e, $1d, $22, $1c, $22, $27, $1e, $af, $af, $af ; $1c04 data/tabel
    db $af, $0c, $4c, $0f, $28, $2d, $22, $28, $27, $af, $af, $af ; $1c10 data/tabel
    db $af, $af, $af, $02, $28, $30, $af, $01, $1e, $25, $25, $af ; $1c1c data/tabel
    db $af, $af, $af, $af, $af, $06, $2b, $1a, $2c, $2c, $af, $12 ; $1c28 data/tabel
    db $1e, $1e, $1d, $2c, $af, $af, $af, $13, $2e, $2b, $27, $22 ; $1c34 data/tabel
    db $29, $af, $12, $1e, $1e, $1d, $2c, $af, $af, $0f, $28, $2d ; $1c40 data/tabel
    db $1a, $2d, $28, $af, $12, $1e, $1e, $1d, $2c, $af, $af, $13 ; $1c4c data/tabel
    db $28, $26, $1a, $2d, $28, $af, $12, $1e, $1e, $1d, $2c, $af ; $1c58 data/tabel
    db $af, $02, $28, $2b, $27, $af, $12, $1e, $1e, $1d, $2c, $af ; $1c64 data/tabel
    db $af, $af, $af, $04, $20, $20, $29, $25, $1a, $27, $2d, $af ; $1c70 data/tabel
    db $12, $1e, $1e, $1d, $2c, $0f, $1e, $1a, $27, $2e, $2d, $af ; $1c7c data/tabel
    db $12, $1e, $1e, $1d, $2c, $af, $af, $02, $1a, $2b, $2b, $28 ; $1c88 data/tabel
    db $2d, $af, $12, $1e, $1e, $1d, $2c, $af, $af, $01, $2b, $28 ; $1c94 data/tabel
    db $1c, $1c, $28, $25, $22, $af, $12, $1e, $1e, $1d, $2c, $0f ; $1ca0 data/tabel
    db $22, $1c, $24, $af, $00, $31, $af, $af, $af, $af, $af, $af ; $1cac data/tabel
    db $af, $14, $26, $1b, $2b, $1e, $25, $25, $1a, $af, $af, $af ; $1cb8 data/tabel
    db $af, $af, $af, $05, $22, $2c, $21, $22, $27, $20, $af, $11 ; $1cc4 data/tabel
    db $28, $1d, $af, $af, $af, $02, $28, $30, $af, $05, $1e, $1e ; $1cd0 data/tabel
    db $1d, $af, $af, $af, $af, $af, $af, $02, $21, $22, $1c, $24 ; $1cdc data/tabel
    db $1e, $27, $af, $05, $1e, $1e, $1d, $af, $af ; $1ce8 data/tabel

SECTION "readable_36f4", ROM0[$36f4]

; mesin dialog: pesan [$cb52] tabel $3421, 1 karakter/frame, $ff akhir $fe tunggu A $ef spasi
DialogUpdate:
    ld a, [$cb14]                  ; $36f4
    or a                           ; $36f7
    ret nz                         ; $36f8
    ld a, [$cb15]                  ; $36f9
    or a                           ; $36fc
    ret nz                         ; $36fd
    ld a, [$cb16]                  ; $36fe
    or a                           ; $3701
    ret nz                         ; $3702
    ld a, [$cb17]                  ; $3703
    or a                           ; $3706
    ret nz                         ; $3707
    ld a, [$cb18]                  ; $3708
    or a                           ; $370b
    ret nz                         ; $370c
    ld a, [$cb19]                  ; $370d
    or a                           ; $3710
    ret nz                         ; $3711
    call DialogTimerTick           ; $3712
    ld a, [$cb52]                  ; $3715
    cp $ff                         ; $3718
    jp z, DialogCloseCheck         ; $371a
    ld a, [$cb52]                  ; $371d
    cp $3c                         ; $3720
    call z, DialogSkipCheck        ; $3722
    ld a, [$cb52]                  ; $3725
    ld [$cb4d], a                  ; $3728
    ld l, a                        ; $372b
    ld h, $00                      ; $372c
    add hl, hl                     ; $372e
    add a, l                       ; $372f
    ld l, a                        ; $3730
    ld a, $00                      ; $3731
    adc a, h                       ; $3733
    ld h, a                        ; $3734
    ld de, $3421                   ; $3735
    add hl, de                     ; $3738
    ld a, [$4000]                  ; $3739
    ldh [$ffa4], a                 ; $373c
    inc hl                         ; $373e
    inc hl                         ; $373f
    ld a, [hl-]                    ; $3740
    ld [$2100], a                  ; $3741
    dec hl                         ; $3744
    ld a, [hl+]                    ; $3745
    ld c, a                        ; $3746
    ld a, [hl]                     ; $3747
    ld h, a                        ; $3748
    ld l, c                        ; $3749
    ld a, [$cb54]                  ; $374a
    ld d, a                        ; $374d
    ld a, [$cb53]                  ; $374e
    ld e, a                        ; $3751
    add hl, de                     ; $3752
    ld a, [$cb55]                  ; $3753
    or a                           ; $3756
    call z, DialogReadHeader       ; $3757
    ld a, [hl]                     ; $375a
    cp $ff                         ; $375b
    jr z, L_37d7                   ; $375d
    cp $fe                         ; $375f
    jp z, DialogWaitPage           ; $3761
    cp $ef                         ; $3764
    jr z, L_3785                   ; $3766
    cp $e9                         ; $3768
    jr z, L_3785                   ; $376a
    cp $a0                         ; $376c
    jr c, L_3785                   ; $376e
    push bc                        ; $3770
    ld a, [hl]                     ; $3771
    ld b, a                        ; $3772
    push hl                        ; $3773
    push af                        ; $3774
    ld l, $39                      ; $3775
    ld h, $77                      ; $3777
    ld a, $17                      ; $3779
    call FarCall                   ; $377b
    pop af                         ; $377e
    pop hl                         ; $377f
    ld a, c                        ; $3780
    ld l, a                        ; $3781
    ld a, b                        ; $3782
    ld h, a                        ; $3783
    pop bc                         ; $3784
L_3785:
    ld a, [hl]                     ; $3785
    cp $ef                         ; $3786
    jr z, L_37c4                   ; $3788
    ld c, a                        ; $378a
    ld a, [$cb55]                  ; $378b
    or $80                         ; $378e
    ld e, a                        ; $3790
    push af                        ; $3791
    ld hl, $4001                   ; $3792
    ld a, $11                      ; $3795
    ld d, a                        ; $3797
    call FarQueueTileCopy8000      ; $3798
    pop af                         ; $379b
    ld b, a                        ; $379c
    ld [$cb63], a                  ; $379d
    ld a, $ff                      ; $37a0
    ld [$cb64], a                  ; $37a2
    ld de, $cb63                   ; $37a5
    ld a, b                        ; $37a8
    and $10                        ; $37a9
    sla a                          ; $37ab
    sla a                          ; $37ad
    ld hl, $9c22                   ; $37af
    add a, l                       ; $37b2
    ld l, a                        ; $37b3
    ld a, $00                      ; $37b4
    adc a, h                       ; $37b6
    ld h, a                        ; $37b7
    ld a, b                        ; $37b8
    and $0f                        ; $37b9
    add a, l                       ; $37bb
    ld l, a                        ; $37bc
    ld a, $00                      ; $37bd
    adc a, h                       ; $37bf
    ld h, a                        ; $37c0
    call QueueTextFF               ; $37c1
L_37c4:
    ld hl, $cb53                   ; $37c4
    ld bc, $0001                   ; $37c7
    call AddBcToMem16              ; $37ca
    ld hl, $cb55                   ; $37cd
    inc [hl]                       ; $37d0
    ldh a, [$ffa4]                 ; $37d1
    ld [$2100], a                  ; $37d3
    ret                            ; $37d6
L_37d7:
    ld a, [$cb52]                  ; $37d7
    cp $04                         ; $37da
    jr nz, L_37e1                  ; $37dc
    call DrawHeldItemIcon          ; $37de
L_37e1:
    ld a, $ff                      ; $37e1
    ld [$cb52], a                  ; $37e3
    xor a                          ; $37e6
    ld [$cb53], a                  ; $37e7
    ld [$cb54], a                  ; $37ea
    ld [$cb55], a                  ; $37ed
    ld a, [$cb6e]                  ; $37f0
    ld l, a                        ; $37f3
    ld a, [$cb6f]                  ; $37f4
    ld h, a                        ; $37f7
    ld a, [$4000]                  ; $37f8
    call FarCall                   ; $37fb
    ldh a, [$ffa4]                 ; $37fe
    ld [$2100], a                  ; $3800
    ret                            ; $3803

; byte $fe: tunggu tombol A / pilihan, lalu halaman berikut
DialogWaitPage:
    ld a, [$cb69]                  ; $3804
    or a                           ; $3807
    jr z, L_3813                   ; $3808
    call DialogChoiceInput         ; $380a
    ldh a, [$ffa4]                 ; $380d
    ld [$2100], a                  ; $380f
    ret                            ; $3812
L_3813:
    ldh a, [$ff8b]                 ; $3813
    and $01                        ; $3815
    jr z, L_3837                   ; $3817
    call ClearDialogWindow         ; $3819
    ld hl, $cb53                   ; $381c
    ld bc, $0001                   ; $381f
    call AddBcToMem16              ; $3822
    xor a                          ; $3825
    ld [$cb55], a                  ; $3826
    ld a, [$cb6e]                  ; $3829
    ld l, a                        ; $382c
    ld a, [$cb6f]                  ; $382d
    ld h, a                        ; $3830
    ld a, [$4000]                  ; $3831
    call FarCall                   ; $3834
L_3837:
    ldh a, [$ffa4]                 ; $3837
    ld [$2100], a                  ; $3839
    ret                            ; $383c

; cek tombol B untuk tutup dialog menurut id pesan
DialogCloseCheck:
    ld a, [$cb56]                  ; $383d
    or a                           ; $3840
    ret z                          ; $3841
    ld a, [$cb78]                  ; $3842
    or a                           ; $3845
    ret nz                         ; $3846
    ld a, [$cb4d]                  ; $3847
    cp $ff                         ; $384a
    ret z                          ; $384c
    ldh a, [$ff8b]                 ; $384d
    and $02                        ; $384f
    jr nz, L_3854                  ; $3851
    ret                            ; $3853
L_3854:
    ld a, [$cb4d]                  ; $3854
    cp $00                         ; $3857
    jr z, L_3871                   ; $3859
    ld a, [$cb4d]                  ; $385b
    cp $01                         ; $385e
    jr z, L_387f                   ; $3860
    ld a, [$cb4d]                  ; $3862
    cp $3c                         ; $3865
    jr z, L_389b                   ; $3867
    ld a, [$cb4d]                  ; $3869
    cp $03                         ; $386c
    jr z, L_389b                   ; $386e
    ret                            ; $3870
L_3871:
    call DialogReset               ; $3871
    ld a, $ff                      ; $3874
    ld [$cb4d], a                  ; $3876
    ld a, $51                      ; $3879
    call SoundPlayCmdAlt2          ; $387b
    ret                            ; $387e
L_387f:
    call DialogReset               ; $387f
    xor a                          ; $3882
    call ShowMessage               ; $3883
    xor a                          ; $3886
    ld [$cb58], a                  ; $3887
    ld [$cb57], a                  ; $388a
    ld [$cb5f], a                  ; $388d
    ld a, $ff                      ; $3890
    ld [$cb4d], a                  ; $3892
    ld a, $51                      ; $3895
    call SoundPlayCmdAlt2          ; $3897
    ret                            ; $389a
L_389b:
    ld a, $01                      ; $389b
    call ShowMessage               ; $389d
    xor a                          ; $38a0
    ld [$cb58], a                  ; $38a1
    ld [$cb5f], a                  ; $38a4
    ld a, $ff                      ; $38a7
    ld [$cb4d], a                  ; $38a9
    xor a                          ; $38ac
    ld [$cb5f], a                  ; $38ad
    ld a, $01                      ; $38b0
    ld [$cb57], a                  ; $38b2
    ld a, [$cbea]                  ; $38b5
    ld [$b906], a                  ; $38b8
    ld a, $51                      ; $38bb
    call SoundPlayCmdAlt2          ; $38bd
    ret                            ; $38c0

; pesan $3c: B melewati dialog
DialogSkipCheck:
    ld a, [$cb55]                  ; $38c1
    cp $20                         ; $38c4
    ret nz                         ; $38c6
    ldh a, [$ff8b]                 ; $38c7
    and $02                        ; $38c9
    ret z                          ; $38cb
    ld a, $ff                      ; $38cc
    ld [$cb52], a                  ; $38ce
    ld a, $01                      ; $38d1
    call ShowMessage               ; $38d3
    xor a                          ; $38d6
    ld [$cb58], a                  ; $38d7
    ld [$cb55], a                  ; $38da
    ld [$cb53], a                  ; $38dd
    ld [$cb54], a                  ; $38e0
    ld [$cb5f], a                  ; $38e3
    ld a, $ff                      ; $38e6
    ld [$cb4d], a                  ; $38e8
    xor a                          ; $38eb
    ld [$cb5f], a                  ; $38ec
    ld a, $01                      ; $38ef
    ld [$cb57], a                  ; $38f1
    pop hl                         ; $38f4
    ld a, $51                      ; $38f5
    call SoundPlayCmdAlt2          ; $38f7
    ret                            ; $38fa

; hitung mundur [$cbeb], tutup window saat habis
DialogTimerTick:
    ld a, [$cbeb]                  ; $38fb
    or a                           ; $38fe
    ret z                          ; $38ff
    ld a, [$c0a8]                  ; $3900
    and $01                        ; $3903
    ret z                          ; $3905
    ld a, [$cbeb]                  ; $3906
    dec a                          ; $3909
    ld [$cbeb], a                  ; $390a
    or a                           ; $390d
    ret nz                         ; $390e
    call DialogReset               ; $390f
    ret                            ; $3912

; baca header halaman 10 byte -> $cb69-$cb6f (pilihan, kursor, callback)
DialogReadHeader:
    ld a, [$cb53]                  ; $3913
    add a, $0a                     ; $3916
    ld [$cb53], a                  ; $3918
    ld a, [$cb54]                  ; $391b
    adc a, $00                     ; $391e
    ld [$cb54], a                  ; $3920
    ld a, [hl+]                    ; $3923
    ld [$cb69], a                  ; $3924
    ld a, [hl+]                    ; $3927
    ld [$cb6a], a                  ; $3928
    ld a, [hl+]                    ; $392b
    ld [$cb6b], a                  ; $392c
    ld a, [hl+]                    ; $392f
    ld [$cb6c], a                  ; $3930
    ld a, [hl+]                    ; $3933
    ld [$cb6d], a                  ; $3934
    inc hl                         ; $3937
    ld a, [hl+]                    ; $3938
    ld [$cb6e], a                  ; $3939
    ld a, [hl+]                    ; $393c
    ld [$cb6f], a                  ; $393d
    inc hl                         ; $3940
    inc hl                         ; $3941
    xor a                          ; $3942
    ld [$cb72], a                  ; $3943
    ld a, [$cb6d]                  ; $3946
    ld de, $9c22                   ; $3949
    add a, e                       ; $394c
    ld e, a                        ; $394d
    ld a, $00                      ; $394e
    adc a, d                       ; $3950
    ld d, a                        ; $3951
    call WaitVramSafe              ; $3952
    ld a, [$cb5c]                  ; $3955
    ld [de], a                     ; $3958
    ld a, [$cb6c]                  ; $3959
    ld de, $9c22                   ; $395c
    add a, e                       ; $395f
    ld e, a                        ; $3960
    ld a, $00                      ; $3961
    adc a, d                       ; $3963
    ld d, a                        ; $3964
    call WaitVramSafe              ; $3965
    ld a, [$cb5c]                  ; $3968
    ld [de], a                     ; $396b
    ret                            ; $396c

; input pilihan dialog kiri/kanan + A, lompat halaman target*43
DialogChoiceInput:
    ld a, [$cb72]                  ; $396d
    cp $00                         ; $3970
    jr z, L_39a9                   ; $3972
    ld a, [$cb6d]                  ; $3974
    ld de, $9c22                   ; $3977
    add a, e                       ; $397a
    ld e, a                        ; $397b
    ld a, $00                      ; $397c
    adc a, d                       ; $397e
    ld d, a                        ; $397f
    call WaitVramSafe              ; $3980
    ld a, [$cb5d]                  ; $3983
    ld [de], a                     ; $3986
    ld a, [$cb6c]                  ; $3987
    ld de, $9c22                   ; $398a
    add a, e                       ; $398d
    ld e, a                        ; $398e
    ld a, $00                      ; $398f
    adc a, d                       ; $3991
    ld d, a                        ; $3992
    call WaitVramSafe              ; $3993
    ld a, [$cb5c]                  ; $3996
    ld [de], a                     ; $3999
    ldh a, [$ff8b]                 ; $399a
    and $20                        ; $399c
    jr z, L_39dd                   ; $399e
    call PlaySound48               ; $39a0
    xor a                          ; $39a3
    ld [$cb72], a                  ; $39a4
    jr L_39dd                      ; $39a7
L_39a9:
    ld a, [$cb6c]                  ; $39a9
    ld de, $9c22                   ; $39ac
    add a, e                       ; $39af
    ld e, a                        ; $39b0
    ld a, $00                      ; $39b1
    adc a, d                       ; $39b3
    ld d, a                        ; $39b4
    call WaitVramSafe              ; $39b5
    ld a, [$cb5d]                  ; $39b8
    ld [de], a                     ; $39bb
    ld a, [$cb6d]                  ; $39bc
    ld de, $9c22                   ; $39bf
    add a, e                       ; $39c2
    ld e, a                        ; $39c3
    ld a, $00                      ; $39c4
    adc a, d                       ; $39c6
    ld d, a                        ; $39c7
    call WaitVramSafe              ; $39c8
    ld a, [$cb5c]                  ; $39cb
    ld [de], a                     ; $39ce
    ldh a, [$ff8b]                 ; $39cf
    and $10                        ; $39d1
    jr z, L_39dd                   ; $39d3
    ld a, $01                      ; $39d5
    ld [$cb72], a                  ; $39d7
    call PlaySound48               ; $39da
L_39dd:
    ldh a, [$ff8b]                 ; $39dd
    and $01                        ; $39df
    ret z                          ; $39e1
    call PlaySound42               ; $39e2
    ld hl, $cb6a                   ; $39e5
    ld a, [$cb72]                  ; $39e8
    add a, l                       ; $39eb
    ld l, a                        ; $39ec
    ld a, $00                      ; $39ed
    adc a, h                       ; $39ef
    ld h, a                        ; $39f0
    ld a, [hl]                     ; $39f1
    or a                           ; $39f2
    jr z, L_3a09                   ; $39f3
    ld c, $2b                      ; $39f5
    call Mul8                      ; $39f7
    ld a, l                        ; $39fa
    ld [$cb53], a                  ; $39fb
    ld a, h                        ; $39fe
    ld [$cb54], a                  ; $39ff
    call ClearDialogWindow         ; $3a02
    xor a                          ; $3a05
    ld [$cb55], a                  ; $3a06
L_3a09:
    ld a, [$cb6e]                  ; $3a09
    ld l, a                        ; $3a0c
    ld a, [$cb6f]                  ; $3a0d
    ld h, a                        ; $3a10
    ld a, [$4000]                  ; $3a11
    call FarCall                   ; $3a14
    ret                            ; $3a17

; bersihkan tile window dialog $9c22/$9c62
ClearDialogWindow:
    ld a, [$cb5c]                  ; $3a18
    ld c, a                        ; $3a1b
    ld hl, $9c22                   ; $3a1c
    ld b, $04                      ; $3a1f
L_3a21:
    call WaitVramSafe              ; $3a21
    ld a, c                        ; $3a24
    ld [hl+], a                    ; $3a25
    ld [hl+], a                    ; $3a26
    call WaitVramSafe              ; $3a27
    ld a, c                        ; $3a2a
    ld [hl+], a                    ; $3a2b
    ld [hl+], a                    ; $3a2c
    dec b                          ; $3a2d
    jr nz, L_3a21                  ; $3a2e
    ld hl, $9c62                   ; $3a30
    ld b, $04                      ; $3a33
L_3a35:
    call WaitVramSafe              ; $3a35
    ld a, c                        ; $3a38
    ld [hl+], a                    ; $3a39
    ld [hl+], a                    ; $3a3a
    call WaitVramSafe              ; $3a3b
    ld a, c                        ; $3a3e
    ld [hl+], a                    ; $3a3f
    ld [hl+], a                    ; $3a40
    dec b                          ; $3a41
    jr nz, L_3a35                  ; $3a42
    ld hl, $9c32                   ; $3a44
    call WaitVramSafe              ; $3a47
    ld a, c                        ; $3a4a
    ld [hl], a                     ; $3a4b
    ld hl, $9c50                   ; $3a4c
    call WaitVramSafe              ; $3a4f
    ld a, c                        ; $3a52
    ld [hl+], a                    ; $3a53
    call WaitVramSafe              ; $3a54
    ld a, c                        ; $3a57
    ld [hl+], a                    ; $3a58
    call WaitVramSafe              ; $3a59
    ld a, c                        ; $3a5c
    ld [hl+], a                    ; $3a5d
    ld hl, $9c72                   ; $3a5e
    call WaitVramSafe              ; $3a61
    ld a, c                        ; $3a64
    ld [hl+], a                    ; $3a65
    ret                            ; $3a66
    db $22, $9c, $2c, $9c, $62, $9c, $6c, $9c ; $3a67 data/tabel

; input menu status [$cb57] (pilihan B905/B906)
StatusMenuInput:
    ld a, [$cb57]                  ; $3a6f
    cp $01                         ; $3a72
    jp z, L_3b88                   ; $3a74
    cp $02                         ; $3a77
    jp z, L_3aed                   ; $3a79
    ldh a, [$ff8b]                 ; $3a7c
    and $01                        ; $3a7e
    jr nz, L_3ab9                  ; $3a80
    ldh a, [$ff8b]                 ; $3a82
    cp $20                         ; $3a84
    jr z, L_3acf                   ; $3a86
    cp $10                         ; $3a88
    jr z, L_3ade                   ; $3a8a
    ld a, [$b906]                  ; $3a8c
    cp $00                         ; $3a8f
    jr z, L_3aa6                   ; $3a91
    call WaitVramSafe              ; $3a93
    ld a, [$cb5d]                  ; $3a96
    ld [$9c6d], a                  ; $3a99
    call WaitVramSafe              ; $3a9c
    ld a, [$cb5c]                  ; $3a9f
    ld [$9c62], a                  ; $3aa2
    ret                            ; $3aa5
L_3aa6:
    call WaitVramSafe              ; $3aa6
    ld a, [$cb5d]                  ; $3aa9
    ld [$9c62], a                  ; $3aac
    call WaitVramSafe              ; $3aaf
    ld a, [$cb5c]                  ; $3ab2
    ld [$9c6d], a                  ; $3ab5
    ret                            ; $3ab8
L_3ab9:
    call HideWindow                ; $3ab9
    ld a, $01                      ; $3abc
    ld [$cb52], a                  ; $3abe
    ld [$cb57], a                  ; $3ac1
    call ShowWindow                ; $3ac4
    xor a                          ; $3ac7
    ld [$cb58], a                  ; $3ac8
    call PlaySound42               ; $3acb
    ret                            ; $3ace
L_3acf:
    ld a, [$b906]                  ; $3acf
    cp $01                         ; $3ad2
    ret nz                         ; $3ad4
    ld a, $00                      ; $3ad5
    ld [$b906], a                  ; $3ad7
    call PlaySound48               ; $3ada
    ret                            ; $3add
L_3ade:
    ld a, [$b906]                  ; $3ade
    cp $00                         ; $3ae1
    ret nz                         ; $3ae3
    ld a, $01                      ; $3ae4
    ld [$b906], a                  ; $3ae6
    call PlaySound48               ; $3ae9
    ret                            ; $3aec
L_3aed:
    ret                            ; $3aed
    db $f0, $8b, $e6, $01, $20, $38, $f0, $8b, $fe, $20, $28, $70 ; $3aee data/tabel
    db $fe, $10, $ca, $79, $3b, $fa, $05, $b9, $fe, $00, $28, $13 ; $3afa data/tabel
    db $cd, $a9, $0d, $fa, $5d, $cb, $ea, $6d, $9c, $cd, $a9, $0d ; $3b06 data/tabel
    db $fa, $5c, $cb, $ea, $62, $9c, $c9, $cd, $a9, $0d, $fa, $5d ; $3b12 data/tabel
    db $cb, $ea, $62, $9c, $cd, $a9, $0d, $fa, $5c, $cb, $ea, $6d ; $3b1e data/tabel
    db $9c, $c9, $fa, $05, $b9, $b7, $20, $22, $af, $ea, $56, $cb ; $3b2a data/tabel
    db $ea, $57, $cb, $cd, $fc, $3e, $fa, $06, $b9, $b7, $c0, $3e ; $3b36 data/tabel
    db $04, $ea, $52, $cb, $cd, $0b, $3f, $af, $ea, $58, $cb, $ea ; $3b42 data/tabel
    db $57, $cb, $cd, $a2, $3f, $c9, $cd, $fc, $3e, $3e, $01, $ea ; $3b4e data/tabel
    db $52, $cb, $ea, $57, $cb, $cd, $0b, $3f, $af, $ea, $58, $cb ; $3b5a data/tabel
    db $cd, $a2, $3f, $c9, $fa, $05, $b9, $fe, $01, $c0, $3e, $00 ; $3b66 data/tabel
    db $ea, $05, $b9, $cd, $ae, $3f, $c9, $fa, $05, $b9, $fe, $00 ; $3b72 data/tabel
    db $c0, $3e, $01, $ea, $05, $b9, $cd, $ae, $3f, $c9 ; $3b7e data/tabel
L_3b88:
    ldh a, [$ff8b]                 ; $3b88
    and $04                        ; $3b8a
    jp nz, L_3c10                  ; $3b8c
    ldh a, [$ff8b]                 ; $3b8f
    and $01                        ; $3b91
    jr nz, L_3bc2                  ; $3b93
    ld hl, $3a67                   ; $3b95
    ld a, [$cb58]                  ; $3b98
    sla a                          ; $3b9b
    add a, l                       ; $3b9d
    ld l, a                        ; $3b9e
    ld a, $00                      ; $3b9f
    adc a, h                       ; $3ba1
    ld h, a                        ; $3ba2
    ld a, [hl+]                    ; $3ba3
    ld e, a                        ; $3ba4
    ld a, [hl]                     ; $3ba5
    ld h, a                        ; $3ba6
    ld l, e                        ; $3ba7
    call WaitVramSafe              ; $3ba8
    ld a, [$cb5d]                  ; $3bab
    ld [hl], a                     ; $3bae
    ldh a, [$ff8b]                 ; $3baf
    cp $20                         ; $3bb1
    jr z, L_3bca                   ; $3bb3
    cp $10                         ; $3bb5
    jr z, L_3bdb                   ; $3bb7
    cp $40                         ; $3bb9
    jr z, L_3bec                   ; $3bbb
    cp $80                         ; $3bbd
    jr z, L_3bfe                   ; $3bbf
    ret                            ; $3bc1
L_3bc2:
    ld hl, $cb57                   ; $3bc2
    inc [hl]                       ; $3bc5
    call L_3c44                    ; $3bc6
    ret                            ; $3bc9
L_3bca:
    ld a, [$cb58]                  ; $3bca
    and $01                        ; $3bcd
    ret z                          ; $3bcf
    call L_3c29                    ; $3bd0
    ld hl, $cb58                   ; $3bd3
    dec [hl]                       ; $3bd6
    call PlaySound48               ; $3bd7
    ret                            ; $3bda
L_3bdb:
    ld a, [$cb58]                  ; $3bdb
    and $01                        ; $3bde
    ret nz                         ; $3be0
    call L_3c29                    ; $3be1
    ld hl, $cb58                   ; $3be4
    inc [hl]                       ; $3be7
    call PlaySound48               ; $3be8
    ret                            ; $3beb
L_3bec:
    ld a, [$cb58]                  ; $3bec
    and $02                        ; $3bef
    ret z                          ; $3bf1
    call L_3c29                    ; $3bf2
    ld hl, $cb58                   ; $3bf5
    dec [hl]                       ; $3bf8
    dec [hl]                       ; $3bf9
    call PlaySound48               ; $3bfa
    ret                            ; $3bfd
L_3bfe:
    ld a, [$cb58]                  ; $3bfe
    and $02                        ; $3c01
    ret nz                         ; $3c03
    call L_3c29                    ; $3c04
    ld hl, $cb58                   ; $3c07
    inc [hl]                       ; $3c0a
    inc [hl]                       ; $3c0b
    call PlaySound48               ; $3c0c
    ret                            ; $3c0f
L_3c10:
    xor a                          ; $3c10
    ld [$cb58], a                  ; $3c11
    ld [$cb57], a                  ; $3c14
    ld [$cb53], a                  ; $3c17
    ld [$cb54], a                  ; $3c1a
    ld [$cb55], a                  ; $3c1d
    ld a, $ff                      ; $3c20
    ld [$cb52], a                  ; $3c22
    call DialogReset               ; $3c25
    ret                            ; $3c28
L_3c29:
    ld hl, $3a67                   ; $3c29
    ld a, [$cb58]                  ; $3c2c
    sla a                          ; $3c2f
    add a, l                       ; $3c31
    ld l, a                        ; $3c32
    ld a, $00                      ; $3c33
    adc a, h                       ; $3c35
    ld h, a                        ; $3c36
    ld a, [hl+]                    ; $3c37
    ld e, a                        ; $3c38
    ld a, [hl]                     ; $3c39
    ld h, a                        ; $3c3a
    ld l, e                        ; $3c3b
    call WaitVramSafe              ; $3c3c
    ld a, [$cb5c]                  ; $3c3f
    ld [hl], a                     ; $3c42
    ret                            ; $3c43
L_3c44:
    ld a, [$cb58]                  ; $3c44
    cp $00                         ; $3c47
    jr z, L_3c6d                   ; $3c49
    cp $01                         ; $3c4b
    jp z, L_3cf2                   ; $3c4d
    cp $02                         ; $3c50
    jr z, L_3cb2                   ; $3c52
    ld a, [$b906]                  ; $3c54
    ld [$cbea], a                  ; $3c57
    call HideWindow                ; $3c5a
    ld a, $03                      ; $3c5d
    ld [$cb52], a                  ; $3c5f
    ld [$cb57], a                  ; $3c62
    call ShowWindow                ; $3c65
    xor a                          ; $3c68
    ld [$cb58], a                  ; $3c69
    ret                            ; $3c6c
L_3c6d:
    call PlaySound42               ; $3c6d
    xor a                          ; $3c70
    ld [$cb56], a                  ; $3c71
    ld [$cb57], a                  ; $3c74
    call HideWindow                ; $3c77
    ld a, $01                      ; $3c7a
    ld [$cbff], a                  ; $3c7c
    ld a, $3c                      ; $3c7f
    ld [$c906], a                  ; $3c81
    xor a                          ; $3c84
    ld [$c908], a                  ; $3c85
    ld a, $13                      ; $3c88
    call DispatchBank6Table        ; $3c8a
    ld a, $3e                      ; $3c8d
    ld [$c912], a                  ; $3c8f
    ld a, [$c620]                  ; $3c92
    ld [$cb87], a                  ; $3c95
    ld a, $00                      ; $3c98
    ld [$c620], a                  ; $3c9a
    ld a, [$b906]                  ; $3c9d
    or a                           ; $3ca0
    ret nz                         ; $3ca1
    ld a, $04                      ; $3ca2
    ld [$cb52], a                  ; $3ca4
    call ShowWindow                ; $3ca7
    xor a                          ; $3caa
    ld [$cb58], a                  ; $3cab
    ld [$cb57], a                  ; $3cae
    ret                            ; $3cb1
L_3cb2:
    call PlaySound42               ; $3cb2
    xor a                          ; $3cb5
    ld [$cb56], a                  ; $3cb6
    ld [$cb57], a                  ; $3cb9
    call HideWindow                ; $3cbc
    ld a, $50                      ; $3cbf
    ld [$cbfe], a                  ; $3cc1
    xor a                          ; $3cc4
    ld [$c908], a                  ; $3cc5
    ld a, $13                      ; $3cc8
    call DispatchBank6Table        ; $3cca
    ld a, $3e                      ; $3ccd
    ld [$c912], a                  ; $3ccf
    ld a, [$c620]                  ; $3cd2
    ld [$cb87], a                  ; $3cd5
    ld a, $00                      ; $3cd8
    ld [$c620], a                  ; $3cda
    ld a, [$b906]                  ; $3cdd
    or a                           ; $3ce0
    ret nz                         ; $3ce1
    ld a, $04                      ; $3ce2
    ld [$cb52], a                  ; $3ce4
    call ShowWindow                ; $3ce7
    xor a                          ; $3cea
    ld [$cb58], a                  ; $3ceb
    ld [$cb57], a                  ; $3cee
    ret                            ; $3cf1
L_3cf2:
    ld a, $3c                      ; $3cf2
    call ShowMessage               ; $3cf4
    ret                            ; $3cf7

; input farm: dialog/menu status/tombol A menurut state
FarmInputDispatch:
    ld a, [$cb8f]                  ; $3cf8
    or a                           ; $3cfb
    jr z, L_3d07                   ; $3cfc
    ld hl, $4341                   ; $3cfe
    ld a, $08                      ; $3d01
    call FarCall                   ; $3d03
    ret                            ; $3d06
L_3d07:
    ld a, [$cb52]                  ; $3d07
    cp $ff                         ; $3d0a
    ret nz                         ; $3d0c
    ld a, [$cb57]                  ; $3d0d
    or a                           ; $3d10
    jr z, L_3d17                   ; $3d11
    call StatusMenuInput           ; $3d13
    ret                            ; $3d16
L_3d17:
    ld a, [$cb56]                  ; $3d17
    cp $00                         ; $3d1a
    jr z, L_3d7b                   ; $3d1c
    ldh a, [$ff8b]                 ; $3d1e
    cp $04                         ; $3d20
    jr nz, L_3d41                  ; $3d22
    ld a, [$cb5f]                  ; $3d24
    or a                           ; $3d27
    ret nz                         ; $3d28
    call HideWindow                ; $3d29
    ld a, $01                      ; $3d2c
    ld [$cb56], a                  ; $3d2e
    ld a, $01                      ; $3d31
    ld [$cb52], a                  ; $3d33
    ld [$cb57], a                  ; $3d36
    xor a                          ; $3d39
    ld [$cb58], a                  ; $3d3a
    call ShowWindow                ; $3d3d
    ret                            ; $3d40
L_3d41:
    call SetCbF6Timer              ; $3d41
    ldh a, [$ff8b]                 ; $3d44
    and $01                        ; $3d46
    ret z                          ; $3d48
    xor a                          ; $3d49
    ldh [$ff8b], a                 ; $3d4a
    ld a, $01                      ; $3d4c
    ld [$cbf6], a                  ; $3d4e
    xor a                          ; $3d51
    ld [$cb56], a                  ; $3d52
    ld [$cbeb], a                  ; $3d55
    ld [$cb78], a                  ; $3d58
    ld [$cb5f], a                  ; $3d5b
    ld a, [$b88c]                  ; $3d5e
    or a                           ; $3d61
    ret nz                         ; $3d62
    call HideWindow                ; $3d63
    ld a, [$b906]                  ; $3d66
    or a                           ; $3d69
    ret nz                         ; $3d6a
    ld a, $04                      ; $3d6b
    ld [$cb52], a                  ; $3d6d
    call ShowWindow                ; $3d70
    xor a                          ; $3d73
    ld [$cb58], a                  ; $3d74
    ld [$cb57], a                  ; $3d77
    ret                            ; $3d7a
L_3d7b:
    xor a                          ; $3d7b
    ld [$cc1b], a                  ; $3d7c
    ldh a, [$ff8b]                 ; $3d7f
    and $04                        ; $3d81
    ret z                          ; $3d83
    ld a, [$cb4e]                  ; $3d84
    or a                           ; $3d87
    ret nz                         ; $3d88
    ld a, [$cb4f]                  ; $3d89
    or a                           ; $3d8c
    ret nz                         ; $3d8d
    call CheckPlayerBusy           ; $3d8e
    xor a                          ; $3d91
    ld [$cb14], a                  ; $3d92
    ld [$cb15], a                  ; $3d95
    ld [$cb16], a                  ; $3d98
    ld a, $00                      ; $3d9b
    call DispatchBank6Table        ; $3d9d
    call ShowWindow                ; $3da0
    ld a, $00                      ; $3da3
    ld [$cb52], a                  ; $3da5
    ld a, $03                      ; $3da8
    ld [$c912], a                  ; $3daa
    ld a, $01                      ; $3dad
    ld [$cb56], a                  ; $3daf
    ret                            ; $3db2

; cek pemain sibuk (timer/animasi), pop return bila sibuk
CheckPlayerBusy:
    ld a, [$c912]                  ; $3db3
    or a                           ; $3db6
    jr nz, L_3deb                  ; $3db7
    ld a, [$c90d]                  ; $3db9
    or a                           ; $3dbc
    jr nz, L_3deb                  ; $3dbd
    ld a, [$c620]                  ; $3dbf
    or a                           ; $3dc2
    jr nz, L_3deb                  ; $3dc3
    ld a, [$c640]                  ; $3dc5
    or a                           ; $3dc8
    jr nz, L_3deb                  ; $3dc9
    ld a, [$cb84]                  ; $3dcb
    or a                           ; $3dce
    jr nz, L_3deb                  ; $3dcf
    ld a, [$cb8b]                  ; $3dd1
    or a                           ; $3dd4
    jr nz, L_3deb                  ; $3dd5
    ld a, [$c602]                  ; $3dd7
    cp $04                         ; $3dda
    jr z, L_3deb                   ; $3ddc
    cp $05                         ; $3dde
    jr z, L_3deb                   ; $3de0
    cp $06                         ; $3de2
    jr z, L_3deb                   ; $3de4
    cp $07                         ; $3de6
    jr z, L_3deb                   ; $3de8
    ret                            ; $3dea
L_3deb:
    pop hl                         ; $3deb
    ret                            ; $3dec

; pasang timer [$cbf6]=$b4 bila [$b88c] aktif
SetCbF6Timer:
    ld a, [$b88c]                  ; $3ded
    or a                           ; $3df0
    ret z                          ; $3df1
    ld a, [$cbf6]                  ; $3df2
    or a                           ; $3df5
    ret nz                         ; $3df6
    ld a, $b4                      ; $3df7
    ld [$cbf6], a                  ; $3df9
    ret                            ; $3dfc

; tampilkan pesan status id 4 bila [$b906]=0
ShowStatusMessage:
    ld a, [$b906]                  ; $3dfd
    or a                           ; $3e00
    ret nz                         ; $3e01
    ld a, $04                      ; $3e02
    ld [$cb52], a                  ; $3e04
    call ShowWindow                ; $3e07
    ld a, $01                      ; $3e0a
    ld [$cc1b], a                  ; $3e0c
    xor a                          ; $3e0f
    ld [$cb58], a                  ; $3e10
    ld [$cb57], a                  ; $3e13
    ld [$cb5f], a                  ; $3e16
    ret                            ; $3e19

; gambar ikon item dipegang dari inventaris $b8f8+[$b8fb], tabel $1b20/$3ebc
DrawHeldItemIcon:
    ld hl, $9c30                   ; $3e1a
    call WaitVramSafe              ; $3e1d
    ld a, $88                      ; $3e20
    ld [hl+], a                    ; $3e22
    inc a                          ; $3e23
    ld [hl], a                     ; $3e24
    call WaitVramSafe              ; $3e25
    ld a, $8a                      ; $3e28
    ld [$9c32], a                  ; $3e2a
    inc a                          ; $3e2d
    ld [$9c50], a                  ; $3e2e
    call WaitVramSafe              ; $3e31
    ld a, $8c                      ; $3e34
    ld [$9c51], a                  ; $3e36
    inc a                          ; $3e39
    ld [$9c52], a                  ; $3e3a
    call WaitVramSafe              ; $3e3d
    ld a, $8e                      ; $3e40
    ld [$9c70], a                  ; $3e42
    inc a                          ; $3e45
    ld [$9c71], a                  ; $3e46
    call WaitVramSafe              ; $3e49
    ld a, $9f                      ; $3e4c
    ld [$9c72], a                  ; $3e4e
    ld hl, $b8f8                   ; $3e51
    ld a, [$b8fb]                  ; $3e54
    add a, l                       ; $3e57
    ld l, a                        ; $3e58
    ld a, $00                      ; $3e59
    adc a, h                       ; $3e5b
    ld h, a                        ; $3e5c
    ld a, [hl]                     ; $3e5d
    cp $ff                         ; $3e5e
    jr nz, L_3e66                  ; $3e60
    ld b, $1f                      ; $3e62
    jr L_3e73                      ; $3e64
L_3e66:
    ld c, a                        ; $3e66
    ld hl, $1b20                   ; $3e67
    ld b, $00                      ; $3e6a
L_3e6c:
    ld a, [hl+]                    ; $3e6c
    cp c                           ; $3e6d
    jr z, L_3e73                   ; $3e6e
    inc b                          ; $3e70
    jr L_3e6c                      ; $3e71
L_3e73:
    ld a, b                        ; $3e73
    add a, a                       ; $3e74
    ld hl, $3ebc                   ; $3e75
    add a, l                       ; $3e78
    ld l, a                        ; $3e79
    ld a, $00                      ; $3e7a
    adc a, h                       ; $3e7c
    ld h, a                        ; $3e7d
    ld a, [hl+]                    ; $3e7e
    ld c, a                        ; $3e7f
    ld a, [hl+]                    ; $3e80
    ld b, a                        ; $3e81
    ld hl, $6ce2                   ; $3e82
    add hl, bc                     ; $3e85
    ld a, [$4000]                  ; $3e86
    ldh [$ffa5], a                 ; $3e89
    ld a, $08                      ; $3e8b
    ld [$2100], a                  ; $3e8d
    ld de, $8880                   ; $3e90
    ld b, $08                      ; $3e93
L_3e95:
    ld c, $10                      ; $3e95
L_3e97:
    call WaitVramSafe              ; $3e97
    ld a, [hl+]                    ; $3e9a
    ld [de], a                     ; $3e9b
    inc de                         ; $3e9c
    dec c                          ; $3e9d
    jr nz, L_3e97                  ; $3e9e
    dec b                          ; $3ea0
    jr nz, L_3e95                  ; $3ea1
    ld de, $89f0                   ; $3ea3
    ld b, $01                      ; $3ea6
L_3ea8:
    ld c, $10                      ; $3ea8
L_3eaa:
    call WaitVramSafe              ; $3eaa
    ld a, [hl+]                    ; $3ead
    ld [de], a                     ; $3eae
    inc de                         ; $3eaf
    dec c                          ; $3eb0
    jr nz, L_3eaa                  ; $3eb1
    dec b                          ; $3eb3
    jr nz, L_3ea8                  ; $3eb4
    ldh a, [$ffa5]                 ; $3eb6
    ld [$2100], a                  ; $3eb8
    ret                            ; $3ebb
    db $90, $00, $20, $01, $b0, $01, $40, $02, $60, $03, $f0, $03 ; $3ebc data/tabel
    db $80, $04, $10, $05, $d0, $0b, $30, $0f, $00, $10, $d0, $02 ; $3ec8 data/tabel
    db $a0, $05, $30, $06, $f0, $0c, $60, $0c, $80, $0d, $c0, $06 ; $3ed4 data/tabel
    db $50, $07, $e0, $07, $70, $08, $00, $09, $90, $09, $20, $0a ; $3ee0 data/tabel
    db $b0, $0a, $40, $0b, $b0, $11, $90, $10, $20, $11, $10, $0e ; $3eec data/tabel
    db $a0, $0e, $00, $00 ; $3ef8 data/tabel

; sembunyikan window (LCDC $c3), [$cb4c]=0
HideWindow:
    call WaitVramSafe              ; $3efc
    ld a, $c3                      ; $3eff
    ld [$c0a2], a                  ; $3f01
    ldh [$ff40], a                 ; $3f04
    xor a                          ; $3f06
    ld [$cb4c], a                  ; $3f07
    ret                            ; $3f0a

; tampilkan window bawah WX=7 WY=$68 (LCDC $e3)
ShowWindow:
    call ClearDialogWindow         ; $3f0b
    ld a, $07                      ; $3f0e
    ldh [$ff96], a                 ; $3f10
    ld a, $68                      ; $3f12
    ldh [$ff95], a                 ; $3f14
    call WaitVramSafe              ; $3f16
    ld a, $e3                      ; $3f19
    ld [$c0a2], a                  ; $3f1b
    ldh [$ff40], a                 ; $3f1e
    ld a, $01                      ; $3f20
    ld [$cb4c], a                  ; $3f22
    ret                            ; $3f25

; reset state dialog, tampilkan lagi pesan status bila perlu
DialogReset:
    ld a, $ff                      ; $3f26
    ld [$cb52], a                  ; $3f28
    xor a                          ; $3f2b
    ld [$cb53], a                  ; $3f2c
    ld [$cb54], a                  ; $3f2f
    ld [$cb55], a                  ; $3f32
    xor a                          ; $3f35
    ld [$cb56], a                  ; $3f36
    ld [$cb5f], a                  ; $3f39
    ld a, [$b906]                  ; $3f3c
    or a                           ; $3f3f
    jr nz, HideWindow              ; $3f40
    ld a, $04                      ; $3f42
    ld [$cb52], a                  ; $3f44
    call ShowWindow                ; $3f47
    xor a                          ; $3f4a
    ld [$cb58], a                  ; $3f4b
    ld [$cb57], a                  ; $3f4e
    ret                            ; $3f51

; tampilkan pesan a bila tidak ada dialog aktif
ShowMessage:
    ld b, a                        ; $3f52
    ld a, [$cb52]                  ; $3f53
    cp $ff                         ; $3f56
    ret nz                         ; $3f58
    ld a, b                        ; $3f59
    ld [$cb52], a                  ; $3f5a
    ld a, $01                      ; $3f5d
    ld [$cb56], a                  ; $3f5f
    ld [$cb5f], a                  ; $3f62
    ld [$cc1b], a                  ; $3f65
    call ShowWindow                ; $3f68
    ret                            ; $3f6b

; switch bank d, antre salin tile $3f7c, pulihkan bank
FarQueueTileCopy8000:
    ld a, [$4000]                  ; $3f6c
    push af                        ; $3f6f
    ld a, d                        ; $3f70
    ld [$2100], a                  ; $3f71
    call QueueTileCopy8000B        ; $3f74
    pop af                         ; $3f77
    ld [$2100], a                  ; $3f78
    ret                            ; $3f7b

; antre salin tile 16 byte ke VRAM $8000+e*16 (tulis langsung, tunggu VRAM)
QueueTileCopy8000B:
    ld a, c                        ; $3f7c
    ld b, h                        ; $3f7d
    ld c, l                        ; $3f7e
    ld h, $00                      ; $3f7f
    ld l, a                        ; $3f81
    add hl, hl                     ; $3f82
    add hl, hl                     ; $3f83
    add hl, hl                     ; $3f84
    add hl, hl                     ; $3f85
    add hl, bc                     ; $3f86
    push hl                        ; $3f87
    ld h, $00                      ; $3f88
    ld l, e                        ; $3f8a
    add hl, hl                     ; $3f8b
    add hl, hl                     ; $3f8c
    add hl, hl                     ; $3f8d
    add hl, hl                     ; $3f8e
    ld de, $8000                   ; $3f8f
    add hl, de                     ; $3f92
    ld d, h                        ; $3f93
    ld e, l                        ; $3f94
    pop hl                         ; $3f95
    ld c, $10                      ; $3f96
L_3f98:
    call WaitVramSafe              ; $3f98
    ld a, [hl+]                    ; $3f9b
    ld [de], a                     ; $3f9c
    inc de                         ; $3f9d
    dec c                          ; $3f9e
    jr nz, L_3f98                  ; $3f9f
    ret                            ; $3fa1

; bunyi $42 (konfirmasi)
PlaySound42:
    push hl                        ; $3fa2
    push de                        ; $3fa3
    push bc                        ; $3fa4
    ld a, $42                      ; $3fa5
    call SoundPlayCmdAlt2          ; $3fa7
    pop bc                         ; $3faa
    pop de                         ; $3fab
    pop hl                         ; $3fac
    ret                            ; $3fad

; bunyi $48 (pindah kursor)
PlaySound48:
    push hl                        ; $3fae
    push de                        ; $3faf
    push bc                        ; $3fb0
    ld a, $48                      ; $3fb1
    call SoundStartCmd             ; $3fb3
    pop bc                         ; $3fb6
    pop de                         ; $3fb7
    pop hl                         ; $3fb8
    ret                            ; $3fb9

SECTION "readable_2160", ROM0[$2160]

; rst $00: jp tabel 2 byte sesudah rst, indeks a
JumpTableDispatch:
    ld l, a                        ; $2160
    ld h, $00                      ; $2161
    add hl, hl                     ; $2163
    ld e, l                        ; $2164
    ld d, h                        ; $2165
    pop hl                         ; $2166
    add hl, de                     ; $2167
    ld a, [hl+]                    ; $2168
    ld h, [hl]                     ; $2169
    ld l, a                        ; $216a
    jp hl                          ; $216b

; rst $08: entri 3 byte (alamat+bank) sesudah rst, indeks a
FarCallTableDispatch:
    ld e, a                        ; $216c
    ld d, $00                      ; $216d
    ld l, a                        ; $216f
    ld h, $00                      ; $2170
    add hl, hl                     ; $2172
    add hl, de                     ; $2173
    ld e, l                        ; $2174
    ld d, h                        ; $2175
    pop hl                         ; $2176
    add hl, de                     ; $2177
    ld e, [hl]                     ; $2178
    inc hl                         ; $2179
    ld d, [hl]                     ; $217a
    inc hl                         ; $217b
    ld a, [hl]                     ; $217c
    ld l, e                        ; $217d
    ld h, d                        ; $217e

; call hl di bank a; bank lama dibaca dari [$4000], dipulihkan sesudahnya
FarCall:
    push bc                        ; $217f
    ld b, a                        ; $2180
    ld a, [$4000]                  ; $2181
    ld c, a                        ; $2184
    ld a, b                        ; $2185
    ld [$2100], a                  ; $2186
    ld a, c                        ; $2189
    pop bc                         ; $218a
    push af                        ; $218b
    call L_2194                    ; $218c
    pop af                         ; $218f
    ld [$2100], a                  ; $2190
    ret                            ; $2193
L_2194:
    jp hl                          ; $2194

; baca JOYP $ff00 dua fase -> [$ff8a] tahan, [$ff8b] baru ditekan; opsi rekam/putar SRAM
JoypadRead:
    ld a, [$cbf1]                  ; $2195
    or a                           ; $2198
    jr z, L_21d4                   ; $2199
    ld a, [$4000]                  ; $219b
    ldh [$ffa5], a                 ; $219e
    ld a, [$cbf5]                  ; $21a0
    ld [$2100], a                  ; $21a3
    ld a, [$cbf4]                  ; $21a6
    ld [$4000], a                  ; $21a9
    ld a, [$cbee]                  ; $21ac
    ld e, a                        ; $21af
    ld a, [$cbef]                  ; $21b0
    ld d, a                        ; $21b3
    ld a, [$cbf2]                  ; $21b4
    ld l, a                        ; $21b7
    ld a, [$cbf3]                  ; $21b8
    ld h, a                        ; $21bb
    add hl, de                     ; $21bc
    ld a, [hl+]                    ; $21bd
    ldh [$ffa4], a                 ; $21be
    inc de                         ; $21c0
    ld a, e                        ; $21c1
    ld [$cbee], a                  ; $21c2
    ld a, d                        ; $21c5
    ld [$cbef], a                  ; $21c6
    xor a                          ; $21c9
    ld [$4000], a                  ; $21ca
    ldh a, [$ffa5]                 ; $21cd
    ld [$2100], a                  ; $21cf
    jr L_222f                      ; $21d2
L_21d4:
    ld a, $20                      ; $21d4
    ldh [$ff00], a                 ; $21d6
    ldh a, [$ff00]                 ; $21d8
    ldh a, [$ff00]                 ; $21da
    cpl                            ; $21dc
    and $0f                        ; $21dd
    swap a                         ; $21df
    ld b, a                        ; $21e1
    ld a, $10                      ; $21e2
    ldh [$ff00], a                 ; $21e4
    ldh a, [$ff00]                 ; $21e6
    ldh a, [$ff00]                 ; $21e8
    ldh a, [$ff00]                 ; $21ea
    ldh a, [$ff00]                 ; $21ec
    ldh a, [$ff00]                 ; $21ee
    ldh a, [$ff00]                 ; $21f0
    ldh a, [$ff00]                 ; $21f2
    ldh a, [$ff00]                 ; $21f4
    ldh a, [$ff00]                 ; $21f6
    ldh a, [$ff00]                 ; $21f8
    ldh a, [$ff00]                 ; $21fa
    ldh a, [$ff00]                 ; $21fc
    ldh a, [$ff00]                 ; $21fe
    ldh a, [$ff00]                 ; $2200
    cpl                            ; $2202
    and $0f                        ; $2203
    or b                           ; $2205
    ldh [$ffa4], a                 ; $2206
    ld a, [$cbf0]                  ; $2208
    or a                           ; $220b
    jr z, L_222f                   ; $220c
    ld a, $01                      ; $220e
    ld [$4000], a                  ; $2210
    ld a, [$cbee]                  ; $2213
    ld e, a                        ; $2216
    ld a, [$cbef]                  ; $2217
    ld d, a                        ; $221a
    ld hl, $a000                   ; $221b
    add hl, de                     ; $221e
    ldh a, [$ffa4]                 ; $221f
    ld [hl], a                     ; $2221
    inc de                         ; $2222
    ld a, l                        ; $2223
    ld [$cbee], a                  ; $2224
    ld a, h                        ; $2227
    ld [$cbef], a                  ; $2228
    xor a                          ; $222b
    ld [$4000], a                  ; $222c
L_222f:
    ldh a, [$ffa4]                 ; $222f
    ld c, a                        ; $2231
    ldh a, [$ff8c]                 ; $2232
    xor c                          ; $2234
    and c                          ; $2235
    ldh [$ff8b], a                 ; $2236
    ld a, c                        ; $2238
    ldh [$ff8a], a                 ; $2239
    ldh [$ff8c], a                 ; $223b
    ld a, $30                      ; $223d
    ldh [$ff00], a                 ; $223f
    ret                            ; $2241

; salin rutin DMA 10 byte ke HRAM $ff80
InstallOamDma:
    ld c, $80                      ; $2242
    ld b, $0a                      ; $2244
    ld hl, $2250                   ; $2246
L_2249:
    ld a, [hl+]                    ; $2249
    ldh [c], a                     ; $224a
    inc c                          ; $224b
    dec b                          ; $224c
    jr nz, L_2249                  ; $224d
    ret                            ; $224f

; sumber salinan: ld a,$c0; ldh [$ff46],a; tunggu (jalan di HRAM)
OamDmaRoutine:
    ld a, $c0                      ; $2250
    ldh [$ff46], a                 ; $2252
    ld a, $28                      ; $2254
L_2256:
    dec a                          ; $2256
    jr nz, L_2256                  ; $2257
    ret                            ; $2259

; tunggu LY=$91 lalu matikan LCD (bit7 LCDC), IE dipulihkan
LcdOffWaitVBlank:
    ld hl, $ff40                   ; $225a
    bit 7, [hl]                    ; $225d
    ret z                          ; $225f
    ldh a, [$ffff]                 ; $2260
    push af                        ; $2262
    res 0, a                       ; $2263
    ldh [$ffff], a                 ; $2265
L_2267:
    ldh a, [$ff44]                 ; $2267
    cp $91                         ; $2269
    jr nz, L_2267                  ; $226b
    res 7, [hl]                    ; $226d
    pop af                         ; $226f
    ldh [$ffff], a                 ; $2270
    ret                            ; $2272

; [$c0a2] -> LCDC $ff40
ApplyLcdc:
    ld a, [$c0a2]                  ; $2273
    ldh [$ff40], a                 ; $2276
    ret                            ; $2278

; IF=0; [$c0a0] -> IE $ffff
ApplyInterruptEnable:
    xor a                          ; $2279
    ldh [$ff0f], a                 ; $227a
    ld a, [$c0a0]                  ; $227c
    ldh [$ffff], a                 ; $227f
    ret                            ; $2281

; nolkan bc byte mulai hl
MemsetZero:
    xor a                          ; $2282
    ld [hl+], a                    ; $2283
    dec bc                         ; $2284
    ld a, c                        ; $2285
    or b                           ; $2286
    jr nz, MemsetZero              ; $2287
    ret                            ; $2289

; nolkan $9800-$9bff mundur dari $9bff (1 KiB)
ClearTilemap9B:
    ld hl, $9bff                   ; $228a
L_228d:
    ld bc, $0400                   ; $228d
L_2290:
    ld a, $00                      ; $2290
    ld [hl-], a                    ; $2292
    dec bc                         ; $2293
    ld a, b                        ; $2294
    or c                           ; $2295
    jr nz, L_2290                  ; $2296
    ret                            ; $2298

; nolkan $9c00-$9fff mundur dari $9fff
ClearTilemap9F:
    ld hl, $9fff                   ; $2299
    jr L_228d                      ; $229c

; isi $9800-$9bff dengan [$ffa4]
FillTilemap9B:
    ld hl, $9bff                   ; $229e
    ld bc, $0400                   ; $22a1
L_22a4:
    ldh a, [$ffa4]                 ; $22a4
    ld [hl-], a                    ; $22a6
    dec bc                         ; $22a7
    ld a, b                        ; $22a8
    or c                           ; $22a9
    jr nz, L_22a4                  ; $22aa
    ret                            ; $22ac
L_22ad:
    inc de                         ; $22ad
    ld h, a                        ; $22ae
    ld a, [de]                     ; $22af
    ld l, a                        ; $22b0
    inc de                         ; $22b1
    ld a, [de]                     ; $22b2
    inc de                         ; $22b3
    ld c, a                        ; $22b4
    and $3f                        ; $22b5
    ld b, a                        ; $22b7
    ld a, c                        ; $22b8
    rlca                           ; $22b9
    rlca                           ; $22ba
    and $03                        ; $22bb
    jr z, L_22d3                   ; $22bd
    dec a                          ; $22bf
    jr z, L_22e2                   ; $22c0
    dec a                          ; $22c2
    jr z, L_22ea                   ; $22c3
L_22c5:
    ld a, [de]                     ; $22c5
    ld [hl], a                     ; $22c6
    ld a, b                        ; $22c7
    ld bc, $0020                   ; $22c8
    add hl, bc                     ; $22cb
    ld b, a                        ; $22cc
    dec b                          ; $22cd
    jr nz, L_22c5                  ; $22ce
    inc de                         ; $22d0
    jr DecodeTilemapStream         ; $22d1
L_22d3:
    ld a, [de]                     ; $22d3
    ld [hl+], a                    ; $22d4
    inc de                         ; $22d5
    dec b                          ; $22d6
    jr nz, L_22d3                  ; $22d7

; stream perintah tilemap dari de, berhenti byte 0; mode salin di bit6-7
DecodeTilemapStream:
    xor a                          ; $22d9
    ld [$cb75], a                  ; $22da
    ld a, [de]                     ; $22dd
    or a                           ; $22de
    jr nz, L_22ad                  ; $22df
    ret                            ; $22e1
L_22e2:
    ld a, [de]                     ; $22e2
    inc de                         ; $22e3
L_22e4:
    ld [hl+], a                    ; $22e4
    dec b                          ; $22e5
    jr nz, L_22e4                  ; $22e6
    jr DecodeTilemapStream         ; $22e8
L_22ea:
    ld a, [de]                     ; $22ea
    ld [hl], a                     ; $22eb
    inc de                         ; $22ec
    ld a, b                        ; $22ed
    ld bc, $0020                   ; $22ee
    add hl, bc                     ; $22f1
    ld b, a                        ; $22f2
    dec b                          ; $22f3
    jr nz, L_22ea                  ; $22f4
    jr DecodeTilemapStream         ; $22f6

; salin b byte hl -> de
CopyBytesB:
    ld a, [hl+]                    ; $22f8
    ld [de], a                     ; $22f9
    inc de                         ; $22fa
    dec b                          ; $22fb
    jr nz, CopyBytesB              ; $22fc
    ret                            ; $22fe

; salin bc byte hl -> de
CopyBytesBC:
    ld a, [hl+]                    ; $22ff
    ld [de], a                     ; $2300
    inc de                         ; $2301
    dec bc                         ; $2302
    ld a, b                        ; $2303
    or c                           ; $2304
    jr nz, CopyBytesBC             ; $2305
    ret                            ; $2307

; salin bc byte dari bank a (hl -> de), bank dipulihkan
CopyFromBank:
    push hl                        ; $2308
    ld l, a                        ; $2309
    ld a, [$4000]                  ; $230a
    ld h, a                        ; $230d
    ld a, l                        ; $230e
    ld [$2100], a                  ; $230f
    ld a, h                        ; $2312
    pop hl                         ; $2313
    push af                        ; $2314
    call CopyBytesBC               ; $2315
    pop af                         ; $2318
    ld [$2100], a                  ; $2319
    ret                            ; $231c

; salin dari bank a dengan escape $ff (RLE)
CopyRleFromBank:
    push hl                        ; $231d
    ld l, a                        ; $231e
    ld a, [$4000]                  ; $231f
    ld h, a                        ; $2322
    ld a, l                        ; $2323
    push hl                        ; $2324
    ld [$2100], a                  ; $2325
    pop hl                         ; $2328
    ld a, h                        ; $2329
    pop hl                         ; $232a
    push af                        ; $232b
    call CopyRle                   ; $232c
    pop af                         ; $232f
    ld [$2100], a                  ; $2330
    ret                            ; $2333

; inti RLE: $ff = ulangi byte berikut sebanyak hitungan
CopyRle:
    ld a, [hl+]                    ; $2334
    cp $ff                         ; $2335
    jr z, L_2341                   ; $2337
    ld [de], a                     ; $2339
    inc de                         ; $233a
    dec bc                         ; $233b
    ld a, b                        ; $233c
    or c                           ; $233d
    jr nz, CopyRle                 ; $233e
    ret                            ; $2340
L_2341:
    ld a, [hl+]                    ; $2341
    ldh [$ffa4], a                 ; $2342
    ld a, [hl+]                    ; $2344
    push hl                        ; $2345
    ld h, a                        ; $2346
    ldh a, [$ffa4]                 ; $2347
    ld l, a                        ; $2349
L_234a:
    ld a, h                        ; $234a
    ld [de], a                     ; $234b
    inc de                         ; $234c
    dec l                          ; $234d
    jr z, L_2357                   ; $234e
    dec bc                         ; $2350
    ld a, b                        ; $2351
    or c                           ; $2352
    jr nz, L_234a                  ; $2353
    pop hl                         ; $2355
    ret                            ; $2356
L_2357:
    pop hl                         ; $2357
    dec bc                         ; $2358
    ld a, b                        ; $2359
    or c                           ; $235a
    jr nz, CopyRle                 ; $235b
    ret                            ; $235d

; bila flag $cb14..$cb19 aktif: salin tile 16 byte dari bank [$cb60]+$18(CGB)/$38(DMG)
CopyTileIfFlagged:
    ld a, [$cb1c]                  ; $235e
    cp $00                         ; $2361
    jr z, L_237a                   ; $2363
    cp $01                         ; $2365
    jr z, L_2381                   ; $2367
    cp $02                         ; $2369
    jr z, L_2388                   ; $236b
    cp $03                         ; $236d
    jr z, L_238e                   ; $236f
    cp $04                         ; $2371
    jr z, L_2394                   ; $2373
    cp $05                         ; $2375
    jr z, L_239a                   ; $2377
    ret                            ; $2379
L_237a:
    ld a, [$cb14]                  ; $237a
    or a                           ; $237d
    jr nz, L_239f                  ; $237e
    ret                            ; $2380
L_2381:
    ld a, [$cb15]                  ; $2381
    or a                           ; $2384
    jr nz, L_239f                  ; $2385
    ret                            ; $2387
L_2388:
    ld a, [$cb16]                  ; $2388
    or a                           ; $238b
    jr nz, L_239f                  ; $238c
L_238e:
    ld a, [$cb17]                  ; $238e
    or a                           ; $2391
    jr nz, L_239f                  ; $2392
L_2394:
    ld a, [$cb18]                  ; $2394
    or a                           ; $2397
    jr nz, L_239f                  ; $2398
L_239a:
    ld a, [$cb19]                  ; $239a
    or a                           ; $239d
    ret z                          ; $239e
L_239f:
    ld a, [$cb61]                  ; $239f
    and $03                        ; $23a2
    swap a                         ; $23a4
    ld d, a                        ; $23a6
    ld h, $00                      ; $23a7
    ld l, c                        ; $23a9
    add hl, hl                     ; $23aa
    add hl, hl                     ; $23ab
    add hl, hl                     ; $23ac
    add hl, hl                     ; $23ad
    ld bc, $4001                   ; $23ae
    add hl, bc                     ; $23b1
    ld b, d                        ; $23b2
    ld c, $00                      ; $23b3
    add hl, bc                     ; $23b5
    push hl                        ; $23b6
    ld h, $00                      ; $23b7
    ld l, e                        ; $23b9
    add hl, hl                     ; $23ba
    add hl, hl                     ; $23bb
    add hl, hl                     ; $23bc
    add hl, hl                     ; $23bd
    ld de, $c913                   ; $23be
    add hl, de                     ; $23c1
    pop de                         ; $23c2
    ld a, [$4000]                  ; $23c3
    ld b, a                        ; $23c6
    ld a, [$cb60]                  ; $23c7
    ld c, a                        ; $23ca
    ld a, [$c0bb]                  ; $23cb
    or a                           ; $23ce
    jr z, L_23d6                   ; $23cf
    ld a, c                        ; $23d1
    add a, $18                     ; $23d2
    jr L_23d9                      ; $23d4
L_23d6:
    ld a, c                        ; $23d6
    add a, $38                     ; $23d7
L_23d9:
    ld [$2100], a                  ; $23d9
    ld c, $10                      ; $23dc
L_23de:
    ld a, [de]                     ; $23de
    inc de                         ; $23df
    ld [hl+], a                    ; $23e0
    dec c                          ; $23e1
    jr nz, L_23de                  ; $23e2
    ld a, b                        ; $23e4
    ld [$2100], a                  ; $23e5
    ret                            ; $23e8

SECTION "readable_23e9", ROM0[$23e9]

; kirim paket SGB 16 byte x (hl[0]&7) lewat pulsa JOYP
SgbSendPacket:
    ld a, [hl]                     ; $23e9
    and $07                        ; $23ea
    ret z                          ; $23ec
    ld b, a                        ; $23ed
    ld c, $00                      ; $23ee
L_23f0:
    push bc                        ; $23f0
    ld a, $00                      ; $23f1
    ldh [c], a                     ; $23f3
    ld a, $30                      ; $23f4
    ldh [c], a                     ; $23f6
    ld b, $10                      ; $23f7
L_23f9:
    ld e, $08                      ; $23f9
    ld a, [hl+]                    ; $23fb
    ld d, a                        ; $23fc
L_23fd:
    bit 0, d                       ; $23fd
    ld a, $10                      ; $23ff
    jr nz, L_2405                  ; $2401
    ld a, $20                      ; $2403
L_2405:
    ldh [c], a                     ; $2405
    ld a, $30                      ; $2406
    ldh [c], a                     ; $2408
    rr d                           ; $2409
    dec e                          ; $240b
    jr nz, L_23fd                  ; $240c
    dec b                          ; $240e
    jr nz, L_23f9                  ; $240f
    ld a, $20                      ; $2411
    ldh [c], a                     ; $2413
    ld a, $30                      ; $2414
    ldh [c], a                     ; $2416
    pop bc                         ; $2417
    dec b                          ; $2418
    ret z                          ; $2419
    call DelayLoop                 ; $241a
    jr L_23f0                      ; $241d

; kirim hanya bila [$dd00] != 0 (SGB terdeteksi)
SgbSendIfPresent:
    ld a, [$dd00]                  ; $241f
    or a                           ; $2422
    ret z                          ; $2423

; tunda de=$1b58 putaran
DelayLoop:
    ld de, $1b58                   ; $2424
L_2427:
    nop                            ; $2427
    nop                            ; $2428
    nop                            ; $2429
    dec de                         ; $242a
    ld a, d                        ; $242b
    or e                           ; $242c
    jr nz, L_2427                  ; $242d
    ret                            ; $242f

; uji SGB via JOYP; carry=0 bila SGB, carry=1 bila bukan
SgbDetect:
    ld hl, $24a1                   ; $2430
    call SgbSendPacket             ; $2433
    call DelayLoop                 ; $2436
    ldh a, [$ff00]                 ; $2439
    and $03                        ; $243b
    cp $03                         ; $243d
    jr nz, L_2486                  ; $243f
    ld a, $20                      ; $2441
    ldh [$ff00], a                 ; $2443
    ldh a, [$ff00]                 ; $2445
    ldh a, [$ff00]                 ; $2447
    call DelayLoop                 ; $2449
    ld a, $30                      ; $244c
    ldh [$ff00], a                 ; $244e
    call DelayLoop                 ; $2450
    ld a, $10                      ; $2453
    ldh [$ff00], a                 ; $2455
    ldh a, [$ff00]                 ; $2457
    ldh a, [$ff00]                 ; $2459
    ldh a, [$ff00]                 ; $245b
    ldh a, [$ff00]                 ; $245d
    ldh a, [$ff00]                 ; $245f
    ldh a, [$ff00]                 ; $2461
    call DelayLoop                 ; $2463
    ld a, $30                      ; $2466
    ldh [$ff00], a                 ; $2468
    ldh a, [$ff00]                 ; $246a
    ldh a, [$ff00]                 ; $246c
    ldh a, [$ff00]                 ; $246e
    call DelayLoop                 ; $2470
    ldh a, [$ff00]                 ; $2473
    and $03                        ; $2475
    cp $03                         ; $2477
    jr nz, L_2486                  ; $2479
    ld hl, $2491                   ; $247b
    call SgbSendPacket             ; $247e
    call DelayLoop                 ; $2481
    sub a                          ; $2484
    ret                            ; $2485
L_2486:
    ld hl, $2491                   ; $2486
    call SgbSendPacket             ; $2489
    call DelayLoop                 ; $248c
    scf                            ; $248f
    ret                            ; $2490
    db $89, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $2491 data/tabel
    db $00, $00, $00, $00, $89, $01, $00, $00, $00, $00, $00, $00 ; $249d data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00 ; $24a9 data/tabel

SECTION "readable_2527", ROM0[$2527]

; NR52 on, volume, nolkan state kanal $d300
SoundInit:
    ld bc, $0000                   ; $2527
    call SoundSetPriority          ; $252a
    ld a, $80                      ; $252d
    ldh [$ff26], a                 ; $252f
    xor a                          ; $2531
    ldh [$ff25], a                 ; $2532
    ld [$d397], a                  ; $2534
    ld a, $77                      ; $2537
    ldh [$ff24], a                 ; $2539
    ld hl, $d300                   ; $253b
    ld b, $06                      ; $253e
    ld a, $ff                      ; $2540
L_2542:
    ld [hl], a                     ; $2542
    ld de, $0017                   ; $2543
    add hl, de                     ; $2546
    ld [hl], a                     ; $2547
    ld de, $0002                   ; $2548
    add hl, de                     ; $254b
    dec b                          ; $254c
    jr nz, L_2542                  ; $254d
    xor a                          ; $254f
    ld [$d3a3], a                  ; $2550
    ret                            ; $2553

SECTION "readable_263a", ROM0[$263a]

; switch bank $1e, update 6 kanal suara, pulihkan bank
SoundUpdate:
    ld a, [$4000]                  ; $263a
    push af                        ; $263d
    ld a, $1e                      ; $263e
    ld [$2100], a                  ; $2640
    ld a, [$d3a3]                  ; $2643
    ld [$d39d], a                  ; $2646
    xor a                          ; $2649
    ld [$d396], a                  ; $264a
    ld hl, $d39c                   ; $264d
    inc [hl]                       ; $2650
    ld hl, $d300                   ; $2651
L_2654:
    push hl                        ; $2654
    ld de, $ffe6                   ; $2655
    ld b, $19                      ; $2658
L_265a:
    ld a, [hl+]                    ; $265a
    ld [de], a                     ; $265b
    inc e                          ; $265c
    dec b                          ; $265d
    jr nz, L_265a                  ; $265e
    ldh a, [$ffe7]                 ; $2660
    and $03                        ; $2662
    ld [$d398], a                  ; $2664
    ld b, a                        ; $2667
    add a, a                       ; $2668
    add a, a                       ; $2669
    add a, b                       ; $266a
    ld [$d39b], a                  ; $266b
    inc b                          ; $266e
    ld a, $88                      ; $266f
L_2671:
    rlca                           ; $2671
    dec b                          ; $2672
    jr nz, L_2671                  ; $2673
    ld [$d399], a                  ; $2675
    ld [$d39a], a                  ; $2678
    ldh a, [$ffe6]                 ; $267b
    ld b, a                        ; $267d
    ldh a, [$fffd]                 ; $267e
    or b                           ; $2680
    and a                          ; $2681
    jp z, L_2701                   ; $2682
    ldh a, [$fffd]                 ; $2685
    and b                          ; $2687
    cp $ff                         ; $2688
    jr z, L_26e3                   ; $268a
    call L_2a5f                    ; $268c
    call L_2ace                    ; $268f
    ldh a, [$fff2]                 ; $2692
    ld b, a                        ; $2694
    ldh a, [$fff3]                 ; $2695
    inc a                          ; $2697
    cp b                           ; $2698
    jr c, L_269c                   ; $2699
    ld a, b                        ; $269b
L_269c:
    ldh [$fff3], a                 ; $269c
    ld hl, $ffeb                   ; $269e
    ldh a, [$ffea]                 ; $26a1
    and $0f                        ; $26a3
    add a, [hl]                    ; $26a5
    cp $10                         ; $26a6
    jr c, L_26af                   ; $26a8
    sub $10                        ; $26aa
    ld [hl], a                     ; $26ac
    jr L_26cb                      ; $26ad
L_26af:
    ld [hl], a                     ; $26af
    call L_2a20                    ; $26b0
    ldh a, [$fffc]                 ; $26b3
    and a                          ; $26b5
    jr z, L_26bb                   ; $26b6
    dec a                          ; $26b8
    ldh [$fffc], a                 ; $26b9
L_26bb:
    ld hl, $ffed                   ; $26bb
    dec [hl]                       ; $26be
    jr nz, L_26cb                  ; $26bf
    call SoundMarkChannel          ; $26c1
L_26c4:
    ldh a, [$fffb]                 ; $26c4
    ldh [$fffc], a                 ; $26c6
    call SoundSequencerStep        ; $26c8
L_26cb:
    ld a, [$d399]                  ; $26cb
    ld b, a                        ; $26ce
    ld a, [$d396]                  ; $26cf
    or b                           ; $26d2
    ld [$d396], a                  ; $26d3
    pop hl                         ; $26d6
    push hl                        ; $26d7
    ld de, $ffe6                   ; $26d8
    ld b, $19                      ; $26db
L_26dd:
    ld a, [de]                     ; $26dd
    ld [hl+], a                    ; $26de
    inc e                          ; $26df
    dec b                          ; $26e0
    jr nz, L_26dd                  ; $26e1
L_26e3:
    pop hl                         ; $26e3
    ld de, $0019                   ; $26e4
    add hl, de                     ; $26e7
    ld a, [$d39d]                  ; $26e8
    inc a                          ; $26eb
    ld [$d39d], a                  ; $26ec
    cp $06                         ; $26ef
    jp c, L_2654                   ; $26f1
    ld a, [$d397]                  ; $26f4
    ldh [$ff25], a                 ; $26f7
    pop af                         ; $26f9
    ld [$2100], a                  ; $26fa
    call SoundApplyPriority        ; $26fd
    ret                            ; $2700
L_2701:
    ldh a, [$ffe8]                 ; $2701
    ld l, a                        ; $2703
    ldh a, [$ffe9]                 ; $2704
    ld h, a                        ; $2706
    xor a                          ; $2707
    ldh [$ffeb], a                 ; $2708
    ld a, [hl+]                    ; $270a
    and $0f                        ; $270b
    ld d, a                        ; $270d
    ld a, [$d398]                  ; $270e
    cp $02                         ; $2711
    jr z, L_2741                   ; $2713
    ld a, [hl+]                    ; $2715
    rrca                           ; $2716
    rrca                           ; $2717
    and $c0                        ; $2718
    or d                           ; $271a
L_271b:
    ldh [$ffea], a                 ; $271b
    ld a, [hl+]                    ; $271d
    swap a                         ; $271e
    ldh [$ffec], a                 ; $2720
    ld a, [$d398]                  ; $2722
    cp $02                         ; $2725
    jr z, L_2747                   ; $2727
    ld a, [hl+]                    ; $2729
    ldh [$ffee], a                 ; $272a
L_272c:
    xor a                          ; $272c
    ldh [$ffef], a                 ; $272d
    ldh [$fff0], a                 ; $272f
    ldh [$fff1], a                 ; $2731
    ldh [$fff4], a                 ; $2733
    ldh [$fffd], a                 ; $2735
    dec a                          ; $2737
    ldh [$fffa], a                 ; $2738
    ld a, $02                      ; $273a
    ldh [$ffe6], a                 ; $273c
    jp L_26c4                      ; $273e
L_2741:
    ld a, [hl+]                    ; $2741
    ldh [$fff2], a                 ; $2742
    ld a, d                        ; $2744
    jr L_271b                      ; $2745
L_2747:
    xor a                          ; $2747
    ldh [$ff1a], a                 ; $2748
    ld d, a                        ; $274a
    ldh a, [$ffee]                 ; $274b
    ld e, a                        ; $274d
    cp $ff                         ; $274e
    jr nz, L_2756                  ; $2750
    ld e, [hl]                     ; $2752
    ld a, e                        ; $2753
    ldh [$ffee], a                 ; $2754
L_2756:
    ld [$d3a5], a                  ; $2756
    swap e                         ; $2759
    ld hl, $64fa                   ; $275b
    add hl, de                     ; $275e
    ld de, $ff30                   ; $275f
    ld b, $10                      ; $2762
L_2764:
    ld a, [hl+]                    ; $2764
    ld [de], a                     ; $2765
    inc de                         ; $2766
    dec b                          ; $2767
    jr nz, L_2764                  ; $2768
    jr L_272c                      ; $276a

SECTION "readable_3311", ROM0[$3311]

; far-call handler STAT per mode (tabel $3345), tunggu LY berubah
StatHandler:
    push af                        ; $3311
    push bc                        ; $3312
    push de                        ; $3313
    push hl                        ; $3314
    ld a, [$c0a7]                  ; $3315
    ld e, a                        ; $3318
    add a, a                       ; $3319
    add a, e                       ; $331a
    ld e, a                        ; $331b
    ld d, $00                      ; $331c
    ld hl, $3345                   ; $331e
    add hl, de                     ; $3321
    ld a, [hl+]                    ; $3322
    ld e, a                        ; $3323
    ld d, [hl]                     ; $3324
    inc hl                         ; $3325
    ld a, [$4000]                  ; $3326
    push af                        ; $3329
    ld a, [hl]                     ; $332a
    ld [$2100], a                  ; $332b
    ld l, e                        ; $332e
    ld h, d                        ; $332f
    call JpHlStub                  ; $3330
    pop af                         ; $3333
    ld [$2100], a                  ; $3334
    pop hl                         ; $3337
    pop de                         ; $3338
    ldh a, [$ff44]                 ; $3339
    ld c, a                        ; $333b
L_333c:
    ldh a, [$ff44]                 ; $333c
    cp c                           ; $333e
    jr z, L_333c                   ; $333f
    pop bc                         ; $3341
    pop af                         ; $3342
    reti                           ; $3343

; jp hl (trampolin far-call)
JpHlStub:
    jp hl                          ; $3344

SECTION "readable_3345", ROM0[$3345]
    db $c3, $33, $00, $55, $78, $1f, $55, $78, $1f, $55, $78, $1f ; $3345 data/tabel
    db $55, $78, $1f, $55, $78, $1f, $30, $47, $06, $c3, $33, $00 ; $3351 data/tabel
    db $55, $78, $1f, $55, $78, $1f, $55, $78, $1f, $55, $78, $1f ; $335d data/tabel
    db $55, $78, $1f, $c3, $33, $00, $c3, $33, $00, $55, $78, $1f ; $3369 data/tabel
    db $5c, $43, $1d, $75, $46, $1d, $c3, $33, $00, $c3, $33, $00 ; $3375 data/tabel
    db $c3, $33, $00, $c3, $33, $00, $c3, $33, $00, $c3, $33, $00 ; $3381 data/tabel
    db $c3, $33, $00, $c3, $33, $00, $c3, $33, $00, $c3, $33, $00 ; $338d data/tabel
    db $c3, $33, $00, $c3, $33, $00, $c3, $33, $00, $c3, $33, $00 ; $3399 data/tabel
    db $c3, $33, $00, $a6, $4e, $06, $c3, $33, $00, $c3, $33, $00 ; $33a5 data/tabel
    db $c3, $33, $00, $c3, $33, $00, $c3, $33, $00, $55, $78, $1f ; $33b1 data/tabel
    db $c3, $33, $00, $55, $78, $1f ; $33bd data/tabel

SECTION "readable_33c3", ROM0[$33c3]

; auto-repeat tombol: [$cd24] hasil, jeda awal $12, ulang 7 frame
JoypadRepeat:
    ret                            ; $33c3
    db $f0, $8a, $ea, $25, $cd, $f0, $8b, $b7, $21, $26, $cd, $20 ; $33c4 data/tabel
    db $21, $7e, $b7, $28, $06, $35, $af, $ea, $24, $cd, $c9, $af ; $33d0 data/tabel
    db $ea, $24, $cd, $fa, $27, $cd, $b7, $20, $08, $fa, $25, $cd ; $33dc data/tabel
    db $ea, $24, $cd, $3e, $07, $3d, $ea, $27, $cd, $c9, $ea, $24 ; $33e8 data/tabel
    db $cd, $3e, $12, $77, $c9 ; $33f4 data/tabel

; TAC=$02, TMA=$eb, mulai transfer serial SC=$81
TimerHandler:
    push af                        ; $33f9
    ld a, $02                      ; $33fa
    ldh [$ff07], a                 ; $33fc
    ld a, $eb                      ; $33fe
    ldh [$ff05], a                 ; $3400
    ld a, $81                      ; $3402
    ldh [$ff02], a                 ; $3404
    pop af                         ; $3406
    reti                           ; $3407

; far-call $67a7 bank $1f (link serial)
SerialHandler:
    push af                        ; $3408
    push bc                        ; $3409
    push de                        ; $340a
    push hl                        ; $340b
    ld a, [$4000]                  ; $340c
    push af                        ; $340f
    ld a, $1f                      ; $3410
    ld [$2100], a                  ; $3412
    call $67a7                     ; $3415
    pop af                         ; $3418
    ld [$2100], a                  ; $3419
    pop hl                         ; $341c
    pop de                         ; $341d
    pop bc                         ; $341e
    pop af                         ; $341f
    reti                           ; $3420

SECTION "readable_3fba", ROM0[$3fba]

; stub perintah suara/musik $22 -> $25c5
SoundCmd22:
    ld a, $22                      ; $3fba
    jr SoundCmdCall                ; $3fbc

; stub $2a
SoundCmd2A:
    ld a, $2a                      ; $3fbe
    jr SoundCmdCall                ; $3fc0

; stub $26
SoundCmd26:
    ld a, $26                      ; $3fc2
    jr SoundCmdCall                ; $3fc4

; stub $17
SoundCmd17:
    ld a, $17                      ; $3fc6
    jr SoundCmdCall                ; $3fc8

; stub $00
SoundCmd00:
    ld a, $00                      ; $3fca
    jr SoundCmdCall                ; $3fcc

; stub $04
SoundCmd04:
    ld a, $04                      ; $3fce
    jr SoundCmdCall                ; $3fd0

; stub $54
SoundCmd54:
    ld a, $54                      ; $3fd2
    jr SoundCmdCall                ; $3fd4

; stub $1e
SoundCmd1E:
    ld a, $1e                      ; $3fd6
    jr SoundCmdCall                ; $3fd8

; stub $1b
SoundCmd1B:
    ld a, $1b                      ; $3fda

; call $25c5 dengan a=perintah
SoundCmdCall:
    call SoundPlayCmd              ; $3fdc

; ret (entri tabel mode tanpa suara)
RetStub:
    ret                            ; $3fdf

; a=$08; call $25c8
SoundCmd08Alt:
    ld a, $08                      ; $3fe0
    call SoundPlayCmdAlt           ; $3fe2
    ret                            ; $3fe5

SECTION "readable_0297", ROM0[$0297]

; tabel far-call setup 42 mode DMG + 42 CGB (3 byte/entri); sesudahnya kode palet CGB
ModeSetupTable:
    db $6e, $6f, $1f, $19, $40, $01, $39, $50, $02, $01, $40, $03 ; $0297 data/tabel
    db $01, $40, $04, $01, $40, $05, $01, $40, $06, $01, $40, $10 ; $02a3 data/tabel
    db $09, $40, $0e, $0d, $55, $0e, $fe, $5a, $0e, $ab, $61, $0e ; $02af data/tabel
    db $b2, $66, $0e, $a8, $4f, $10, $be, $4f, $10, $8d, $63, $0f ; $02bb data/tabel
    db $01, $40, $1d, $5d, $43, $1d, $a6, $46, $1d, $01, $40, $09 ; $02c7 data/tabel
    db $09, $47, $09, $c2, $4c, $09, $f3, $4d, $09, $00, $4f, $09 ; $02d3 data/tabel
    db $f6, $50, $09, $fe, $51, $09, $a1, $55, $09, $6d, $56, $09 ; $02df data/tabel
    db $0e, $53, $1d, $0e, $53, $1d, $cd, $65, $09, $d4, $67, $09 ; $02eb data/tabel
    db $ec, $56, $1d, $cc, $47, $06, $d0, $40, $1f, $0e, $53, $1d ; $02f7 data/tabel
    db $92, $51, $1d, $a6, $6c, $0f, $01, $40, $07, $80, $6e, $1d ; $0303 data/tabel
    db $01, $40, $02, $18, $73, $1d, $45, $6e, $3f, $01, $40, $21 ; $030f data/tabel
    db $1b, $50, $22, $01, $40, $23, $01, $40, $24, $01, $40, $25 ; $031b data/tabel
    db $01, $40, $26, $01, $40, $30, $01, $40, $2e, $ea, $54, $2e ; $0327 data/tabel
    db $c6, $5a, $2e, $60, $61, $2e, $5a, $66, $2e, $17, $4f, $30 ; $0333 data/tabel
    db $2d, $4f, $30, $8e, $63, $2f, $01, $40, $3d, $50, $43, $3d ; $033f data/tabel
    db $8c, $46, $3d, $01, $40, $29, $fc, $46, $29, $a5, $4c, $29 ; $034b data/tabel
    db $d2, $4d, $29, $db, $4e, $29, $cd, $50, $29, $d1, $51, $29 ; $0357 data/tabel
    db $63, $55, $29, $14, $56, $29, $c9, $52, $3d, $c9, $52, $3d ; $0363 data/tabel
    db $74, $65, $29, $7b, $67, $29, $a7, $56, $3d, $cc, $47, $26 ; $036f data/tabel
    db $01, $40, $3f, $c9, $52, $3d, $60, $51, $3d, $50, $6c, $2f ; $037b data/tabel
    db $01, $40, $27, $30, $6d, $3d, $01, $40, $22, $bb, $71, $3d ; $0387 data/tabel
    db $c9, $f5, $3e, $f0, $e0, $47, $f1, $c9 ; $0393 data/tabel

; muat 64 byte palet BG CGB dari hl ke BCPS/BCPD $ff68/$ff69
LoadBgPalettesCgb:
    ld c, $68                      ; $039b
    ld a, $80                      ; $039d
    ldh [c], a                     ; $039f
    inc c                          ; $03a0
    ld b, $20                      ; $03a1
L_03a3:
    ld a, [hl+]                    ; $03a3
    ldh [c], a                     ; $03a4
    ld a, [hl+]                    ; $03a5
    ldh [c], a                     ; $03a6
    dec b                          ; $03a7
    jr nz, L_03a3                  ; $03a8
    ret                            ; $03aa

; muat 64 byte palet OBJ CGB dari hl ke OCPS/OCPD $ff6a/$ff6b
LoadObjPalettesCgb:
    ld c, $6a                      ; $03ab
    ld a, $80                      ; $03ad
    ldh [c], a                     ; $03af
    inc c                          ; $03b0
    ld b, $20                      ; $03b1
L_03b3:
    ld a, [hl+]                    ; $03b3
    ldh [c], a                     ; $03b4
    ld a, [hl+]                    ; $03b5
    ldh [c], a                     ; $03b6
    dec b                          ; $03b7
    jr nz, L_03b3                  ; $03b8
    ret                            ; $03ba

; salin palet hl ke $dd02, lalu semua palet BG jadi putih $7fff
InitBgPalettesWhite:
    ld de, $dd02                   ; $03bb
    ld b, $40                      ; $03be
    call CopyBytesB                ; $03c0
    xor a                          ; $03c3
    ld [$cd22], a                  ; $03c4
    inc a                          ; $03c7
    ld [$cd23], a                  ; $03c8
    ld c, $68                      ; $03cb
    ld a, $80                      ; $03cd
    ldh [c], a                     ; $03cf
    inc c                          ; $03d0
    ld b, $20                      ; $03d1
L_03d3:
    ld a, $ff                      ; $03d3
    ldh [c], a                     ; $03d5
    ld a, $7f                      ; $03d6
    ldh [c], a                     ; $03d8
    dec b                          ; $03d9
    jr nz, L_03d3                  ; $03da
    ret                            ; $03dc

; muat 8 byte palet OBJ indeks 24 dari hl
LoadObjPalette3:
    ld b, $98                      ; $03dd
    call LoadObjPalette8           ; $03df
    ret                            ; $03e2

; muat 8 byte palet OBJ indeks 16 dari hl
LoadObjPalette2:
    ld b, $90                      ; $03e3
    call LoadObjPalette8           ; $03e5
    ret                            ; $03e8

; muat 8 byte palet OBJ indeks 40 dari hl
LoadObjPalette5:
    ld b, $a8                      ; $03e9
    call LoadObjPalette8           ; $03eb
    ret                            ; $03ee

; muat 8 byte palet OBJ indeks 56 dari hl
LoadObjPalette7:
    ld b, $b8                      ; $03ef
    call LoadObjPalette8           ; $03f1
    ret                            ; $03f4
    db $06, $a0, $cd, $07, $04, $c9 ; $03f5 data/tabel

; muat 8 byte palet OBJ indeks 48 dari hl
LoadObjPalette6:
    ld b, $b0                      ; $03fb
    call LoadObjPalette8           ; $03fd
    ret                            ; $0400

; muat 8 byte palet BG indeks 56 dari hl
LoadBgPalette7:
    ld b, $b8                      ; $0401
    call LoadBgPalette8            ; $0403
    ret                            ; $0406

; inti muat palet OBJ: indeks b, 8 byte dari hl, tunggu VRAM
LoadObjPalette8:
    ld c, $6a                      ; $0407
    ld a, b                        ; $0409
    ldh [c], a                     ; $040a
    ld c, $6b                      ; $040b
    ld d, $08                      ; $040d
L_040f:
    call WaitVramSafe              ; $040f
    ld a, [hl+]                    ; $0412
    ldh [c], a                     ; $0413
    dec d                          ; $0414
    jr nz, L_040f                  ; $0415
    ret                            ; $0417

; inti muat palet BG: indeks b, 8 byte dari hl, tunggu VRAM
LoadBgPalette8:
    ld c, $68                      ; $0418
    ld a, b                        ; $041a
    ldh [c], a                     ; $041b
    ld c, $69                      ; $041c
    ld d, $08                      ; $041e
L_0420:
    call WaitVramSafe              ; $0420
    ld a, [hl+]                    ; $0423
    ldh [c], a                     ; $0424
    dec d                          ; $0425
    jr nz, L_0420                  ; $0426
    ret                            ; $0428

; muat palet OBJ bawaan $043d/$0445
LoadDefaultObjPalettes:
    ld hl, $043d                   ; $0429
    call LoadObjPalette7           ; $042c
    ld hl, $0445                   ; $042f
    call LoadObjPalette3           ; $0432
    ret                            ; $0435

; muat palet OBJ 7 bawaan $044d
LoadDefaultObjPalette7:
    ld hl, $044d                   ; $0436
    call LoadObjPalette7           ; $0439
    ret                            ; $043c
    db $7c, $4e, $84, $00, $6f, $2d, $7f, $47, $7c, $4e, $84, $00 ; $043d data/tabel
    db $6f, $2d, $7f, $47, $7c, $4e, $84, $00, $00, $1b, $f8, $03 ; $0449 data/tabel

; gambar tile bingkai window $0463 ke tilemap $9c00 (20x5)
DrawDialogFrameTiles:
    ld hl, $9c00                   ; $0455
    ld de, $0463                   ; $0458
    ld b, $14                      ; $045b
    ld c, $05                      ; $045d
    call CopyRows                  ; $045f
    ret                            ; $0462
    db $a0, $a1, $a1, $a1, $a1, $a1, $a1, $a1, $a1, $a1, $a1, $a1 ; $0463 data/tabel
    db $a1, $a1, $a1, $a1, $a1, $a1, $a1, $a2, $f9, $a8, $a8, $a8 ; $046f data/tabel
    db $a8, $a8, $a8, $a8, $a8, $a8, $a8, $a8, $a8, $a8, $a8, $a8 ; $047b data/tabel
    db $a8, $a8, $a8, $a5, $f9, $a8, $a8, $a8, $a8, $a8, $a8, $a8 ; $0487 data/tabel
    db $a8, $a8, $a8, $a8, $a8, $a8, $a8, $a8, $a8, $a8, $a8, $a5 ; $0493 data/tabel
    db $f9, $a8, $a8, $a8, $a8, $a8, $a8, $a8, $a8, $a8, $a8, $a8 ; $049f data/tabel
    db $a8, $a8, $a8, $a8, $a8, $a8, $a8, $a5, $a3, $5b, $5b, $5b ; $04ab data/tabel
    db $5b, $5b, $5b, $5b, $5b, $5b, $5b, $5b, $5b, $5b, $5b, $5b ; $04b7 data/tabel
    db $5b, $5b, $5b, $a4 ; $04c3 data/tabel

SECTION "readable_0576", ROM0[$0576]

; tabel far-call VBlank 42 mode DMG + 42 CGB (3 byte/entri), data saja
ModeVBlankTable:
    db $2a, $70, $1f, $e2, $41, $01, $a0, $52, $02, $28, $41, $03 ; $0576 data/tabel
    db $21, $41, $04, $c8, $40, $05, $b9, $40, $06, $f2, $40, $10 ; $0582 data/tabel
    db $40, $41, $0e, $db, $55, $0e, $ed, $5b, $0e, $96, $62, $0e ; $058e data/tabel
    db $92, $67, $0e, $67, $50, $10, $7b, $50, $10, $80, $64, $0f ; $059a data/tabel
    db $a4, $40, $1d, $58, $44, $1d, $e2, $47, $1d, $c6, $40, $09 ; $05a6 data/tabel
    db $1e, $47, $09, $d8, $4c, $09, $09, $4e, $09, $16, $4f, $09 ; $05b2 data/tabel
    db $0c, $51, $09, $5d, $52, $09, $41, $56, $09, $33, $57, $09 ; $05be data/tabel
    db $3d, $53, $1d, $3d, $53, $1d, $5e, $66, $09, $1a, $68, $09 ; $05ca data/tabel
    db $a5, $57, $1d, $24, $49, $06, $8b, $41, $1f, $3d, $53, $1d ; $05d6 data/tabel
    db $1d, $52, $1d, $41, $6d, $0f, $73, $40, $07, $41, $6f, $1d ; $05e2 data/tabel
    db $79, $41, $02, $df, $73, $1d, $01, $6f, $3f, $d3, $41, $21 ; $05ee data/tabel
    db $f9, $51, $22, $1b, $41, $23, $14, $41, $24, $b8, $40, $25 ; $05fa data/tabel
    db $b9, $40, $26, $d7, $40, $30, $1c, $41, $2e, $ab, $55, $2e ; $0606 data/tabel
    db $a2, $5b, $2e, $3e, $62, $2e, $2d, $67, $2e, $c9, $4f, $30 ; $0612 data/tabel
    db $dd, $4f, $30, $74, $64, $2f, $97, $40, $3d, $3e, $44, $3d ; $061e data/tabel
    db $b0, $47, $3d, $b9, $40, $29, $0e, $47, $29, $b7, $4c, $29 ; $062a data/tabel
    db $e4, $4d, $29, $ed, $4e, $29, $df, $50, $29, $2c, $52, $29 ; $0636 data/tabel
    db $e8, $55, $29, $da, $56, $29, $f8, $52, $3d, $f8, $52, $3d ; $0642 data/tabel
    db $05, $66, $29, $c1, $67, $29, $53, $57, $3d, $ea, $48, $26 ; $064e data/tabel
    db $af, $40, $3f, $f8, $52, $3d, $d8, $51, $3d, $de, $6c, $2f ; $065a data/tabel
    db $66, $40, $27, $e4, $6d, $3d, $6b, $41, $22, $75, $72, $3d ; $0666 data/tabel
    db $c9 ; $0672 data/tabel

SECTION "readable_1850", ROM0[$1850]

; rst $08: handler entitas pasture bank 18, indeks a (18 entri)
DispatchPastureEntity:
    rst $08                        ; $1850
    db $8a, $73, $12, $8e, $73, $12, $92, $73, $12, $96, $73, $12 ; $1851 data/tabel
    db $9a, $73, $12, $9e, $73, $12, $a2, $73, $12, $a6, $73, $12 ; $185d data/tabel
    db $aa, $73, $12, $ae, $73, $12, $b2, $73, $12, $b6, $73, $12 ; $1869 data/tabel
    db $ba, $73, $12, $be, $73, $12, $c2, $73, $12, $c6, $73, $12 ; $1875 data/tabel
    db $ca, $73, $12, $ce, $73, $12 ; $1881 data/tabel

; rst $08: handler entitas sapi bank 18, indeks a (22 entri)
DispatchCowEntity:
    rst $08                        ; $1887
    db $e6, $73, $12, $08, $74, $12, $2a, $74, $12, $4c, $74, $12 ; $1888 data/tabel
    db $6e, $74, $12, $90, $74, $12, $b2, $74, $12, $d4, $74, $12 ; $1894 data/tabel
    db $f6, $74, $12, $18, $75, $12, $3a, $75, $12, $5c, $75, $12 ; $18a0 data/tabel
    db $7e, $75, $12, $a0, $75, $12, $c2, $75, $12, $e4, $75, $12 ; $18ac data/tabel
    db $06, $76, $12, $28, $76, $12, $4a, $76, $12, $6c, $76, $12 ; $18b8 data/tabel
    db $8e, $76, $12, $b0, $76, $12, $d2, $76, $12, $f4, $76, $12 ; $18c4 data/tabel

; rst $08: handler entitas ayam bank 18, indeks a (8 entri)
DispatchChickenEntity:
    rst $08                        ; $18d0
    db $2a, $77, $12, $4c, $77, $12, $6e, $77, $12, $90, $77, $12 ; $18d1 data/tabel
    db $b2, $77, $12, $d4, $77, $12, $f6, $77, $12 ; $18dd data/tabel

; rst $08: handler entitas area luar bank 18, indeks a (5 entri)
DispatchOutdoorEntity:
    rst $08                        ; $18e6
    db $a8, $78, $12, $bb, $78, $12, $ce, $78, $12, $d5, $78, $12 ; $18e7 data/tabel
    db $dc, $78, $12 ; $18f3 data/tabel

; far-call $54cd bank 5 (collision/grid)
FarCallBank5_54CD:
    ld hl, $54cd                   ; $18f6
    ld a, $05                      ; $18f9
    call FarCall                   ; $18fb
    ret                            ; $18fe

; far-call $55a9 bank 5
FarCallBank5_55A9:
    ld hl, $55a9                   ; $18ff
    ld a, $05                      ; $1902
    call FarCall                   ; $1904
    ret                            ; $1907

; far-call $5689 bank 5
FarCallBank5_5689:
    ld hl, $5689                   ; $1908
    ld a, $05                      ; $190b
    call FarCall                   ; $190d
    ret                            ; $1910

; far-call $5774 bank 5
FarCallBank5_5774:
    ld hl, $5774                   ; $1911
    ld a, $05                      ; $1914
    call FarCall                   ; $1916
    ret                            ; $1919

; far-call $585f bank 5
FarCallBank5_585F:
    ld hl, $585f                   ; $191a
    ld a, $05                      ; $191d
    call FarCall                   ; $191f
    ret                            ; $1922

; START: slot inventaris [$b8fb] maju 0-2, spawn barang terpilih bila ada
CycleInventorySlot:
    ld a, [$cb4a]                  ; $1923
    or a                           ; $1926
    ret nz                         ; $1927
    ld a, [$cb84]                  ; $1928
    or a                           ; $192b
    ret nz                         ; $192c
    ld a, [$cb8b]                  ; $192d
    or a                           ; $1930
    ret nz                         ; $1931
    ld a, $42                      ; $1932
    call SoundPlayCmdAlt2          ; $1934
    ld a, $38                      ; $1937
    ld [$c912], a                  ; $1939
    ld a, $21                      ; $193c
    call SetPlayerAnim             ; $193e
    ld a, [$b8fb]                  ; $1941
    inc a                          ; $1944
    cp $03                         ; $1945
    jr nz, L_194a                  ; $1947
    xor a                          ; $1949
L_194a:
    ld [$b8fb], a                  ; $194a
    ld hl, $b8f8                   ; $194d
    add a, l                       ; $1950
    ld l, a                        ; $1951
    ld a, $00                      ; $1952
    adc a, h                       ; $1954
    ld h, a                        ; $1955
    ld a, [hl]                     ; $1956
    cp $ff                         ; $1957
    ret z                          ; $1959
    call DispatchStoreB93C         ; $195a
    ret                            ; $195d

; alamat tilemap $9800 dari posisi pemain [$c60a/$c60b] + offset b/c + scroll
PlayerTilemapAddr:
    ld a, [$c60a]                  ; $195e
    add a, b                       ; $1961
    ld l, a                        ; $1962
    ld h, $00                      ; $1963
    ldh a, [$ff93]                 ; $1965
    ld e, a                        ; $1967
    ldh a, [$ff94]                 ; $1968
    ld d, a                        ; $196a
    add hl, de                     ; $196b
    ld a, l                        ; $196c
    srl a                          ; $196d
    srl a                          ; $196f
    srl a                          ; $1971
    push af                        ; $1973
    ld a, [$c60b]                  ; $1974
    add a, c                       ; $1977
    ld l, a                        ; $1978
    ld h, $00                      ; $1979
    ldh a, [$ff91]                 ; $197b
    ld e, a                        ; $197d
    ldh a, [$ff92]                 ; $197e
    ld d, a                        ; $1980
    add hl, de                     ; $1981
    ld a, l                        ; $1982
    srl a                          ; $1983
    srl a                          ; $1985
    srl a                          ; $1987
    ld c, $20                      ; $1989
    call Mul8                      ; $198b
    ld de, $9800                   ; $198e
    add hl, de                     ; $1991
    pop af                         ; $1992
    add a, l                       ; $1993
    ld l, a                        ; $1994
    ld a, $00                      ; $1995
    adc a, h                       ; $1997
    ld h, a                        ; $1998
    ret                            ; $1999

; bungkus alamat tilemap hl antara $9800-$9bff dan $9c00-$9fff
WrapTilemapAddr:
    ld a, h                        ; $199a
    cp $98                         ; $199b
    jr c, L_19a6                   ; $199d
    cp $9c                         ; $199f
    ret c                          ; $19a1
    sub $04                        ; $19a2
    ld h, a                        ; $19a4
    ret                            ; $19a5
L_19a6:
    add a, $04                     ; $19a6
    ld h, a                        ; $19a8
    ret                            ; $19a9

; cek entitas $c7a0 dekat pemain (ambang x 11, y 28/4): hasil [$cb89]
CheckEntityC7A0Near:
    ld a, [$cb84]                  ; $19aa
    or a                           ; $19ad
    jr nz, L_19f2                  ; $19ae
    xor a                          ; $19b0
    ld [$cb89], a                  ; $19b1
    ld a, [$c7a0]                  ; $19b4
    or a                           ; $19b7
    ret z                          ; $19b8
    ld a, [$c60a]                  ; $19b9
    add a, d                       ; $19bc
    ld b, a                        ; $19bd
    ld a, [$c7aa]                  ; $19be
    sub b                          ; $19c1
    bit 7, a                       ; $19c2
    jr z, L_19c8                   ; $19c4
    cpl                            ; $19c6
    inc a                          ; $19c7
L_19c8:
    cp $0b                         ; $19c8
    ret nc                         ; $19ca
    ld a, [$c60b]                  ; $19cb
    add a, e                       ; $19ce
    ld b, a                        ; $19cf
    ld a, [$c7ab]                  ; $19d0
    cp b                           ; $19d3
    jr nc, L_19e2                  ; $19d4
    sub b                          ; $19d6
    bit 7, a                       ; $19d7
    jr z, L_19dd                   ; $19d9
    cpl                            ; $19db
    inc a                          ; $19dc
L_19dd:
    cp $1c                         ; $19dd
    ret nc                         ; $19df
    jr L_19ec                      ; $19e0
L_19e2:
    sub b                          ; $19e2
    bit 7, a                       ; $19e3
    jr z, L_19e9                   ; $19e5
    cpl                            ; $19e7
    inc a                          ; $19e8
L_19e9:
    cp $04                         ; $19e9
    ret nc                         ; $19eb
L_19ec:
    ld a, $01                      ; $19ec
    ld [$cb89], a                  ; $19ee
    ret                            ; $19f1
L_19f2:
    xor a                          ; $19f2
    ld [$cb89], a                  ; $19f3
    ret                            ; $19f6

; stamina [$b8ed] -= b (clamp 0); peringatan lelah [$cb91] dari tabel $1aba indeks [$b904]; 0 = batalkan pemanggil
SpendStaminaWarn:
    ld a, [$b8ed]                  ; $19f7
    or a                           ; $19fa
    jp z, L_1aae                   ; $19fb
    sub b                          ; $19fe
    ld [$b8ed], a                  ; $19ff
    jr nc, L_1a08                  ; $1a02
    xor a                          ; $1a04
    ld [$b8ed], a                  ; $1a05
L_1a08:
    ld a, [$b8ed]                  ; $1a08
    ld c, a                        ; $1a0b
    ld a, b                        ; $1a0c
    cp $01                         ; $1a0d
    jr z, L_1a19                   ; $1a0f
    cp $02                         ; $1a11
    jr z, L_1a3a                   ; $1a13
    jp L_1a65                      ; $1a15
    db $c9 ; $1a18 data/tabel
L_1a19:
    ld hl, $1aba                   ; $1a19
    ld a, [$b904]                  ; $1a1c
    add a, a                       ; $1a1f
    add a, a                       ; $1a20
    add a, l                       ; $1a21
    ld l, a                        ; $1a22
    ld a, $00                      ; $1a23
    adc a, h                       ; $1a25
    ld h, a                        ; $1a26
    ld a, [hl+]                    ; $1a27
    cp c                           ; $1a28
    jr z, L_1a9c                   ; $1a29
    ld a, [hl+]                    ; $1a2b
    cp c                           ; $1a2c
    jr z, L_1aa2                   ; $1a2d
    ld a, [hl+]                    ; $1a2f
    cp c                           ; $1a30
    jp z, L_1aa8                   ; $1a31
    ld a, [hl]                     ; $1a34
    cp c                           ; $1a35
    jp z, L_1ab4                   ; $1a36
    ret                            ; $1a39
L_1a3a:
    ld hl, $1aba                   ; $1a3a
    ld a, [$b904]                  ; $1a3d
    add a, a                       ; $1a40
    add a, a                       ; $1a41
    add a, l                       ; $1a42
    ld l, a                        ; $1a43
    ld a, $00                      ; $1a44
    adc a, h                       ; $1a46
    ld h, a                        ; $1a47
    ld a, [hl+]                    ; $1a48
    cp c                           ; $1a49
    jr z, L_1a9c                   ; $1a4a
    dec a                          ; $1a4c
    cp c                           ; $1a4d
    jr z, L_1a9c                   ; $1a4e
    ld a, [hl+]                    ; $1a50
    cp c                           ; $1a51
    jr z, L_1aa2                   ; $1a52
    dec a                          ; $1a54
    cp c                           ; $1a55
    jr z, L_1aa2                   ; $1a56
    ld a, [hl+]                    ; $1a58
    cp c                           ; $1a59
    jr z, L_1aa8                   ; $1a5a
    dec a                          ; $1a5c
    cp c                           ; $1a5d
    jr z, L_1aa8                   ; $1a5e
    ld a, [hl]                     ; $1a60
    cp c                           ; $1a61
    jr z, L_1ab4                   ; $1a62
    ret                            ; $1a64
L_1a65:
    ld hl, $1aba                   ; $1a65
    ld a, [$b904]                  ; $1a68
    add a, a                       ; $1a6b
    add a, a                       ; $1a6c
    add a, l                       ; $1a6d
    ld l, a                        ; $1a6e
    ld a, $00                      ; $1a6f
    adc a, h                       ; $1a71
    ld h, a                        ; $1a72
    ld a, [hl+]                    ; $1a73
    cp c                           ; $1a74
    jr z, L_1a9c                   ; $1a75
    dec a                          ; $1a77
    cp c                           ; $1a78
    jr z, L_1a9c                   ; $1a79
    dec a                          ; $1a7b
    cp c                           ; $1a7c
    jr z, L_1a9c                   ; $1a7d
    ld a, [hl+]                    ; $1a7f
    cp c                           ; $1a80
    jr z, L_1aa2                   ; $1a81
    dec a                          ; $1a83
    cp c                           ; $1a84
    jr z, L_1aa2                   ; $1a85
    dec a                          ; $1a87
    cp c                           ; $1a88
    jr z, L_1aa2                   ; $1a89
    ld a, [hl+]                    ; $1a8b
    cp c                           ; $1a8c
    jr z, L_1aa8                   ; $1a8d
    dec a                          ; $1a8f
    cp c                           ; $1a90
    jr z, L_1aa8                   ; $1a91
    dec a                          ; $1a93
    cp c                           ; $1a94
    jr z, L_1aa8                   ; $1a95
    ld a, [hl]                     ; $1a97
    cp c                           ; $1a98
    jr z, L_1ab4                   ; $1a99
    ret                            ; $1a9b
L_1a9c:
    ld a, $b4                      ; $1a9c
    ld [$cb91], a                  ; $1a9e
    ret                            ; $1aa1
L_1aa2:
    ld a, $6e                      ; $1aa2
    ld [$cb91], a                  ; $1aa4
    ret                            ; $1aa7
L_1aa8:
    ld a, $50                      ; $1aa8
    ld [$cb91], a                  ; $1aaa
    ret                            ; $1aad
L_1aae:
    pop hl                         ; $1aae
    ld a, $01                      ; $1aaf
    ld [$c912], a                  ; $1ab1
L_1ab4:
    ld a, $a0                      ; $1ab4
    ld [$cb91], a                  ; $1ab6
    ret                            ; $1ab9
    db $32, $21, $11, $00, $37, $25, $12, $00, $3c, $28, $14, $00 ; $1aba data/tabel
    db $41, $2b, $16, $00, $46, $2f, $18, $00, $4b, $32, $19, $00 ; $1ac6 data/tabel
    db $50, $35, $1b, $00, $55, $39, $1c, $00, $5a, $3c, $1e, $00 ; $1ad2 data/tabel
    db $5f, $3f, $20, $00, $64, $43, $21, $00 ; $1ade data/tabel

SECTION "readable_1cf1", ROM0[$1cf1]
    db $af, $af, $af, $af, $af, $af, $af, $af, $af, $af, $af, $af ; $1cf1 data/tabel
    db $af, $af ; $1cfd data/tabel

; shipping barang dipegang [$b93c]: harga tabel $1d4e ke akumulator [$b93d] clamp 50000, hanya 06:00-16:59, bukan mode 38-41
AddShipping:
    ld a, [$c0a7]                  ; $1cff
    cp $26                         ; $1d02
    ret z                          ; $1d04
    cp $27                         ; $1d05
    ret z                          ; $1d07
    cp $29                         ; $1d08
    ret z                          ; $1d0a
    ld a, [$b882]                  ; $1d0b
    cp $11                         ; $1d0e
    ret nc                         ; $1d10
    cp $06                         ; $1d11
    ret c                          ; $1d13
    ld hl, $b93f                   ; $1d14
    call IncCounter24Clamp         ; $1d17
    ld hl, $ba35                   ; $1d1a
    call IncCounter24Clamp         ; $1d1d
    ld a, [$b93c]                  ; $1d20
    ld hl, $1d4e                   ; $1d23
    call GetTablePtr2              ; $1d26
    ld d, h                        ; $1d29
    ld e, l                        ; $1d2a
    ld a, [$b93d]                  ; $1d2b
    ld l, a                        ; $1d2e
    ld a, [$b93e]                  ; $1d2f
    ld h, a                        ; $1d32
    add hl, de                     ; $1d33
    ld a, h                        ; $1d34
    cp $c3                         ; $1d35
    jr c, L_1d42                   ; $1d37
    ld a, l                        ; $1d39
    cp $50                         ; $1d3a
    jr c, L_1d42                   ; $1d3c
    ld l, $50                      ; $1d3e
    ld h, $c3                      ; $1d40
L_1d42:
    ld a, l                        ; $1d42
    ld [$b93d], a                  ; $1d43
    ld a, h                        ; $1d46
    ld [$b93e], a                  ; $1d47
    call FormatB93D                ; $1d4a
    ret                            ; $1d4d
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $1d4e data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $1d5a data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $1d66 data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $1d72 data/tabel
    db $00, $00, $00, $00, $96, $00, $78, $00, $00, $00, $00, $00 ; $1d7e data/tabel
    db $00, $00, $3c, $00, $00, $00, $50, $00, $00, $00, $5e, $01 ; $1d8a data/tabel
    db $00, $00, $fa, $00, $00, $00, $96, $00, $00, $00, $46, $00 ; $1d96 data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $1da2 data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $1dae data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $1dba data/tabel
    db $64, $00, $00, $00, $00, $00, $00, $00, $2c, $01, $2c, $01 ; $1dc6 data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $1dd2 data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $1dde data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $1dea data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $1df6 data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $1e02 data/tabel
    db $00, $00, $f4, $01, $f4, $01, $f4, $01, $f4, $01, $f4, $01 ; $1e0e data/tabel
    db $f4, $01, $00, $00, $00, $00, $96, $00, $3c, $00, $50, $00 ; $1e1a data/tabel
    db $96, $00, $00, $00, $00, $00, $00, $00, $00, $00, $dc, $05 ; $1e26 data/tabel

; alirkan tile sprite pemain dari bank $0a DMG/$2a CGB ke VRAM bertahap per frame
StreamPlayerTiles:
    ld a, $0a                      ; $1e32
    ldh [$ffab], a                 ; $1e34
    ld a, $7a                      ; $1e36
    ldh [$ffac], a                 ; $1e38
    ld a, $79                      ; $1e3a
    ldh [$ffad], a                 ; $1e3c
    ld a, [$c0bb]                  ; $1e3e
    or a                           ; $1e41
    jr nz, L_1e50                  ; $1e42
    ld a, $2a                      ; $1e44
    ldh [$ffab], a                 ; $1e46
    ld a, $b0                      ; $1e48
    ldh [$ffac], a                 ; $1e4a
    ld a, $79                      ; $1e4c
    ldh [$ffad], a                 ; $1e4e
L_1e50:
    ld a, [$cc76]                  ; $1e50
    inc a                          ; $1e53
    ld [$cc76], a                  ; $1e54
    cp $10                         ; $1e57
    jr z, L_1ec4                   ; $1e59
    cp $20                         ; $1e5b
    ret nz                         ; $1e5d
    xor a                          ; $1e5e
    ld [$cc76], a                  ; $1e5f
    ld a, [$4000]                  ; $1e62
    ldh [$ffa4], a                 ; $1e65
    ldh a, [$ffab]                 ; $1e67
    ld [$2100], a                  ; $1e69
L_1e6c:
    ld hl, $1f1c                   ; $1e6c
    ld a, [$cc77]                  ; $1e6f
    call GetTablePtr2              ; $1e72
    ld a, [$cc76]                  ; $1e75
    call GetTablePtr2              ; $1e78
    ldh a, [$ffac]                 ; $1e7b
    ld e, a                        ; $1e7d
    ldh a, [$ffad]                 ; $1e7e
    ld d, a                        ; $1e80
    add hl, de                     ; $1e81
    ld d, h                        ; $1e82
    ld e, l                        ; $1e83
    ld hl, $1f14                   ; $1e84
    ld a, [$cc76]                  ; $1e87
    call GetTablePtr2              ; $1e8a
    ld b, $10                      ; $1e8d
L_1e8f:
    di                             ; $1e8f
L_1e90:
    ldh a, [$ff41]                 ; $1e90
    bit 1, a                       ; $1e92
    jr nz, L_1e90                  ; $1e94
    ld a, [de]                     ; $1e96
    ld [hl+], a                    ; $1e97
    inc de                         ; $1e98
    ei                             ; $1e99
    dec b                          ; $1e9a
    jr nz, L_1e8f                  ; $1e9b
    ld a, [$cc76]                  ; $1e9d
    inc a                          ; $1ea0
    ld [$cc76], a                  ; $1ea1
    cp $04                         ; $1ea4
    jr c, L_1e6c                   ; $1ea6
    xor a                          ; $1ea8
    ld [$cc76], a                  ; $1ea9
    ldh a, [$ffa4]                 ; $1eac
    ld [$2100], a                  ; $1eae
    ld a, [$cc77]                  ; $1eb1
    cp $00                         ; $1eb4
    jr nz, L_1ebe                  ; $1eb6
    ld a, $01                      ; $1eb8
    ld [$cc77], a                  ; $1eba
    ret                            ; $1ebd
L_1ebe:
    ld a, $00                      ; $1ebe
    ld [$cc77], a                  ; $1ec0
    ret                            ; $1ec3
L_1ec4:
    xor a                          ; $1ec4
    ld [$cc78], a                  ; $1ec5
    ld a, [$4000]                  ; $1ec8
    ldh [$ffa4], a                 ; $1ecb
    ldh a, [$ffab]                 ; $1ecd
    ld [$2100], a                  ; $1ecf
L_1ed2:
    ld hl, $1f40                   ; $1ed2
    ld a, [$cc77]                  ; $1ed5
    call GetTablePtr2              ; $1ed8
    ld a, [$cc78]                  ; $1edb
    call GetTablePtr2              ; $1ede
    ldh a, [$ffac]                 ; $1ee1
    ld e, a                        ; $1ee3
    ldh a, [$ffad]                 ; $1ee4
    ld d, a                        ; $1ee6
    add hl, de                     ; $1ee7
    ld d, h                        ; $1ee8
    ld e, l                        ; $1ee9
    ld hl, $1f30                   ; $1eea
    ld a, [$cc78]                  ; $1eed
    call GetTablePtr2              ; $1ef0
    ld b, $10                      ; $1ef3
L_1ef5:
    di                             ; $1ef5
L_1ef6:
    ldh a, [$ff41]                 ; $1ef6
    bit 1, a                       ; $1ef8
    jr nz, L_1ef6                  ; $1efa
    ld a, [de]                     ; $1efc
    ld [hl+], a                    ; $1efd
    inc de                         ; $1efe
    ei                             ; $1eff
    dec b                          ; $1f00
    jr nz, L_1ef5                  ; $1f01
    ld a, [$cc78]                  ; $1f03
    inc a                          ; $1f06
    ld [$cc78], a                  ; $1f07
    cp $08                         ; $1f0a
    jr c, L_1ed2                   ; $1f0c
    ldh a, [$ffa4]                 ; $1f0e
    ld [$2100], a                  ; $1f10
    ret                            ; $1f13
    db $60, $96, $70, $96, $60, $97, $70, $97, $20, $1f, $28, $1f ; $1f14 data/tabel
    db $40, $01, $50, $01, $60, $01, $70, $01, $00, $01, $10, $01 ; $1f20 data/tabel
    db $20, $01, $30, $01, $80, $90, $90, $90, $80, $91, $90, $91 ; $1f2c data/tabel
    db $80, $92, $90, $92, $80, $93, $90, $93, $44, $1f, $54, $1f ; $1f38 data/tabel
    db $80, $00, $90, $00, $a0, $00, $b0, $00, $c0, $00, $d0, $00 ; $1f44 data/tabel
    db $e0, $00, $f0, $00, $00, $00, $10, $00, $20, $00, $30, $00 ; $1f50 data/tabel
    db $40, $00, $50, $00, $60, $00, $70, $00 ; $1f5c data/tabel

; penghitung 24-bit [hl] += 1, clamp 99999
IncCounter24Clamp:
    ld a, [hl]                     ; $1f64
    inc a                          ; $1f65
    ld [hl], a                     ; $1f66
    or a                           ; $1f67
    jr nz, L_1f77                  ; $1f68
    inc hl                         ; $1f6a
    ld a, [hl]                     ; $1f6b
    inc a                          ; $1f6c
    ld [hl], a                     ; $1f6d
    or a                           ; $1f6e
    jr nz, L_1f78                  ; $1f6f
    inc hl                         ; $1f71
    ld a, [hl]                     ; $1f72
    inc a                          ; $1f73
    ld [hl], a                     ; $1f74
    jr L_1f79                      ; $1f75
L_1f77:
    inc hl                         ; $1f77
L_1f78:
    inc hl                         ; $1f78
L_1f79:
    ld a, [hl]                     ; $1f79
    cp $01                         ; $1f7a
    ret nz                         ; $1f7c
    dec hl                         ; $1f7d
    ld a, [hl]                     ; $1f7e
    cp $86                         ; $1f7f
    ret c                          ; $1f81
    dec hl                         ; $1f82
    ld a, [hl]                     ; $1f83
    cp $9f                         ; $1f84
    ret c                          ; $1f86
    ld a, $9f                      ; $1f87
    ld [hl+], a                    ; $1f89
    ld a, $86                      ; $1f8a
    ld [hl+], a                    ; $1f8c
    ld a, $01                      ; $1f8d
    ld [hl], a                     ; $1f8f
    ret                            ; $1f90

; CGB: tulis atribut tile dari tabel $1fd8 menurut tile [hl-1] ke [de]
WriteCgbAttrFromTile:
    ld a, [$c0bb]                  ; $1f91
    or a                           ; $1f94
    ret z                          ; $1f95
    push hl                        ; $1f96
    dec hl                         ; $1f97
    ld c, $4f                      ; $1f98
    ld a, $01                      ; $1f9a
    ldh [c], a                     ; $1f9c
    ld a, [hl]                     ; $1f9d
    ld hl, $1fd8                   ; $1f9e
    add a, l                       ; $1fa1
    ld l, a                        ; $1fa2
    ld a, $00                      ; $1fa3
    adc a, h                       ; $1fa5
    ld h, a                        ; $1fa6
L_1fa7:
    ldh a, [$ff41]                 ; $1fa7
    and $02                        ; $1fa9
    jr nz, L_1fa7                  ; $1fab
    ld a, [hl]                     ; $1fad
    ld [de], a                     ; $1fae
    ld c, $4f                      ; $1faf
    xor a                          ; $1fb1
    ldh [c], a                     ; $1fb2
    pop hl                         ; $1fb3
    ret                            ; $1fb4

; CGB: tulis atribut tile a dari tabel $1fd8 ke [hl]
WriteCgbAttr:
    ldh [$ffaa], a                 ; $1fb5
    push hl                        ; $1fb7
    ld c, $4f                      ; $1fb8
    ld a, $01                      ; $1fba
    ldh [c], a                     ; $1fbc
    call WaitVramSafe              ; $1fbd
    ldh a, [$ffaa]                 ; $1fc0
    ld hl, $1fd8                   ; $1fc2
    add a, l                       ; $1fc5
    ld l, a                        ; $1fc6
    ld a, $00                      ; $1fc7
    adc a, h                       ; $1fc9
    ld h, a                        ; $1fca
    ld a, [hl]                     ; $1fcb
    pop hl                         ; $1fcc
    ld [hl], a                     ; $1fcd
    ld c, $4f                      ; $1fce
    xor a                          ; $1fd0
    ldh [c], a                     ; $1fd1
    call WaitVramSafe              ; $1fd2
    ldh a, [$ffaa]                 ; $1fd5
    ret                            ; $1fd7
    db $00, $04, $00, $03, $03, $01, $01, $00, $00, $00, $00, $00 ; $1fd8 data/tabel
    db $03, $03, $03, $03, $00, $00, $00, $03, $03, $01, $01, $00 ; $1fe4 data/tabel
    db $00, $00, $00, $00, $00, $03, $03, $03, $00, $00, $00, $00 ; $1ff0 data/tabel
    db $03, $03, $03, $05, $05, $07, $07, $06, $06, $05, $05, $00 ; $1ffc data/tabel
    db $00, $00, $00, $00, $03, $03, $03, $05, $05, $07, $07, $06 ; $2008 data/tabel
    db $06, $05, $05, $00, $00, $00, $00, $00, $03, $03, $03, $05 ; $2014 data/tabel
    db $05, $00, $01, $01, $00, $00, $06, $05, $00, $00, $00, $00 ; $2020 data/tabel
    db $02, $02, $02, $05, $05, $04, $04, $00, $00, $00, $06, $05 ; $202c data/tabel
    db $00, $00, $00, $00, $02, $02, $02, $06, $06, $00, $00, $00 ; $2038 data/tabel
    db $00, $00, $06, $05, $00, $00, $00, $00, $02, $02, $02, $06 ; $2044 data/tabel
    db $06, $00, $00, $00, $00, $00, $06, $05, $00, $00, $00, $00 ; $2050 data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $205c data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $2068 data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $2074 data/tabel
    db $00, $00, $00, $04, $04, $04, $00, $00, $00, $00, $00, $00 ; $2080 data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $04, $04, $00, $00 ; $208c data/tabel
    db $04, $04, $04, $04, $04, $00, $04, $04, $04, $00, $06, $06 ; $2098 data/tabel
    db $05, $05, $00, $00, $04, $04, $04, $04, $04, $00, $04, $04 ; $20a4 data/tabel
    db $04, $00, $06, $06, $05, $05, $00, $00, $04, $04, $04, $04 ; $20b0 data/tabel
    db $04, $00, $04, $04, $00, $00, $06, $06, $05, $05, $00, $00 ; $20bc data/tabel
    db $04, $04, $04, $04, $04, $00, $04, $04, $00, $00, $06, $06 ; $20c8 data/tabel
    db $05, $05, $00, $00, $00, $0a, $0e, $12, $0a, $1a ; $20d4 data/tabel

; gambar entitas hl ke shadow OAM $c000 mulai [$ff99], tile dari bank grafik
DrawEntityOam:
    xor a                          ; $20de
    ldh [$ff9b], a                 ; $20df
L_20e1:
    ld a, [$cb59]                  ; $20e1
    or a                           ; $20e4
    jr nz, L_20ef                  ; $20e5
    ld a, $ff                      ; $20e7
    ld [$cb1c], a                  ; $20e9
    xor a                          ; $20ec
    jr L_20fc                      ; $20ed
L_20ef:
    ld a, [$cb1c]                  ; $20ef
    ld de, $20d8                   ; $20f2
    add a, e                       ; $20f5
    ld e, a                        ; $20f6
    ld a, $00                      ; $20f7
    adc a, d                       ; $20f9
    ld d, a                        ; $20fa
    ld a, [de]                     ; $20fb
L_20fc:
    ld [$cb13], a                  ; $20fc
    ld a, $10                      ; $20ff
    add a, b                       ; $2101
    ld b, a                        ; $2102
    ld a, $08                      ; $2103
    add a, c                       ; $2105
    ld c, a                        ; $2106
    ldh a, [$ff99]                 ; $2107
    cp $a0                         ; $2109
    ret z                          ; $210b
    ld e, a                        ; $210c
    ld d, $c0                      ; $210d
L_210f:
    ld a, [hl]                     ; $210f
    cp $80                         ; $2110
    jr z, L_2157                   ; $2112
    ld a, [hl+]                    ; $2114
    add a, b                       ; $2115
    ld [de], a                     ; $2116
    inc e                          ; $2117
    ldh a, [$ff9b]                 ; $2118
    bit 5, a                       ; $211a
    ld a, [hl+]                    ; $211c
    jr z, L_2123                   ; $211d
    cpl                            ; $211f
    inc a                          ; $2120
    sub $08                        ; $2121
L_2123:
    add a, c                       ; $2123
    ld [de], a                     ; $2124
    inc e                          ; $2125
    ld a, [$cb1c]                  ; $2126
    cp $ff                         ; $2129
    jr nz, L_2132                  ; $212b
    ld a, [hl+]                    ; $212d
    ld [de], a                     ; $212e
    inc e                          ; $212f
    jr L_214c                      ; $2130
L_2132:
    ld a, [hl+]                    ; $2132
    push af                        ; $2133
    push bc                        ; $2134
    push de                        ; $2135
    push hl                        ; $2136
    ld c, a                        ; $2137
    ld a, [$cb13]                  ; $2138
    ld e, a                        ; $213b
    call CopyTileIfFlagged         ; $213c
    pop hl                         ; $213f
    pop de                         ; $2140
    pop bc                         ; $2141
    pop af                         ; $2142
    ld a, [$cb13]                  ; $2143
    ld [de], a                     ; $2146
    inc a                          ; $2147
    ld [$cb13], a                  ; $2148
    inc e                          ; $214b
L_214c:
    ldh a, [$ff9b]                 ; $214c
    xor [hl]                       ; $214e
    ld [de], a                     ; $214f
    inc hl                         ; $2150
    inc e                          ; $2151
    ld a, e                        ; $2152
    cp $a0                         ; $2153
    jr nz, L_210f                  ; $2155
L_2157:
    ld a, e                        ; $2157
    ldh [$ff99], a                 ; $2158
    ret                            ; $215a
    db $23, $23, $23, $18, $af ; $215b data/tabel

SECTION "readable_24b1", ROM0[$24b1]
    db $d5, $e5, $cd, $5a, $22, $e1, $3e, $e4, $e0, $47, $11, $00 ; $24b1 data/tabel
    db $88, $cd, $ff, $22, $af, $e0, $42, $e0, $43, $21, $00, $98 ; $24bd data/tabel
    db $11, $0c, $00, $3e, $80, $0e, $0d, $06, $14, $22, $3c, $05 ; $24c9 data/tabel
    db $20, $fb, $19, $0d, $20, $f5, $3e, $81, $e0, $40, $cd, $24 ; $24d5 data/tabel
    db $24, $e1, $cd, $e9, $23, $cd, $24, $24, $c9 ; $24e1 data/tabel

; SGB: muat border/tile dari bank c alamat hl, kirim paket SGB
SgbLoadBorder:
    push de                        ; $24ea
    push af                        ; $24eb
    push hl                        ; $24ec
    call LcdOffWaitVBlank          ; $24ed
    pop hl                         ; $24f0
    ld a, $e4                      ; $24f1
    ldh [$ff47], a                 ; $24f3
    pop af                         ; $24f5
    ld c, a                        ; $24f6
    ld de, $8800                   ; $24f7
    call DecompressLz              ; $24fa
    xor a                          ; $24fd
    ldh [$ff42], a                 ; $24fe
    ldh [$ff43], a                 ; $2500
    ld hl, $9800                   ; $2502
    ld de, $000c                   ; $2505
    ld a, $80                      ; $2508
    ld c, $0d                      ; $250a
L_250c:
    ld b, $14                      ; $250c
L_250e:
    ld [hl+], a                    ; $250e
    inc a                          ; $250f
    dec b                          ; $2510
    jr nz, L_250e                  ; $2511
    add hl, de                     ; $2513
    dec c                          ; $2514
    jr nz, L_250c                  ; $2515
    ld a, $81                      ; $2517
    ldh [$ff40], a                 ; $2519
    call DelayLoop                 ; $251b
    pop hl                         ; $251e
    call SgbSendPacket             ; $251f
    call DelayLoop                 ; $2522
    ret                            ; $2525
    db $c9 ; $2526 data/tabel

SECTION "readable_2554", ROM0[$2554]
    db $af, $ea, $a3, $d3, $fa, $a4, $d3, $ea, $97, $d3, $c9, $3e ; $2554 data/tabel
    db $04, $ea, $a3, $d3, $af, $ea, $97, $d3, $c9 ; $2560 data/tabel

; simpan prioritas suara bc ke $d3a0/$d3a1, nolkan $d3a2
SoundSetPriority:
    ld a, b                        ; $2569
    ld [$d3a0], a                  ; $256a
    ld a, c                        ; $256d
    ld [$d3a1], a                  ; $256e
    xor a                          ; $2571
    ld [$d3a2], a                  ; $2572
    ret                            ; $2575

; tandai kanal suara aktif di $d3a2 menurut [$d39d]
SoundMarkChannel:
    ld a, [$d39d]                  ; $2576
    inc a                          ; $2579
    ld b, a                        ; $257a
    ld a, $01                      ; $257b
L_257d:
    dec b                          ; $257d
    jr z, L_2583                   ; $257e
    add a, a                       ; $2580
    jr L_257d                      ; $2581
L_2583:
    ld b, a                        ; $2583
    ld a, [$d3a2]                  ; $2584
    or b                           ; $2587
    ld [$d3a2], a                  ; $2588
    ret                            ; $258b

; terapkan prioritas/volume kanal suara $d300 bila mask cocok
SoundApplyPriority:
    ld a, [$d3a2]                  ; $258c
    ld hl, $d3a0                   ; $258f
    and [hl]                       ; $2592
    cp [hl]                        ; $2593
    jr nz, L_25c0                  ; $2594
    ld hl, $d304                   ; $2596
    ld a, [$d3a1]                  ; $2599
    and $0f                        ; $259c
    ld b, a                        ; $259e
    ld a, [$d3a0]                  ; $259f
L_25a2:
    srl a                          ; $25a2
    ld [$d3a2], a                  ; $25a4
    jr nc, L_25ae                  ; $25a7
    ld a, [hl]                     ; $25a9
    and $f0                        ; $25aa
    or b                           ; $25ac
    ld [hl], a                     ; $25ad
L_25ae:
    ld a, l                        ; $25ae
    add a, $19                     ; $25af
    ld l, a                        ; $25b1
    ld a, h                        ; $25b2
    adc a, $00                     ; $25b3
    ld h, a                        ; $25b5
    ld a, [$d3a2]                  ; $25b6
    and a                          ; $25b9
    jr nz, L_25a2                  ; $25ba
    xor a                          ; $25bc
    ld [$d3a0], a                  ; $25bd
L_25c0:
    xor a                          ; $25c0
    ld [$d3a2], a                  ; $25c1
    ret                            ; $25c4

; mainkan perintah suara/musik a (masuk SoundStartCmd)
SoundPlayCmd:
    call SoundStartCmd             ; $25c5

; varian SoundPlayCmd
SoundPlayCmdAlt:
    call SoundStartCmd             ; $25c8

; varian SoundPlayCmd
SoundPlayCmdAlt2:
    call SoundStartCmd             ; $25cb

; mulai perintah suara a: entri 4 byte bank $1e $4001+a*4 ke state kanal $d300
SoundStartCmd:
    push bc                        ; $25ce
    push de                        ; $25cf
    push hl                        ; $25d0
    ld [$d39e], a                  ; $25d1
    ld l, a                        ; $25d4
    ld a, [$4000]                  ; $25d5
    push af                        ; $25d8
    ld a, $1e                      ; $25d9
    ld [$2100], a                  ; $25db
    ld h, $00                      ; $25de
    add hl, hl                     ; $25e0
    add hl, hl                     ; $25e1
    ld de, $4001                   ; $25e2
    add hl, de                     ; $25e5
    push hl                        ; $25e6
    pop de                         ; $25e7
    ld a, [de]                     ; $25e8
    inc de                         ; $25e9
    ld c, a                        ; $25ea
    ld b, $00                      ; $25eb
    ld hl, $d300                   ; $25ed
    add hl, bc                     ; $25f0
    ld a, [hl]                     ; $25f1
    cp $ff                         ; $25f2
    jr z, L_2613                   ; $25f4
    inc hl                         ; $25f6
    ld a, [hl-]                    ; $25f7
    ld b, $ee                      ; $25f8
    and $03                        ; $25fa
    jr z, L_260c                   ; $25fc
    ld b, $dd                      ; $25fe
    cp $01                         ; $2600
    jr z, L_260c                   ; $2602
    ld b, $bb                      ; $2604
    cp $02                         ; $2606
    jr z, L_260c                   ; $2608
    ld b, $77                      ; $260a
L_260c:
    ld a, [$d397]                  ; $260c
    and b                          ; $260f
    ld [$d397], a                  ; $2610
L_2613:
    xor a                          ; $2613
    ld [hl+], a                    ; $2614
    ld a, [de]                     ; $2615
    inc de                         ; $2616
    ld [hl+], a                    ; $2617
    ld a, [de]                     ; $2618
    inc de                         ; $2619
    ld [hl+], a                    ; $261a
    ld a, [de]                     ; $261b
    inc de                         ; $261c
    ld [hl], a                     ; $261d
    push hl                        ; $261e
    inc hl                         ; $261f
    inc hl                         ; $2620
    inc hl                         ; $2621
    inc hl                         ; $2622
    inc hl                         ; $2623
    ld a, $ff                      ; $2624
    ld [hl], a                     ; $2626
    pop hl                         ; $2627
    ld de, $0014                   ; $2628
    add hl, de                     ; $262b
    xor a                          ; $262c
    ld [hl], a                     ; $262d
    pop af                         ; $262e
    ld [$2100], a                  ; $262f
    ld a, [$d39e]                  ; $2632
    inc a                          ; $2635
    pop hl                         ; $2636
    pop de                         ; $2637
    pop bc                         ; $2638
    ret                            ; $2639

SECTION "readable_276c", ROM0[$276c]

; langkah sequencer suara: baca stream bank $1e, opcode $a0-$ff perintah, selain itu nada
SoundSequencerStep:
    ldh a, [$ffe6]                 ; $276c
    ld l, a                        ; $276e
    ldh a, [$fffd]                 ; $276f
    ld h, a                        ; $2771
    add hl, hl                     ; $2772
    ldh a, [$ffe8]                 ; $2773
    ld e, a                        ; $2775
    ldh a, [$ffe9]                 ; $2776
    ld d, a                        ; $2778
    add hl, de                     ; $2779
L_277a:
    ldh a, [$ffe6]                 ; $277a
    add a, $01                     ; $277c
    ldh [$ffe6], a                 ; $277e
    ldh a, [$fffd]                 ; $2780
    adc a, $00                     ; $2782
    ldh [$fffd], a                 ; $2784
    ld a, [hl+]                    ; $2786
    cp $d0                         ; $2787
    jr nc, L_27b2                  ; $2789
    cp $b0                         ; $278b
    jr nc, L_27f0                  ; $278d
    cp $a0                         ; $278f
    jp nc, L_282f                  ; $2791
    jp L_2948                      ; $2794
L_2797:
    cp $fd                         ; $2797
    jr nz, L_27a6                  ; $2799
    ldh a, [$ffe6]                 ; $279b
    ldh [$fff9], a                 ; $279d
    ldh a, [$fffd]                 ; $279f
    ldh [$fffe], a                 ; $27a1
L_27a3:
    inc hl                         ; $27a3
    jr L_277a                      ; $27a4
L_27a6:
    cp $ff                         ; $27a6
    jr nz, L_27a3                  ; $27a8
    ldh [$ffe6], a                 ; $27aa
    ldh [$fffd], a                 ; $27ac
    call L_2b7a                    ; $27ae
    ret                            ; $27b1
L_27b2:
    cp $f0                         ; $27b2
    jr nc, L_2797                  ; $27b4
    cp $e0                         ; $27b6
    jr nc, L_27be                  ; $27b8
    and $0f                        ; $27ba
    jr L_27c2                      ; $27bc
L_27be:
    and $0f                        ; $27be
    cpl                            ; $27c0
    inc a                          ; $27c1
L_27c2:
    ld b, a                        ; $27c2
    ld a, [$d398]                  ; $27c3
    cp $02                         ; $27c6
    jr z, L_27d2                   ; $27c8
    ld a, b                        ; $27ca
    ldh [$fff4], a                 ; $27cb
    ld a, [hl]                     ; $27cd
    ldh [$fff5], a                 ; $27ce
    ldh [$fff6], a                 ; $27d0
L_27d2:
    inc hl                         ; $27d2
    jr L_277a                      ; $27d3
L_27d5:
    and $0f                        ; $27d5
    ld b, a                        ; $27d7
    ld a, [$d398]                  ; $27d8
    cp $02                         ; $27db
    jr z, L_27ed                   ; $27dd
    ldh a, [$ffec]                 ; $27df
    and $0f                        ; $27e1
    jr nz, L_27ed                  ; $27e3
    ld a, [hl]                     ; $27e5
    ldh [$fff2], a                 ; $27e6
    ld a, b                        ; $27e8
    swap a                         ; $27e9
    ldh [$fff1], a                 ; $27eb
L_27ed:
    inc hl                         ; $27ed
    jr L_277a                      ; $27ee
L_27f0:
    cp $c0                         ; $27f0
    jr nc, L_27d5                  ; $27f2
    and $0f                        ; $27f4
    jr z, L_281b                   ; $27f6
    ld e, a                        ; $27f8
    ld a, [hl]                     ; $27f9
    and a                          ; $27fa
    jr nz, L_280d                  ; $27fb
    ldh a, [$ffef]                 ; $27fd
    dec a                          ; $27ff
    ldh [$ffef], a                 ; $2800
    jr z, L_282c                   ; $2802
    bit 7, a                       ; $2804
    jr z, L_281b                   ; $2806
    ld a, e                        ; $2808
    ldh [$ffef], a                 ; $2809
    jr L_281b                      ; $280b
L_280d:
    ldh a, [$fff0]                 ; $280d
    dec a                          ; $280f
    ldh [$fff0], a                 ; $2810
    jr z, L_282c                   ; $2812
    bit 7, a                       ; $2814
    jr z, L_281b                   ; $2816
    ld a, e                        ; $2818
    ldh [$fff0], a                 ; $2819
L_281b:
    ld a, [hl]                     ; $281b
    and a                          ; $281c
    jr nz, L_2821                  ; $281d
    ldh a, [$fff9]                 ; $281f
L_2821:
    ldh [$ffe6], a                 ; $2821
    jr nz, L_2829                  ; $2823
    ldh a, [$fffe]                 ; $2825
    jr L_282a                      ; $2827
L_2829:
    xor a                          ; $2829
L_282a:
    ldh [$fffd], a                 ; $282a
L_282c:
    jp SoundSequencerStep          ; $282c
L_282f:
    cp $a0                         ; $282f
    jr nz, L_2849                  ; $2831
    ld a, [hl+]                    ; $2833
    swap a                         ; $2834
    ldh [$ffec], a                 ; $2836
    ld a, [$d399]                  ; $2838
    ld b, a                        ; $283b
    ld a, [$d396]                  ; $283c
    and b                          ; $283f
    jp nz, L_277a                  ; $2840
    call L_2a96                    ; $2843
    jp L_277a                      ; $2846
L_2849:
    cp $a1                         ; $2849
    jr nz, L_2889                  ; $284b
    ld a, [$d398]                  ; $284d
    cp $02                         ; $2850
    jr z, L_285a                   ; $2852
    ld a, [hl+]                    ; $2854
    ldh [$ffee], a                 ; $2855
    jp L_277a                      ; $2857
L_285a:
    xor a                          ; $285a
    ldh [$ff1a], a                 ; $285b
    ld d, a                        ; $285d
    ld a, [hl+]                    ; $285e
    ld e, a                        ; $285f
    ldh [$ffee], a                 ; $2860
    ld a, [$d399]                  ; $2862
    ld b, a                        ; $2865
    ld a, [$d396]                  ; $2866
    and b                          ; $2869
    jr z, L_286f                   ; $286a
    jp L_277a                      ; $286c
L_286f:
    push hl                        ; $286f
    ld a, e                        ; $2870
    ld [$d3a5], a                  ; $2871
    swap e                         ; $2874
    ld hl, $64fa                   ; $2876
    add hl, de                     ; $2879
    ld de, $ff30                   ; $287a
    ld b, $10                      ; $287d
L_287f:
    ld a, [hl+]                    ; $287f
    ld [de], a                     ; $2880
    inc de                         ; $2881
    dec b                          ; $2882
    jr nz, L_287f                  ; $2883
    pop hl                         ; $2885
    jp L_277a                      ; $2886
L_2889:
    cp $a2                         ; $2889
    jr nz, L_28aa                  ; $288b
    ld a, [$d398]                  ; $288d
    cp $02                         ; $2890
    jr z, L_28a4                   ; $2892
    ld a, [hl+]                    ; $2894
    rrca                           ; $2895
    rrca                           ; $2896
    and $c0                        ; $2897
    ld d, a                        ; $2899
    ldh a, [$ffea]                 ; $289a
    and $3f                        ; $289c
    or d                           ; $289e
    ldh [$ffea], a                 ; $289f
    jp L_277a                      ; $28a1
L_28a4:
    ld a, [hl+]                    ; $28a4
    ldh [$fff2], a                 ; $28a5
    jp L_277a                      ; $28a7
L_28aa:
    cp $a3                         ; $28aa
    jr nz, L_28d1                  ; $28ac
    ld a, [hl+]                    ; $28ae
    bit 7, a                       ; $28af
    jr nz, L_28cb                  ; $28b1
    ld b, a                        ; $28b3
    and $0f                        ; $28b4
    add a, a                       ; $28b6
    ldh [$fffb], a                 ; $28b7
    ldh [$fffc], a                 ; $28b9
    ld a, b                        ; $28bb
    and $70                        ; $28bc
    ld e, a                        ; $28be
    ldh a, [$ffe7]                 ; $28bf
    and $0f                        ; $28c1
    or e                           ; $28c3
    or $80                         ; $28c4
L_28c6:
    ldh [$ffe7], a                 ; $28c6
    jp L_277a                      ; $28c8
L_28cb:
    ldh a, [$ffe7]                 ; $28cb
    and $0f                        ; $28cd
    jr L_28c6                      ; $28cf
L_28d1:
    cp $a5                         ; $28d1
    jr nz, L_28e3                  ; $28d3
    ld a, [hl+]                    ; $28d5
    cp $01                         ; $28d6
    jr nz, L_28de                  ; $28d8
    ldh a, [$fffa]                 ; $28da
    swap a                         ; $28dc
L_28de:
    ldh [$fffa], a                 ; $28de
    jp L_277a                      ; $28e0
L_28e3:
    cp $a6                         ; $28e3
    jr nz, L_28ed                  ; $28e5
    ld a, [hl+]                    ; $28e7
    ldh [$ff24], a                 ; $28e8
    jp L_277a                      ; $28ea
L_28ed:
    cp $a7                         ; $28ed
    jr nz, L_28f7                  ; $28ef
    ld a, [hl]                     ; $28f1
    ldh [$ffed], a                 ; $28f2
    jp L_29ff                      ; $28f4
L_28f7:
    cp $ae                         ; $28f7
    jr nz, L_2909                  ; $28f9
    ld a, [hl+]                    ; $28fb
    and $10                        ; $28fc
    ld b, a                        ; $28fe
    ldh a, [$ffea]                 ; $28ff
    and $ef                        ; $2901
    or b                           ; $2903
    ldh [$ffea], a                 ; $2904
    jp L_277a                      ; $2906
L_2909:
    cp $af                         ; $2909
    jr nz, L_291b                  ; $290b
    ld a, [hl+]                    ; $290d
    and $0f                        ; $290e
    ld b, a                        ; $2910
    ldh a, [$ffea]                 ; $2911
    and $f0                        ; $2913
    or b                           ; $2915
    ldh [$ffea], a                 ; $2916
    jp L_277a                      ; $2918
L_291b:
    inc hl                         ; $291b
    jp L_277a                      ; $291c
    db $00, $01, $11, $12, $14, $23, $07, $15, $17, $32, $33, $60 ; $291f data/tabel
    db $61, $45, $53, $62 ; $292b data/tabel
L_292f:
    xor a                          ; $292f
    ldh [$fff7], a                 ; $2930
    ld a, $80                      ; $2932
    ldh [$fff8], a                 ; $2934
    ld a, [$d398]                  ; $2936
    cp $02                         ; $2939
    jr z, L_2941                   ; $293b
    call L_2b72                    ; $293d
    ret                            ; $2940
L_2941:
    call L_2b8a                    ; $2941
    xor a                          ; $2944
    ldh [$ff1a], a                 ; $2945
    ret                            ; $2947
L_2948:
    ld b, a                        ; $2948
    ld a, [hl]                     ; $2949
    ldh [$ffed], a                 ; $294a
    ld a, [$d398]                  ; $294c
    cp $03                         ; $294f
    jr nz, L_296f                  ; $2951
    ld a, b                        ; $2953
    cp $1f                         ; $2954
    jr z, L_292f                   ; $2956
    cp $10                         ; $2958
    jr nc, L_296a                  ; $295a
    ld hl, $291f                   ; $295c
    add a, l                       ; $295f
    ld l, a                        ; $2960
    ld a, h                        ; $2961
    adc a, $00                     ; $2962
    ld h, a                        ; $2964
    ld l, [hl]                     ; $2965
    ld h, $00                      ; $2966
    jr L_29a2                      ; $2968
L_296a:
    ld l, a                        ; $296a
    ld h, $00                      ; $296b
    jr L_29a2                      ; $296d
L_296f:
    ld a, b                        ; $296f
    and $0f                        ; $2970
    cp $0c                         ; $2972
    jr nc, L_292f                  ; $2974
    add a, a                       ; $2976
    ld e, a                        ; $2977
    ldh a, [$ffea]                 ; $2978
    and $10                        ; $297a
    jr z, L_2982                   ; $297c
    ld a, e                        ; $297e
    add a, $18                     ; $297f
    ld e, a                        ; $2981
L_2982:
    ld d, $00                      ; $2982
    ld hl, $2b95                   ; $2984
    add hl, de                     ; $2987
    ld a, [hl+]                    ; $2988
    ld h, [hl]                     ; $2989
    ld l, a                        ; $298a
    ld a, b                        ; $298b
    swap a                         ; $298c
    and $0f                        ; $298e
    jr z, L_299a                   ; $2990
    ld b, a                        ; $2992
L_2993:
    srl h                          ; $2993
    rr l                           ; $2995
    dec b                          ; $2997
    jr nz, L_2993                  ; $2998
L_299a:
    ld a, $00                      ; $299a
    sub l                          ; $299c
    ld l, a                        ; $299d
    ld a, $08                      ; $299e
    sbc a, h                       ; $29a0
    ld h, a                        ; $29a1
L_29a2:
    xor a                          ; $29a2
    ldh [$fff3], a                 ; $29a3
    call L_2b8a                    ; $29a5
    ld a, [$d398]                  ; $29a8
    cp $02                         ; $29ab
    jr nz, L_29b6                  ; $29ad
    call L_2d45                    ; $29af
    ld a, $80                      ; $29b2
    ldh [$ff1a], a                 ; $29b4
L_29b6:
    push hl                        ; $29b6
    call L_2a88                    ; $29b7
    pop hl                         ; $29ba
    ld a, [$d398]                  ; $29bb
    and a                          ; $29be
    ldh a, [$ffee]                 ; $29bf
    ld c, $10                      ; $29c1
    call z, L_2aae                 ; $29c3
    ld a, l                        ; $29c6
    ld c, $13                      ; $29c7
    call L_2aae                    ; $29c9
    ld a, l                        ; $29cc
    cp $02                         ; $29cd
    jr c, L_29d9                   ; $29cf
    cp $fe                         ; $29d1
    jr c, L_29db                   ; $29d3
    ld a, $fd                      ; $29d5
    jr L_29db                      ; $29d7
L_29d9:
    ld a, $02                      ; $29d9
L_29db:
    ldh [$fff7], a                 ; $29db
    ld a, [$d398]                  ; $29dd
    cp $02                         ; $29e0
    jr z, L_2a12                   ; $29e2
    cp $02                         ; $29e4
    jr nc, L_29f3                  ; $29e6
    ldh a, [$ffea]                 ; $29e8
    and $c0                        ; $29ea
    or $3f                         ; $29ec
    ld c, $11                      ; $29ee
    call L_2aae                    ; $29f0
L_29f3:
    ld a, h                        ; $29f3
    and $07                        ; $29f4
    or $80                         ; $29f6
L_29f8:
    ldh [$fff8], a                 ; $29f8
    ld c, $14                      ; $29fa
    call L_2aae                    ; $29fc
L_29ff:
    ld a, [$d39a]                  ; $29ff
    ld b, a                        ; $2a02
    cpl                            ; $2a03
    ld c, a                        ; $2a04
    ldh a, [$fffa]                 ; $2a05
    and b                          ; $2a07
    ld b, a                        ; $2a08
    ld a, [$d397]                  ; $2a09
    and c                          ; $2a0c
    or b                           ; $2a0d
    ld [$d397], a                  ; $2a0e
    ret                            ; $2a11
L_2a12:
    xor a                          ; $2a12
    ldh [$ff1b], a                 ; $2a13
    ldh a, [$ff26]                 ; $2a15
    and $04                        ; $2a17
    jr z, L_29f3                   ; $2a19
    ld a, h                        ; $2a1b
    and $07                        ; $2a1c
    jr L_29f8                      ; $2a1e
L_2a20:
    ld a, [$d398]                  ; $2a20
    cp $02                         ; $2a23
    ret z                          ; $2a25
    ldh a, [$fff4]                 ; $2a26
    and a                          ; $2a28
    ret z                          ; $2a29
    ld hl, $fff6                   ; $2a2a
    dec [hl]                       ; $2a2d
    ret nz                         ; $2a2e
    ldh a, [$ffec]                 ; $2a2f
    swap a                         ; $2a31
    cp $10                         ; $2a33
    ret nc                         ; $2a35
    and $0f                        ; $2a36
    ld b, a                        ; $2a38
    ldh a, [$fff5]                 ; $2a39
    ldh [$fff6], a                 ; $2a3b
    ld hl, $fff4                   ; $2a3d
    ld a, [hl]                     ; $2a40
    bit 7, a                       ; $2a41
    jr nz, L_2a53                  ; $2a43
    dec [hl]                       ; $2a45
    ld a, b                        ; $2a46
    cp $0f                         ; $2a47
    ret z                          ; $2a49
    ldh a, [$ffec]                 ; $2a4a
    add a, $10                     ; $2a4c
    ldh [$ffec], a                 ; $2a4e
    jp L_2a96                      ; $2a50
L_2a53:
    inc [hl]                       ; $2a53
    ld a, b                        ; $2a54
    and a                          ; $2a55
    ret z                          ; $2a56
    ldh a, [$ffec]                 ; $2a57
    sub $10                        ; $2a59
    ldh [$ffec], a                 ; $2a5b
    jr L_2a96                      ; $2a5d
L_2a5f:
    call L_2b8a                    ; $2a5f
    ld a, [$d398]                  ; $2a62
    cp $03                         ; $2a65
    ret z                          ; $2a67
    ldh a, [$fffc]                 ; $2a68
    and a                          ; $2a6a
    ret nz                         ; $2a6b
    ldh a, [$ffe7]                 ; $2a6c
    bit 7, a                       ; $2a6e
    ret z                          ; $2a70
    and $70                        ; $2a71
    ld b, a                        ; $2a73
    ld a, [$d39c]                  ; $2a74
    and $0f                        ; $2a77
    or b                           ; $2a79
    ld e, a                        ; $2a7a
    ld d, $00                      ; $2a7b
    ld hl, $2cc5                   ; $2a7d
    add hl, de                     ; $2a80
    ldh a, [$fff7]                 ; $2a81
    add a, [hl]                    ; $2a83
    ld c, $13                      ; $2a84
    jr L_2aae                      ; $2a86
L_2a88:
    ld a, [$d398]                  ; $2a88
    cp $02                         ; $2a8b
    jr z, L_2ab7                   ; $2a8d
    ldh a, [$fff1]                 ; $2a8f
    and a                          ; $2a91
    jr nz, L_2ae8                  ; $2a92
    ldh a, [$ffec]                 ; $2a94
L_2a96:
    ld b, a                        ; $2a96
    and $07                        ; $2a97
    jr nz, L_2a9f                  ; $2a99
    ld a, b                        ; $2a9b
    or $08                         ; $2a9c
    ld b, a                        ; $2a9e
L_2a9f:
    ld a, [$d39b]                  ; $2a9f
    add a, $12                     ; $2aa2
    ld c, a                        ; $2aa4
    ldh a, [c]                     ; $2aa5
    cp b                           ; $2aa6
    ret z                          ; $2aa7
    ld a, b                        ; $2aa8
    ldh [c], a                     ; $2aa9
    ldh a, [$fff8]                 ; $2aaa
    ld c, $14                      ; $2aac
L_2aae:
    ld b, a                        ; $2aae
    ld a, [$d39b]                  ; $2aaf
    add a, c                       ; $2ab2
    ld c, a                        ; $2ab3
    ld a, b                        ; $2ab4
    ldh [c], a                     ; $2ab5
    ret                            ; $2ab6
L_2ab7:
    ldh a, [$ffec]                 ; $2ab7
    ld c, $12                      ; $2ab9
    jr L_2aae                      ; $2abb
L_2abd:
    ld a, e                        ; $2abd
    srl a                          ; $2abe
    add a, $02                     ; $2ac0
    swap a                         ; $2ac2
    ld hl, $ffec                   ; $2ac4
    cp [hl]                        ; $2ac7
    ret c                          ; $2ac8
    and $60                        ; $2ac9
    ldh [$ff1c], a                 ; $2acb
    ret                            ; $2acd
L_2ace:
    call L_2b8a                    ; $2ace
    ldh a, [$fff7]                 ; $2ad1
    and a                          ; $2ad3
    jr nz, L_2add                  ; $2ad4
    ldh a, [$fff8]                 ; $2ad6
    and $7f                        ; $2ad8
    jp z, L_2b72                   ; $2ada
L_2add:
    ld a, [$d398]                  ; $2add
    cp $02                         ; $2ae0
    jr z, L_2ae8                   ; $2ae2
    ldh a, [$fff1]                 ; $2ae4
    and a                          ; $2ae6
    ret z                          ; $2ae7
L_2ae8:
    ldh a, [$fff2]                 ; $2ae8
    and a                          ; $2aea
    ret z                          ; $2aeb
    ld e, $00                      ; $2aec
    ld c, a                        ; $2aee
    ldh a, [$fff3]                 ; $2aef
    ld b, $04                      ; $2af1
L_2af3:
    add a, a                       ; $2af3
    cp c                           ; $2af4
    jr c, L_2af8                   ; $2af5
    sub c                          ; $2af7
L_2af8:
    ccf                            ; $2af8
    rl e                           ; $2af9
    dec b                          ; $2afb
    jr nz, L_2af3                  ; $2afc
    ld a, [$d398]                  ; $2afe
    cp $02                         ; $2b01
    jr z, L_2abd                   ; $2b03
    ldh a, [$fff1]                 ; $2b05
    or e                           ; $2b07
    ld e, a                        ; $2b08
    ld d, $00                      ; $2b09
    ld hl, $65ba                   ; $2b0b
    add hl, de                     ; $2b0e
    ldh a, [$ffec]                 ; $2b0f
    swap a                         ; $2b11
    ld e, a                        ; $2b13
    ld a, [hl]                     ; $2b14
    ld h, a                        ; $2b15
    and $f0                        ; $2b16
    or e                           ; $2b18
    ld e, a                        ; $2b19
    bit 2, h                       ; $2b1a
    jr nz, L_2b3e                  ; $2b1c
    inc b                          ; $2b1e
    ld a, c                        ; $2b1f
    swap a                         ; $2b20
    and $0f                        ; $2b22
    jr z, L_2b3e                   ; $2b24
    ld b, a                        ; $2b26
    bit 3, e                       ; $2b27
    jr nz, L_2b37                  ; $2b29
    sla b                          ; $2b2b
    bit 2, e                       ; $2b2d
    jr nz, L_2b37                  ; $2b2f
    sla b                          ; $2b31
    bit 1, e                       ; $2b33
    jr z, L_2b3c                   ; $2b35
L_2b37:
    ld a, b                        ; $2b37
    cp $08                         ; $2b38
    jr c, L_2b3e                   ; $2b3a
L_2b3c:
    ld b, $00                      ; $2b3c
L_2b3e:
    bit 1, h                       ; $2b3e
    jr z, L_2b47                   ; $2b40
    ld a, b                        ; $2b42
    jr z, L_2b47                   ; $2b43
    srl b                          ; $2b45
L_2b47:
    ld a, h                        ; $2b47
    and $08                        ; $2b48
    or b                           ; $2b4a
    ld b, a                        ; $2b4b
    bit 0, h                       ; $2b4c
    jr z, L_2b59                   ; $2b4e
    ld hl, $2bc5                   ; $2b50
    add hl, de                     ; $2b53
    ld a, [hl]                     ; $2b54
    or b                           ; $2b55
    jp L_2a96                      ; $2b56
L_2b59:
    ld c, $12                      ; $2b59
    ld a, [$d39b]                  ; $2b5b
    add a, c                       ; $2b5e
    ld c, a                        ; $2b5f
    ldh a, [c]                     ; $2b60
    and $08                        ; $2b61
    ld l, a                        ; $2b63
    ld a, h                        ; $2b64
    and $08                        ; $2b65
    cp l                           ; $2b67
    ret z                          ; $2b68
    ld hl, $2bc5                   ; $2b69
    add hl, de                     ; $2b6c
    ld a, [hl]                     ; $2b6d
    or b                           ; $2b6e
    jp L_2a96                      ; $2b6f
L_2b72:
    call L_2b8a                    ; $2b72
    ld a, $00                      ; $2b75
    jp L_2a96                      ; $2b77
L_2b7a:
    call L_2b8a                    ; $2b7a
    ld a, [$d399]                  ; $2b7d
    cpl                            ; $2b80
    ld b, a                        ; $2b81
    ld a, [$d397]                  ; $2b82
    and b                          ; $2b85
    ld [$d397], a                  ; $2b86
    ret                            ; $2b89
L_2b8a:
    ld a, [$d399]                  ; $2b8a
    ld b, a                        ; $2b8d
    ld a, [$d396]                  ; $2b8e
    and b                          ; $2b91
    ret z                          ; $2b92
    pop af                         ; $2b93
    ret                            ; $2b94
    db $d4, $07, $64, $07, $f9, $06, $95, $06, $37, $06, $dd, $05 ; $2b95 data/tabel
    db $89, $05, $3a, $05, $f0, $04, $a8, $04, $65, $04, $26, $04 ; $2ba1 data/tabel
    db $9c, $07, $2e, $07, $c7, $06, $66, $06, $0a, $06, $b3, $05 ; $2bad data/tabel
    db $61, $05, $15, $05, $cc, $04, $86, $04, $45, $04, $08, $04 ; $2bb9 data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $2bc5 data/tabel
    db $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00, $00 ; $2bd1 data/tabel
    db $10, $10, $10, $10, $10, $10, $10, $10, $00, $00, $00, $00 ; $2bdd data/tabel
    db $10, $10, $10, $10, $10, $10, $10, $10, $20, $20, $20, $20 ; $2be9 data/tabel
    db $00, $00, $00, $10, $10, $10, $10, $10, $20, $20, $20, $20 ; $2bf5 data/tabel
    db $20, $30, $30, $30, $00, $00, $10, $10, $10, $10, $20, $20 ; $2c01 data/tabel
    db $20, $20, $30, $30, $30, $30, $40, $40, $00, $00, $10, $10 ; $2c0d data/tabel
    db $10, $20, $20, $20, $30, $30, $30, $40, $40, $40, $50, $50 ; $2c19 data/tabel
    db $00, $00, $10, $10, $20, $20, $20, $30, $30, $40, $40, $40 ; $2c25 data/tabel
    db $50, $50, $60, $60, $00, $00, $10, $10, $20, $20, $30, $30 ; $2c31 data/tabel
    db $40, $40, $50, $50, $60, $60, $70, $70, $00, $10, $10, $20 ; $2c3d data/tabel
    db $20, $30, $30, $40, $40, $50, $50, $60, $60, $70, $70, $80 ; $2c49 data/tabel
    db $00, $10, $10, $20, $20, $30, $40, $40, $50, $50, $60, $70 ; $2c55 data/tabel
    db $70, $80, $80, $90, $00, $10, $10, $20, $30, $30, $40, $50 ; $2c61 data/tabel
    db $50, $60, $70, $70, $80, $90, $90, $a0, $00, $10, $10, $20 ; $2c6d data/tabel
    db $30, $40, $40, $50, $60, $70, $70, $80, $90, $a0, $a0, $b0 ; $2c79 data/tabel
    db $00, $10, $20, $20, $30, $40, $50, $60, $60, $70, $80, $90 ; $2c85 data/tabel
    db $a0, $a0, $b0, $c0, $00, $10, $20, $30, $30, $40, $50, $60 ; $2c91 data/tabel
    db $70, $80, $90, $a0, $a0, $b0, $c0, $d0, $00, $10, $20, $30 ; $2c9d data/tabel
    db $40, $50, $60, $70, $70, $80, $90, $a0, $b0, $c0, $d0, $e0 ; $2ca9 data/tabel
    db $00, $10, $20, $30, $40, $50, $60, $70, $80, $90, $a0, $b0 ; $2cb5 data/tabel
    db $c0, $d0, $e0, $f0, $00, $00, $01, $01, $00, $00, $ff, $ff ; $2cc1 data/tabel
    db $00, $00, $01, $01, $00, $00, $ff, $ff, $00, $00, $00, $00 ; $2ccd data/tabel
    db $01, $01, $01, $01, $00, $00, $00, $00, $ff, $ff, $ff, $ff ; $2cd9 data/tabel
    db $00, $01, $02, $01, $00, $ff, $fe, $ff, $00, $01, $02, $01 ; $2ce5 data/tabel
    db $00, $ff, $fe, $ff, $00, $00, $01, $01, $02, $02, $01, $01 ; $2cf1 data/tabel
    db $00, $00, $ff, $ff, $fe, $fe, $ff, $ff, $ff, $ff, $ff, $ff ; $2cfd data/tabel
    db $ff, $ff, $ff, $ff, $ff, $ff, $ff, $ff, $ff, $ff, $ff, $ff ; $2d09 data/tabel
    db $fe, $fe, $fe, $fe, $fe, $fe, $fe, $fe, $fe, $fe, $fe, $fe ; $2d15 data/tabel
    db $fe, $fe, $fe, $fe, $01, $01, $01, $01, $01, $01, $01, $01 ; $2d21 data/tabel
    db $01, $01, $01, $01, $01, $01, $01, $01, $02, $02, $02, $02 ; $2d2d data/tabel
    db $02, $02, $02, $02, $02, $02, $02, $02, $02, $02, $02, $02 ; $2d39 data/tabel
L_2d45:
    ld a, [$d3a5]                  ; $2d45
    ld b, a                        ; $2d48
    ldh a, [$ffee]                 ; $2d49
    cp b                           ; $2d4b
    ret z                          ; $2d4c
    ld [$d3a5], a                  ; $2d4d
    ld e, a                        ; $2d50
    swap e                         ; $2d51
    xor a                          ; $2d53
    ldh [$ff1a], a                 ; $2d54
    ld d, a                        ; $2d56
    ld hl, $64fa                   ; $2d57
    add hl, de                     ; $2d5a
    ld de, $ff30                   ; $2d5b
    ld b, $10                      ; $2d5e
L_2d60:
    ld a, [hl+]                    ; $2d60
    ld [de], a                     ; $2d61
    inc de                         ; $2d62
    dec b                          ; $2d63
    jr nz, L_2d60                  ; $2d64
    ret                            ; $2d66

; update 24 entitas $c600 stride $20: dispatch per tipe + gambar OAM
UpdateEntities:
    ld hl, $c600                   ; $2d67
    ld b, $00                      ; $2d6a
L_2d6c:
    ld a, [hl]                     ; $2d6c
    or a                           ; $2d6d
    jr z, L_2d98                   ; $2d6e
    ld d, h                        ; $2d70
    ld e, l                        ; $2d71
    ld a, $0e                      ; $2d72
    add a, e                       ; $2d74
    ld e, a                        ; $2d75
    ld a, $00                      ; $2d76
    adc a, d                       ; $2d78
    ld d, a                        ; $2d79
    ld a, [de]                     ; $2d7a
    ld [$cb59], a                  ; $2d7b
    ld d, h                        ; $2d7e
    ld e, l                        ; $2d7f
    ld a, $10                      ; $2d80
    add a, e                       ; $2d82
    ld e, a                        ; $2d83
    ld a, $00                      ; $2d84
    adc a, d                       ; $2d86
    ld d, a                        ; $2d87
    ld a, [de]                     ; $2d88
    ld [$cb4b], a                  ; $2d89
    push bc                        ; $2d8c
    push hl                        ; $2d8d
    call DispatchEntityUpdate      ; $2d8e
    pop hl                         ; $2d91
    push hl                        ; $2d92
    call DrawEntity                ; $2d93
    pop hl                         ; $2d96
    pop bc                         ; $2d97
L_2d98:
    inc b                          ; $2d98
    ld a, b                        ; $2d99
    cp $18                         ; $2d9a
    ret nc                         ; $2d9c
    ld de, $0020                   ; $2d9d
    add hl, de                     ; $2da0
    jr L_2d6c                      ; $2da1
    db $c9 ; $2da3 data/tabel

; rst $08: handler update entitas menurut [hl+1], bank 5/8/18
DispatchEntityUpdate:
    inc hl                         ; $2da4
    ld a, [hl]                     ; $2da5
    rst $08                        ; $2da6
    db $01, $40, $08, $4b, $79, $12, $82, $52, $08, $75, $53, $08 ; $2da7 data/tabel
    db $5e, $55, $08, $38, $5a, $08, $ed, $78, $12, $13, $64, $08 ; $2db3 data/tabel
    db $13, $64, $08, $6e, $67, $05, $37, $5f, $05, $8b, $61, $05 ; $2dbf data/tabel
    db $13, $64, $08, $25, $55, $08, $13, $64, $08, $38, $55, $08 ; $2dcb data/tabel
    db $21, $55, $08, $22, $55, $08, $23, $55, $08, $24, $55, $08 ; $2dd7 data/tabel
    db $13, $64, $08, $13, $64, $08, $13, $64, $08, $13, $64, $08 ; $2de3 data/tabel
    db $37, $5f, $05 ; $2def data/tabel

; gambar satu entitas hl ke OAM menurut animasi/arah/palet
DrawEntity:
    ld a, [$4000]                  ; $2df2
    push af                        ; $2df5
    push hl                        ; $2df6
    ld a, [hl+]                    ; $2df7
    and $01                        ; $2df8
    jp z, L_2f4e                   ; $2dfa
    ld a, [hl+]                    ; $2dfd
    ldh [$ffa4], a                 ; $2dfe
    ld a, [hl+]                    ; $2e00
    ldh [$ffa5], a                 ; $2e01
    ld a, [hl+]                    ; $2e03
    ldh [$ffa6], a                 ; $2e04
    ld a, [hl+]                    ; $2e06
    ldh [$ffa7], a                 ; $2e07
    ld a, [hl+]                    ; $2e09
    ldh [$ffa8], a                 ; $2e0a
    inc hl                         ; $2e0c
    inc hl                         ; $2e0d
    inc hl                         ; $2e0e
    inc hl                         ; $2e0f
    ld a, [hl+]                    ; $2e10
    ldh [$ffa9], a                 ; $2e11
    ld a, [hl+]                    ; $2e13
    ldh [$ffaa], a                 ; $2e14
    ldh a, [$ffa4]                 ; $2e16
    cp $02                         ; $2e18
    jr z, L_2e22                   ; $2e1a
    cp $03                         ; $2e1c
    jr z, L_2e22                   ; $2e1e
    jr L_2e31                      ; $2e20
L_2e22:
    pop hl                         ; $2e22
    push hl                        ; $2e23
    ld a, $14                      ; $2e24
    add a, l                       ; $2e26
    ld l, a                        ; $2e27
    ld a, $00                      ; $2e28
    adc a, h                       ; $2e2a
    ld h, a                        ; $2e2b
    ld a, [hl]                     ; $2e2c
    or a                           ; $2e2d
    jp nz, L_2f4e                  ; $2e2e
L_2e31:
    ldh a, [$ffa4]                 ; $2e31
    cp $06                         ; $2e33
    jr z, L_2e51                   ; $2e35
    cp $0b                         ; $2e37
    jr z, L_2e5d                   ; $2e39
    cp $0a                         ; $2e3b
    jr z, L_2e59                   ; $2e3d
    cp $09                         ; $2e3f
    jr z, L_2e55                   ; $2e41
    cp $0c                         ; $2e43
    jr z, L_2e5d                   ; $2e45
    cp $18                         ; $2e47
    jr z, L_2e4d                   ; $2e49
    jr L_2e5f                      ; $2e4b
L_2e4d:
    ld a, $05                      ; $2e4d
    jr L_2e5f                      ; $2e4f
L_2e51:
    ld a, $04                      ; $2e51
    jr L_2e5f                      ; $2e53
L_2e55:
    ld a, $01                      ; $2e55
    jr L_2e5f                      ; $2e57
L_2e59:
    ld a, $02                      ; $2e59
    jr L_2e5f                      ; $2e5b
L_2e5d:
    ld a, $03                      ; $2e5d
L_2e5f:
    ld [$cb1c], a                  ; $2e5f
    ld a, [$cb59]                  ; $2e62
    or a                           ; $2e65
    jr nz, L_2e6a                  ; $2e66
    jr L_2eb3                      ; $2e68
L_2e6a:
    ldh a, [$ffa4]                 ; $2e6a
    cp $06                         ; $2e6c
    jr z, L_2e8a                   ; $2e6e
    cp $0b                         ; $2e70
    jr z, L_2e96                   ; $2e72
    cp $0a                         ; $2e74
    jr z, L_2e92                   ; $2e76
    cp $09                         ; $2e78
    jr z, L_2e8e                   ; $2e7a
    cp $0c                         ; $2e7c
    jr z, L_2e96                   ; $2e7e
    cp $18                         ; $2e80
    jr z, L_2e86                   ; $2e82
    jr L_2e98                      ; $2e84
L_2e86:
    ld a, $05                      ; $2e86
    jr L_2e98                      ; $2e88
L_2e8a:
    ld a, $04                      ; $2e8a
    jr L_2e98                      ; $2e8c
L_2e8e:
    ld a, $01                      ; $2e8e
    jr L_2e98                      ; $2e90
L_2e92:
    ld a, $02                      ; $2e92
    jr L_2e98                      ; $2e94
L_2e96:
    ld a, $03                      ; $2e96
L_2e98:
    ld hl, $cb14                   ; $2e98
    add a, l                       ; $2e9b
    ld l, a                        ; $2e9c
    ld a, $00                      ; $2e9d
    adc a, h                       ; $2e9f
    ld h, a                        ; $2ea0
    ld a, [hl]                     ; $2ea1
    or a                           ; $2ea2
    jp nz, L_2f3f                  ; $2ea3
    ld a, [$cb14]                  ; $2ea6
    or a                           ; $2ea9
    jr z, L_2eb3                   ; $2eaa
    ldh a, [$ffa6]                 ; $2eac
    cp $ff                         ; $2eae
    jp z, L_2f4e                   ; $2eb0
L_2eb3:
    ldh a, [$ffa8]                 ; $2eb3
    or a                           ; $2eb5
    jp z, L_2ebf                   ; $2eb6
    dec a                          ; $2eb9
    ldh [$ffa8], a                 ; $2eba
    jp L_2f31                      ; $2ebc
L_2ebf:
    ld a, [$cb59]                  ; $2ebf
    or a                           ; $2ec2
    jr z, L_2ec8                   ; $2ec3
    ld a, $01                      ; $2ec5
    ld [hl], a                     ; $2ec7
L_2ec8:
    ld hl, $2f54                   ; $2ec8
    ldh a, [$ffa4]                 ; $2ecb
    ld b, a                        ; $2ecd
    sla b                          ; $2ece
    add a, b                       ; $2ed0
    add a, l                       ; $2ed1
    ld l, a                        ; $2ed2
    ld a, $00                      ; $2ed3
    adc a, h                       ; $2ed5
    ld h, a                        ; $2ed6
    ld a, [hl+]                    ; $2ed7
    ld c, a                        ; $2ed8
    ld a, [hl+]                    ; $2ed9
    ld b, a                        ; $2eda
    ld a, [hl]                     ; $2edb
    ld [$2100], a                  ; $2edc
    ld l, c                        ; $2edf
    ld h, b                        ; $2ee0
    ldh a, [$ffa5]                 ; $2ee1
    ld b, a                        ; $2ee3
    add a, l                       ; $2ee4
    ld l, a                        ; $2ee5
    ld a, $00                      ; $2ee6
    adc a, h                       ; $2ee8
    ld h, a                        ; $2ee9
    ld a, b                        ; $2eea
    add a, l                       ; $2eeb
    ld l, a                        ; $2eec
    ld a, $00                      ; $2eed
    adc a, h                       ; $2eef
    ld h, a                        ; $2ef0
    ld a, [hl+]                    ; $2ef1
    ld c, a                        ; $2ef2
    ld a, [hl+]                    ; $2ef3
    ld b, a                        ; $2ef4
    ld l, c                        ; $2ef5
    ld h, b                        ; $2ef6
    ld d, h                        ; $2ef7
    ld e, l                        ; $2ef8
    ldh a, [$ffa6]                 ; $2ef9
    cp $ff                         ; $2efb
    jr z, L_2f16                   ; $2efd
    sla a                          ; $2eff
    add a, l                       ; $2f01
    ld l, a                        ; $2f02
    ld a, $00                      ; $2f03
    adc a, h                       ; $2f05
    ld h, a                        ; $2f06
    inc hl                         ; $2f07
    inc hl                         ; $2f08
    ld a, [hl]                     ; $2f09
    cp $ff                         ; $2f0a
    jp z, L_2f16                   ; $2f0c
    cp $fe                         ; $2f0f
    jp z, L_2f4e                   ; $2f11
    jr L_2f26                      ; $2f14
L_2f16:
    ld h, d                        ; $2f16
    ld l, e                        ; $2f17
    ld a, $00                      ; $2f18
    ldh [$ffa6], a                 ; $2f1a
    ld a, [hl]                     ; $2f1c
    ldh [$ffa8], a                 ; $2f1d
    inc hl                         ; $2f1f
    ld a, [hl]                     ; $2f20
    ldh [$ffa7], a                 ; $2f21
    jp L_2f31                      ; $2f23
L_2f26:
    ldh [$ffa8], a                 ; $2f26
    inc hl                         ; $2f28
    ld a, [hl]                     ; $2f29
    ldh [$ffa7], a                 ; $2f2a
    ldh a, [$ffa6]                 ; $2f2c
    inc a                          ; $2f2e
    ldh [$ffa6], a                 ; $2f2f
L_2f31:
    pop hl                         ; $2f31
    push hl                        ; $2f32
    inc hl                         ; $2f33
    inc hl                         ; $2f34
    inc hl                         ; $2f35
    ldh a, [$ffa6]                 ; $2f36
    ld [hl+], a                    ; $2f38
    ldh a, [$ffa7]                 ; $2f39
    ld [hl+], a                    ; $2f3b
    ldh a, [$ffa8]                 ; $2f3c
    ld [hl], a                     ; $2f3e
L_2f3f:
    ldh a, [$ffa7]                 ; $2f3f
    ld e, a                        ; $2f41
    ldh a, [$ffa4]                 ; $2f42
    ld d, a                        ; $2f44
    ldh a, [$ffa9]                 ; $2f45
    ld c, a                        ; $2f47
    ldh a, [$ffaa]                 ; $2f48
    ld b, a                        ; $2f4a
    call L_2f9f                    ; $2f4b
L_2f4e:
    pop hl                         ; $2f4e
    pop af                         ; $2f4f
    ld [$2100], a                  ; $2f50
    ret                            ; $2f53
    db $7a, $5b, $13, $fb, $52, $14, $fb, $52, $14, $fb, $52, $14 ; $2f54 data/tabel
    db $99, $79, $0b, $12, $76, $17, $84, $63, $0f, $92, $57, $10 ; $2f60 data/tabel
    db $49, $7e, $0a, $27, $74, $13, $12, $64, $17, $02, $70, $13 ; $2f6c data/tabel
    db $fc, $42, $0a, $9e, $4f, $05, $60, $71, $14, $41, $6a, $14 ; $2f78 data/tabel
    db $49, $63, $14, $49, $63, $14, $49, $63, $14, $49, $63, $14 ; $2f84 data/tabel
    db $d3, $67, $14, $d3, $67, $14, $d3, $67, $14, $d3, $67, $14 ; $2f90 data/tabel
    db $77, $66, $17 ; $2f9c data/tabel
L_2f9f:
    xor a                          ; $2f9f
    ldh [$ff9b], a                 ; $2fa0
    ld hl, $310a                   ; $2fa2
    ld a, [$c0bb]                  ; $2fa5
    or a                           ; $2fa8
    jr nz, L_2fae                  ; $2fa9
    ld hl, $3155                   ; $2fab
L_2fae:
    ld a, l                        ; $2fae
    ldh [$ffac], a                 ; $2faf
    ld a, h                        ; $2fb1
    ldh [$ffad], a                 ; $2fb2
    ld a, d                        ; $2fb4
    or a                           ; $2fb5
    jr nz, L_2fcc                  ; $2fb6
    ld a, [$b8ec]                  ; $2fb8
    or a                           ; $2fbb
    jp nz, L_3063                  ; $2fbc
    ldh a, [$ffa5]                 ; $2fbf
    cp $80                         ; $2fc1
    jr c, L_2fcc                   ; $2fc3
    sub $80                        ; $2fc5
    ldh [$ffa5], a                 ; $2fc7
    jp L_3017                      ; $2fc9
L_2fcc:
    ldh a, [$ffac]                 ; $2fcc
    ld l, a                        ; $2fce
    ldh a, [$ffad]                 ; $2fcf
    ld h, a                        ; $2fd1
    ld a, d                        ; $2fd2
    add a, a                       ; $2fd3
    add a, d                       ; $2fd4
    add a, l                       ; $2fd5
    ld l, a                        ; $2fd6
    ld a, $00                      ; $2fd7
    adc a, h                       ; $2fd9
    ld h, a                        ; $2fda
    inc hl                         ; $2fdb
    inc hl                         ; $2fdc
    ld d, [hl]                     ; $2fdd
    ld a, [$4000]                  ; $2fde
    ldh [$ffa4], a                 ; $2fe1
    ld a, d                        ; $2fe3
    ld [$2100], a                  ; $2fe4
    dec hl                         ; $2fe7
    dec hl                         ; $2fe8
    ld a, [hl+]                    ; $2fe9
    ld h, [hl]                     ; $2fea
    ld l, a                        ; $2feb
    ldh a, [$ffa5]                 ; $2fec
    push bc                        ; $2fee
    ld c, a                        ; $2fef
    ld b, $00                      ; $2ff0
    sla c                          ; $2ff2
    rl b                           ; $2ff4
    sla c                          ; $2ff6
    rl b                           ; $2ff8
    add hl, bc                     ; $2ffa
    pop bc                         ; $2ffb
    ld a, [hl+]                    ; $2ffc
    ld [$cb61], a                  ; $2ffd
    ld a, [hl+]                    ; $3000
    ld [$cb60], a                  ; $3001
    ld a, [hl+]                    ; $3004
    ld h, [hl]                     ; $3005
    ld l, a                        ; $3006
    ld d, $00                      ; $3007
    add hl, de                     ; $3009
    add hl, de                     ; $300a
    ld a, [hl+]                    ; $300b
    ld h, [hl]                     ; $300c
    ld l, a                        ; $300d
    call L_20e1                    ; $300e
    ldh a, [$ffa4]                 ; $3011
    ld [$2100], a                  ; $3013
    ret                            ; $3016
L_3017:
    ldh a, [$ffac]                 ; $3017
    ld l, a                        ; $3019
    ldh a, [$ffad]                 ; $301a
    ld h, a                        ; $301c
    ld a, d                        ; $301d
    add a, a                       ; $301e
    add a, d                       ; $301f
    add a, l                       ; $3020
    ld l, a                        ; $3021
    ld a, $00                      ; $3022
    adc a, h                       ; $3024
    ld h, a                        ; $3025
    inc hl                         ; $3026
    inc hl                         ; $3027
    ld d, [hl]                     ; $3028
    ld a, [$4000]                  ; $3029
    ldh [$ffa4], a                 ; $302c
    ld a, d                        ; $302e
    inc a                          ; $302f
    ld [$2100], a                  ; $3030
    dec hl                         ; $3033
    dec hl                         ; $3034
    ld a, [hl+]                    ; $3035
    ld h, [hl]                     ; $3036
    ld l, a                        ; $3037
    ldh a, [$ffa5]                 ; $3038
    push bc                        ; $303a
    ld c, a                        ; $303b
    ld b, $00                      ; $303c
    sla c                          ; $303e
    rl b                           ; $3040
    sla c                          ; $3042
    rl b                           ; $3044
    add hl, bc                     ; $3046
    pop bc                         ; $3047
    ld a, [hl+]                    ; $3048
    ld [$cb61], a                  ; $3049
    ld a, [hl+]                    ; $304c
    ld [$cb60], a                  ; $304d
    ld a, [hl+]                    ; $3050
    ld h, [hl]                     ; $3051
    ld l, a                        ; $3052
    ld d, $00                      ; $3053
    add hl, de                     ; $3055
    add hl, de                     ; $3056
    ld a, [hl+]                    ; $3057
    ld h, [hl]                     ; $3058
    ld l, a                        ; $3059
    call L_20e1                    ; $305a
    ldh a, [$ffa4]                 ; $305d
    ld [$2100], a                  ; $305f
    ret                            ; $3062
L_3063:
    ldh a, [$ffa5]                 ; $3063
    cp $80                         ; $3065
    jr c, L_3070                   ; $3067
    sub $80                        ; $3069
    ldh [$ffa5], a                 ; $306b
    jp L_30bd                      ; $306d
L_3070:
    ldh a, [$ffac]                 ; $3070
    ld l, a                        ; $3072
    ldh a, [$ffad]                 ; $3073
    ld h, a                        ; $3075
    ld a, d                        ; $3076
    add a, a                       ; $3077
    add a, d                       ; $3078
    add a, l                       ; $3079
    ld l, a                        ; $307a
    ld a, $00                      ; $307b
    adc a, h                       ; $307d
    ld h, a                        ; $307e
    inc hl                         ; $307f
    inc hl                         ; $3080
    ld d, [hl]                     ; $3081
    ld a, [$4000]                  ; $3082
    ldh [$ffa4], a                 ; $3085
    ld a, d                        ; $3087
    add a, $fa                     ; $3088
    ld [$2100], a                  ; $308a
    dec hl                         ; $308d
    dec hl                         ; $308e
    ld a, [hl+]                    ; $308f
    ld h, [hl]                     ; $3090
    ld l, a                        ; $3091
    ldh a, [$ffa5]                 ; $3092
    push bc                        ; $3094
    ld c, a                        ; $3095
    ld b, $00                      ; $3096
    sla c                          ; $3098
    rl b                           ; $309a
    sla c                          ; $309c
    rl b                           ; $309e
    add hl, bc                     ; $30a0
    pop bc                         ; $30a1
    ld a, [hl+]                    ; $30a2
    ld [$cb61], a                  ; $30a3
    ld a, [hl+]                    ; $30a6
    ld [$cb60], a                  ; $30a7
    ld a, [hl+]                    ; $30aa
    ld h, [hl]                     ; $30ab
    ld l, a                        ; $30ac
    ld d, $00                      ; $30ad
    add hl, de                     ; $30af
    add hl, de                     ; $30b0
    ld a, [hl+]                    ; $30b1
    ld h, [hl]                     ; $30b2
    ld l, a                        ; $30b3
    call L_20e1                    ; $30b4
    ldh a, [$ffa4]                 ; $30b7
    ld [$2100], a                  ; $30b9
    ret                            ; $30bc
L_30bd:
    ldh a, [$ffac]                 ; $30bd
    ld l, a                        ; $30bf
    ldh a, [$ffad]                 ; $30c0
    ld h, a                        ; $30c2
    ld a, d                        ; $30c3
    add a, a                       ; $30c4
    add a, d                       ; $30c5
    add a, l                       ; $30c6
    ld l, a                        ; $30c7
    ld a, $00                      ; $30c8
    adc a, h                       ; $30ca
    ld h, a                        ; $30cb
    inc hl                         ; $30cc
    inc hl                         ; $30cd
    ld d, [hl]                     ; $30ce
    ld a, [$4000]                  ; $30cf
    ldh [$ffa4], a                 ; $30d2
    ld a, d                        ; $30d4
    add a, $fb                     ; $30d5
    ld [$2100], a                  ; $30d7
    dec hl                         ; $30da
    dec hl                         ; $30db
    ld a, [hl+]                    ; $30dc
    ld h, [hl]                     ; $30dd
    ld l, a                        ; $30de
    ldh a, [$ffa5]                 ; $30df
    push bc                        ; $30e1
    ld c, a                        ; $30e2
    ld b, $00                      ; $30e3
    sla c                          ; $30e5
    rl b                           ; $30e7
    sla c                          ; $30e9
    rl b                           ; $30eb
    add hl, bc                     ; $30ed
    pop bc                         ; $30ee
    ld a, [hl+]                    ; $30ef
    ld [$cb61], a                  ; $30f0
    ld a, [hl+]                    ; $30f3
    ld [$cb60], a                  ; $30f4
    ld a, [hl+]                    ; $30f7
    ld h, [hl]                     ; $30f8
    ld l, a                        ; $30f9
    ld d, $00                      ; $30fa
    add hl, de                     ; $30fc
    add hl, de                     ; $30fd
    ld a, [hl+]                    ; $30fe
    ld h, [hl]                     ; $30ff
    ld l, a                        ; $3100
    call L_20e1                    ; $3101
    ldh a, [$ffa4]                 ; $3104
    ld [$2100], a                  ; $3106
    ret                            ; $3109
    db $01, $40, $12, $01, $40, $14, $01, $40, $14, $01, $40, $14 ; $310a data/tabel
    db $ed, $72, $0b, $ce, $6b, $17, $ff, $62, $0f, $d5, $56, $10 ; $3116 data/tabel
    db $fa, $7a, $0a, $9f, $70, $13, $01, $60, $17, $14, $60, $13 ; $3122 data/tabel
    db $01, $40, $0a, $65, $48, $05, $59, $6a, $14, $2e, $68, $14 ; $312e data/tabel
    db $87, $55, $14, $87, $55, $14, $87, $55, $14, $87, $55, $14 ; $313a data/tabel
    db $87, $64, $14, $87, $64, $14, $87, $64, $14, $87, $64, $14 ; $3146 data/tabel
    db $8d, $64, $17, $01, $40, $32, $01, $40, $34, $01, $40, $34 ; $3152 data/tabel
    db $01, $40, $34, $f3, $73, $2b, $e6, $6b, $37, $00, $63, $2f ; $315e data/tabel
    db $40, $56, $30, $30, $7b, $2a, $9f, $70, $33, $01, $60, $37 ; $316a data/tabel
    db $14, $60, $33, $01, $40, $2a, $ce, $47, $25, $59, $6a, $34 ; $3176 data/tabel
    db $2e, $68, $34, $87, $55, $34, $87, $55, $34, $87, $55, $34 ; $3182 data/tabel
    db $87, $55, $34, $87, $64, $34, $87, $64, $34, $87, $64, $34 ; $318e data/tabel
    db $87, $64, $34, $8d, $64, $37 ; $319a data/tabel

; dekompresi LZ dari hl bank c ke de: header panjang, bitstream literal/back-reference
DecompressLz:
    ld a, [$4000]                  ; $31a0
    push af                        ; $31a3
    ld a, c                        ; $31a4
    ld [$2100], a                  ; $31a5
    ld a, d                        ; $31a8
    ldh [$ffb9], a                 ; $31a9
    ld a, e                        ; $31ab
    ldh [$ffb8], a                 ; $31ac
    ld a, [hl+]                    ; $31ae
    ldh [$ffba], a                 ; $31af
    add a, e                       ; $31b1
    ldh [$ffbc], a                 ; $31b2
    ld a, [hl+]                    ; $31b4
    ldh [$ffbb], a                 ; $31b5
    adc a, d                       ; $31b7
    ldh [$ffbd], a                 ; $31b8
    ld c, $00                      ; $31ba
L_31bc:
    ld a, c                        ; $31bc
    and a                          ; $31bd
    jr nz, L_31c4                  ; $31be
    ld a, [hl+]                    ; $31c0
    ld b, a                        ; $31c1
    ld c, $08                      ; $31c2
L_31c4:
    dec c                          ; $31c4
    srl b                          ; $31c5
    push bc                        ; $31c7
    jr nc, L_31cf                  ; $31c8
    ld a, [hl+]                    ; $31ca
    ld [de], a                     ; $31cb
    inc de                         ; $31cc
    jr L_3224                      ; $31cd
L_31cf:
    ld a, [hl+]                    ; $31cf
    ld c, a                        ; $31d0
    and $0f                        ; $31d1
    inc a                          ; $31d3
    inc a                          ; $31d4
    inc a                          ; $31d5
    ldh [$ffbe], a                 ; $31d6
    ld a, [hl+]                    ; $31d8
    ld b, a                        ; $31d9
    push hl                        ; $31da
    srl b                          ; $31db
    rr c                           ; $31dd
    srl b                          ; $31df
    rr c                           ; $31e1
    srl b                          ; $31e3
    rr c                           ; $31e5
    srl b                          ; $31e7
    rr c                           ; $31e9
    ld a, e                        ; $31eb
    sub c                          ; $31ec
    ld c, a                        ; $31ed
    ld a, d                        ; $31ee
    sbc a, b                       ; $31ef
    ld b, a                        ; $31f0
    ldh a, [$ffb9]                 ; $31f1
    cp b                           ; $31f3
    jr c, L_3218                   ; $31f4
    jr nz, L_31ff                  ; $31f6
    ldh a, [$ffb8]                 ; $31f8
    cp c                           ; $31fa
    jr c, L_3218                   ; $31fb
    jr z, L_3218                   ; $31fd
L_31ff:
    ld a, c                        ; $31ff
    xor $ff                        ; $3200
    inc a                          ; $3202
    ld b, a                        ; $3203
    ldh a, [$ffbe]                 ; $3204
    ld c, a                        ; $3206
    xor a                          ; $3207
L_3208:
    ld [de], a                     ; $3208
    inc de                         ; $3209
    dec c                          ; $320a
    jr z, L_3223                   ; $320b
    dec b                          ; $320d
    jr nz, L_3208                  ; $320e
    ld hl, $ffb8                   ; $3210
    ld a, [hl+]                    ; $3213
    ld h, [hl]                     ; $3214
    ld l, a                        ; $3215
    jr L_321d                      ; $3216
L_3218:
    ld h, b                        ; $3218
    ld l, c                        ; $3219
    ldh a, [$ffbe]                 ; $321a
    ld c, a                        ; $321c
L_321d:
    ld a, [hl+]                    ; $321d
    ld [de], a                     ; $321e
    inc de                         ; $321f
    dec c                          ; $3220
    jr nz, L_321d                  ; $3221
L_3223:
    pop hl                         ; $3223
L_3224:
    ldh a, [$ffbd]                 ; $3224
    ld b, a                        ; $3226
    ld a, d                        ; $3227
    cp b                           ; $3228
    jr c, L_3234                   ; $3229
    jr nz, L_3237                  ; $322b
    ldh a, [$ffbc]                 ; $322d
    ld c, a                        ; $322f
    ld a, e                        ; $3230
    cp c                           ; $3231
    jr nc, L_3237                  ; $3232
L_3234:
    pop bc                         ; $3234
    jr L_31bc                      ; $3235
L_3237:
    pop bc                         ; $3237
    pop af                         ; $3238
    ld [$2100], a                  ; $3239
    ret                            ; $323c

; nolkan shadow OAM $c000-$c09f
ClearOamShadow:
    ld b, $a0                      ; $323d
    ld a, $00                      ; $323f
    ld hl, $c000                   ; $3241
L_3244:
    ld [hl+], a                    ; $3244
    dec b                          ; $3245
    jr nz, L_3244                  ; $3246
    ret                            ; $3248
    db $47, $11, $00, $50, $fa, $00, $00, $ea, $00, $00, $1b, $7a ; $3249 data/tabel
    db $b3, $20, $f5, $05, $20, $f2, $c9 ; $3255 data/tabel

; format nilai hl 24-bit ke digit tile $cccd-$ccd1 (nol depan jadi spasi $af)
FormatMoneyDigits:
    ld a, h                        ; $325c
    ld [$cccb], a                  ; $325d
    ld a, l                        ; $3260
    ld [$ccca], a                  ; $3261
    xor a                          ; $3264
    ld [$cccc], a                  ; $3265

; format nilai $ccca-$cccc ke digit tile $cccd-$ccd1
FormatDigitsCcca:
    xor a                          ; $3268
    ld hl, $cccd                   ; $3269
    ld [hl+], a                    ; $326c
    ld [hl+], a                    ; $326d
    ld [hl+], a                    ; $326e
    ld [hl+], a                    ; $326f
    ld [hl], a                     ; $3270
    ld hl, $ccca                   ; $3271
    ld a, [hl+]                    ; $3274
    ld h, [hl]                     ; $3275
    ld l, a                        ; $3276
    ld de, $cccd                   ; $3277
    ld a, [$cccc]                  ; $327a
    or a                           ; $327d
    jr z, L_3288                   ; $327e
    ld bc, $63c0                   ; $3280
    add hl, bc                     ; $3283
    ld a, [de]                     ; $3284
    add a, $04                     ; $3285
    ld [de], a                     ; $3287
L_3288:
    ld bc, $d8f0                   ; $3288
    ld a, [de]                     ; $328b
L_328c:
    inc a                          ; $328c
    add hl, bc                     ; $328d
    jr c, L_328c                   ; $328e
    ld bc, $2710                   ; $3290
    add hl, bc                     ; $3293
    dec a                          ; $3294
    ld [de], a                     ; $3295
    ld bc, $fc18                   ; $3296
    inc de                         ; $3299
    ld a, [de]                     ; $329a
L_329b:
    inc a                          ; $329b
    add hl, bc                     ; $329c
    jr c, L_329b                   ; $329d
    ld bc, $03e8                   ; $329f
    add hl, bc                     ; $32a2
    dec a                          ; $32a3
    ld [de], a                     ; $32a4
    ld bc, $ff9c                   ; $32a5
    inc de                         ; $32a8
    ld a, [de]                     ; $32a9
L_32aa:
    inc a                          ; $32aa
    add hl, bc                     ; $32ab
    jr c, L_32aa                   ; $32ac
    ld bc, $0064                   ; $32ae
    add hl, bc                     ; $32b1
    dec a                          ; $32b2
    ld [de], a                     ; $32b3
    ld bc, $fff6                   ; $32b4
    inc de                         ; $32b7
    ld a, [de]                     ; $32b8
L_32b9:
    inc a                          ; $32b9
    add hl, bc                     ; $32ba
    jr c, L_32b9                   ; $32bb
    ld bc, $000a                   ; $32bd
    add hl, bc                     ; $32c0
    dec a                          ; $32c1
    ld [de], a                     ; $32c2
    inc de                         ; $32c3
    ld a, l                        ; $32c4
    ld [de], a                     ; $32c5
    ld hl, $32fa                   ; $32c6
    ld de, $cccd                   ; $32c9
    ld c, $04                      ; $32cc
L_32ce:
    ld a, [de]                     ; $32ce
    or a                           ; $32cf
    jr nz, L_32dd                  ; $32d0
    push af                        ; $32d2
    ld a, $af                      ; $32d3
    ld [de], a                     ; $32d5
    pop af                         ; $32d6
    inc de                         ; $32d7
    dec c                          ; $32d8
    jr z, L_32f0                   ; $32d9
    jr L_32ce                      ; $32db
L_32dd:
    ld a, [de]                     ; $32dd
    push af                        ; $32de
    push hl                        ; $32df
    add a, l                       ; $32e0
    ld l, a                        ; $32e1
    ld a, $00                      ; $32e2
    adc a, h                       ; $32e4
    ld h, a                        ; $32e5
    ld a, [hl]                     ; $32e6
    ld [de], a                     ; $32e7
    pop hl                         ; $32e8
    pop af                         ; $32e9
    inc de                         ; $32ea
    dec c                          ; $32eb
    jr z, L_32f0                   ; $32ec
    jr L_32dd                      ; $32ee
L_32f0:
    ld a, [de]                     ; $32f0
    add a, l                       ; $32f1
    ld l, a                        ; $32f2
    ld a, $00                      ; $32f3
    adc a, h                       ; $32f5
    ld h, a                        ; $32f6
    ld a, [hl]                     ; $32f7
    ld [de], a                     ; $32f8
    ret                            ; $32f9
    db $34, $35, $36, $37, $38, $39, $3a, $3b, $3c, $3d ; $32fa data/tabel

; format byte a ke digit tile lewat FormatDigitsCcca
FormatByteDigits:
    ld [$ccca], a                  ; $3304
    xor a                          ; $3307
    ld [$cccb], a                  ; $3308
    ld [$cccc], a                  ; $330b
    jp FormatDigitsCcca            ; $330e

SECTION "readable_3421", ROM0[$3421]

; tabel pesan dialog (ptr+bank per id), data saja; dibaca DialogUpdate $36f4
DialogMessageTable:
    db $01, $45, $07, $2c, $45, $07, $57, $45, $07, $57, $45, $07 ; $3421 data/tabel
    db $ad, $45, $07, $d8, $45, $07, $03, $46, $07, $03, $46, $07 ; $342d data/tabel
    db $2e, $46, $07, $84, $46, $07, $30, $47, $07, $86, $47, $07 ; $3439 data/tabel
    db $d2, $47, $07, $28, $48, $07, $a9, $48, $07, $ff, $48, $07 ; $3445 data/tabel
    db $55, $49, $07, $d6, $49, $07, $2c, $4a, $07, $82, $4a, $07 ; $3451 data/tabel
    db $d8, $4a, $07, $d8, $4a, $07, $da, $4b, $07, $5b, $4c, $07 ; $345d data/tabel
    db $b1, $4c, $07, $07, $4d, $07, $07, $4d, $07, $32, $4d, $07 ; $3469 data/tabel
    db $5d, $4d, $07, $88, $4d, $07, $b3, $4d, $07, $b5, $4e, $07 ; $3475 data/tabel
    db $61, $4f, $07, $b7, $4f, $07, $b9, $50, $07, $e6, $51, $07 ; $3481 data/tabel
    db $67, $52, $07, $13, $53, $07, $94, $53, $07, $c1, $54, $07 ; $348d data/tabel
    db $c3, $55, $07, $19, $56, $07, $f2, $57, $07, $9e, $58, $07 ; $3499 data/tabel
    db $23, $5b, $07, $23, $5b, $07, $50, $5c, $07, $54, $5e, $07 ; $34a5 data/tabel
    db $58, $60, $07, $85, $61, $07, $db, $61, $07, $89, $63, $07 ; $34b1 data/tabel
    db $0a, $64, $07, $e1, $64, $07, $37, $65, $07, $64, $66, $07 ; $34bd data/tabel
    db $10, $67, $07, $91, $67, $07, $be, $68, $07, $6a, $69, $07 ; $34c9 data/tabel
    db $eb, $69, $07, $ef, $6b, $07, $1a, $6c, $07, $70, $6c, $07 ; $34d5 data/tabel
    db $9b, $6c, $07, $1c, $6d, $07, $47, $6d, $07, $72, $6d, $07 ; $34e1 data/tabel
    db $59, $4b, $07, $a1, $6f, $07, $22, $70, $07, $af, $4b, $07 ; $34ed data/tabel
    db $45, $6c, $07, $c6, $6c, $07, $f1, $6c, $07, $9d, $6d, $07 ; $34f9 data/tabel
    db $c8, $6d, $07, $f3, $6d, $07, $1e, $6e, $07, $49, $6e, $07 ; $3505 data/tabel
    db $74, $6e, $07, $9f, $6e, $07, $ca, $6e, $07, $f4, $58, $07 ; $3511 data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $351d data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $3529 data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $3535 data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $3541 data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $354d data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $3559 data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $3565 data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $3571 data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $357d data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $3589 data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $3595 data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $35a1 data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $35ad data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $35b9 data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $35c5 data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $35d1 data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $35dd data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $35e9 data/tabel
    db $d1, $75, $07, $d1, $75, $07, $d1, $75, $07, $d1, $75, $07 ; $35f5 data/tabel
    db $23, $43, $0a, $79, $43, $0a, $cf, $43, $0a, $25, $44, $0a ; $3601 data/tabel
    db $7b, $44, $0a, $d1, $44, $0a, $27, $45, $0a, $52, $45, $0a ; $360d data/tabel
    db $a8, $45, $0a, $fe, $45, $0a, $54, $46, $0a, $7f, $46, $0a ; $3619 data/tabel
    db $d5, $46, $0a, $2b, $47, $0a, $81, $47, $0a, $d7, $47, $0a ; $3625 data/tabel
    db $2d, $48, $0a, $83, $48, $0a, $db, $49, $0a, $31, $4a, $0a ; $3631 data/tabel
    db $b2, $4a, $0a, $08, $4b, $0a, $5e, $4b, $0a, $b4, $4b, $0a ; $363d data/tabel
    db $0a, $4c, $0a, $8b, $4c, $0a, $e1, $4c, $0a, $37, $4d, $0a ; $3649 data/tabel
    db $8d, $4d, $0a, $b8, $4d, $0a, $04, $4e, $0a, $2f, $4e, $0a ; $3655 data/tabel
    db $8d, $6d, $0c, $e7, $6f, $0c, $16, $72, $0c, $6c, $72, $0c ; $3661 data/tabel
    db $ed, $72, $0c, $70, $74, $0c, $72, $75, $0c, $22, $78, $0c ; $366d data/tabel
    db $ce, $78, $0c, $0a, $51, $0a, $a5, $79, $0c, $26, $7a, $0c ; $3679 data/tabel
    db $7c, $7a, $0c, $d2, $7a, $0c, $fd, $7a, $0c, $53, $7b, $0c ; $3685 data/tabel
    db $a9, $7b, $0c, $2a, $7c, $0c, $80, $7c, $0c, $b4, $50, $0a ; $3691 data/tabel
    db $9b, $57, $10, $1c, $58, $10, $72, $58, $10, $f3, $58, $10 ; $369d data/tabel
    db $49, $59, $10, $9f, $59, $10, $f5, $59, $10, $4b, $5a, $10 ; $36a9 data/tabel
    db $a1, $5a, $10, $22, $5b, $10, $a3, $5b, $10, $24, $5c, $10 ; $36b5 data/tabel
    db $7a, $5c, $10, $d0, $5c, $10, $26, $5d, $10, $7c, $5d, $10 ; $36c1 data/tabel
    db $d2, $5d, $10, $28, $5e, $10, $d4, $5e, $10, $82, $60, $10 ; $36cd data/tabel
    db $ad, $60, $10, $d8, $60, $10, $03, $61, $10, $2e, $61, $10 ; $36d9 data/tabel
    db $5e, $50, $0a, $89, $50, $0a, $3b, $54, $0a, $66, $54, $0a ; $36e5 data/tabel
    db $59, $61, $10 ; $36f1 data/tabel
