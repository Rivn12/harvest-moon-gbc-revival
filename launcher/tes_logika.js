#!/usr/bin/env node
/* Tes logika Launcher Mod HM GBC: MD5, judul ROM, patch IPS HUD Stamina,
   Teks Indonesia, dan Fondasi NPC Uji (sendiri-sendiri + semua gabungan),
   checksum global, dan base64 jembatan Android.
   Pakai: node tes_logika.js <launcher.html> <rom.gbc> [ips-hud] [ips-teks] [ips-npc] [ips-kota]
   ROM hanya dibaca lokal untuk tes, tidak disalin ke mana pun. */
"use strict";
const fs = require("fs");
const crypto = require("crypto");
const vm = require("vm");

const [htmlPath, romPath, ipsHudPath, ipsTeksPath, ipsNpcPath, ipsKotaPath] = process.argv.slice(2);
if (!htmlPath || !romPath) {
  console.error(
    "Pakai: node tes_logika.js <launcher.html> <rom.gbc> [ips-hud] [ips-teks] [ips-npc] [ips-kota]");
  process.exit(2);
}

const html = fs.readFileSync(htmlPath, "utf8");
const cocok = html.match(/<script>([\s\S]*)<\/script>/);
if (!cocok) { console.error("GAGAL: <script> tidak ditemukan"); process.exit(1); }

const konteks = { console, atob, btoa, Uint8Array, Blob: undefined };
vm.createContext(konteks);
vm.runInContext(
  cocok[1] +
  "\n;globalThis.__api = { md5Hex, terapkanPatchIps, terapkanModTerpilih," +
  " hitungUlangChecksumGlobal, base64KeByte, byteKeBase64, bacaJudulRom," +
  " patchHudStaminaTersedia, patchTeksIndonesiaTersedia," +
  " patchFondasiNpcTersedia, patchKotaUjiTersedia, ROM_YANG_COCOK," +
  " PATCH_HUD_STAMINA_BASE64," +
  " PATCH_TEKS_INDONESIA_BASE64, PATCH_FONDASI_NPC_BASE64," +
  " PATCH_KOTA_UJI_BASE64 };",
  konteks
);
const api = konteks.__api;

let gagal = 0;
function cek(nama, kondisi, detail) {
  console.log(`${kondisi ? "OK  " : "GAGAL"} ${nama}${detail ? " — " + detail : ""}`);
  if (!kondisi) gagal++;
}
function md5Node(byte) {
  return crypto.createHash("md5").update(byte).digest("hex");
}
function samaByte(a, b) {
  return a.length === b.length && Buffer.from(a).equals(Buffer.from(b));
}
function checksumGlobalBenar(byte) {
  let total = 0;
  for (let i = 0; i < byte.length; i++) {
    if (i !== 0x014e && i !== 0x014f) total = (total + byte[i]) & 0xffff;
  }
  return byte[0x014e] === ((total >> 8) & 0xff) &&
    byte[0x014f] === (total & 0xff);
}

const rom = new Uint8Array(fs.readFileSync(romPath));
const md5Rom = md5Node(rom);

cek("ukuran ROM", rom.length === api.ROM_YANG_COCOK.ukuranByte, `${rom.length} byte`);
cek("judul ROM", api.bacaJudulRom(rom) === api.ROM_YANG_COCOK.judul,
    api.bacaJudulRom(rom));
cek("MD5 launcher = MD5 Node", api.md5Hex(rom) === md5Rom, api.md5Hex(rom));
cek("MD5 ROM = acuan", md5Rom === api.ROM_YANG_COCOK.md5, md5Rom);
cek("MD5 vektor kosong",
    api.md5Hex(new Uint8Array(0)) === "d41d8cd98f00b204e9800998ecf8427e");
cek("MD5 vektor 'abc'",
    api.md5Hex(new Uint8Array([97, 98, 99])) ===
      "900150983cd24fb0d6963f7d28e17f72");

// Patch sintetis: catatan biasa + RLE, hasilnya dicek byte per byte.
const ipsSintetis = new Uint8Array([
  ...Buffer.from("PATCH"),
  0x00, 0x01, 0x00, 0x00, 0x03, 0xaa, 0xbb, 0xcc,       // offset 0x100, 3 byte
  0x00, 0x02, 0x00, 0x00, 0x00, 0x00, 0x04, 0x5a,       // offset 0x200, RLE 4x 0x5a
  ...Buffer.from("EOF"),
]);
const hasilSintetis = api.terapkanPatchIps(rom, ipsSintetis);
cek("patch sintetis catatan biasa",
    hasilSintetis[0x100] === 0xaa && hasilSintetis[0x101] === 0xbb &&
      hasilSintetis[0x102] === 0xcc);
