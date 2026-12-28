# Harvest Moon GBC (USA) — disassembly & rebuild

RE mandiri dari ROM pribadi user (MD5 `498c0a50a5e5cde16127617a97ad6162`).
**ROM tidak disertakan** di proyek ini; semua perintah membaca ROM user lokal.

## Toolchain
- RGBDS v1.0.5 (binary rilis resmi linux-x86_64) di `../tools/rgbds/`,
  atau `rgbasm`/`rgblink` dari PATH.
- Python 3.12 untuk tool sendiri di `tools/` (disassembler SM83 mandiri;
  mgbdis tidak dipakai — clone-nya gagal TLS, lihat laporan).

## Perintah
```sh
make ROM=/path/ke/rom-user.gbc          # pecah bank, rakit, buktikan byte-identical
make readable ROM=/path/ke/rom-user.gbc # rakit fungsi bernama bank 0 + verifikasi byte
python3 tools/analyze.py ROM disassembly # listing per bank + stats.json
python3 tools/gbdis.py ROM --start 0x150 --end 0x4000
make clean                               # hapus build/ (salinan ROM) + src/banks.asm
```

## Isi
- `src/main.asm` — rebuild tahap incbin per bank (bank dipecah lokal ke
  `build/banks/`, masuk `.gitignore`, jangan didistribusikan).
- `src/bank0_readable.asm` — 80 label bernama bank 0, komentar Indonesia,
  byte hasil rakitan terverifikasi identik per rentang.
- `disassembly/bank_00.asm` … `bank_63.asm` — listing traversal otomatis
  (kode terjangkau + `db` data, label `Func_BB_AAAA`), `stats.json`.
- `tools/gbdis.py` disassembler, `tools/analyze.py` ekspansi seed
  tabel rst/far-call, `tools/make_readable.py`, `tools/split_rom.py`.

Laporan lengkap: `../research/disassembly-rebuild.md`.
