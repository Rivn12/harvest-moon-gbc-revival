# Laporan Tahap 5 Jalur C — Hati Lanjutan, Event, Jadwal, Teks Sisa

28 Desember 2026. Ekspansi fitur in-game di atas fondasi hati
tahap 4, sesuai penegasan pengguna (fitur terbukti di atas
persen readable; fondasi readable tidak disentuh jalur ini).
NPC uji sekarang punya variasi hadiah per kategori, event hati
pertama, dan jadwal sederhana di farm; teks Indonesia sisa yang
terjangkau diterjemahkan dengan gaya yang sama (natural sopan
ringkas ala Gen Z, tidak kaku, tetap formal). Belum nikah:
nama placeholder "NPC UJI", tanpa lamaran/pernikahan/anak.
ROM/save pengguna tidak disertakan; deliverable hanya IPS,
launcher web tanpa ROM, screenshot, video tes berskrip.
APK tidak dibangun/dilampirkan di jalur ini.

## Yang dibangun

### 1. Variasi hadiah (tombol B, item slot terpilih)

| Kategori | Item | Nilai | Dikonsumsi |
|---|---|---:|---|
| Favorit | benih wortel, benih brokoli | +15 | ya |
| Biasa | benih lobak/kentang/tomat/jagung/terong/kacang | +10 | ya |
| Pakan | pakan sapi, pakan ayam | +5 | ya |
| Rumput | benih rumput | +3 | ya |
| Obat | obat sapi, ramuan kawin, obat cegah | -3 | tidak |
| Alat | lonceng sapi, alat, alat super, beliung, payung, joran | 0 | tidak |

- Hadiah diterima sekali sehari; penolakan tidak mengunci
  hadiah hari itu, jadi bisa coba item lain. -3 obat hanya
  sekali sehari (flag harian bit 2). Alat/obat tidak pernah
  hilang dari inventaris.
- Dialog tiap kategori beda ("Ini favoritku!", "Rumputnya buat
  hewan aja ya.", "Eh jangan ya. Obat itu bukan buat hadiah.",
  "Alatmu simpan aja ya."). Maksimum +20/hari.
- Kategori terakhir tersimpan SRAM `$BA6A`; flag event `$BA69`.

### 2. Event hati pertama