cek("patch sintetis RLE",
    [0x200, 0x201, 0x202, 0x203].every((o) => hasilSintetis[o] === 0x5a));
cek("ROM asli tidak berubah oleh patch",
    rom[0x100] !== 0xaa || rom[0x101] !== 0xbb);
cek("ukuran hasil patch sintetis", hasilSintetis.length === rom.length);

// Jembatan Android: byte -> base64 -> byte harus utuh untuk ROM 1 MiB.
const pulangPergi = api.base64KeByte(api.byteKeBase64(rom));
cek("base64 jembatan Android utuh",
    pulangPergi.length === rom.length && md5Node(pulangPergi) === md5Rom);

// Patch tertanam (bila sudah di-embed).
const definisiPatch = [
  { nama: "HUD Stamina", tersedia: api.patchHudStaminaTersedia(),
    base64: api.PATCH_HUD_STAMINA_BASE64, path: ipsHudPath },
  { nama: "Teks Indonesia", tersedia: api.patchTeksIndonesiaTersedia(),
    base64: api.PATCH_TEKS_INDONESIA_BASE64, path: ipsTeksPath },
  { nama: "Fondasi NPC + Hati", tersedia: api.patchFondasiNpcTersedia(),
    base64: api.PATCH_FONDASI_NPC_BASE64, path: ipsNpcPath },
  { nama: "Kota Uji", tersedia: api.patchKotaUjiTersedia(),
    base64: api.PATCH_KOTA_UJI_BASE64, path: ipsKotaPath },
];
for (const d of definisiPatch) {
  d.patch = d.tersedia ? api.base64KeByte(d.base64) : null;
  if (d.patch) {
    console.log(`Patch ${d.nama} tertanam: ${d.patch.length} byte, MD5 ${md5Node(d.patch)}`);
    if (d.path) {
      const ipsFile = fs.readFileSync(d.path);
      cek(`patch ${d.nama} tertanam = file IPS persis`,
          samaByte(d.patch, ipsFile), `${ipsFile.length} byte`);
    }
  } else {
    console.log(`Patch ${d.nama} BELUM tertanam (toggle akan nonaktif di UI).`);
  }
}

if (definisiPatch.every((d) => d.patch)) {
  // Semua 15 kombinasi toggle: hasil launcher harus sama persis IPS
  // terpilih diterapkan berurutan + global checksum dihitung ulang.
  // (Overlap antar-IPS hanya checksum dan hook/dispatcher identik.)
  for (let mask = 1; mask < 16; mask++) {
    const aktif = [!!(mask & 1), !!(mask & 2), !!(mask & 4), !!(mask & 8)];
    const label = definisiPatch.filter((_, i) => aktif[i])
      .map((d) => d.nama).join(" + ");
    let harapan = rom;
    definisiPatch.forEach((d, i) => {
      if (aktif[i]) harapan = api.terapkanPatchIps(harapan, d.patch);
    });
    harapan = api.hitungUlangChecksumGlobal(harapan);
    const hasil = api.terapkanModTerpilih(rom, aktif[0], aktif[1], aktif[2], aktif[3]);
    console.log(`Hasil ${label}: ${hasil.length} byte, MD5 ${md5Node(hasil)}`);
    cek(`hasil launcher ${label} = IPS berurutan + checksum ulang`,
        samaByte(hasil, harapan));
    cek(`checksum global hasil ${label} benar`, checksumGlobalBenar(hasil));
    if (aktif.filter(Boolean).length === 1) {
      const tunggal = api.terapkanPatchIps(
        rom, definisiPatch[aktif.indexOf(true)].patch);
      cek(`hasil launcher hanya ${label} = IPS langsung persis`,
          samaByte(hasil, tunggal));
    }
  }
  // HUD/teks/NPC urutan apa pun tidak boleh mengubah hasil,
  // asal kota tetap terakhir (dispatcher superset tahap 5).
  let urutanLain = rom;
  for (const i of [2, 0, 1, 3]) {
    urutanLain = api.terapkanPatchIps(urutanLain, definisiPatch[i].patch);
  }
  urutanLain = api.hitungUlangChecksumGlobal(urutanLain);
  cek("gabungan berempat sama (kota terakhir)",
      samaByte(urutanLain,
        api.terapkanModTerpilih(rom, true, true, true, true)));
}

console.log(gagal === 0 ? "SEMUA TES LULUS" : `${gagal} TES GAGAL`);
process.exit(gagal === 0 ? 0 : 1);
