// CONTOH ADEGAN dunia 09 Lembar Hitung (Short 2:55, 14 bagian). Salin ke <proyek>/_bin/hitung/adegan.js lalu ganti isinya dari naskah.
// Waktu = onset akustik kata (kata-onset.json), diketik sebagai angka. Koordinat = bingkai 1080×1920 per bagian (isi di y 250–1330).
const DUR = 174.56;
const ASET = { gambar: ['muhyi', 'rizky', 'ridwan', 'romli', 'yaqut', 'suv', 'tas', 'gelang', 'rumah'], klip: { vd: 94, vr: 105 } };
// ---------- stasiun ----------
// S1 — surat tuntutan: daftar 24 nama + jumlah
const TIGA = { 4: 'Ridwan Kurniawan', 11: 'Rizky Fisa Abadi', 17: 'Abdul Muhyi' };
ST[0] = t => {
  kop('SURAT TUNTUTAN · PERKARA KUOTA HAJI', E(t, .05, .7));
  const vo = 1 - E(t, 9.9, .7);
  if (vo > 0) { g.save(); g.globalAlpha *= vo; g.translate(0, -(1 - vo) * 70); foto(KLIP.vd[Math.min(KLIP.vd.length - 1, Math.floor(Math.max(0, t) * 15))], 70, 250, 940, 528, P(t, -.3, .5), { il: 1, fy: .5 }); g.restore(); }
  if (t > 10.2) {
    const a = E(t, 10.25, .5);
    T('USD', 70, 300, { px: 38, w: 700, c: ABU, a });
    const n = alir(t, 326, 11.04, 14.95, i => [70 + rnd(i) * 900, 236], i => [70 + (i % 22) * 42.73, 328 + Math.floor(i / 22) * 24.4], { w: 37, h: 15, fl: .42, busur: 0 });
    mono(ribu(n >= 326 ? 3255900 : n * 10000), 168, 302, 84, { a });
    bd(790, 276, 44, 18, 0, a); T('= USD10.000', 1010, 293, { px: 22, w: 600, c: ABU, al: 'right', a });
    if (t > 15.6) {
      const k = P(t, 15.86, 2.1), m = Math.round(65 * Q(k)), v = k >= 1 ? 653.6 : 653.6 * Q(k);
      T('Rp' + v.toFixed(1).replace('.', ',') + ' juta', 70, 756, { px: 58, w: 800, c: MR, a: P(t, 15.7, .3) });
      g.fillStyle = MR; for (let i = 0; i < m; i++) g.fillRect(70 + i * 14.4, 772, 11, 11);
      g.save(); g.globalAlpha = P(t, 15.9, .4); g.fillStyle = MR; g.fillRect(826, 734, 12, 12); g.restore(); T('= Rp10 juta', 1010, 747, { px: 22, w: 600, c: ABU, al: 'right', a: P(t, 15.9, .4) });
    }
  }
  const pp = P(t, 1.55, .9); lembar(70, 830, 940, 500, pp);
  if (pp > .5) {
    T(ketik('DAFTAR PIHAK YANG DIPERKAYA', P(t, 2.0, 1.2)), 116, 884, { px: 30, w: 800, ls: 1 });
    T(ketik('menurut jaksa · dari fee percepatan haji', P(t, 3.0, 1.6)), 116, 918, { px: 22, w: 500, c: ABU });
    const nb = Math.round(24 * P(t, 6.15, 2.4));
    if (nb > 0) { T(String(nb), 905, 906, { px: 62, w: 800, c: MR, al: 'right' }); T('nama', 915, 906, { px: 24, w: 700, c: INK }); }
    for (let i = 0; i < nb; i++) {
      const c = Math.floor(i / 12), r = i % 12, x = 116 + c * 448, y = 958 + r * 30, a = P(t, 6.15 + i * .1, .25);
      T(String(i + 1).padStart(2, '0'), x, y + 10, { px: 18, w: 700, c: ABU, a });
      const hi = TIGA[i] ? E(t, 19.4 + ({ 4: 0, 11: .25, 17: .5 })[i], .4) : 0;
      g.save(); g.globalAlpha = a * (1 - hi); g.fillStyle = '#cbc6bb';
      const w1 = 70 + rnd(i * 3) * 90, w2 = 50 + rnd(i * 3 + 1) * 110; g.fillRect(x + 40, y, w1, 10); g.fillRect(x + 48 + w1, y, w2, 10); g.fillStyle = '#ddd8ce'; g.fillRect(x + 330, y, 70, 10); g.restore();
      if (hi > 0) { g.save(); g.globalAlpha = hi; g.fillStyle = MR; g.fillRect(x + 32, y - 9, 4, 28); g.restore(); T(ketik(TIGA[i], hi * 1.3), x + 44, y + 12, { px: 24, w: 800, c: MR }); }
    }
  }
};
// S2 — tiga hadir sebagai saksi untuk Gus Yaqut
ST[1] = t => {
  kop('PERSIDANGAN · PENGADILAN TIPIKOR JAKARTA', E(t, 21.9, .7));
  orang(IM.ridwan, 70, 250, 290, P(t, 22.1, .6), 'Ridwan Kurniawan', { kr: 'Foto: Arina.id', npx: 27, tengah: 1 });
  orang(IM.rizky, 395, 250, 290, P(t, 22.3, .6), 'Rizky Fisa Abadi', { kr: 'Foto: iNews.id', npx: 27, tengah: 1 });
  orang(IM.muhyi, 720, 250, 290, P(t, 22.5, .6), 'Abdul Muhyi', { kr: ' ', npx: 27, tengah: 1 });
  const a3 = E(t, 23.0, .5);
  T('3', 70, 868, { px: 130, w: 800, c: MR, a: a3 }); T('saksi', 164, 826, { px: 46, w: 800, a: a3 }); T('hadir di persidangan', 166, 862, { px: 24, w: 500, c: ABU, a: a3 });
  foto(IM.yaqut, 70, 930, 360, 374, P(t, 23.7, .7), { kr: 'Foto: Kemenag RI', fy: 0 });
  T(ketik('Yaqut Cholil Qoumas', P(t, 23.75, .7)), 470, 1010, { px: 43, w: 800 });
  T('mantan Menteri Agama', 470, 1056, { px: 29, w: 500, c: ABU, a: P(t, 24.58, .4) });
  T('DITUNTUT', 470, 1138, { px: 22, w: 800, ls: 2.4, c: MR, a: P(t, 26.0, .3) });
  for (let i = 0; i < 8; i++) {
    const w = i < 7 ? 56 : 28, x = 470 + i * 62, a = P(t, 26.0, .3), f = P(t, 26.52 + i * .2, .2);
    g.save(); g.globalAlpha = a; g.strokeStyle = INK; g.lineWidth = 2; g.strokeRect(x, 1158, w, 46); g.fillStyle = MR; g.fillRect(x, 1158, w * f, 46); g.restore();
  }
  T(ketik('7 tahun 6 bulan penjara', P(t, 26.52, 1.7)), 470, 1256, { px: 36, w: 800 });
};
// S3 — Ridwan: mengumpulkan USD1.236.500, memakai USD331.500
ST[2] = t => {
  kop('KETERANGAN SAKSI DI PERSIDANGAN', E(t, 28.7, .7));
  orang(IM.ridwan, 70, 250, 300, P(t, 28.85, .7), 'Ridwan Kurniawan', { kr: 'Foto: Arina.id', peran: 'saksi' });
  label('DI BAWAH SUMPAH', 410, 262, P(t, 30.3, .4));
  pihk(698, 400, P(t, 31.75, .6));
  const slot = i => [70 + (i % 20) * 47, 870 + Math.floor(i / 20) * 30];
  const merah = i => i >= 91 ? P(t, 41.18 + (i - 91) * .082, .25) : 0;
  const slot2 = i => [70 + ((i - 91) % 11) * 47, 1196 + Math.floor((i - 91) / 11) * 30];
  let n = 0;
  if (t > 31.6) {
    const a = P(t, 31.9, .4); T('USD', 70, 836, { px: 36, w: 700, c: ABU, a });
    // yang sudah mendarat (dan belum dipisah)
    const fl = .5, dt = (37.7 - 32.46 - fl) / 123;
    for (let i = 0; i < 124; i++) {
      const p = P(t, 32.46 + i * dt, fl); if (p <= 0) continue; if (p >= 1) n++;
      const s = [744 + (i % 3) * 110, 500], d = slot(i), e = Q(p); let x = lerp(s[0], d[0], e), y = lerp(s[1], d[1], e) - Math.sin(Math.PI * e) * 30, st = 0;
      if (i >= 91) { const m = merah(i); if (m > 0) st = 1; const mv = E(t, 41.5 + (i - 91) * .082, .6), d2 = slot2(i); x = lerp(x, d2[0], mv); y = lerp(y, d2[1], mv); }
      bd(x, y, 41, 18, st, cl(p * 4));
    }
    mono(ribu(n >= 124 ? 1236500 : n * 10000), 160, 838, 78, { a });
    T('dikumpulkan · 2023', 1010, 832, { px: 26, w: 600, c: ABU, al: 'right', a: P(t, 38.16, .4) });
  }
  if (t > 40.6) {
    const k = cl(Math.floor((t - 41.18) / .082) + 1, 0, 33), a = P(t, 40.7, .35);
    T('USD', 70, 1166, { px: 30, w: 700, c: MR, a }); mono(ribu(k >= 33 ? 331500 : k * 10000), 146, 1168, 62, { c: MR, a });
    T(ketik('untuk dirinya sendiri', P(t, 44.06, .9)), 1010, 1162, { px: 32, w: 800, c: MR, al: 'right' });
    garis(40, 1010, 40, 1228, E(t, 40.7, .8), { c: MR, lw: 4, k: 14 });
  }
};
// S4 — barang bukti satu per satu
ST[3] = t => {
  kop('SURAT TUNTUTAN · BARANG BUKTI', E(t, 45.9, .7));
  const a0 = P(t, 45.8, .5);
  const item = [[49.95, 540, 610], [51.39, 297, 1050], [52.71, 782, 1050]];
  for (let i = 0; i < 33; i++) {
    const r = Math.floor(i / 11), [ti, dx, dy] = item[r], p = P(t, ti - .25 + (i % 11) * .035, .55), e = Q(p);
    const sx = 70 + (i % 11) * 36, sy = 250 + r * 22;
    bd(lerp(sx, dx, e), lerp(sy, dy, e), 31, 14, 1, a0 * (1 - cl((p - .75) * 4)));
  }
  T('USD331.500', 490, 286, { px: 44, w: 800, c: MR, a: a0 }); T('dipakai Ridwan untuk dirinya', 490, 320, { px: 23, w: 500, c: ABU, a: a0 });
  T(ketik('“… dibeli dengan menggunakan uang yang bersumber dari fee percepatan”', P(t, 47.15, 2.0)), 70, 374, { px: 28, fam: 'ISerif', w: 400, c: INK });
  T('Surat tuntutan, hlm. 245', 1010, 404, { px: 18, w: 500, c: ABU, al: 'right', a: P(t, 48.9, .4) });
  const nm = (no, s, x, y, tt, px = 26) => { const a = P(tt, 0, .35); if (a <= 0) return; const w = T('No. ' + no, x, y, { px, w: 800, c: MR, a }); T(s, x + w + 14, y, { px, w: 700, a }); };
  foto(IM.suv, 70, 424, 940, 380, P(t, 49.95, .6), { il: 1, fy: .62 }); nm('1523', 'Mobil Range Rover Evoque 2015', 70, 850, t - 50.3, 28);
  foto(IM.tas, 70, 900, 455, 300, P(t, 51.39, .6), { il: 1, fy: .5 }); nm('1506', 'Tas Christian Dior Lady Dior', 70, 1246, t - 51.7, 23);
  foto(IM.gelang, 555, 900, 455, 300, P(t, 52.71, .6), { il: 1, fy: .5 }); nm('1508', 'Gelang emas putih berlian', 555, 1246, t - 52.95, 23);
  nm('1509', 'Kalung emas putih berlian', 555, 1282, t - 53.64, 23);
};
// S5 — Rizky: rumah Jagakarsa; uang untuk pimpinan tidak pernah diserahkan
ST[4] = t => {
  kop('KETERANGAN SAKSI DI PERSIDANGAN', E(t, 54.7, .7));
  orang(IM.rizky, 70, 250, 300, P(t, 54.85, .7), 'Rizky Fisa Abadi', { kr: 'Foto: iNews.id', peran: 'saksi' });
  foto(IM.rumah, 410, 250, 600, 375, P(t, 56.66, .6), { il: 1, fy: .5 });
  const a = P(t, 57.14, .35); if (a > 0) { const w = T('No. 1561', 410, 668, { px: 23, w: 800, c: MR, a }); T('Tanah dan bangunan di Jagakarsa', 410 + w + 12, 668, { px: 23, w: 700, a }); }
  T('lebih dari', 410, 730, { px: 28, w: 600, c: ABU, a: P(t, 58.39, .3) });
  T(ketik('Rp3 miliar', P(t, 58.96, .5)), 410, 812, { px: 88, w: 800, c: MR });
  label('DENGAN UANG FEE 2023', 410, 838, P(t, 60.5, .4));
  // uang untuk para pimpinan
  const pa = P(t, 63.0, .4);
  T('uang yang semula diplot', 70, 990, { px: 24, w: 600, c: ABU, a: pa });
  for (let i = 0; i < 32; i++) {
    const p = P(t, 63.0 + i * .02, .3), mv = E(t, 67.21 + i * .03, .7), x0 = 70 + (i % 8) * 47, y0 = 1012 + Math.floor(i / 8) * 30;
    bd(lerp(x0, 690, mv), lerp(y0, 430, mv), 41, 18, P(t, 66.9 + i * .02, .2) > 0 ? 1 : 0, p * (1 - cl((mv - .8) * 5)));
  }
  kotakPutus(720, 980, 290, 150, P(t, 64.18, .4)); T('para pimpinan', 865, 1064, { px: 28, w: 700, c: ABU, al: 'center', a: P(t, 64.33, .4) });
  garis(470, 1055, 706, 1055, E(t, 63.69, 1.2) * .62, { lw: 5 });
  silang(650, 1055, 26, P(t, 65.14, .45));
  T(ketik('tidak pernah diserahkan', P(t, 65.52, 1.0)), 470, 1178, { px: 30, w: 800, c: MR });
  label('HABIS DIBELIKAN ASET', 430, 560, P(t, 67.6, .4), { bg: MR, c: '#fff' });
};
// S6 — Muhyi: menerima fee langsung
ST[5] = t => {
  kop('KETERANGAN SAKSI DI PERSIDANGAN', E(t, 68.75, .7));
  orang(IM.muhyi, 70, 250, 380, P(t, 68.85, .7), 'Abdul Muhyi', { peran: 'saksi', npx: 40 });
  pihk(698, 320, P(t, 70.0, .5));
  garis(850, 446, 850, 560, E(t, 70.31, .6), { lw: 5 });
  alir(t, 12, 70.5, 72.2, i => [744 + (i % 3) * 110, 440], i => [640 + (i % 6) * 62, 596 + Math.floor(i / 6) * 34], { w: 52, h: 23, fl: .5 });
  T(ketik('fee diterima langsung', P(t, 70.72, .9)), 1010, 720, { px: 32, w: 800, al: 'right' });
};
// S7 — apa hubungannya dengan Gus Yaqut? tidak ada
ST[6] = t => {
  kop('APA HUBUNGANNYA DENGAN GUS YAQUT?', E(t, 73.5, 1.0));
  const Y = [300, 620, 940], nm = ['Ridwan Kurniawan', 'Rizky Fisa Abadi', 'Abdul Muhyi'], im = [IM.ridwan, IM.rizky, IM.muhyi];
  for (let i = 0; i < 3; i++) orang(im[i], 70, Y[i], 180, P(t, 73.4 + i * .18, .6), nm[i], { npx: 24, h: 225 });
  T('Foto: Arina.id · iNews.id · Kemenag RI', 70, 1318, { px: 17, w: 500, c: ABU, a: P(t, 74, .5) });
  foto(IM.yaqut, 790, 610, 220, 228, P(t, 75.19, .6), { fy: 0 }); T('Gus Yaqut', 900, 884, { px: 30, w: 800, al: 'center', a: P(t, 75.4, .4) });
  // garis umum (bertanya), putus pada "tidak ada"
  const hil = 1 - P(t, 79.4, .5);
  for (let i = 0; i < 3; i++) {
    const y1 = Y[i] + 112, p = E(t, 74.26 + i * .25, 1.2), cut = E(t, 78.69, .35), pe = p * (1 - .45 * cut);
    garis(275, y1, 772, 724, pe, { dash: [14, 10], c: '#7c7e82', lw: 4, a: hil, kepala: cut < .5 });
    if (cut <= 0) T('?', lerp(275, 772, .5) - 4, lerp(y1, 724, .5) - 14, { px: 44, w: 800, c: ABU, a: cl(p * 3 - 2) });
    g.save(); g.globalAlpha = hil; silang(lerp(275, 772, .62), lerp(y1, 724, .62), 20, P(t, 78.75 + i * .08, .35), 7); g.restore();
  }
  T(ketik('TIDAK ADA', P(t, 78.69, .35)), 1010, 1206, { px: 78, w: 800, c: MR, al: 'right' });
  // rincian per saksi: kata kerja naskah, garis tumbuh lalu putus
  const baris = (s, x0, y, tg, tx, x1 = 620) => {
    T(s, x0 + 6, y - 20, { px: 26, w: 700, a: P(t, tg + .25, .3) });
    garis(x0, y, x1, y, E(t, tg, .8), { lw: 5 }); silang(x1 + 42, y, 20, P(t, tx, .35), 7);
  };
  baris('menyerahkan uang', 285, 385, 80.12, 81.11);
  baris('melaporkan urusan fee', 285, 485, 82.62, 84.09);
  baris('berkomunikasi', 285, 705, 86.39, 87.94);
  baris('langsung', 285, 805, 89.0, 89.45, 420); baris('tidak langsung', 500, 805, 89.79, 90.5, 690);
  baris('mengetahui ada penyerahan uang', 285, 1040, 91.8, 93.36, 700);
};
// S8 — USD271.500: hanya didengar; "Betul, Pak, tidak ada."
ST[7] = t => {
  kop('ANGKA YANG DIDAKWAKAN', E(t, 94.9, .7));
  const a = P(t, 95.2, .4), k = P(t, 95.45, 2.6), n = Math.round(27 * k), redup = 1 - .6 * P(t, 109.09, .4);
  T('USD', 70, 332, { px: 36, w: 700, c: ABU, a }); mono(ribu(k >= 1 ? 271500 : n * 10000), 160, 334, 78, { a });
  for (let i = 0; i < n; i++) bd(70 + (i % 9) * 47, 372 + Math.floor(i / 9) * 30, 41, 18, 2, redup);
  T('didakwakan kepada Gus Yaqut', 70, 506, { px: 26, w: 600, c: ABU, a: P(t, 98.5, .4) });
  foto(IM.yaqut, 720, 250, 290, 301, P(t, 99.0, .6), { kr: 'Foto: Kemenag RI', fy: 0 }); T('Gus Yaqut', 865, 630, { px: 30, w: 800, al: 'center', a: P(t, 99.39, .4) });
  const pg = E(t, 98.5, 1.1), dn = .5 + .5 * Math.sin((t - 105.3) * 5);
  garis(505, 410, 700, 410, pg, { dash: [12, 9], c: t > 105.3 && t < 108 ? `rgba(213,64,56,${.5 + .5 * dn})` : '#7c7e82', lw: 5, a: redup });
  silang(280, 410, 58, P(t, 109.09, .45), 10); silang(602, 410, 24, P(t, 109.4, .35), 7);
  // didengar Ridwan dari ucapan Rizky
  orang(IM.rizky, 70, 690, 200, P(t, 101.2, .6), 'Rizky', { npx: 26, tengah: 1, kr: 'Foto: iNews.id' });
  orang(IM.ridwan, 810, 690, 200, P(t, 100.5, .6), 'Ridwan', { npx: 26, tengah: 1, kr: 'Foto: Arina.id' });
  const pw = P(t, 101.39, 1.3);
  if (pw > 0) { g.save(); g.strokeStyle = INK; g.lineWidth = 4; g.lineCap = 'round';
    for (let i = 0; i < 9; i++) { const f = i / 9; if (f > pw) break; const x = 300 + f * 470; g.globalAlpha = Math.abs(f - pw) < .25 ? 1 : .45; g.beginPath(); g.arc(x - 30, 815, 44, -.62, .62); g.stroke(); }
    g.restore(); }
  T('ucapan', 300, 742, { px: 28, w: 800, a: P(t, 101.59, .35) }); T('hanya didengar', 780, 742, { px: 28, w: 800, al: 'right', a: P(t, 100.61, .35) });
  T('JAKSA BERTANYA', 70, 1076, { px: 21, w: 800, ls: 2.4, c: MR, a: P(t, 103.56, .35) });
  T(ketik('Tidak ada uang yang bergerak ke arah Gus Yaqut?', P(t, 105.36, 2.2)), 70, 1122, { px: 33, w: 700 });
  T(ketik('“Betul, Pak, tidak ada.”', P(t, 109.09, .7)), 70, 1226, { px: 86, fam: 'ISerif', w: 400, c: MR });
  T('Rizky Fisa Abadi, saksi', 74, 1272, { px: 23, w: 600, c: ABU, a: P(t, 109.9, .4) });
};
// S9 — Menteri melarang; rapat menjelang Pansus Haji
ST[8] = t => {
  kop('FAKTA PERSIDANGAN · KETERANGAN RIZKY', E(t, 111.25, .7));
  foto(IM.yaqut, 70, 250, 250, 260, P(t, 111.7, .6), { fy: 0, kr: 'Foto: Kemenag RI' }); T('Gus Yaqut', 195, 590, { px: 28, w: 800, al: 'center', a: P(t, 111.9, .4) });
  T(ketik('MELARANG', P(t, 112.41, .45)), 360, 322, { px: 66, w: 800, c: MR });
  T(ketik('jajarannya menerima apa pun', P(t, 112.98, 1.0)), 362, 372, { px: 30, w: 700 });
  T(ketik('terkait haji', P(t, 114.75, .5)), 362, 412, { px: 30, w: 700 });
  for (let i = 0; i < 6; i++) { const p = P(t, 112.98 + i * .08, .35); if (p <= 0) continue; const x = 392 + i * 78, y = 500;
    g.save(); g.globalAlpha = p; g.strokeStyle = INK; g.lineWidth = 3.5; g.beginPath(); g.arc(x, y - 22, 16, 0, 7); g.stroke(); g.beginPath(); g.arc(x, y + 34, 30, Math.PI, 0); g.stroke(); g.restore(); }
  const ps = P(t, 113.46, .45);
  if (ps > 0) { bd(896, 478, 78, 34, 0, ps); g.save(); g.globalAlpha = ps; g.strokeStyle = MR; g.lineWidth = 9; g.beginPath(); g.arc(935, 495, 62, 0, 6.2832 * SO(ps)); g.stroke(); g.beginPath(); g.moveTo(891, 451); g.lineTo(891 + 88 * ps, 451 + 88 * ps); g.stroke(); g.restore(); }
  if (t > 115.6) foto(KLIP.vr[cl(Math.floor((t - 115.96) * 15), 0, KLIP.vr.length - 1)], 70, 660, 940, 500, P(t, 115.9, .5), { il: 1, fy: .2, tag: 'RAPAT MENJELANG PANSUS HAJI' });
  T(ketik('“Ngaku saja di sini, siapa yang menyeleweng.”', P(t, 119.78, 2.2)), 70, 1232, { px: 49, fam: 'ISerif', w: 400, c: MR });
  T('ucapan Menteri, menurut keterangan Rizky Fisa Abadi', 72, 1276, { px: 22, w: 600, c: ABU, a: P(t, 121.2, .4) });
};
// S10 — surat tuntutan: tidak terdapat pertambahan kekayaan
ST[9] = t => {
  kop('SURAT TUNTUTAN', E(t, 122.2, .6));
  lembar(70, 250, 940, 440, P(t, 122.3, .7));
  const L = ['“Bahwa berdasarkan fakta persidangan', 'tidak terdapat pertambahan kekayaan', 'yang diperoleh oleh Terdakwa', 'YAQUT CHOLIL QOUMAS …”'], t0 = [122.75, 124.27, 126.14, 126.92], d = [1.4, 1.7, .75, .8];
  for (let i = 0; i < 4; i++) T(ketik(L[i], P(t, t0[i], d[i])), 120, 350 + i * 68, { px: i == 1 ? 44 : 40, w: i == 1 ? 800 : 500, c: i == 1 ? MR : INK });
  g.fillStyle = MR; g.fillRect(120, 432, 770 * E(t, 124.5, 1.3), 6);
  T('Surat tuntutan, hlm. 1775', 980, 660, { px: 19, w: 500, c: ABU, al: 'right', a: P(t, 123, .5) });
  foto(IM.yaqut, 70, 790, 330, 343, P(t, 125.9, .6), { fy: 0, kr: 'Foto: Kemenag RI' }); T('Gus Yaqut', 235, 1212, { px: 30, w: 800, al: 'center', a: P(t, 126.3, .4) });
  const pk = P(t, 125.55, .4); kotakPutus(450, 800, 560, 250, pk); T('pertambahan kekayaan', 474, 846, { px: 25, w: 600, c: ABU, a: pk });
  for (let i = 0; i < 20; i++) bd(474 + (i % 10) * 52, 872 + Math.floor(i / 10) * 30, 44, 19, 2, pk * .8);
  T(ketik('TIDAK ADA', P(t, 126.5, .4)), 730, 1012, { px: 70, w: 800, c: MR, al: 'center' });
};
// S11 — kuota tambahan 2024; Prof. Romli: diskresi
ST[10] = t => {
  kop('KEBIJAKAN YANG DIPERSOALKAN JAKSA', E(t, 127.7, .8));
  const a = P(t, 128.2, .5), sp = E(t, 130.38, .7);
  T('KUOTA HAJI TAMBAHAN 2024', 70, 282, { px: 24, w: 700, c: ABU, a: P(t, 130.95, .4) });
  g.save(); g.globalAlpha = a; g.fillStyle = PUTIH; g.strokeStyle = INK; g.lineWidth = 3.5;
  const gp = 14 * sp; g.fillRect(70, 304, 470 - gp, 110); g.strokeRect(70, 304, 470 - gp, 110); g.fillRect(540 + gp, 304, 470 - gp, 110); g.strokeRect(540 + gp, 304, 470 - gp, 110);
  if (sp < 1) { g.globalAlpha = a * (1 - sp); g.fillStyle = PUTIH; g.fillRect(530, 306, 20, 106); }
  g.restore();
  T('20.000', 540, 378, { px: 54, w: 800, al: 'center', a: a * (1 - sp) });
  T('10.000', 305 - gp / 2, 364, { px: 46, w: 800, al: 'center', a: sp }); T('haji reguler', 305 - gp / 2, 398, { px: 24, w: 600, c: ABU, al: 'center', a: sp });
  T('10.000', 775 + gp / 2, 364, { px: 46, w: 800, al: 'center', a: sp }); T('haji khusus', 775 + gp / 2, 398, { px: 24, w: 600, c: ABU, al: 'center', a: sp });
  foto(IM.romli, 70, 540, 360, 450, P(t, 133.6, .7), { kr: 'Foto: Kompas.com', fy: .2 });
  T(ketik('Prof. Romli', P(t, 134.1, .6)), 470, 610, { px: 50, w: 800 }); T(ketik('Atmasasmita', P(t, 135.15, .7)), 470, 668, { px: 50, w: 800 });
  T('ahli hukum pidana', 470, 722, { px: 30, w: 500, c: ABU, a: P(t, 136.3, .4) });
  label('DIHADIRKAN JAKSA', 470, 752, P(t, 137.58, .4), { bg: MR, c: '#fff' });
  T('menteri', 470, 880, { px: 30, w: 600, c: ABU, a: P(t, 140.09, .3) });
  const pb = P(t, 140.5, .35); if (pb > 0) { g.save(); g.globalAlpha = cl(pb * 3); g.translate(690, 870); g.rotate(-.05); const sc = 1 + (1 - SO(pb)) * .25; g.scale(sc, sc); g.fillStyle = KN; g.fillRect(-100, -52, 250, 84); g.restore(); T('BOLEH', 598, 892, { px: 60, w: 800, a: cl(pb * 3) }); }
  T(ketik('menetapkan kuota tambahan', P(t, 140.9, 1.5)), 470, 960, { px: 30, w: 700 });
  g.fillStyle = KN; g.fillRect(70, 1206, 700 * E(t, 143.02, .55), 26);
  T(ketik('DISKRESI', P(t, 143.02, .5)), 64, 1222, { px: 132, w: 800 });
};
// S12 — pertanggungjawaban melekat pada orang yang berbuat
ST[11] = t => {
  kop('HUKUM PIDANA · KETERANGAN AHLI', E(t, 144.7, .7));
  g.save(); g.translate(0, 130);
  const im = [IM.ridwan, IM.rizky, IM.muhyi], nm = ['Ridwan', 'Rizky', 'Muhyi'];
  for (let i = 0; i < 3; i++) {
    orang(im[i], 95 + i * 212, 480, 186, P(t, 144.9 + i * .15, .6), nm[i], { npx: 24, tengah: 1, h: 232 });
    for (let j = 0; j < 6; j++) bd(113 + i * 212 + (j % 3) * 52, 790 + Math.floor(j / 3) * 24, 46, 19, 1, P(t, 152.36 + j * .04, .25));
  }
  T('Foto: Arina.id · iNews.id · Kemenag RI', 70, 1188, { px: 17, w: 500, c: ABU, a: P(t, 145.2, .5) });
  // bingkai merah tumbuh mengelilingi yang berbuat
  const pr = E(t, 147.05, 1.3); if (pr > 0) { const L = 2 * (660 + 520); g.save(); g.strokeStyle = MR; g.lineWidth = 7; g.setLineDash([L * pr, L]); g.strokeRect(68, 440, 660, 520); g.restore(); }
  const pt = P(t, 146.25, .4), dr = E(t, 147.0, .45); if (pt > 0) { const y = lerp(330, 414, dr); g.save(); g.globalAlpha = cl(pt * 3); g.fillStyle = MR; g.fillRect(96, y, 440, 54); g.restore(); T('PERTANGGUNGJAWABAN', 114, y + 38, { px: 30, w: 800, ls: 1.5, c: '#fff', a: cl(pt * 3) }); }
  T(ketik('orang yang berbuat', P(t, 147.91, .8)), 398, 1010, { px: 36, w: 800, al: 'center' });
  T('memungut', 250, 900, { px: 30, w: 800, c: MR, al: 'center', a: P(t, 152.93, .3) }); T('memakai', 540, 900, { px: 30, w: 800, c: MR, al: 'center', a: P(t, 153.66, .3) });
  foto(IM.yaqut, 800, 480, 210, 218, P(t, 149.6, .6), { fy: 0 }); T('Gus Yaqut', 905, 742, { px: 26, w: 800, al: 'center', a: P(t, 149.9, .4) }); T('menteri', 905, 774, { px: 22, w: 500, c: ABU, al: 'center', a: P(t, 150.08, .4) });
  T('tidak bisa', 905, 838, { px: 24, w: 600, c: ABU, al: 'center', a: P(t, 150.48, .3) });
  T('DIPIDANA', 905, 884, { px: 38, w: 800, al: 'center', a: P(t, 150.91, .3) }); g.fillStyle = MR; g.fillRect(808, 866, 194 * E(t, 151.44, .4), 7);
  const pd = E(t, 154.76, .7); if (pd > 0) { g.save(); g.setLineDash([12, 10]); g.strokeStyle = INK; g.lineWidth = 3.5; g.beginPath(); g.moveTo(764, 440); g.lineTo(764, 440 + 520 * pd); g.stroke(); g.restore(); }
  T(ketik('tanpa sepengetahuannya', P(t, 154.76, 1.1)), 1010, 1010, { px: 24, w: 800, al: 'right' });
  g.restore();
};
// S13 — nama-namanya sudah ditulis jaksa sendiri, lengkap dengan jumlah uangnya
ST[12] = t => {
  kop('SURAT TUNTUTAN · HLM. 1718–1719', E(t, 156.5, .7));
  lembar(70, 250, 940, 1070, P(t, 156.6, .8));
  T(ketik('“… telah memperkaya subjek hukum orang”', P(t, 157.0, 1.6)), 116, 318, { px: 34, fam: 'ISerif', w: 400 });
  T('penyelenggaraan haji 2023', 116, 354, { px: 21, w: 500, c: ABU, a: P(t, 158.2, .4) });
  const pt = P(t, 159.04, .4); if (pt > 0) { g.save(); g.globalAlpha = cl(pt * 3); g.fillStyle = MR; g.fillRect(606, 368, 380, 46); g.restore(); T('PERTANGGUNGJAWABAN', 620, 400, { px: 25, w: 800, ls: 1.5, c: '#fff', a: cl(pt * 3) }); }
  const R = [[IM.rizky, 'Rizky Fisa Abadi', 698500, 70, 'dan Rp50 juta', 161.62], [IM.muhyi, 'Abdul Muhyi', 181000, 18, '', 162.45], [IM.ridwan, 'Ridwan Kurniawan', 512500, 51, '', 163.3]];
  R.forEach(([im, nama, usd, nb, tmb, tn], i) => {
    const y = 440 + i * 290;
    g.save(); g.globalAlpha = P(t, 157.2, .5) * .35; g.fillStyle = INK; g.fillRect(100, y - 16, 880, 1.5); g.restore();
    foto(im, 112, y + 8, 180, 225, P(t, 157.5 + i * .35, .6));
    T(ketik(nama, P(t, tn, .7)), 330, y + 70, { px: 42, w: 800 });
    const ta = 164.72 + i * .28, k = Q(P(t, ta, .6)), a = P(t, ta, .25);
    T('USD', 330, y + 136, { px: 28, w: 700, c: MR, a }); mono(ribu(k >= 1 ? usd : Math.round(usd * k / 500) * 500), 396, y + 138, 54, { c: MR, a });
    if (tmb) T(tmb, 690, y + 136, { px: 28, w: 700, c: MR, a: P(t, ta + .5, .3) });
    const m = Math.round(nb * k); for (let j = 0; j < m; j++) bd(330 + (j % 26) * 24.5, y + 162 + Math.floor(j / 26) * 15, 21, 10, 1);
  });
  T('Foto: iNews.id · Arina.id', 980, 1296, { px: 17, w: 500, c: ABU, al: 'right', a: P(t, 158, .5) });
};
// S14 — Selasa, 22 Desember: putusan
ST[13] = t => {
  kop('PUTUSAN', E(t, 166.7, .5));
  const a = P(t, 166.75, .5);
  T('DESEMBER 2026', 70, 300, { px: 42, w: 800, a });
  ['Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab', 'Min'].forEach((h, i) => T(h, 113 + i * 86, 356, { px: 22, w: i == 1 ? 800 : 600, c: i == 1 && t > 166.84 ? MR : ABU, al: 'center', a }));
  g.save(); g.globalAlpha = a * .3; g.fillStyle = INK; g.fillRect(70, 372, 602, 1.5); g.restore();
  for (let d = 1; d <= 31; d++) { const c = d % 7, r = Math.floor(d / 7), on = d == 22 && t > 167.23; T(String(d), 113 + c * 86, 426 + r * 72, { px: 30, w: on ? 800 : 500, c: on ? MR : INK, al: 'center', a: a * (d == 22 ? 1 : .8) }); }
  const pc = E(t, 167.23, .5); if (pc > 0) { g.save(); g.strokeStyle = MR; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); g.arc(113 + 86, 416 + 3 * 72, 38, -1.6, -1.6 + 6.2832 * pc); g.stroke(); g.restore(); }
  T(ketik('PEMBACAAN', P(t, 169.18, .5)), 716, 500, { px: 42, w: 800 }); T(ketik('PUTUSAN', P(t, 169.98, .4)), 716, 552, { px: 42, w: 800, c: MR });
  T('Pengadilan Tipikor Jakarta', 716, 592, { px: 21, w: 500, c: ABU, a: P(t, 169.6, .4) });
  foto(IM.yaqut, 70, 830, 420, 436, P(t, 170.5, .7), { fy: 0, kr: 'Foto: Kemenag RI' });
  T(ketik('Gus Yaqut', P(t, 170.92, .5)), 530, 900, { px: 60, w: 800 });
  const pk = P(t, 171.92, .4); kotakPutus(530, 950, 480, 230, pk); T('uang fee yang diterima', 554, 994, { px: 24, w: 600, c: ABU, a: pk });
  for (let i = 0; i < 16; i++) bd(554 + (i % 8) * 54, 1018 + Math.floor(i / 8) * 30, 46, 19, 2, pk * .8);
  T(ketik('TIDAK PERNAH', P(t, 172.36, .5)), 770, 1150, { px: 54, w: 800, c: MR, al: 'center' });
};

// posisi tiap bagian di lembar besar (kolom, baris) + detik pindah kamera
const POS = [[0, 0], [0, 1], [1, 1], [1, 2], [2, 2], [2, 3], [3, 3], [3, 4], [4, 4], [4, 5], [5, 5], [5, 6], [6, 6], [6, 7]].map(([c, r]) => [c * 1220, r * 2080]);
const CUT = [22.0, 28.75, 45.95, 54.75, 68.8, 73.3, 95.0, 111.3, 122.25, 127.7, 144.8, 156.55, 166.75];
window.CUT = CUT;
