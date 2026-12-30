// PUSTAKA BENDA dunia Pindai Sinar-X /pangan: setiap benda = daftar BAGIAN 2,5D (bentuk + profil tebal + kerapatan per bahan).
// Satuan: piksel desain (bingkai 1080 lebar; ±0,86 px/mm). Koordinat lokal berpusat 0, y ke bawah.
// Bahan (redaman per piksel tebal penuh): o = organik (kertas, kain, kulit, plastik, kayu) → jingga; i = anorganik ringan
// (aluminium, kaca, baterai) → hijau; m = logam berat (baja, kuningan) → biru; sangat rapat → hitam.
// Bentuk: 'kotak' (sudut membulat r), 'elips', 'cincin' (R jari-jari, w tebal). Profil: 'rata' | 'bantal' (tebal di tengah) |
// 'cangkang' (wadah berongga: dinding `wall` px dengan kerapatan ×wallK di tepi). pola: [frekuensi/px, isi, kuat, sudut°] = garis halus
// (gigi ritsleting, tepi halaman, papan sirkuit).

const B = (s, x, y, w, h, o = {}) => ({ s, x, y, w, h, rot: 0, r: 0, p: 'rata', wall: 0, wallK: 0, o: 0, i: 0, m: 0, pola: null, ...o });
export const kotak = (x, y, w, h, o) => B('kotak', x, y, w, h, o);
export const elips = (x, y, w, h, o) => B('elips', x, y, w, h, o);
export const cincin = (x, y, R, w, o) => B('cincin', x, y, 2 * R + 2 * w, 2 * R + 2 * w, { R, wr: w, ...o });

// geser + putar sekelompok bagian (lokal → lokal induk)
export function pindah(bag, dx, dy, rotDeg = 0) {
  const a = rotDeg * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
  return bag.map(b => ({ ...b, x: dx + b.x * c - b.y * s, y: dy + b.x * s + b.y * c, rot: (b.rot || 0) + rotDeg }));
}
let _s = 11; const acak = (seed) => { if (seed !== undefined) _s = seed; _s = (_s * 16807) % 2147483647; return _s / 2147483647; };

// ---------- wadah ----------
export function baki(w = 480, h = 320) {        // baki plastik pemeriksaan
  return { w, h, wadah: true, dinding: 16, bag: [
    kotak(0, 0, w, h, { r: 26, p: 'cangkang', wall: 14, wallK: 2.4, o: 0.09 }),
    kotak(0, 0, w - 60, h - 60, { r: 16, o: 0.05, pola: [0.06, 0.5, 0.35, 0] }),          // rusuk dasar
    kotak(-w / 2 + 9, 0, 6, h * 0.42, { r: 3, o: 0.25 }), kotak(w / 2 - 9, 0, 6, h * 0.42, { r: 3, o: 0.25 }),   // pegangan
  ] };
}
export function tas(w = 460, h = 300) {         // tas kerja kain lunak, ritsleting di atas, dua tali pegangan berangka logam
  const bag = [
    kotak(0, 0, w, h, { r: 34, p: 'cangkang', wall: 12, wallK: 1.6, o: 0.10 }),
    kotak(0, 0, w - 30, h - 30, { r: 26, p: 'bantal', o: 0.05 }),
    kotak(0, -h / 2 + 24, w - 70, 7, { r: 3, m: 0.32, pola: [0.45, 0.5, 0.8, 90] }),       // ritsleting (gigi)
    kotak(-w / 2 + 60, -h / 2 + 24, 18, 10, { r: 3, m: 0.9 }), kotak(-w / 2 + 44, -h / 2 + 26, 12, 6, { r: 2, m: 0.7 }),
    kotak(0, h / 2 - 40, w - 90, 3, { o: 0.25 }),                                              // jahitan kantong
  ];
  for (const sx of [-1, 1]) {                    // pegangan: pipa logam tipis di dalam tali
    bag.push(kotak(sx * 70, -h / 2 + 52, 6, 64, { r: 3, p: 'bantal', m: 0.22, o: 0.2 }));
    bag.push(kotak(sx * 125, -h / 2 + 52, 6, 64, { r: 3, p: 'bantal', m: 0.22, o: 0.2 }));
    bag.push(kotak(sx * 97, -h / 2 + 22, 62, 6, { r: 3, p: 'bantal', m: 0.22, o: 0.2 }));
  }
  for (const [x, y] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) bag.push(elips(x * (w / 2 - 30), y * (h / 2 - 28), 16, 16, { p: 'bantal', m: 1.1 }));   // kaki logam
  return { w, h, wadah: true, dinding: 14, bag };
}
export function kardus(w = 600, h = 340) {      // kotak karton bersolasi
  return { w, h, wadah: true, dinding: 12, bag: [
    kotak(0, 0, w, h, { r: 6, p: 'cangkang', wall: 10, wallK: 2.6, o: 0.10 }),
    kotak(0, 0, w - 4, 46, { o: 0.05 }),                                                     // lakban plastik
    kotak(0, 0, w - 24, 2, { o: 0.20 }),                                                     // celah tutup
  ] };
}

