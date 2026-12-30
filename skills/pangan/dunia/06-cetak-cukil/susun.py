"""SUSUN — lembar cetak cukil (dunia 06 CETAK CUKIL /pangan): panel-panel balok cukil di satu kertas.
Setiap isi panel: GULUNG (rol tinta hitam menyapu → balok hitam utuh, menutup isi lama) → UKIR (goresan putih tercukil memanjang
sampai gambar utuh) → gambar bergerak 8 fps ditahan. MERAH = balok kedua (tinta merah) dicetak di bawah: bidang putih jadi merah.
KIKIS = isi dicukil habis (balok kosong). Teks = huruf yang dicukil (plat nama) atau dicetak (cap angka).

python susun.py <adegan.json> <dir_npz> <keluar.mp4> [--still t,t,… --keluar-still dir]"""
import sys, os, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

A = sys.argv[1:]; AD = json.load(open(A[0])); NPZ = A[1]; KELUAR = A[2]
W, H, FPS = 540, 960, 30
D0, D1 = AD['dari'], AD['sampai']
HUR = os.path.expanduser('~/.claude/skills/pangan/hf/huruf/')
KERTAS = np.array([0.914, 0.886, 0.827], np.float32)[::-1]      # krem (BGR)
TINTA = np.array([0.090, 0.082, 0.078], np.float32)[::-1]
MERAH = np.array([0.690, 0.196, 0.165], np.float32)[::-1]       # #b0322a

rng = np.random.default_rng(6)
def _n(sig, s=1.0):
    return cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), sig) * s
serat = 1 + _n(0.7, 0.9) * 0.03 + _n(14, 6) * 0.01                # serat kertas
bercak = np.clip(0.94 + _n(3, 3) * 0.05 + _n(20, 8) * 0.03, 0.80, 1.0)   # tinta tidak rata
bintik = (_n(0.9, 1) > 0.11 * 7.2).astype(np.float32)               # kertas tembus di bidang hitam luas (jarang)

def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

# ---------- sumber isi ----------
CACHE = {}
def shot(n):
    if n not in CACHE:
        z = np.load(os.path.join(NPZ, n + '.npz'))
        tinta = z['tinta']; fase = z['fase'].astype(np.float32)
        CACHE[n] = (tinta, fase, int(z['fps']))
    return CACHE[n]

def teks_img(t, w, h):
    """huruf cukil: balik=True → huruf putih tercukil di plat hitam; False → huruf tinta di kertas (cap)"""
    im = Image.new('L', (w * 2, h * 2), 0 if t.get('balik', True) else 255); d = ImageDraw.Draw(im)
    y = int(t.get('y', 0.18) * h * 2)
    for baris in t['baris']:
        f = ImageFont.truetype(HUR + baris.get('huruf', 'PlusJakartaSans-ExtraBold.ttf'), int(baris['px'] * 2))
        tx = baris['isi']; bw = d.textlength(tx, font=f)
        x = (w * 2 - bw) / 2 if t.get('tengah', True) else int(t.get('x', 0.05) * w * 2)
        d.text((x, y), tx, font=f, fill=255 if t.get('balik', True) else 0); y += int(baris['px'] * 2 * baris.get('jarak', 1.25))
    a = np.asarray(im).astype(np.float32) / 255
    a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    a = (a + cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 1.2) * 0.25 > 0.5).astype(np.float32)  # tepi cukilan kasar
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return (a * 255).astype(np.uint8), (xx + yy * 0.15)

