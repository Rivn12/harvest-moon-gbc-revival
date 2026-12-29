; Tile rumah farm asli HM GBC (atap merah, jendela, pintu
; kayu, dinding) ditanam ke slot bangunan kota 62-65,
; 72-75, E8-EB, F8-FB saat district luar aktif.
; Sumber tile farm: AB AC AD BC / 7C 4C 69 6A /
; 4D 7D B5 B6 / 6B 7B B9 AC.
TileRumahKota_atap:
    db $BF,$C0,$FF,$80,$EA,$95,$55,$AA,$FF,$00,$FF,$7F,$80,$7F,$FF,$00 ; tile farm $AB
    db $FF,$00,$FF,$00,$EA,$15,$D5,$2A,$FF,$00,$FF,$FF,$00,$FF,$FF,$00 ; tile farm $AC
    db $FD,$03,$FF,$01,$D7,$29,$AA,$55,$FF,$00,$FF,$FE,$01,$FE,$FF,$00 ; tile farm $AD
    db $A1,$5F,$C1,$3F,$A1,$5F,$C1,$3F,$A1,$5F,$C1,$3F,$A1,$5F,$C1,$3F ; tile farm $BC
TileRumahKota_jendela_pintu_atas:
    db $2B,$DA,$29,$D8,$29,$D8,$2D,$DC,$2B,$DA,$2B,$DA,$2D,$DC,$2D,$DC ; tile farm $7C
    db $C0,$3F,$80,$7F,$80,$7F,$FF,$7F,$FF,$00,$FF,$61,$DF,$41,$D1,$51 ; tile farm $4C
    db $80,$40,$BF,$7F,$BF,$7F,$80,$7F,$FF,$00,$82,$7C,$B5,$79,$AB,$73 ; tile farm $69
    db $13,$22,$AF,$CE,$5D,$9E,$BB,$3C,$77,$78,$E9,$F6,$D7,$EE,$AF,$DE ; tile farm $6A
TileRumahKota_dinding:
    db $03,$FC,$01,$FE,$01,$FE,$FF,$FE,$FF,$00,$7D,$04,$7D,$04,$4D,$4C ; tile farm $4D
    db $AF,$2B,$AF,$2B,$8F,$0B,$DF,$5B,$DF,$5B,$9F,$1B,$CF,$4B,$9F,$1B ; tile farm $7D
    db $29,$D8,$2F,$DE,$2F,$DE,$2F,$DE,$2F,$DE,$2F,$DE,$2F,$DE,$1F,$E0 ; tile farm $B5
    db $3D,$FC,$29,$FC,$29,$FC,$29,$FC,$09,$FC,$4B,$FE,$01,$FE,$FF,$00 ; tile farm $B6
TileRumahKota_pintu_bawah:
    db $AB,$77,$B5,$7B,$FE,$01,$81,$42,$BE,$7F,$BF,$7F,$80,$7F,$FF,$00 ; tile farm $6B
    db $AF,$9E,$D1,$CE,$EF,$E0,$75,$F0,$BB,$78,$5D,$BC,$2F,$DE,$FF,$00 ; tile farm $7B
    db $BF,$3B,$FF,$7B,$EF,$6B,$FF,$7B,$FF,$7B,$FF,$7B,$FF,$7B,$FF,$07 ; tile farm $B9
    db $FF,$00,$FF,$00,$EA,$15,$D5,$2A,$FF,$00,$FF,$FF,$00,$FF,$FF,$00 ; tile farm $AC