// ---------- isi ----------
export function buku(w = 400, h = 280, penanda = []) {   // buku hukum bersampul keras; penanda = [y, …] (bendera halaman di tepi kanan)
  const bag = [
    kotak(0, 0, w, h, { r: 5, p: 'cangkang', wall: 7, wallK: 0.7, o: 1.05, pola: [0.42, 0.5, 0.05, 0] }),
    kotak(-w / 2 + 11, 0, 20, h - 4, { r: 6, p: 'bantal', o: 0.55 }),                       // punggung
    kotak(-w / 2 + 24, 0, 3, h - 14, { o: 0.4 }),                                            // lipatan engsel
    kotak(40, 0, w - 140, 1.5, { o: 0.15 }),                                                 // pita pembatas
  ];
  for (const y of penanda) bag.push(kotak(w / 2 + 12, y, 44, 24, { r: 2, o: 0.45 }));     // bendera halaman plastik
  return { w, h, bag };
}
export function dompet() {                      // dompet kulit lipat dua: kartu, beberapa lembar uang, dua koin
  const bag = [
    kotak(0, 0, 96, 80, { r: 9, p: 'cangkang', wall: 5, wallK: 1.4, o: 0.42 }),
    kotak(0, 0, 92, 2, { o: 0.3 }),                                                          // lipatan
    kotak(-6, -12, 74, 46, { r: 4, o: 0.14 }), kotak(-3, -6, 74, 46, { r: 4, o: 0.14 }), kotak(0, 0, 74, 46, { r: 4, o: 0.14 }),
    kotak(-22, -8, 10, 8, { r: 1, m: 0.7, i: 0.3, pola: [0.6, 0.5, 0.5, 0] }),               // cip kartu
    kotak(4, 10, 84, 34, { o: 0.10 }), kotak(6, 12, 84, 34, { o: 0.10 }),                    // dua lembar uang terlipat (tipis)
    elips(28, 22, 20, 20, { p: 'bantal', m: 0.9 }), elips(20, 27, 18, 18, { p: 'bantal', m: 0.8 }),
  ];
  return { w: 96, h: 80, bag };
}
export function ponsel() {                      // ponsel: rangka, layar kaca, baterai rapat, papan sirkuit berkomponen, sekrup, kamera
  acak(41);
  const bag = [
    kotak(0, 0, 134, 64, { r: 10, p: 'cangkang', wall: 3, wallK: 2.2, i: 0.22, m: 0.05 }),
    kotak(0, 0, 126, 56, { r: 8, i: 0.10, var: 0.03 }),                                       // layar
    kotak(10, 1, 78, 46, { r: 4, i: 0.62, m: 0.12, var: 0.05 }), kotak(10, 1, 70, 2, { i: 0.3 }),   // baterai + sambungan sel
    kotak(-44, 0, 34, 54, { r: 3, m: 0.18, i: 0.15, pola: [0.33, 0.4, 0.35, 0] }),            // papan sirkuit
    elips(-50, -17, 12, 12, { p: 'bantal', m: 0.55 }), cincin(-50, -17, 7.5, 1.6, { m: 0.7 }), elips(-50, -3, 9, 9, { p: 'bantal', m: 0.45 }),
    kotak(57, 0, 6, 22, { r: 2, m: 0.45, pola: [0.5, 0.5, 0.6, 90] }),                         // pengeras suara
  ];
  for (let k = 0; k < 9; k++) bag.push(kotak(-50 + acak() * 22, -22 + acak() * 44, 3 + acak() * 7, 3 + acak() * 6, { r: 0.5, m: 0.4 + acak() * 0.8, var: 0 }));
  for (const [x, y] of [[-60, -25], [-60, 25], [58, -25], [58, 25], [-28, 24]]) bag.push(elips(x, y, 3.4, 3.4, { m: 1.3, var: 0 }));
  return { w: 134, h: 64, bag };
}
export function arloji() {                      // arloji tangan bergelang logam
  const bag = [cincin(0, 0, 17, 4, { p: 'bantal', m: 1.3 }), elips(0, 0, 30, 30, { i: 0.35, m: 0.15 }), kotak(22, 0, 6, 6, { r: 2, m: 1.0 })];
  for (const sy of [-1, 1]) for (let k = 0; k < 6; k++) bag.push(kotak(0, sy * (26 + k * 9), 20, 7, { r: 2, m: 0.75 }));
  return { w: 44, h: 140, bag };
}
export function kunci() {                       // serenceng kunci: cincin + tiga anak kunci + gantungan plastik
  const bag = [cincin(0, 0, 15, 2.5, { m: 1.0 })];
  for (const [a, L] of [[-22, 62], [-4, 56], [16, 50]]) {
    const k = [cincin(0, 30, 9, 6, { m: 0.9, var: 0.04 }), kotak(0, 46, 14, 8, { r: 2, m: 0.9 }),
               kotak(0, 50 + L / 2, 10, L, { r: 2, m: 0.85, pola: [0.22, 0.55, 0.45, 0] }), kotak(4, 50 + L / 2, 3, L - 6, { m: -0.25, var: 0 })];
    bag.push(...pindah(k, 0, 0, a));
  }
  bag.push(...pindah([kotak(0, 0, 34, 56, { r: 10, o: 0.30 }), elips(0, 8, 16, 16, { m: 0.9 }), kotak(0, -12, 20, 12, { m: 0.25, pola: [0.4, 0.5, 0.5, 0] })], -4, -40, 150));
  return { w: 120, h: 120, bag };
}
export function pena() {
  return { w: 124, h: 12, bag: [kotak(0, 0, 124, 10, { r: 5, p: 'bantal', o: 0.32 }), kotak(18, 0, 34, 2.5, { m: 0.6, pola: [0.5, 0.5, 0.7, 90] }),
    kotak(60, 0, 10, 4, { r: 2, m: 0.9 }), kotak(-36, -7, 44, 3, { r: 1, m: 0.7 })] };
}
export function amplop(w = 196, h = 124) {      // amplop cokelat berisi satu gepok uang berpita kertas + penjepit
  return { w, h, bag: [
    kotak(0, 0, w, h, { r: 3, p: 'cangkang', wall: 3, wallK: 1.5, o: 0.08 }),
    kotak(0, -h / 2 + 30, w - 10, 2, { o: 0.12 }),                                             // lipatan tutup
    kotak(4, 10, 140, 60, { r: 3, p: 'cangkang', wall: 2.5, wallK: 0.35, o: 1.55, pola: [0.9, 0.5, 0.06, 90] }),   // gepok uang
    kotak(4, 10, 14, 62, { o: 0.25 }),                                                       // pita kertas
    kotak(-w / 2 + 18, -h / 2 + 14, 5, 34, { r: 2, m: 0.55 }), kotak(-w / 2 + 26, -h / 2 + 14, 5, 26, { r: 2, m: 0.55 }),   // penjepit kertas
  ] };
}
export function paspor(tebal = 1.5, seed = 1) {   // setumpuk paspor: tepi buklet bergaris, cip + antena logam tipis
  acak(seed * 31 + 7);
  const bag = [kotak(0, 0, 104, 74, { r: 5, p: 'cangkang', wall: 4, wallK: 0.5, o: tebal, pola: [0.24, 0.5, 0.22, 90] })];
  for (let k = 0; k < 3; k++) bag.push(kotak((acak() - 0.5) * 8, (acak() - 0.5) * 6, 100, 70, { r: 5, rot: (acak() - 0.5) * 5, o: tebal * 0.12 }));
  bag.push(kotak(26, 0, 13, 11, { m: 0.3, i: 0.25 }), kotak(26, 0, 40, 30, { r: 2, p: 'cangkang', wall: 1.5, wallK: 1, m: 0.03 }));
  return { w: 104, h: 74, bag };
}
export function bundel(w = 150, h = 110) {      // bundel dokumen berjilid cincin logam
  const bag = [kotak(0, 0, w, h, { r: 3, o: 1.25, pola: [0.5, 0.5, 0.06, 0] })];
  for (let k = 0; k < 4; k++) bag.push(cincin(-w / 2 + 10, -h / 2 + 18 + k * (h - 36) / 3, 6, 2, { m: 0.9 }));
  return { w, h, bag };
}
export function gumpal(w, h, seed = 5) {        // massa rapat tak terbaca (penetrasi biasa: hitam)
  acak(seed); const bag = [];
  for (let k = 0; k < 5; k++) bag.push(kotak((acak() - 0.5) * w * 0.5, (acak() - 0.5) * h * 0.4, w * (0.35 + acak() * 0.3), h * (0.35 + acak() * 0.35),
    { r: 4, rot: (acak() - 0.5) * 14, o: 0.45 + acak() * 0.5, i: acak() * 0.15, pola: [0.4, 0.5, 0.08, 0] }));
  return { w, h, bag };
}

