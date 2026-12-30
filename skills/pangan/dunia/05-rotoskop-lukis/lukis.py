"""LUKIS — footage stok → lukisan bergerak (rotoskop dokumenter) untuk dunia ROTOSKOP LUKIS /pangan.
Per shot: bingkai 12 fps (gerak "on twos") → matte sosok BiRefNet_lite (MIT) → palet hangat-redup DIKUNCI per shot (k-means OpenCV)
→ bidang warna datar (bilateral + kuantisasi + bersih bintik) → garis tinta informative-drawings (MIT) → wajah disederhanakan (bidang
warna tanpa detail) → latar dilukis SEKALI bila kamera diam (median bingkai tanpa sosok), per bingkai bila kamera bergerak → satu aksen
merah untuk benda kunci (rentang warna benda di footage). Footage tidak pernah tampil mentah.

python lukis.py <rencana.json> <keluar_dir> [--lebar 540] [--shot n]
rencana.json: {"shot": [{"klip": path, "mulai": dtk_klip, "dur": dtk, "x": 0..1 (pusat potong 9:16), "zoom": 1.0, "latar": "diam|gerak",
               "aksen": {"h": [lo, hi], "s": 0.25, "v": 0.2} | null, "wajah": true, "k": 8}]}
Keluar: <keluar_dir>/<nn>.mp4 (12 fps, ditahan) + waktu tiap tahap."""
import sys, os, json, time, subprocess
import numpy as np, cv2, torch
A = sys.argv[1:]; RENC, OUT = A[0], A[1]
op = lambda n, d: A[A.index(n) + 1] if n in A else d
LB = int(op('--lebar', 540)); TG = LB * 16 // 9; FPS = 12
os.makedirs(OUT, exist_ok=True)
dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
T = {}
def jam(k, t0): T[k] = T.get(k, 0) + time.time() - t0

# ---------- model ----------
t0 = time.time()
os.environ.setdefault('HF_HUB_OFFLINE', '1')
from transformers import AutoModelForImageSegmentation
BR = AutoModelForImageSegmentation.from_pretrained('ZhengPeng7/BiRefNet_lite', trust_remote_code=True).eval().to(dev)
if dev == 'mps': BR = BR.half()
AL = os.path.expanduser('~/Video-Pamitnya/alat/informative-drawings'); sys.path.insert(0, AL)
from model import Generator
G = Generator(3, 1, 3); G.load_state_dict(torch.load(os.path.join(AL, 'checkpoints/model/opensketch_style/netG_A_latest.pth'), map_location='cpu')); G.eval().to(dev)
jam('muat model', t0)
MEAN = torch.tensor([0.485, 0.456, 0.406], device=dev).view(1, 3, 1, 1); STD = torch.tensor([0.229, 0.224, 0.225], device=dev).view(1, 3, 1, 1)

def bingkai(s):
    """potong 9:16 (pusat x, zoom) → LB×TG, 12 fps"""
    w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', s['klip']],
                                  capture_output=True, text=True).stdout.strip().split(',')[:2])
    z = s.get('zoom', 1.0)
    ch = h / z; cw = min(w, ch * 9 / 16); ch = cw * 16 / 9
    cx = s.get('x', 0.5) * w; x0 = int(min(max(0, cx - cw / 2), w - cw)); y0 = int((h - ch) * s.get('y', 0.5))
    vf = f'fps={FPS},crop={int(cw)}:{int(ch)}:{x0}:{y0},scale={LB}:{TG}:flags=lanczos'
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(s['mulai']), '-t', str(s['dur']), '-i', s['klip'], '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                       capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, TG, LB, 3).copy()

@torch.no_grad()
def matte(F, uk=512, batch=4):
    out = []
    for i in range(0, len(F), batch):
        x = torch.from_numpy(np.stack([cv2.resize(f[:, :, ::-1], (uk, uk)) for f in F[i:i + batch]])).to(dev).permute(0, 3, 1, 2).float() / 255
        x = ((x - MEAN) / STD).half() if dev == 'mps' else (x - MEAN) / STD
        y = BR(x)[-1].sigmoid().float().cpu().numpy()[:, 0]
        out += [cv2.resize(a, (LB, TG)) for a in y]
        del x
        if dev == 'mps': torch.mps.empty_cache()
    return np.stack(out)

@torch.no_grad()
def garis(F, batch=4):
    out = []
    for i in range(0, len(F), batch):
        x = torch.from_numpy(np.stack([f[:, :, ::-1] for f in F[i:i + batch]]).copy()).to(dev).permute(0, 3, 1, 2).float().div(127.5).sub(1)
        out += list(G(x)[:, 0].clamp(0, 1).cpu().numpy())
        if dev == 'mps': torch.mps.empty_cache()
    return np.stack(out)

