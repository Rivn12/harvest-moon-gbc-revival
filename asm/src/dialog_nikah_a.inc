; Dialog nikah grup A id 94 — DIHASILKAN
; tools/build_patch_nikah.py, jangan edit manual.
; Satuan 86 byte: 0 lamaran, 1 batal, 2 ditolak,
; 3 upacara 4 halaman, 5/6/7 pasangan waktu.
    ; satuan 0 lamaran YA/TIDAK
    db $00,$00,$00,$00,$00,$00
    dw CallbackNikahA
    db $00,$00
    db $0C,$04,$0B,$00,$0C,$00,$11,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $0A,$1A,$26,$2E,$EF,$26,$1A,$2E,$EF,$26,$1E,$25,$1A,$26,$1A,$2B
    db $FE
    db $01,$00,$00,$40,$4A,$00
    dw CallbackLamaranStub
    db $00,$00
    db $1D,$22,$1A,$EF,$29,$1A,$2C,$1A,$27,$20,$1A,$27,$26,$2E,$41,$EF
    db $EF,$18,$00,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$13,$08,$03,$00,$0A
    db $FE
    ; satuan 1
    db $00,$00,$00,$00,$00,$00
    dw CallbackNikahA
    db $00,$00
    db $0D,$0F,$02,$EF,$14,$09,$08,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $0E,$24,$1E,$EF,$2C,$1A,$27,$2D,$1A,$22,$EF,$1A,$23,$1A,$4C,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackNikahA
    db $00,$00
    db $13,$22,$1D,$1A,$24,$EF,$1B,$2E,$2B,$2E,$EF,$24,$28,$24,$4C,$EF
    db $0F,$22,$24,$22,$2B,$EF,$1D,$2E,$25,$2E,$EF,$32,$1A,$4C,$EF,$EF
    db $FF
    ; satuan 2
    db $00,$00,$00,$00,$00,$00
    dw CallbackNikahA
    db $00,$00
    db $0D,$0F,$02,$EF,$14,$09,$08,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $0C,$1A,$1A,$1F,$EF,$32,$1A,$EF,$21,$1A,$2D,$22,$24,$2E,$EF,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackNikahA
    db $00,$00
    db $1B,$1E,$25,$2E,$26,$EF,$2C,$22,$1A,$29,$EF,$27,$22,$21,$4C,$EF
    db $07,$1A,$2D,$22,$EF,$29,$1E,$27,$2E,$21,$EF,$1D,$2E,$25,$2E,$4C
    db $FF
    ; satuan 3-4 upacara 4 halaman
    db $00,$00,$00,$00,$00,$00
    dw CallbackNikahA
    db $00,$00
    db $0F,$00,$12,$00,$0D,$06,$00,$0D,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $07,$1A,$2B,$22,$EF,$1B,$1A,$21,$1A,$20,$22,$1A,$40,$EF,$EF,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackNikahA
    db $00,$00
    db $0A,$22,$2D,$1A,$EF,$2B,$1E,$2C,$26,$22,$EF,$23,$1A,$1D,$22,$EF
    db $29,$1A,$2C,$1A,$27,$20,$1A,$27,$EF,$32,$1A,$4C,$EF,$EF,$EF,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackNikahA
    db $00,$00
    db $09,$1A,$27,$23,$22,$EF,$2C,$1A,$25,$22,$27,$20,$EF,$EF,$EF,$EF
    db $23,$1A,$20,$1A,$EF,$1D,$1A,$27,$EF,$1D,$2E,$24,$2E,$27,$20,$4C
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackNikahA
    db $00,$00
    db $0C,$2E,$25,$1A,$22,$EF,$2C,$1E,$24,$1A,$2B,$1A,$27,$20,$EF,$EF
    db $1A,$24,$2E,$EF,$1D,$22,$EF,$2B,$2E,$26,$1A,$21,$26,$2E,$4C,$EF
    db $FF
    ; satuan 5
    db $00,$00,$00,$00,$00,$00
    dw CallbackNikahA
    db $00,$00
    db $0F,$00,$12,$00,$0D,$06,$00,$0D,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $0F,$1A,$20,$22,$40,$EF,$13,$22,$1D,$2E,$2B,$26,$2E,$EF,$EF,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackNikahA
    db $00,$00
    db $27,$32,$1E,$27,$32,$1A,$24,$EF,$24,$1A,$27,$41,$EF,$EF,$EF,$EF
    db $12,$1E,$26,$1A,$27,$20,$1A,$2D,$EF,$32,$1A,$4C,$EF,$EF,$EF,$EF
    db $FF
    ; satuan 6
    db $00,$00,$00,$00,$00,$00
    dw CallbackNikahA
    db $00,$00
    db $0F,$00,$12,$00,$0D,$06,$00,$0D,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $12,$22,$1A,$27,$20,$40,$EF,$12,$2E,$1D,$1A,$21,$EF,$EF,$EF,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackNikahA
    db $00,$00
    db $26,$1A,$24,$1A,$27,$EF,$1B,$1E,$25,$2E,$26,$41,$EF,$EF,$EF,$EF
    db $08,$2C,$2D,$22,$2B,$1A,$21,$1A,$2D,$EF,$32,$1A,$4C,$EF,$EF,$EF
    db $FF
    ; satuan 7
    db $00,$00,$00,$00,$00,$00
    dw CallbackNikahA
    db $00,$00
    db $0F,$00,$12,$00,$0D,$06,$00,$0D,$EF,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $0C,$1A,$25,$1A,$26,$40,$EF,$02,$1A,$29,$1E,$24,$EF,$32,$1A,$EF
    db $FE
    db $00,$00,$00,$00,$00,$00
    dw CallbackNikahA
    db $00,$00
    db $21,$1A,$2B,$22,$EF,$22,$27,$22,$41,$EF,$EF,$EF,$EF,$EF,$EF,$EF
    db $13,$22,$1D,$2E,$2B,$EF,$32,$2E,$24,$4C,$EF,$EF,$EF,$EF,$EF,$EF
    db $FF
