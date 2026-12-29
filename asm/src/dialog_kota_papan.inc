; Halaman dialog NPC kota — DIHASILKAN
; tools/gen_dialog_kota.py, jangan edit manual.
; Satuan dialog 86 byte (2 halaman x 43).
DialogPapanKota:  ; id pesan 89
    ; varian 0
    db $00,$00,$00,$00,$00,$00
    dw CallbackDialogPapan
    db $00,$00
    db $0F,$00,$0F,$00,$0D,$EF,$0A,$0E,$13,$00,$EF,$EF,$EF,$EF,$EF,$EF
    db $13,$28,$24,$28,$EF,$1B,$2E,$24,$1A,$EF,$23,$1A,$26,$EF,$3C,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackDialogPapan
    db $00,$00
    db $2C,$1A,$26,$29,$1A,$22,$EF,$3A,$EF,$2C,$28,$2B,$1E,$4C,$EF,$EF
    db $0C,$22,$27,$20,$20,$2E,$EF,$25,$22,$1B,$2E,$2B,$EF,$32,$1A,$4C
    db $FF
    ; varian 1
    db $00,$00,$00,$00,$00,$00
    dw CallbackDialogPapan
    db $00,$00
    db $0F,$00,$0F,$00,$0D,$EF,$0A,$0E,$13,$00,$EF,$EF,$EF,$EF,$EF,$EF
    db $01,$1A,$2B,$EF,$23,$2E,$2C,$EF,$1B,$2E,$24,$1A,$EF,$EF,$EF,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackDialogPapan
    db $00,$00
    db $23,$1A,$26,$EF,$3A,$EF,$2C,$28,$2B,$1E,$EF,$32,$1A,$4C,$EF,$EF
    db $14,$2D,$1A,$2B,$1A,$EF,$24,$28,$2D,$1A,$EF,$2D,$2E,$21,$4C,$EF
    db $FF
DialogTia:  ; id pesan 90
    ; varian 0
    db $00,$00,$00,$00,$00,$00
    dw CallbackDialogPapan
    db $00,$00
    db $13,$08,$00,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $07,$1A,$22,$40,$EF,$00,$24,$2E,$EF,$13,$22,$1A,$4C,$EF,$EF,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackDialogPapan
    db $00,$00
    db $0F,$25,$1A,$33,$1A,$EF,$22,$27,$22,$EF,$1E,$27,$1A,$24,$EF,$EF
    db $1B,$2E,$1A,$2D,$EF,$2C,$1A,$27,$2D,$1A,$22,$4C,$EF,$EF,$EF,$EF
    db $FF
    ; varian 1
    db $00,$00,$00,$00,$00,$00
    dw CallbackDialogPapan
    db $00,$00
    db $13,$08,$00,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $14,$2D,$1A,$2B,$1A,$EF,$1B,$1A,$2B,$1A,$2D,$EF,$24,$28,$2D,$1A
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackDialogPapan
    db $00,$00
    db $2C,$1E,$24,$1A,$2B,$1A,$27,$20,$EF,$2B,$1A,$26,$1A,$22,$4C,$EF
    db $02,$28,$1B,$1A,$EF,$24,$1E,$25,$22,$25,$22,$27,$20,$40,$EF,$EF
    db $FF
