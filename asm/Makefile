# Rebuild byte-identical Harvest Moon GBC (USA) dari ROM user lokal.
# Pakai:  make ROM=/path/ke/rom-user.gbc
# RGBDS dicari di ../tools/rgbds dulu, lalu PATH. rgbfix SENGAJA tidak
# dijalankan: header ROM asli sudah valid dan rebuild harus byte-identical.
ROM ?= $(HOME)/workspace/user/files/Harvest_Moon_GBC__USA___SGB_Enhanced___GB_Compatible.gbc
RGBDS_DIR := $(firstword $(wildcard ../tools/rgbds) .)
RGBASM := $(if $(wildcard $(RGBDS_DIR)/rgbasm),$(RGBDS_DIR)/rgbasm,rgbasm)
RGBLINK := $(if $(wildcard $(RGBDS_DIR)/rgblink),$(RGBDS_DIR)/rgblink,rgblink)
PY := python3
OUT := build/harvest-moon-gbc-rebuild.gbc

all: verify

build/banks/bank_00.bin: $(ROM) tools/split_rom.py
	$(PY) tools/split_rom.py "$(ROM)" build/banks

src/banks.asm: build/banks/bank_00.bin tools/gen_banks.py
	$(PY) tools/gen_banks.py src/banks.asm

$(OUT): src/main.asm src/banks.asm build/banks/bank_00.bin
	mkdir -p build
	$(RGBASM) -o build/main.o src/main.asm
	$(RGBLINK) -o $(OUT) -n build/rebuild.sym -m build/rebuild.map build/main.o

verify: $(OUT)
	@echo "asli   : $$(md5sum "$(ROM)" | cut -d' ' -f1)  $(ROM)"
	@echo "rebuild: $$(md5sum $(OUT) | cut -d' ' -f1)  $(OUT)"
	@cmp "$(ROM)" $(OUT) && echo "BYTE-IDENTICAL: cmp bersih"

# Assembly readable bank 0: rakit + buktikan byte-nya sama dengan ROM asli.
readable: build/banks/bank_00.bin
	$(PY) tools/make_readable.py "$(ROM)" src/bank0_readable.asm
	$(RGBASM) -o build/readable.o src/bank0_readable.asm
	$(RGBLINK) -p 0xff -o build/readable.gbc build/readable.o
	$(PY) tools/verify_readable.py "$(ROM)" build/readable.gbc src/bank0_readable.asm
	$(PY) tools/make_readable_banks.py "$(ROM)" src/banks_readable.asm disassembly/stats.json
	$(RGBASM) -o build/readable_banks.o src/banks_readable.asm
	$(RGBLINK) -p 0xff -o build/readable_banks.gbc build/readable_banks.o
	$(PY) tools/verify_readable_banks.py "$(ROM)" build/readable_banks.gbc src/banks_readable.asm

clean:
	rm -rf build src/banks.asm

.PHONY: all verify readable clean
