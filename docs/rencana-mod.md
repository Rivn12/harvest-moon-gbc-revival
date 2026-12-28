# Rencana Mod Bertahap — Harvest Moon GBC

Tujuan akhir pemilik ROM: mod bebas ala *Friends of Mineral Town* (FoMT),
termasuk fitur nikah. Game aslinya tidak punya sistem pacaran/nikah,
kota hanya menu tujuan, hewan hanya sapi dan ayam, tanaman 8 jenis
(2 per musim). Jadi fitur sosial adalah sistem baru yang ditulis di
atas mesin lama, bukan data yang tinggal diaktifkan.

## Modal yang sudah terbukti (tahap 1)

- Rebuild byte-identical dari incbin per bank — fondasi aman untuk patch.
- Tabel karakter teks terdeduksi (A–Z, a–z, 0–9, spasi, akhir pesan),
  tabel item lebar-tetap 14 byte/record di bank 0.
- Stamina SRAM `B8ED` 0–100, −2/ayunan alat, +20 makan siang jam 12,
  pulih 100 setelah tidur; uang, jam, tanggal, posisi pemain terpetakan.
- Ruang kosong: 29.781 byte padding akhir bank (terbesar bank 32:
  3.628 byte). Bank i dan i+32 pasangan paralel (dugaan DMG/SGB vs
  CGB) — teks/grafik umumnya dobel, mod harus mengubah dua sisi.
- Bar status SELECT memakai window bawah; OAM farm hanya terpakai
  6/40 slot — ruang HUD ada.

## Tahap mod dasar (urutan risiko terendah)

1. **HUD stamina** — selesai sebagai bar sprite permanen ala FoMT dari
   `B8ED`; lihat `docs/mod-hud-stamina.md`.
2. **Teks Bahasa Indonesia + Rupiah** — selesai untuk menu/dialog utama
   yang terjangkau aman dalam slot tetap, dua sisi DMG/CGB; lihat
   `docs/mod-teks-indonesia.md`. Dialog panjang di luar cakupan builder
   masih bisa dilanjutkan bertahap.
3. **Karakter pemain** — sprite pemain diganti (perlu peta tile sprite
   dan palet CGB; belum dipetakan tahap ini).
4. **Kambing** — tahap 1 reskin di atas mesin sapi/ayam (nama, produk,
   ikon), dinyatakan jujur bukan hewan baru penuh; hewan sungguhan
   butuh slot data + perilaku baru.
5. **Save state / QoL** — di launcher/emulator, bukan di ROM; atau
   waktu santai dan item numpuk bila sistem inventaris sudah terpetakan.

## Fitur nikah (target besar, bertahap)

Tidak ada slot NPC pacaran, dialog romantis, atau event lamaran di game
asli. Yang harus ditulis baru, urut:

1. **NPC calon pasangan** — satu dulu: sprite, posisi/jadwal sederhana
   (kota saat ini menu, jadi tempat bertemu perlu diputuskan: area farm
   atau layar kota baru).
2. **Dialog + hati** — variabel hati di SRAM bebas, hadiah menaikkan
   hati, dialog berubah per tingkat hati (pakai mesin teks yang sama).
3. **Lamaran** — item cincin/bulu biru, syarat hati, event terima/tolak.
4. **Upacara + pasangan tinggal di rumah** — sprite pasangan di rumah,
   dialog harian, bantu pekerjaan sederhana.
5. **Anak** — tahap terakhir, sprite + dialog, tanpa sistem tumbuh
   rumit dulu.

Hambatan jujur: ruang ROM kosong ±29,8 KB tersebar di akhir bank
(kode baru harus sadar bank), SRAM 8 KiB sudah dipakai save (ruang
variabel baru belum dipetakan), mesin NPC/dialog kota belum terpetakan,
dan bank dobel DMG/CGB menggandakan banyak perubahan. Ini proyek
bertahap mingguan, tiap tahap dibuktikan in-game sebelum lanjut —
bukan janji jadi dalam semalam.

## Prinsip

- Mod dikirim sebagai IPS patch untuk ROM pemiliknya, bukan ROM utuh.
- Reskin tidak disebut hewan/karakter baru penuh.
- Tiap tahap: build, tes emulator, screenshot bukti, baru lanjut.
