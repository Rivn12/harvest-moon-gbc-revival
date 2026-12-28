#!/usr/bin/env python3
"""Terjemahan tahap 5 jalur C: sisa Inggris yang masih terjangkau.

Dipanggil build_mod_teks.terjemahkan() sesudah tahap 4.
Hasil pemindaian ulang ROM teks tahap 4 (kata Inggris umum +
konteksnya dicek satu per satu; kebanyakan sisa ternyata
potongan kata Indonesia atau grafis):

1. Daftar alat bank 16/48 yang belum diterjemahkan:
   Fishing Rod / PickAx / Umbrella (slot 11) ->
   Joran / Beliung / Payung. "Joran Pancing" tidak muat slot 11,
   jadi "Joran" saja seperti label tukar lain yang ringkas.
2. Label tukar susu bank 31/63: Susu Size -> Isi Susu,
   Size×××× -> Isi ××××, Size -> Isi. "Ukuran" tidak muat
   slotnya (4/8/9), "Isi" natural dan muat.
3. Power Berry -> Berry Sakti (slot sama 11), gaya sama
   dengan istilah lain yang diindonesiakan.
4. Satu halaman dialog jus varian DMG bank 7 yang lolos tahap 3:
   "good<54> but thank you anyway." -> "tapi makasih<54>"
   (<54> byte tanda seru varian halaman itu, dipertahankan).

Yang tetap dipertahankan dan alasannya di
docs/mod-teks-indonesia.md: Male/Female, Dog/Cat (slot 3-4),
Fall (slot 4, "Gugur" butuh 5), AM/PM, NO caution (slot 2),
Master Ranch / Master (gelar), Festival/Super/OK (serapan
umum), nama staf, judul Harvest Moon GB.
"""


def terjemahkan_tahap5(p):
    g = p.ganti
    # --- Daftar alat bank 16/48 (slot 11, padding AF) ---
    g("item", (16, 48), "Fishing_Rod", "Joran______")
    g("item", (16, 48), "PickAx_____", "Beliung____")
    g("item", (16, 48), "Umbrella___", "Payung_____")
    # --- Label isi susu tukar bank 31/63 ---
    # Urutan penting: yang panjang dulu supaya "Size" mandiri
    # yang tersisa hanya label 4 hurufnya.
    g("tukar lanjutan", (31, 63), "Susu_Size", "Isi_Susu_")
    g("tukar lanjutan", (31, 63), "Size××××", "Isi_××××")
    g("tukar lanjutan", (31, 63), "Size", "Isi_")
    # Berry Sakti: entri status "Number of Power Berries Eaten"
    # di build_mod_teks langsung jadi "Jumlah Berry Sakti Dimakan".
    # --- Halaman dialog jus varian DMG yang lolos (bank 7 saja) ---
    p.ganti32("dialog panjang", (7,),
              "good<54> but thank you anyway.    /",
              "tapi makasih<54>|", harap=1)
