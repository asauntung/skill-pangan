// TANGKAP (bersama untuk dunia web /pangan): halaman HTML (window.render(t), window.DUR, window.READY) → mp4 bingkai demi bingkai
// (waktu dari luar, bukan jam). Chrome sistem + GPU (ANGLE Metal), tanpa unduh browser.
// node tangkap.mjs <keluar.mp4|dir_still> --halaman <folder dunia di skill> --data <folder kerja proyek>
//        [--lebar 540 (pratinjau) | 1080 (final)] [--fps 30] [--dari 0 --sampai DUR] [--still t,t,t → JPG]
// Penyajian: /node_modules/* dari _web, /huruf/* dari skill hf/huruf, berkas lain dicari di --data dulu lalu --halaman.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
import puppeteer from 'puppeteer-core'; import { fileURLToPath } from 'node:url';
const A = process.argv.slice(2), op = (n, d) => (A.includes(n) ? A[A.indexOf(n) + 1] : d);
const WEB = path.dirname(fileURLToPath(import.meta.url)), HURUF = path.join(process.env.HOME, '.claude/skills/pangan/hf/huruf');
const HAL = path.resolve(op('--halaman', WEB)), DATA = path.resolve(op('--data', HAL));
const LB = +op('--lebar', 540), TG = Math.round(LB * 16 / 9), FPS = +op('--fps', 30);
const MIME = { '.png': 'image/png', '.jpg': 'image/jpeg', '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.wasm': 'application/wasm', '.json': 'application/json', '.ttf': 'font/ttf', '.bin': 'application/octet-stream' };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  let f;
  if (u.startsWith('/huruf/')) f = path.join(HURUF, u.slice(7));
  else if (u.startsWith('/node_modules/')) f = path.join(WEB, u);
  else { const rel = u === '/' ? 'index.html' : u.slice(1); f = [DATA, HAL].map(d => path.join(d, rel)).find(x => fs.existsSync(x)) || path.join(HAL, rel); }
  if (![HURUF, WEB, HAL, DATA].some(d => f.startsWith(d))) { r.writeHead(403); return r.end(); }
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(d); });
}).listen(0, '127.0.0.1');
await new Promise(r => srv.on('listening', r));
const t0 = Date.now();
const br = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new',
  args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', '--hide-scrollbars'] });
const pg = await br.newPage(); await pg.setViewport({ width: LB, height: TG, deviceScaleFactor: 1 });
pg.on('pageerror', e => { console.error('HALAMAN GALAT:', e.message); process.exitCode = 1; });
pg.on('console', m => { if (m.type() === 'error') console.error('konsol:', m.text()); });
await pg.goto(`http://127.0.0.1:${srv.address().port}/?w=${LB}&h=${TG}`);
await pg.waitForFunction('window.READY === true', { timeout: 60000 });
const DUR = await pg.evaluate('window.DUR');
const shot = async t => { await pg.evaluate(t => window.render(t), t); return pg.screenshot({ type: 'jpeg', quality: 92 }); };
if (A.includes('--still')) {
  const keluar = A[0]; fs.mkdirSync(keluar, { recursive: true });
  for (const t of op('--still').split(',').map(Number)) fs.writeFileSync(path.join(keluar, `still-${t.toFixed(1).padStart(5, '0')}.jpg`), await shot(t));
} else {
  const a = +op('--dari', 0), b = +op('--sampai', DUR), n = Math.round((b - a) * FPS);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', A[0]], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < n; i++) {
    const j = await shot(a + i / FPS);
    if (!ff.stdin.write(j)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 300 === 0) process.stdout.write(`${i}/${n} `);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
}
await br.close(); srv.close();
console.log(`\nTANGKAP selesai ${((Date.now() - t0) / 1000).toFixed(1)} dtk (${LB}×${TG})`);
