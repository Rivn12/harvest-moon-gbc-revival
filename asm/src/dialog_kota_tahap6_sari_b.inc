; Dialog Sari B (hadiah + jualan) — DIHASILKAN
; tools/dialog_kota_tahap6.py, jangan edit manual.
; Indeks satuan 86 byte: 0..5 hadiah, 6 tawaran beli, 7..10 hasil jualan.
    ; hadiah 0
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $12,$00,$11,$08,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $16,$1A,$21,$EF,$1F,$1A,$2F,$28,$2B,$22,$2D,$24,$2E,$40,$EF,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $0C,$1A,$24,$1A,$2C,$22,$21,$EF,$1B,$1A,$27,$32,$1A,$24,$EF,$EF
    db $2C,$1E,$27,$1A,$27,$20,$EF,$1B,$1A,$27,$20,$1E,$2D,$4C,$EF,$EF
    db $FF
    ; hadiah 1
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $12,$00,$11,$08,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $16,$1A,$21,$EF,$26,$1A,$24,$1A,$2C,$22,$21,$EF,$32,$1A,$40,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $08,$27,$22,$EF,$24,$1E,$29,$1A,$24,$1A,$22,$EF,$EF,$EF,$EF,$EF
    db $1B,$1A,$27,$20,$1E,$2D,$EF,$24,$28,$24,$4C,$EF,$EF,$EF,$EF,$EF
    db $FF
    ; hadiah 2
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $12,$00,$11,$08,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $04,$21,$EF,$23,$1A,$27,$20,$1A,$27,$EF,$32,$1A,$4C,$EF,$EF,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $0E,$1B,$1A,$2D,$EF,$22,$2D,$2E,$EF,$1B,$2E,$24,$1A,$27,$EF,$EF
    db $1B,$2E,$1A,$2D,$EF,$21,$1A,$1D,$22,$1A,$21,$4C,$EF,$EF,$EF,$EF
    db $FF
    ; hadiah 3
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $12,$00,$11,$08,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $00,$25,$1A,$2D,$26,$2E,$EF,$2C,$22,$26,$29,$1A,$27,$EF,$EF,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $1A,$23,$1A,$EF,$32,$1A,$4C,$EF,$08,$2D,$2E,$EF,$EF,$EF,$EF,$EF
    db $1B,$2E,$1A,$2D,$EF,$24,$1E,$2B,$23,$1A,$EF,$24,$28,$24,$4C,$EF
    db $FF
    ; hadiah 4
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $12,$00,$11,$08,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $0A,$1A,$25,$1A,$2E,$EF,$26,$1A,$2E,$EF,$24,$1A,$2C,$22,$21,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $21,$1A,$1D,$22,$1A,$21,$EF,$29,$22,$25,$22,$21,$EF,$EF,$EF,$EF
    db $22,$2D,$1E,$26,$27,$32,$1A,$EF,$1D,$2E,$25,$2E,$EF,$32,$1A,$4C
    db $FF
    ; hadiah 5
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $12,$00,$11,$08,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $07,$1A,$1D,$22,$1A,$21,$EF,$21,$1A,$2B,$22,$EF,$22,$27,$22,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $2C,$2E,$1D,$1A,$21,$EF,$1C,$2E,$24,$2E,$29,$4C,$EF,$EF,$EF,$EF
    db $0C,$1A,$24,$1A,$2C,$22,$21,$EF,$32,$1A,$4C,$EF,$EF,$EF,$EF,$EF
    db $FF
    ; tawaran beli benih wortel 200G
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $12,$00,$11,$08,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $01,$1E,$27,$22,$21,$EF,$30,$28,$2B,$2D,$1E,$25,$27,$32,$1A,$EF
    db $FE
    db $01,$00,$00,$40,$4A,$00
    dw CallbackSariBeli
    db $00,$00
    db $36,$34,$34,$06,$4C,$EF,$01,$1E,$25,$22,$EF,$32,$1A,$41,$EF,$EF
    db $EF,$18,$00,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$13,$08,$03,$00,$0A
    db $FE
    ; hasil jualan 0
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $12,$00,$11,$08,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $0C,$1A,$24,$1A,$2C,$22,$21,$EF,$32,$1A,$40,$EF,$EF,$EF,$EF,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $01,$1E,$27,$22,$21,$27,$32,$1A,$EF,$2C,$2E,$1D,$1A,$21,$EF,$EF
    db $1D,$22,$EF,$2D,$1A,$2C,$EF,$24,$1A,$26,$2E,$4C,$EF,$EF,$EF,$EF
    db $FF
    ; hasil jualan 1
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $12,$00,$11,$08,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $14,$1A,$27,$20,$26,$2E,$EF,$24,$2E,$2B,$1A,$27,$20,$EF,$EF,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $27,$22,$21,$4C,$EF,$0D,$1A,$27,$2D,$22,$EF,$1A,$23,$1A,$EF,$EF
    db $32,$1A,$EF,$2D,$22,$1D,$1A,$24,$EF,$1A,$29,$1A,$4C,$EF,$EF,$EF
    db $FF
    ; hasil jualan 2
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $12,$00,$11,$08,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $13,$1A,$2C,$EF,$1A,$2D,$1A,$2E,$EF,$2C,$2D,$28,$24,$26,$2E,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $29,$1E,$27,$2E,$21,$EF,$27,$22,$21,$4C,$EF,$EF,$EF,$EF,$EF,$EF
    db $0A,$28,$2C,$28,$27,$20,$24,$1A,$27,$EF,$1D,$2E,$25,$2E,$4C,$EF
    db $FF
    ; hasil jualan 3
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $12,$00,$11,$08,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $0E,$24,$1E,$EF,$2C,$1A,$27,$2D,$1A,$22,$EF,$1A,$23,$1A,$4C,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackSariB
    db $00,$00
    db $0B,$22,$21,$1A,$2D,$EF,$1D,$2E,$25,$2E,$EF,$1A,$23,$1A,$EF,$EF
    db $23,$2E,$20,$1A,$EF,$1B,$28,$25,$1E,$21,$EF,$24,$28,$24,$4C,$EF
    db $FF
