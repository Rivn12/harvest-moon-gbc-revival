; Rebuild byte-identical Harvest Moon GBC (USA) — tahap incbin.
; Bank dipecah dari ROM user lokal oleh tools/split_rom.py ke build/banks/.
; File .bin itu salinan ROM user: lokal saja, tidak untuk didistribusikan.
; Seiring disassembly dibaca, incbin per rentang diganti assembly asli
; (lihat src/bank0_readable.asm) dan MD5 harus tetap sama.

SECTION "bank00", ROM0
    incbin "build/banks/bank_00.bin"

; Bank 01-63 dihasilkan tools/gen_main.py? Tidak: ditulis eksplisit di
; src/banks.asm oleh Makefile agar file ini tetap kecil dan terbaca.
INCLUDE "src/banks.asm"
