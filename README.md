# Harvest Moon GBC Revival

Reverse engineering dan ekspansi fitur *Harvest Moon GB* (USA, SGB Enhanced,
GB Compatible) — membongkar mesin game aslinya, memahaminya, lalu
mengembangkannya lagi menjadi pengalaman bertani yang lebih hidup, terinspirasi
*Friends of Mineral Town*: kota yang bisa dijelajahi, NPC dengan hati dan
jadwal, dan pada akhirnya fitur pernikahan.

> **ROM tidak disertakan.** Proyek ini hanya berisi kode, dokumentasi, dan
> perkakas. Semua build dan patch diterapkan ke salinan ROM milikmu sendiri.

## Status proyek

| Ukuran | Nilai |
|---|---|
| ROM acuan | 1 MiB, 64 bank, MBC3 + TIMER + RAM + BATT, SRAM 8 KiB |
| MD5 ROM acuan | `498c0a50a5e5cde16127617a97ad6162` |
| Rebuild | Byte-identical dengan ROM asli, terverifikasi |
| Assembly readable | 446 label, 131.589 byte terverifikasi per rentang |
| Cakupan jujur | 12,55% ROM · 57,1% kode terjangkau traversal · kode C 0% |
| Tes mod gabungan | 15/15 kombinasi toggle lulus di emulator (CGB & DMG) |

Game aslinya ditulis dalam assembly SM83, jadi "decompile" di sini berarti
assembly yang diberi nama, dikomentari, dan diverifikasi rentang demi rentang
terhadap ROM asli — bukan kode C. Persentase di atas dilaporkan apa adanya;
detail per tahap ada di [`PROGRESS.md`](PROGRESS.md) dan
[`docs/laporan/`](docs/laporan/).

## Fitur yang sudah terbukti in-game

- **HUD Stamina** — bar stamina permanen ala *Friends of Mineral Town*,
  berubah real-time tiap ayunan alat (hijau → kuning → merah), jalan di mode
  Color maupun Game Boy lama.
- **Teks Bahasa Indonesia + Rupiah** — 1.009 entri dialog, menu, item, dan
  papan nama kota diterjemahkan dengan gaya natural dan sopan; harga dalam Rp.
- **NPC + sistem hati** — NPC gadis desa (sprite hasil redesain contributor)
  dengan hati 0–100 yang tersimpan di SRAM: ngobrol dan memberi hadiah
  menaikkan hati, dialog berubah per level, ada event hati dan jadwal harian.
- **Kota yang bisa dijelajahi** — area kota jalan bebas dengan plaza, taman
  kolam, district utara dan barat, interior kedai yang bisa dimasuki, dan NPC
  penjaga kedai bernama Sari.
- **Launcher mod** — halaman web satu file untuk memilih ROM sendiri,
  menyalakan mod dari daftar, dan mengunduh ROM hasil patch. Tanpa server,
  ROM tidak pernah diunggah.

Semua fitur di atas diverifikasi di emulator dengan screenshot dan laporan tes;
lihat [`docs/laporan/Laporan-Tes-HMGBC-Tahap5.md`](docs/laporan/Laporan-Tes-HMGBC-Tahap5.md).

## Roadmap

1. **Pernikahan** — lamaran, upacara, pasangan tinggal di rumah, lalu anak.
   Fondasi hati, event, dan jadwal sudah hidup.
2. **Kota yang makin hidup** — interior semua bangunan, NPC kota berikutnya,
   hati dan jadwal untuk Sari, toko yang benar-benar berjualan.
3. **Pertanian yang lebih kaya** — hewan baru, festival, item bertumpuk.
4. **Readable terus naik** — bank demi bank diberi nama dan diverifikasi,
   tanpa mengorbankan rebuild byte-identical.

## Cara build & patch

Kamu butuh salinan ROM *Harvest Moon GB* (USA) milikmu sendiri dan Python 3.
Untuk assembly, proyek ini memakai [RGBDS](https://rgbds.gbdev.io/).

```sh
# 1. Rebuild fondasi + verifikasi byte-identical
cd asm
make ROM=/path/ke/rom-kamu.gbc
make readable        # assembly readable + verifikasi per rentang
cd ..

# 2. Hasilkan patch IPS dari ROM milikmu
python3 tools/build_mod_teks.py          # Teks Indonesia + Rupiah
python3 tools/build_mod_fondasi_npc.py   # NPC + hati
python3 tools/build_patch_kota_uji.py    # Kota yang bisa dijelajahi

# 3. Terapkan IPS ke salinan ROM-mu (mis. dengan Lunar IPS),
#    atau pakai launcher web di folder launcher/.
```

Patch IPS tidak dibagikan sebagai file biner di repo ini; builder di atas
menghasilkannya secara deterministik dari ROM acuan, jadi hasilnya sama persis
dengan yang dites maintainer.

## Struktur proyek

| Folder | Isi |
|---|---|
| `asm/` | Assembly RGBDS: rebuild byte-identical, assembly readable, kode mod |
| `tools/` | Builder patch, analisis ROM, dan skrip tes emulator |
| `docs/` | Catatan sistem game, encoding dialog, audit SRAM, rencana mod |
| `docs/laporan/` | Laporan per tahap dan laporan tes |
| `research/` | Laporan riset awal: header, bank, teks, stamina |
| `launcher/` | Launcher mod web satu file dan tes logikanya |
| `assets/` | Sprite NPC hasil redesain contributor dan paletnya |

## Kredit & lisensi

Proyek fan non-komersial oleh maintainer dan contributor. *Harvest Moon*
adalah merek dagang pemiliknya masing-masing; proyek ini tidak berafiliasi
dengan Nintendo, Natsume, atau Marvelous, dan tidak mendistribusikan ROM,
save, atau aset game asli. Kode dan dokumentasi orisinal di repo ini boleh
dipelajari dan dikembangkan untuk keperluan non-komersial dengan mencantumkan
sumbernya.
