// ADEGAN 31-PN 0–59,3 dtk — dunia Pindai Sinar-X. Waktu = W('kata', detik rencana) → onset akustik (kata-onset.json).
// Stasiun = posisi ban: buku hukum (rumusan) → tiga wadah unsur (diri sendiri / orang lain / korporasi) masuk KOSONG → diisi fakta
// (isi dijatuhkan, fisika Rapier) → diperiksa satu per satu di bagian bawah layar; yang selesai keluar, yang berikutnya turun.
export default function (K) {
  const { W, baki, tas, kardus, buku, dompet, ponsel, arloji, kunci, pena, amplop, paspor, bundel, gumpal, kacamata, koin, struk, pengisi, map_ } = K;
  const NETRAL = '#3a434b', SK = 1.3;
  const tLalu = W('lalu', 9.9), tDiisi = W('diisi', 19.42), tIsi = W('mengisinya', 21.8);
  const tTidak = W('tidak', 33.89), tMenuntut = W('menuntut', 39.11), tLalu2 = W('lalu', 53.43);
  const sabuk = [
    { t0: -2.4, t1: 2.2, d: 760 },                    // buku masuk
    { t0: tLalu, t1: 14.7, d: 1140 },                // buku keluar, tiga wadah masuk (kosong)
    { t0: tMenuntut, t1: tMenuntut + 1.9, d: 430 },  // baki diloloskan keluar, tas turun ke tempat periksa
    { t0: tLalu2, t1: tLalu2 + 1.9, d: 430 },        // tas keluar, kardus turun
  ];
  const B1 = 760 + 1140;                             // posisi akhir sesudah sabuk[1]: baki 1130, tas 690, kardus 235 (separuh terpotong tepi atas)
  const wd = { baki: baki(480, 320), tas: tas(460, 300), kardus: kardus(600, 340) };
  const objek = [
    { id: 'buku', b: buku(500, 350, [-80, 50]), x: 530, y: 0, rot: -2, sk: 1.12 },
    { id: 'diktat', b: buku(380, 260, []), induk: 'buku', x: 30, y: -6, rot: 7, jatuh: W('hafalan', 4.23) },   // diktat kuliah jatuh di atas buku
    { id: 'baki', b: wd.baki, x: 528, y: 1130 - B1, sk: SK },
    { id: 'tas', b: wd.tas, x: 548, y: 690 - B1, sk: SK },
    { id: 'kardus', b: wd.kardus, x: 540, y: 235 - B1, sk: SK },
    // diisi fakta — barang pribadi (diri sendiri)
    { id: 'struk', b: struk(), induk: 'baki', x: -36, y: 40, rot: 74, jatuh: tDiisi - 0.06 },
    { id: 'dompet', b: dompet(), induk: 'baki', x: -150, y: -70, rot: 8, jatuh: tDiisi },
    { id: 'ponsel', b: ponsel(), induk: 'baki', x: 22, y: -80, rot: -6, jatuh: tDiisi + 0.12 },
    { id: 'kacamata', b: kacamata(), induk: 'baki', x: 70, y: 6, rot: 9, jatuh: tDiisi + 0.22 },
    { id: 'arloji', b: arloji(), induk: 'baki', x: 150, y: -14, rot: 84, jatuh: tDiisi + 0.32 },
    { id: 'kunci', b: kunci(), induk: 'baki', x: -150, y: 70, rot: -84, jatuh: tDiisi + 0.42 },
    { id: 'pena', b: pena(), induk: 'baki', x: 66, y: 98, rot: -12, jatuh: tDiisi + 0.52 },
    ...[[150, 92], [-40, -6], [-62, 14]].map(([x, y], k) => ({ id: `koin${k}`, b: koin(20 + k * 2), induk: 'baki', x, y, rot: 0, jatuh: tDiisi + 0.6 + k * 0.05, redam: 7 })),
    // orang lain: map dokumen di dasar, empat amplop fee, pengisi daya
    { id: 'map', b: map_(400, 240), induk: 'tas', x: 0, y: 4, rot: 2, jatuh: tDiisi + 0.72, v: [0, 0], w: 0, redam: 30 },
    ...[[-104, -64, -4], [106, -62, 3], [-102, 70, 5], [110, 68, -3]].map(([x, y, r], k) =>
      ({ id: `amplop${k}`, b: amplop(), induk: 'tas', x, y, rot: r, jatuh: tDiisi + 0.86 + k * 0.15, redam: 9 })),
    // korporasi: isi rapat (penetrasi biasa: gelap, tak terbaca)
    ...Array.from({ length: 10 }, (_, k) => ({ id: `paspor${k}`, b: paspor(1.1 + (k * 7 % 5) * 0.18, k), induk: 'kardus',
      x: -222 + (k % 5) * 111 + ((k * 13) % 9 - 4), y: -100 + Math.floor(k / 5) * 82 + ((k * 7) % 7 - 3),
      rot: (k * 37 % 9) - 4, jatuh: tIsi + k * 0.035, v: [0, 0], w: 0, redam: 30, rapat: 1.7 })),
    { id: 'bundel', b: bundel(150, 110), induk: 'kardus', x: -196, y: 92, rot: 3, jatuh: tIsi + 0.38, v: [0, 0], w: 0, redam: 30, rapat: 1.7 },
    { id: 'bundel2', b: bundel(140, 100), induk: 'kardus', x: -40, y: 96, rot: -5, jatuh: tIsi + 0.41, v: [0, 0], w: 0, redam: 30, rapat: 1.7 },
    { id: 'gumpal', b: gumpal(250, 120, 9), induk: 'kardus', x: 150, y: 92, rot: 0, jatuh: tIsi + 0.45, v: [0, 0], w: 0, redam: 30, rapat: 1.7 },
  ];
  const O = id => objek.find(o => o.id === id);
  const ka = (b, pad = 24) => [0, 0, b.w * SK + pad, b.h * SK + pad];
  const tEmpat = W('empat', 49.13), tGus = W('gus', 51.14), tTidak3 = W('tidak', 51.92);
  const anot = [
    { objek: 'buku', t0: 1.2, kotak: [0, 0, 500 * 1.12 + 30, 350 * 1.12 + 30], warna: NETRAL, label: 'UU TIPIKOR', dur: 0.8 },
    { objek: 'buku', t0: W('2', 7.27) - 0.15, kotak: [306, -90, 76, 46], label: 'PASAL 2' },
    { objek: 'buku', t0: W('3', 8.2) - 0.15, kotak: [306, 56, 76, 46], label: 'PASAL 3' },
    { objek: 'baki', t0: W('diri', 11.37), kotak: ka(wd.baki), warna: NETRAL, label: 'DIRI SENDIRI', dur: 0.7 },
    { objek: 'tas', t0: W('orang', 12.12), kotak: ka(wd.tas), warna: NETRAL, label: 'ORANG LAIN', dur: 0.7 },
    { objek: 'kardus', t0: W('korporasi', 13.41), kotak: ka(wd.kardus), warna: NETRAL, label: 'KORPORASI', dur: 0.7, ly: wd.kardus.h * SK + 4, lx: 560 },
    { objek: 'baki', t0: W('diri', 27.42), kotak: ka(wd.baki), tanpaKotak: true, label: 'GUS YAQUT', lx: 228 },
    // fakta persidangan: operator menandai barang pribadi satu per satu
    ...[['dompet', 'menyatakan', 31.32], ['ponsel', 'berdasarkan', 31.98], ['kacamata', 'fakta', 32.61], ['arloji', 'persidangan', 33.0], ['kunci', 'persidangan', 33.4]].map(([id, kt, t], j) => {
      const b = O(id).b, d = Math.max(b.w, b.h) * SK + 16; return { objek: id, t0: j === 4 ? W(kt, 33.0) + 0.35 : W(kt, t), t1: 37.4, kotak: [0, 0, d, d], tebal: 3, dur: 0.35 }; }),
    { objek: 'tas', t0: W('fee', 46.65), t1: tTidak3 - 0.45, kotak: ka(wd.tas), tanpaKotak: true, label: 'FEE PERCEPATAN 2023', lx: 214 },
    ...[0, 1, 2, 3].map(k => { const b = O(`amplop${k}`).b; return { objek: `amplop${k}`, t0: tEmpat + k * 0.2, kotak: [0, 4, b.w * SK + 8, b.h * SK + 4],
      label: `${k + 1}`, sensor: 7, uk: 22, ly: 40, lx: 6, tebal: 3, dur: 0.4, kedip: [tGus + 0.08 + k * 0.17] }; }),
    { objek: 'tas', t0: tTidak3 - 0.05, kotak: ka(wd.tas), tanpaKotak: true, label: 'GUS YAQUT  ·  0 / 4', lx: 214 },
    { objek: 'kardus', t0: W('travel', 54.6), kotak: ka(wd.kardus), tanpaKotak: true, label: 'TRAVEL HAJI KHUSUS', lx: 214 },
  ];
  const roi = (id, pad) => [0, 0, wd[id].w * SK + pad, wd[id].h * SK + pad];
  return {
    dari: 0, sampai: 59.3, sabuk, objek, anot,
    roi: [
      { objek: 'baki', t0: W('periksa', 23.35), t1: tMenuntut + 0.6, kotak: roi('baki', 60) },
      { objek: 'tas', t0: W('orang', 41.94), t1: tLalu2, kotak: roi('tas', 60) },
      { objek: 'kardus', t0: tLalu2 + 1.2, t1: 99, kotak: roi('kardus', 60) },
    ],
    mode: [{ t: tTidak, org: 1 }, { t: W('yaqut', 36.99) + 0.3, org: 0 }, { t: W('diperkaya', 45.16), org: 1 }, { t: W('ada', 49.01) - 0.3, org: 0 }],
    tembus: [{ objek: 'kardus', t0: W('diperkaya', 56.98), t1: W('yaqut', 58.71), sampai: 0.56, k: 0.28 }],
    tombol: [
      { t: tTidak, nama: 'ORGANIK', nyala: 1 }, { t: tTidak, nama: 'WARNA', nyala: 0 },
      { t: W('yaqut', 36.99) + 0.3, nama: 'ORGANIK', nyala: 0 }, { t: W('yaqut', 36.99) + 0.3, nama: 'WARNA', nyala: 1 },
      { t: W('tidak', 38.86), nama: 'LOLOS', nyala: 1 }, { t: W('soal', 40.94), nama: 'LOLOS', nyala: 0 },
      { t: W('diperkaya', 45.16), nama: 'ORGANIK', nyala: 1 }, { t: W('diperkaya', 45.16), nama: 'WARNA', nyala: 0 },
      { t: W('ada', 49.01) - 0.3, nama: 'ORGANIK', nyala: 0 }, { t: W('ada', 49.01) - 0.3, nama: 'WARNA', nyala: 1 },
      { t: W('diperkaya', 56.98), nama: 'TEMBUS', nyala: 1 },
    ].sort((a, b) => a.t - b.t),
    bar: [{ t: 0.3, teks: 'BARANG 01  ·  BUKU HUKUM' }, { t: tLalu, teks: 'UNSUR MEMPERKAYA  ·  3 WADAH' },
      { t: W('periksa', 23.35), teks: 'PERIKSA UNSUR 1  ·  DIRI SENDIRI' }, { t: W('soal', 40.94), teks: 'PERIKSA UNSUR 2  ·  ORANG LAIN' },
      { t: tLalu2, teks: 'PERIKSA UNSUR 3  ·  KORPORASI' }],
    antre: [{ t: W('satu', 25.09), teks: '1 / 3' }, { t: W('soal', 40.94), teks: '2 / 3' }, { t: tLalu2, teks: '3 / 3' }],
  };
}