export function kabel(titik, tebal = 5, o = {}) {   // kabel: rantai kapsul (inti tembaga + selubung plastik)
  const bag = [];
  for (let k = 0; k < titik.length - 1; k++) {
    const [ax, ay] = titik[k], [bx, by] = titik[k + 1], L = Math.hypot(bx - ax, by - ay) + tebal, a = Math.atan2(by - ay, bx - ax) * 180 / Math.PI;
    bag.push(kotak((ax + bx) / 2, (ay + by) / 2, L, tebal, { r: tebal / 2, rot: a, p: 'bantal', o: 0.18, var: 0, ...o }));
    bag.push(kotak((ax + bx) / 2, (ay + by) / 2, L, tebal * 0.32, { r: tebal * 0.16, rot: a, m: 0.38, var: 0 }));
  }
  return bag;
}
export function pengisi() {                     // pengisi daya + kabel tergulung
  const bag = [kotak(0, 0, 58, 52, { r: 8, p: 'cangkang', wall: 3, wallK: 1.5, i: 0.22 }), kotak(-4, 2, 28, 24, { r: 2, m: 0.9, i: 0.3, pola: [0.4, 0.5, 0.5, 0] }),
    kotak(14, -12, 12, 10, { m: 0.5 }), kotak(-31, -9, 10, 4, { m: 1.0 }), kotak(-31, 9, 10, 4, { m: 1.0 })];
  const tt = []; for (let k = 0; k <= 64; k++) { const a = k / 64 * Math.PI * 4.2, r = 46 + 6 * Math.sin(k * 0.7); tt.push([62 + Math.cos(a) * r * 0.9, Math.sin(a) * r * 0.62]); }
  bag.push(...kabel([[29, 0], ...tt], 5));
  return { w: 180, h: 110, bag };
}
export function kacamata() {                    // kacamata baca: lensa kaca, bingkai logam tipis, gagang terlipat
  const bag = [];
  for (const sx of [-1, 1]) { bag.push(elips(sx * 27, 0, 46, 36, { p: 'bantal', i: 0.26 }), cincin(sx * 27, 0, 21, 1.6, { m: 0.55 }), kotak(sx * 52, -4, 8, 4, { m: 0.9 })); }
  bag.push(kotak(0, -6, 14, 3, { r: 1, m: 0.7 }), kotak(-6, 16, 104, 3, { r: 1, rot: 3, m: 0.5 }), kotak(6, 21, 104, 3, { r: 1, rot: -2, m: 0.5 }),
    elips(-14, 8, 8, 6, { o: 0.3 }), elips(14, 8, 8, 6, { o: 0.3 }));
  return { w: 112, h: 44, bag };
}
export function koin(d = 22) { return { w: d, h: d, bag: [elips(0, 0, d, d, { p: 'bantal', m: 0.95, var: 0.05 }), cincin(0, 0, d / 2 - 2, 1, { m: 0.25 })] }; }
export function struk(w = 70, h = 150) {        // kertas struk terlipat (hampir tembus)
  return { w, h, bag: [kotak(0, 0, w, h, { r: 2, o: 0.05 }), kotak(0, -h / 6, w, h / 3, { r: 2, o: 0.05 }), kotak(0, h / 6, w, 2, { o: 0.06 })] };
}
export function map_(w = 400, h = 250) {         // map dokumen berpenjepit
  return { w, h, bag: [kotak(0, 0, w, h, { r: 4, o: 0.55, pola: [0.5, 0.5, 0.05, 0] }), kotak(0, -h / 2 + 16, 90, 18, { r: 3, m: 0.75 }), kotak(0, -h / 2 + 28, 70, 4, { m: 0.6 })] };
}
export const PUSTAKA = { kabel, pengisi, kacamata, koin, struk, map_, baki, tas, kardus, buku, dompet, ponsel, arloji, kunci, pena, amplop, paspor, bundel, gumpal };