def sumber(isi, t):
    """→ (tinta 0..1 [1 = kertas], fase sepanjang goresan) untuk detik t"""
    x, y, w, h = isi['kotak']
    if 'shot' in isi:
        tinta, fase, fps = shot(isi['shot'])
        mulai = isi['t0'] + isi.get('gulung', 0.35)
        j = int((t - mulai + isi.get('off', 0)) * fps)
        if isi.get('tahan_awal') is not None and t < isi['tahan_awal']: j = 0
        j = min(max(j, 0), len(tinta) - 1)
        im = tinta[j].astype(np.float32) / 255; fs = fase[min(j, len(fase) - 1)]
        if im.shape != (h, w): im = cv2.resize(im, (w, h)); fs = cv2.resize(fs, (w, h))
        return im, fs
    if 'teks' in isi:
        k = ('teks', isi['id'])
        if k not in CACHE: CACHE[k] = teks_img(isi['teks'], w, h)
        a, fs = CACHE[k]; return a.astype(np.float32) / 255, fs
    raise ValueError(isi)

def medan_ukir(fs, w, h, seed):
    """urutan mencukil: alur demi alur (baris 5 px), tiap alur memanjang dari kiri dengan awal acak → bekas pahat, bukan sapuan"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.random.default_rng(seed)
    alur = (yy // 5).astype(int); acak = r.random(alur.max() + 1)[alur]
    n = cv2.resize(r.random((max(2, h // 40), max(2, w // 40))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    m = 0.52 * (xx / w) + 0.33 * acak + 0.15 * n
    return (m - m.min()) / (np.ptp(m) + 1e-3)

ISI = sorted(AD['isi'], key=lambda i: i['t0'])
for i, s in enumerate(ISI): s.setdefault('id', f'i{i}')
MEDAN = {}

def panel(isi, t):
    """keadaan satu isi pada t → (hitam 0..1, merah 0..1) dalam kotaknya; None bila belum mulai"""
    x, y, w, h = isi['kotak']
    g = isi.get('gulung', 0.35); u = isi.get('ukir', 0.9)
    if t < isi['t0']: return None
    im, fs = sumber(isi, t)
    hitam = 1 - im
    if isi.get('cetak') == 'tinta':                       # huruf/cap tinta di kertas: dicetak seketika (tanpa balok hitam)
        mr = hitam * (1 if isi.get('warna') == 'merah' else 0); hk = hitam * (0 if isi.get('warna') == 'merah' else 1)
        return hk, mr, None
    if isi['id'] not in MEDAN: MEDAN[isi['id']] = medan_ukir(fs, w, h, len(MEDAN))
    md = MEDAN[isi['id']]
    p = ease((t - isi['t0'] - g) / u) if u > 0 else 1
    ukiran = 1 - (md < p * 1.02).astype(np.float32) * (1 - hitam)        # yang sudah dicukil = sesuai gambar, sisanya hitam utuh
    if isi.get('bingkai', True):                                         # tepi balok (ikut dicukil habis bila dikikis)
        b = 4; ukiran[:b] = 1; ukiran[-b:] = 1; ukiran[:, :b] = 1; ukiran[:, -b:] = 1
    merah = np.zeros_like(hitam)
    if isi.get('merah') is not None:                                     # balok kedua: bidang putih → merah, disapu rol
        q = ease((t - isi['merah']) / 0.45)
        yy = np.linspace(0, 1, h)[:, None]
        merah = (1 - ukiran) * (yy < q * 1.05)
    if isi.get('kikis') is not None:                                     # dicukil habis
        tk, dk = isi['kikis']; q = ease((t - tk) / dk)
        habis = (md < q * 1.02).astype(np.float32)
        ukiran = ukiran * (1 - habis); merah = merah * (1 - habis)
    return ukiran, merah, (g, p)

def gulung_band(t, t0, g, h):
    """baris yang sudah dilewati rol (0..h)"""
    return int(h * ease((t - t0) / g)) if g > 0 else h

def bingkai(t):
    K = np.zeros((H, W), np.float32); R = np.zeros((H, W), np.float32)
    per_kotak = {}
    for s in ISI:
        if s['t0'] <= t and t < s.get('sampai', 1e9): per_kotak.setdefault(tuple(s['kotak']), []).append(s)
    # kotak yang ditimpa kotak lain yang LEBIH baru (tata letak berganti): yang lama dibuang
    aktif = []
    for kt, daftar in per_kotak.items():
        aktif.append((max(d['t0'] for d in daftar), kt, daftar))
    aktif.sort()
    for _, kt, daftar in aktif:
        x, y, w, h = kt
        cur = daftar[-1]; prev = daftar[-2] if len(daftar) > 1 else None
        hk, mr, st = panel(cur, t)
        if st is None:                                                  # tinta langsung (cap)
            K[y:y + h, x:x + w] = np.maximum(K[y:y + h, x:x + w], hk); R[y:y + h, x:x + w] = np.maximum(R[y:y + h, x:x + w], mr); continue
        g = cur.get('gulung', 0.35); rb = gulung_band(t, cur['t0'], g, h)
        if t < cur['t0'] + g:                                           # rol menyapu: di atas pita = hitam utuh, di bawah = isi lama / kosong
            blk = np.zeros((h, w), np.float32); blk[:rb] = 1
            red = np.zeros((h, w), np.float32)
            if prev is not None and not cur.get('bawah'):
                ph, pr, _ = panel(prev, t); blk[rb:] = ph[rb:]; red[rb:] = pr[rb:]
            elif cur.get('bawah'):                                      # tata letak berganti: rol menyapu di atas isi lama kotak lain
                PH = np.zeros((H, W), np.float32); PR = np.zeros((H, W), np.float32)
                for bid in ([cur['bawah']] if isinstance(cur['bawah'], str) else cur['bawah']):
                    lama = next(s_ for s_ in ISI if s_['id'] == bid); lx, ly, lw, lh = lama['kotak']
                    ph, pr, _ = panel(lama, t)
                    if lama.get('bingkai', True): ph = ph.copy(); ph[:4] = 1; ph[-4:] = 1; ph[:, :4] = 1; ph[:, -4:] = 1
                    PH[ly:ly + lh, lx:lx + lw] = np.maximum(PH[ly:ly + lh, lx:lx + lw], ph); PR[ly:ly + lh, lx:lx + lw] = pr
                blk[rb:] = PH[y + rb:y + h, x:x + w]; red[rb:] = PR[y + rb:y + h, x:x + w]
            hk, mr = blk, red
        K[y:y + h, x:x + w] = hk; R[y:y + h, x:x + w] = mr
        if cur.get('sela'): K[max(0, y - 8):y, x:x + w] = 0; R[max(0, y - 8):y, x:x + w] = 0   # sela kertas di atas panel yang menumpang
    # cetak: merah dulu (bergeser 1 px, salah daftar), lalu hitam
    R = np.roll(np.roll(R, 1, 0), -1, 1)
    k = np.clip(K * bercak * (1 - 0.6 * bintik * (K > 0.99)), 0, 1)[..., None]
    r = np.clip(R * (bercak * 0.95), 0, 1)[..., None] * (1 - k)
    img = KERTAS * serat[..., None]
    img = img * (1 - r) + MERAH * r * serat[..., None]
    img = img * (1 - k) + TINTA * k
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)

if '--still' in A:
    od = A[A.index('--keluar-still') + 1] if '--keluar-still' in A else os.path.dirname(KELUAR); os.makedirs(od, exist_ok=True)
    for ts in A[A.index('--still') + 1].split(','):
        cv2.imwrite(os.path.join(od, f'still-{float(ts):06.2f}.png'), bingkai(float(ts)))
    sys.exit()
os.makedirs(os.path.dirname(os.path.abspath(KELUAR)), exist_ok=True)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', KELUAR], stdin=subprocess.PIPE)
n = int((D1 - D0) * FPS)
for i in range(n):
    p.stdin.write(bingkai(D0 + i / FPS).tobytes())
p.stdin.close(); p.wait()
sys.path.insert(0, os.path.expanduser('~/.claude/skills/pangan/dunia')); import cap; cap.tulis(KELUAR, 'cukil', 'susun.py')
print(json.dumps({'keluar': KELUAR, 'bingkai': n}))
