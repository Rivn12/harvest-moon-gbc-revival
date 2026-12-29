# Mekanisme Friends of Mineral Town — adaptasi GBC

Acuan mekanisme tahap 7 adalah *Harvest Moon: Friends of
Mineral Town* (FoMT). Yang ditiru hanya yang muat mesin
Game Boy Color dan mesin game aslinya; ini bukan FoMT penuh
dan tidak mengklaim setara.

| Mekanisme FoMT | Adaptasi di HM GBC tahap 7 | Belum muat / beda |
|---|---|---|
| Jadwal NPC jalan kaki antar lokasi sesuai jam/hari, pulang malam | NPC farm, kota, pasangan, anak menyusuri rute waypoint 4 arah, fase kaki, berhenti dialog/pemain menghalangi, solid | Cuaca belum mengubah rute; rute tetap per jadwal, bukan pathfinding bebas |
| Toko jam buka/tutup + hari libur | Penjaga dialog tutup/libur, papan kota info jam, toko/jasa asli mode 20-26 | Stok toko asli game, bukan stok dinamis FoMT |
| Hati bertahap, hadiah favorit/suka/netral/benci | Poin 0-100, level/warna hati, kategori hadiah +15/+10/+5/+3, obat -3, alat ditolak | Belum semua NPC kota berhati penuh; Sari/Raka/NPC farm yang utama |
| Ngobrol harian, event hati, ulang tahun bonus | Ngobrol +5 sekali sehari, event hati pertama, hadiah 14 Semi bonus +10 | Event hati belum bertingkat banyak cabang |
| Lamaran hati merah + bulu biru, upacara gereja | Lamaran hati >= 90 slot kosong tombol B, upacara dialog 4 halaman, gereja Nadia ada di kota | Belum item bulu biru terpisah; upacara belum cutscene gereja penuh |
| Pasangan di rumah, dialog pagi/malam/musim | Pasangan jalan antar pos pagi/siang/malam, dialog waktu, hadiah sesudah nikah | Dialog musim pasangan terbatas |
| Hamil, anak tumbuh bertahap | Hamil hari nikah ke-2, lahir 3 hari kemudian, besar umur 7 hari, anak besar berkeliaran | Sprite bayi/besar sama; belum tahap remaja/dewasa |
| Festival musiman, NPC berkumpul, hadiah | Festival Bunga 15 Semi di plaza, sambutan, bunga, hadiah benih lobak sekali setahun | Belum kalender festival penuh/minigame |
| Stamina + fatigue | HUD bar stamina permanen dari stamina asli game | Fatigue terpisah belum ada |
| Hewan hati/produk kualitas, pakan/sikat/bicara | Kambing memakai mesin sapi: label, susu kambing, ikon tanduk, dialog kandang | Kambing reskin mesin sapi, bukan hewan baru; kualitas produk/sikat belum |
| Interior khas, dialog musim/cuaca/hati/status | 8 interior khas, dialog hati/jadwal/status nikah | Dialog cuaca terbatas |

## Bug yang ditemukan audit ala FoMT

- Spawn NPC jalan macet karena state set tile awal dianggap
  belum spawn berulang; diperbaiki.
- Hasil helper menghalangi hilang ditimpa far-call; hasil
  dikembalikan lewat register B.
- Stub far-call keluarga nyasar bank; diganti far-call
  langsung ke tabel helper.
- Pos siang pasangan menutup kolom pintu rumah; digeser.
- Sprite bunga festival hilang sesudah DMA; digambar lewat
  shadow OAM append.
- A dengan benih terpilih di plaza bisa kepakai game
  sebelum dialog festival; klaim hadiah tetap jalan, tes
  memakai slot kosong dan batas ini dicatat.

HP/hardware asli belum dites; semua bukti dari emulator
PyBoy CGB+DMG dengan input berskrip dan seed yang dinyatakan
di skrip tes.
