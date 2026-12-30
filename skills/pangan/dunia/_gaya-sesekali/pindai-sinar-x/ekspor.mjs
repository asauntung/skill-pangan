// EKSPOR peristiwa adegan dunia Pindai (tanpa peramban) → JSON untuk komposit.py --dunia pindai (bunyi dipatok ke waktu yang sama dengan gambar).
// node ekspor.mjs <folder_data> → <folder_data>/adegan-ekspor.json
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL, fileURLToPath } from 'node:url';
const D = path.resolve(process.argv[2]), HAL = path.dirname(fileURLToPath(import.meta.url));
const cari = f => [D, HAL].map(d => path.join(d, f)).find(fs.existsSync);
const { PUSTAKA } = await import(pathToFileURL(cari('benda.js')));
const KO = JSON.parse(fs.readFileSync(path.join(D, 'kata-onset.json')));
const W = (kata, r) => { const h = KO.kata.filter(k => k.teks.toLowerCase().replace(/[.,?!"']/g, '') === kata.toLowerCase()).map(k => k.mulai_onset ?? k.mulai);
  if (!h.length) return r; const d = h.reduce((a, b) => Math.abs(b - r) < Math.abs(a - r) ? b : a); return Math.abs(d - r) < 2 ? d : r; };
const AD = (await import(pathToFileURL(cari('adegan.js')))).default({ W, ...PUSTAKA });
const wadah = new Set(AD.objek.filter(o => o.b.wadah).map(o => o.id));
const out = { dari: AD.dari, sampai: AD.sampai, sabuk: AD.sabuk, tembus: AD.tembus || [], mode: AD.mode || [], tombol: AD.tombol || [],
  jatuh: AD.objek.filter(o => o.induk).map(o => ({ id: o.id, t: o.jatuh, induk: o.induk, wadah: wadah.has(o.induk), m: o.b.bag.reduce((s, b) => s + b.m, 0), o: o.b.bag.reduce((s, b) => s + b.o, 0) })),
  anot: (AD.anot || []).map(a => ({ t0: a.t0, objek: a.objek, kotak: !a.tanpaKotak })), roi: AD.roi || [] };
fs.writeFileSync(path.join(D, 'adegan-ekspor.json'), JSON.stringify(out, null, 1)); console.log(path.join(D, 'adegan-ekspor.json'), out.jatuh.length, 'jatuh');