Saat poin pertama mencapai level 1 (>=10) lewat ngobrol atau
hadiah diterima: dialog 4 halaman sekali saja ("Eh tunggu
dulu." / "Kita makin dekat belakangan ini." / "Senang banget
bisa kenal kamu." / "Makasih ya sudah baik sama aku.") +
bonus +5. Flag persisten `$BA69` bit 0, utuh tidur/simpan/
reboot. Save tahap 4 yang poinnya sudah >=10 kena event
susulan sekali di interaksi positif berikutnya.

### 3. Jadwal NPC sederhana (di farm)

| Waktu | Posisi | Dialog ngobrol pertama hari itu |
|---|---|---|
| 06.00-11.59 | timur rumah (168,320) | "Pagi! Udah siap kerja hari ini?" |
| 12.00-17.59 | lebih timur (216,320) | "Siang! Aku lagi jalan sebentar." |
| Minggu 06.00-17.59 | selatan pagar (112,384) | "Hari ini libur. Aku santai aja di sini ya." |
| 18.00-05.59 | pulang, tidak tampil | tidak bisa interaksi |

Ngobrol pertama +5 dengan dialog jadwal; ngobrol berikutnya
dialog level hati seperti tahap 4. Posisi dihitung tiap frame
dari jam SRAM + hari pekan ke WRAM sesi `$CEF7-$CEFA`
(CEF3-CEF6 dipakai NPC kota jalur B, dihindari). NPC berpindah
seketika saat jam berubah, tetap bisa ditembus, interaksi dari
sekeliling posisi jadwalnya. CGB dan DMG sama.

### 4. Teks Indonesia sisa

Pemindaian ulang kata Inggris umum di ROM teks tahap 4 dengan
cek konteks satu per satu (kebanyakan sisa ternyata potongan
kata Indonesia/grafis). Yang benar-benar masih Inggris dan
terjangkau, sekarang diterjemahkan (`tools/teks_tahap5.py`):

- Daftar alat bank 16/48: Fishing Rod/PickAx/Umbrella ->
  Joran/Beliung/Payung.
- Label tukar susu: Susu Size/Size -> Isi Susu/Isi.
- Power Berry -> Berry Sakti.
- Satu halaman dialog jus varian DMG yang lolos tahap 3:
  "good but thank you anyway" -> "tapi makasih".

Builder sekarang **1.009 entri, 2.070 kemunculan fisik**
(naik dari 1.002/2.057). Sisa Inggris yang dipertahankan
dengan alasan slot/gelar/serapan: Male/Female, Dog/Cat,
Fall, AM/PM, NO caution, Master Ranch/Master, Festival/
Super/OK, nama staf, judul Harvest Moon GB.

### Teknis

- Halaman dialog NPC pindah ke padding bank 9 `$7700`
  (1.978 byte: 10 level + 8 hadiah + 3 jadwal + event
  4 halaman) karena bank 41 penuh; kode bank 41 berakhir
  sekitar `$7C98`. Tidak tumpang tindih dispatcher `$7600`
  atau teks Indonesia.
- Bug yang ketemu dan diperbaiki saat tes: indeks dialog
  menimpa nomor slot inventaris sebelum `rst $38`, sehingga
  hadiah kosong sempat terbaca item slot lain; slot sekarang
  disimpan di register B. Tes hadiah kosong mengunci ini.

## File + MD5

| File | MD5 / ukuran |
|---|---|
| `Mod-HMGBC-FondasiNPCUji.ips` (diperbarui) | `df4092430036584f03a60cc3bf69e168`, 3.602 byte |
| `Mod-HMGBC-TeksIndonesia.ips` (diperbarui) | `8d7b3b40380acb1c5ac70d31091e36e9`, 56.405 byte |
| `Launcher-Mod-HMGBC.html` (web, tanpa ROM) | `13033a63fca11db3ac79c3d6db3dfa75`, 107.837 byte |
| ROM mod NPC lokal (tidak dibagikan) | `bff5a5cad2522e17001d8ec402add0f6` |
| ROM gabungan 4 toggle lokal (snapshot tes) | `debf3f56de102d316979110292498d05` |

Sumber: `asm/src/mod_fondasi_npc.asm`,
`asm/src/dialog_npc.inc` (generator `tools/gen_dialog_npc.py`),
`tools/build_mod_fondasi_npc.py`, `tools/teks_tahap5.py`,
`tools/tes_tahap5_jalur_c.py`. Detail di
`docs/fondasi-npc-nikah.md` dan `docs/mod-teks-indonesia.md`
bagian tahap 5. Launcher web di-embed ulang dengan IPS
terbaru saat itu (termasuk kota jalur B yang sedang berjalan;
integrasi akhir sebaiknya embed ulang sekali lagi). APK tidak
dibangun di jalur ini.

## Cara tes di game

1. Terapkan lewat launcher web (toggle Fondasi NPC + Hati,
   boleh gabung HUD/teks/kota) atau IPS manual dengan urutan
   kota terakhir. Cadangkan save dulu.
2. Pagi di farm: NPC timur rumah. A = ngobrol (dialog pagi,
   hati +5), A lagi = dialog level hati.
3. Pilih item di inventaris (START ganti slot), berdiri di
   dekat NPC, tekan B tanpa arah: coba benih wortel/brokoli
   (+15), benih lain (+10), pakan (+5), benih rumput (+3),
   obat (-3, tidak hilang), alat (ditolak, tidak hilang).
4. Capai hati level 1 (10 poin): event 4 halaman jalan sekali.
5. Jam 12 NPC pindah lebih timur; Minggu NPC di selatan pagar;
   jam 18 NPC pulang. Tidur/simpan: hati dan event utuh.

## Bukti tes emulator

`tools/tes_tahap5_jalur_c.py` PyBoy input berskrip:
**SEMUA TES TAHAP 5 JALUR C LULUS**. Tes teks
`tools/tes_mod_teks.py` lulus ulang; tes logika launcher Node
15/15 kombinasi lulus (kota terakhir).

- Gabungan empat IPS: HUD/teks/NPC urutan apa pun + kota
  terakhir hasilnya sama persis di luar checksum. Overlap
  antar-IPS hanya hook/dispatcher bersama (56 byte nilai sama;
  30 byte dispatcher superset kota yang memang harus menang
  terakhir + 2 byte checksum). Dialog NPC bank 9 tidak overlap.
- CGB: pagi dialog jadwal +5 -> dialog level -> hadiah kosong
  -> alat ditolak (item utuh) -> obat -3 sekali (kedua tetap)
  -> rumput +3 -> hari baru benih biasa +10 memicu event
  (poin 20, flag event 1) -> favorit +15 -> pakan +5 ->
  siang NPC (216,320) dialog siang -> Minggu NPC (112,384)
  dialog Minggu -> malam NPC absen dan A tidak memicu dialog
  -> tidur asli hari baru hati 50 utuh -> ngobrol pagi 55 ->
  simpan + reboot CONTINUE hati/event/kategori utuh persis,
  NPC tampil lagi.
- DMG: bar+NPC+hati, dialog jadwal pagi, hadiah brokoli
  favorit memicu event, dialog level 1.
- ROM hanya NPC: poin disemai 95, event susulan sekali,
  jenuh 100, dialog Hati 4.
- Item/jam/tanggal disemai lewat memori emulator (simulasi
  punya item dan waktu berlalu); mekanisme kategori/poin/
  dialog/posisi, tidur asli, dan reboot yang diuji.
- Screenshot `Screenshot-HMGBC-Tahap5-*.png` (ringkasan
  `Screenshot-HMGBC-Tahap5-Ringkasan.png` dilihat sendiri:
  pagi, dialog, tolak obat, event, favorit, siang, Minggu,
  malam kosong, DMG bersih), video berskrip
  `Video-Tes-HMGBC-Tahap5-HatiJadwal.mp4` 121,2 detik.

## Batas jujur

- Belum nikah penuh: tanpa nama asli, lamaran, pernikahan,
  anak, portrait. Jadwal hanya di farm dan NPC berpindah
  seketika (belum jalan kaki/animasi arah, belum jadwal kota).
- Hadiah dari item inventaris yang ada; hasil panen/produk
  (susu, telur, sayur panen) belum jadi item yang bisa
  diberikan. Event baru satu (level 1).
- Teks belum 100% mutlak: sisa slot sempit/gelar/serapan di
  atas; dialog panjang tidak semuanya dicapai screenshot.
- Belum dites festival/link/hardware asli dan APK di HP asli;
  cadangkan save sebelum pertama kali memasang mod hati.
- IPS manual: kota harus diterapkan terakhir, kalau tidak
  dispatcher lama menimpa dispatcher superset kota.