def palet(F, k, M=None):
    """k-means Lab atas sampel bingkai → palet DIKUNCI per shot, digeser hangat-redup"""
    idx = np.linspace(0, len(F) - 1, min(6, len(F))).astype(int)
    px = np.concatenate([cv2.cvtColor(cv2.bilateralFilter(F[i], 9, 40, 7), cv2.COLOR_BGR2Lab).reshape(-1, 3)[::23] for i in idx]).astype(np.float32)
    _, lab, cen = cv2.kmeans(px, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 3, cv2.KMEANS_PP_CENTERS)
    bgr = cv2.cvtColor(cen.reshape(1, -1, 3).astype(np.uint8), cv2.COLOR_Lab2BGR).reshape(-1, 3)
    hsv = cv2.cvtColor(bgr.reshape(1, -1, 3), cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(np.float32)
    hsv[:, 1] *= 0.62                                                    # redup
    hsv[:, 0] = np.where(hsv[:, 1] > 25, hsv[:, 0] * 0.85 + 12 * 0.15, hsv[:, 0])   # tarik ke jingga hangat
    hsv[:, 2] = 26 + hsv[:, 2] * 0.84                                    # hitam diangkat, putih kertas
    warm = cv2.cvtColor(hsv.clip(0, 255).astype(np.uint8).reshape(1, -1, 3), cv2.COLOR_HSV2BGR).reshape(-1, 3)
    warm = (warm.astype(np.float32) * np.array([0.93, 0.98, 1.04])).clip(0, 255)   # sedikit krem
    return cen.astype(np.float32), warm.astype(np.uint8)

def kuantisasi(f, cen, warm):
    b = cv2.bilateralFilter(cv2.bilateralFilter(f, 9, 45, 7), 9, 30, 5)
    lab = cv2.cvtColor(b, cv2.COLOR_BGR2Lab).reshape(-1, 1, 3).astype(np.float32)
    i = np.argmin(((lab - cen[None]) ** 2).sum(-1), 1).astype(np.uint8).reshape(f.shape[:2])
    i = cv2.medianBlur(cv2.medianBlur(i, 9), 5)
    return i

AKSEN = np.array([42, 48, 179], np.uint8)        # #b3302a (BGR)
TINTA = np.array([30, 34, 37], np.float32)      # #25221e
KERTAS = None
def kertas():
    global KERTAS
    if KERTAS is None:
        r = np.random.default_rng(3); n = cv2.resize(r.random((TG // 8, LB // 8)).astype(np.float32), (LB, TG), interpolation=cv2.INTER_CUBIC)
        n2 = cv2.GaussianBlur(r.random((TG, LB)).astype(np.float32), (0, 0), 0.8)
        KERTAS = (0.965 + 0.05 * n + 0.025 * (n2 - 0.5))[..., None]
    return KERTAS

YN = cv2.FaceDetectorYN.create(os.path.expanduser('~/Video-Pamitnya/alat/yunet/face_detection_yunet_2023mar.onnx'), '', (LB, TG), 0.6)
def cari_wajah(f):
    """YuNet (opencv_zoo, MIT): kotak wajah depan/samping"""
    YN.setInputSize((LB, TG)); _, d = YN.detect(f)
    return [] if d is None else [tuple(int(v) for v in r[:4]) for r in d]

REF, KULIT = {}, {}
def poli(kf, t):
    """kf = [[t, [[x,y],…]], …] (x,y pecahan bingkai); interpolasi linear antarkunci; None di luar rentang"""
    if not kf or t < kf[0][0] - 0.05 or t > kf[-1][0] + 0.05: return None
    for (ta, pa), (tb, pb) in zip(kf, kf[1:] + [kf[-1]]):
        if ta - 0.05 <= t <= tb + 1e-6 or tb == ta:
            u = 0 if tb == ta else min(1, max(0, (t - ta) / (tb - ta)))
            return np.array(pa, np.float32) * (1 - u) + np.array(pb, np.float32) * u
    return np.array(kf[-1][1], np.float32)
def lukis_shot(n, s):
    t0 = time.time(); F = bingkai(s); jam('bingkai', t0)
    t0 = time.time(); M = matte(F); jam('matte BiRefNet', t0)
    t0 = time.time(); Lg = garis(F); jam('garis', t0)
    t0 = time.time()
    cen, warm = palet(F, s.get('k', 8))
    ak = s.get('aksen')
    if ak:
        fj = F[min(len(F) - 1, int(ak.get('t', 0) * FPS))]; x_, y_ = int(ak['xy'][0] * LB), int(ak['xy'][1] * TG)
        lab0 = cv2.cvtColor(cv2.bilateralFilter(fj, 9, 40, 7), cv2.COLOR_BGR2Lab)
        REF[n] = lab0[y_ - 4:y_ + 5, x_ - 4:x_ + 5].reshape(-1, 3).mean(0).astype(np.float32)
        if ak.get('kulit'):
            fk = F[min(len(F) - 1, int(ak.get('kulit_t', ak.get('t', 0)) * FPS))]; labk = cv2.cvtColor(cv2.bilateralFilter(fk, 9, 40, 7), cv2.COLOR_BGR2Lab)
            kx, ky = int(ak['kulit'][0] * LB), int(ak['kulit'][1] * TG); KULIT[n] = labk[ky - 4:ky + 5, kx - 4:kx + 5].reshape(-1, 3).mean(0).astype(np.float32)
    # latar: diam = dilukis sekali (median bingkai di luar sosok); gerak = per bingkai
    if s.get('latar', 'diam') == 'diam':
        w = (M < 0.15).astype(np.float32)[..., None]
        num = (F.astype(np.float32) * w).sum(0); den = w.sum(0)
        plate = (num / np.maximum(den, 1e-3)).astype(np.uint8)
        lubang = (den[..., 0] < 0.5).astype(np.uint8) * 255
        if lubang.any(): plate = cv2.inpaint(plate, lubang, 9, cv2.INPAINT_TELEA)
        pl_i = kuantisasi(plate, cen, warm); pl_g = garis(plate[None])[0]
    wajah = []
    if s.get('wajah', True):
        for j in range(0, len(F), 3):
            for (x, y, w_, h_) in cari_wajah(F[j]): wajah.append((j, x, y, w_, h_))
    keluar = []
    for j, f in enumerate(F):
        a = cv2.GaussianBlur(M[j], (0, 0), 1.2)[..., None]
        fi = kuantisasi(f, cen, warm); fg = warm[fi].astype(np.float32); lg = Lg[j].copy()
        if ak:                                                   # benda kunci → aksen merah. Rotoskop sungguhan: POLIGON benda per bingkai
            lab = cv2.cvtColor(cv2.bilateralFilter(f, 9, 40, 7), cv2.COLOR_BGR2Lab).astype(np.float32)   # kunci (diinterpolasi),
            d = np.sqrt(((lab - REF[n]) ** 2).sum(-1))                                                    # jari di atasnya dipisah:
            mk = np.zeros((TG, LB), np.uint8)                                                            # lebih dekat warna kulit
            pol = poli(ak.get('poli'), j / FPS)                                                          # daripada warna benda
            if pol is not None: cv2.fillPoly(mk, [(pol * [LB, TG]).astype(np.int32)], 255)
            if n in KULIT:
                dk = np.sqrt(((lab - KULIT[n]) ** 2).sum(-1))
                mk[dk < d * ak.get('rasio', 0.9)] = 0
            mk = cv2.medianBlur(cv2.morphologyEx(mk, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), 9)
            terang = fg.mean(-1, keepdims=True) / 255
            fg = np.where(mk[..., None] > 0, AKSEN.astype(np.float32) * (0.78 + 0.3 * terang), fg)
        if s.get('latar', 'diam') == 'diam':
            bg = warm[pl_i].astype(np.float32); bl = pl_g
        else:
            bg = fg; bl = lg
        img = bg * (1 - a) + fg * a
        ln = bl * (1 - a[..., 0]) + lg * a[..., 0]
        # wajah: bidang warna rata tanpa garis rinci (garis tepi tetap)
        for (jj, x, y, w_, h_) in wajah:
            if abs(jj - j) > 3: continue
            m_ = np.zeros((TG, LB), np.uint8)
            cv2.ellipse(m_, (x + w_ // 2, y + h_ // 2 + h_ // 12), (int(w_ * 0.40), int(h_ * 0.50)), 0, 0, 360, 1, -1)
            rata = cv2.medianBlur(img.clip(0, 255).astype(np.uint8), 2 * (w_ // 6) + 1).astype(np.float32)   # 2–3 bidang besar
            img = np.where(m_[..., None] > 0, rata, img)
            ln = np.where(m_ > 0, np.maximum(ln, 0.97), ln)       # tanpa mata/mulut; kontur kepala tetap dari matte
        tinta = np.clip((0.62 - ln) * 3.2, 0, 1)                 # garis dalam: hanya goresan tegas (arsir tipis dibuang)
        kon = cv2.morphologyEx((M[j] > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)
        tinta = np.maximum(tinta * 0.85, cv2.GaussianBlur(kon, (0, 0), 0.7) * 0.95)[..., None]   # kontur sosok tegas
        img = img * (1 - tinta) + TINTA * tinta
        img = (img * kertas()).clip(0, 255).astype(np.uint8)
        keluar.append(img)
    jam('lukis', t0)
    t0 = time.time()
    p = os.path.join(OUT, f'{n:02d}.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{LB}x{TG}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', p], stdin=subprocess.PIPE)
    ff.stdin.write(np.stack(keluar).tobytes()); ff.stdin.close(); ff.wait(); jam('tulis', t0)
    sys.path.insert(0, os.path.expanduser('~/.claude/skills/pangan/dunia')); import cap; cap.tulis(p, 'rotoskop', 'lukis.py')
    return p, len(F)

R = json.load(open(RENC)); t_all = time.time(); nb = 0
pilih = [int(x) for x in op('--shot', '').split(',') if x] or range(len(R['shot']))
for n in pilih:
    p, k = lukis_shot(n, R['shot'][n]); nb += k; print('shot', n, k, 'bingkai →', p, flush=True)
print(json.dumps({'bingkai': nb, 'total_dtk': round(time.time() - t_all, 1), **{k: round(v, 1) for k, v in T.items()}}))
