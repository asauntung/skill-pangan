"""UKIR — footage stok → cukilan kayu bergerak (dunia 06 CETAK CUKIL /pangan).
Per shot: bingkai 8 fps (ditahan) → matte sosok BiRefNet_lite → nada (CLAHE, sosok diterangkan, latar ditenggelamkan)
→ arah cukilan = tangen struktur (dihaluskan antarbingkai) → goresan putih yang lebarnya mengikuti terang, hitam utuh di bayangan
→ kontur sosok tinta hitam + halo cukilan putih → serat tinta. Hasil: tumpukan uint8 'tinta' (255 = kertas, 0 = tinta) + 'urut'
(fase goresan untuk animasi mencukil) disimpan .npz per shot.

python ukir.py <rencana.json> <keluar_dir> [--shot nama] [--skala 1]
rencana: {"shot": [{"nama", "klip", "mulai", "dur", "w", "h" (px panel @540), "x", "y", "zoom", "per" (periode goresan px)}]}"""
import sys, os, json, time, subprocess
import numpy as np, cv2, torch
FPS = 8

def jam(T, k, t0): T[k] = T.get(k, 0) + time.time() - t0

class Mesin:
    def __init__(s):
        os.environ.setdefault('HF_HUB_OFFLINE', '1')
        s.dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
        from transformers import AutoModelForImageSegmentation
        s.BR = AutoModelForImageSegmentation.from_pretrained('ZhengPeng7/BiRefNet_lite', trust_remote_code=True).eval().to(s.dev)
        if s.dev == 'mps': s.BR = s.BR.half()
        AL = os.path.expanduser('~/Video-Pamitnya/alat/informative-drawings'); sys.path.insert(0, AL)
        from model import Generator
        s.G = Generator(3, 1, 3)
        s.G.load_state_dict(torch.load(os.path.join(AL, 'checkpoints/model/opensketch_style/netG_A_latest.pth'), map_location='cpu'))
        s.G.eval().to(s.dev)
        s.MEAN = torch.tensor([0.485, 0.456, 0.406], device=s.dev).view(1, 3, 1, 1)
        s.STD = torch.tensor([0.229, 0.224, 0.225], device=s.dev).view(1, 3, 1, 1)

    @torch.no_grad()
    def matte(s, F, uk=512, b=4):
        H, W = F.shape[1:3]; out = []
        for i in range(0, len(F), b):
            x = torch.from_numpy(np.stack([cv2.resize(f[:, :, ::-1], (uk, uk)) for f in F[i:i + b]])).to(s.dev).permute(0, 3, 1, 2).float() / 255
            x = (x - s.MEAN) / s.STD
            y = s.BR(x.half() if s.dev == 'mps' else x)[-1].sigmoid().float().cpu().numpy()[:, 0]
            out += [cv2.resize(a, (W, H)) for a in y]
            if s.dev == 'mps': torch.mps.empty_cache()
        return np.stack(out)

    @torch.no_grad()
    def garis(s, F, b=4):
        out = []
        for i in range(0, len(F), b):
            x = torch.from_numpy(np.stack([f[:, :, ::-1] for f in F[i:i + b]]).copy()).to(s.dev).permute(0, 3, 1, 2).float().div(127.5).sub(1)
            out += list(s.G(x)[:, 0].clamp(0, 1).cpu().numpy())
            if s.dev == 'mps': torch.mps.empty_cache()
        return np.stack(out)

def bingkai(sh, W, H, skala=1):
    """potong sesuai rasio panel (pusat x/y, zoom) → (W*2)×(H*2) dihitung, 8 fps"""
    if sh['klip'].lower().endswith(('.jpg', '.jpeg', '.png')):
        im = cv2.imread(sh['klip']); ih, iw = im.shape[:2]
    else:
        iw, ih = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                          '-of', 'csv=p=0', sh['klip']], capture_output=True, text=True).stdout.strip().split(',')[:2])
    z = sh.get('zoom', 1.0); r = W / H
    cw = iw / z; ch = cw / r
    if ch > ih / z: ch = ih / z; cw = ch * r
    x0 = int(min(max(0, sh.get('x', 0.5) * iw - cw / 2), iw - cw)); y0 = int(min(max(0, sh.get('y', 0.5) * ih - ch / 2), ih - ch))
    OW, OH = int(W * skala), int(H * skala)
    if sh['klip'].lower().endswith(('.jpg', '.jpeg', '.png')):
        f = cv2.resize(im[y0:y0 + int(ch), x0:x0 + int(cw)], (OW, OH), interpolation=cv2.INTER_AREA)
        return np.repeat(f[None], max(1, int(round(sh.get('dur', 1) * FPS))), 0)
    vf = f'fps={FPS},crop={int(cw)}:{int(ch)}:{x0}:{y0},scale={OW}:{OH}:flags=lanczos'
    if sh.get('balik'): vf += ',hflip'
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(sh['mulai']), '-t', str(sh['dur']), '-i', sh['klip'], '-vf', vf,
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, OH, OW, 3).copy()

K_ARAH = 8
YN = None
def wajah(f):
    global YN
    if YN is None: YN = cv2.FaceDetectorYN.create(os.path.expanduser('~/Video-Pamitnya/alat/yunet/face_detection_yunet_2023mar.onnx'), '', (320, 320), 0.55)
    h, w = f.shape[:2]; YN.setInputSize((w, h)); _, d = YN.detect(f)
    return [] if d is None else [tuple(float(v) for v in r[:4]) for r in d]

def ukir(F, M, Lg, sh, seed=0):
    """F: bingkai BGR, M: matte, Lg: garis (1=kertas). → tinta uint8 (255 kertas), fase goresan float16"""
    n, H, W = F.shape[:3]
    per = sh.get('per', 5.0) * W / 500 if sh.get('per_rel') else sh.get('per', 5.0)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.random.default_rng(seed)
    gelombang = [cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), 7) * 7 for _ in range(K_ARAH)]
    TT = sh.get('tegas', 0.0)
    J = None; out, fase = [], []
    lo = np.percentile(F[..., 1], 3); hi = np.percentile(F[..., 1], 98)
    clahe = cv2.createCLAHE(sh.get('clahe', 2.2), (6, 6))
    WJ = {}
    if sh.get('wajah', True):
        for j in range(0, n, 2):
            for b in wajah(F[j]): WJ.setdefault(j, []).append(b); WJ.setdefault(j + 1, []).append(b)
    for j in range(n):
        g = cv2.cvtColor(cv2.bilateralFilter(F[j], 9, 40, 7), cv2.COLOR_BGR2GRAY).astype(np.float32)
        g = ((g - lo) / (hi - lo + 1e-3)).clip(0, 1)
        g = clahe.apply((g * 255).astype(np.uint8)).astype(np.float32) / 255
        g = g ** sh.get('gamma', 1.0)
        m = cv2.GaussianBlur(M[j], (0, 0), 1.5)
        g = g * (sh.get('latar', 0.6) + (1 - sh.get('latar', 0.6)) * m) + 0.06 * m
        # struktur (EMA antarbingkai → goresan tidak berkedip); arah hanya dipakai di dalam sosok
        gs = cv2.GaussianBlur(g, (0, 0), 3)
        gx = cv2.Sobel(gs, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(gs, cv2.CV_32F, 0, 1, ksize=5)
        Jn = np.stack([cv2.GaussianBlur(a, (0, 0), 14) for a in (gx * gx, gy * gy, gx * gy)])
        J = Jn if J is None else 0.5 * J + 0.5 * Jn
        th = 0.5 * np.arctan2(2 * J[2], J[0] - J[1])
        wfig = cv2.GaussianBlur(np.clip(m * 1.4, 0, 1), (0, 0), 4)      # sosok: goresan mengikuti bentuk; latar: mendatar
        acc = np.zeros((H, W), np.float32); ws = np.zeros((H, W), np.float32); ph_acc = np.zeros((H, W), np.float32)
        for k in range(K_ARAH):
            a = k * np.pi / K_ARAH
            wk = np.clip(np.cos(2 * (th - a)), 0, 1) ** 6 * wfig + (1 - wfig) * (1.0 if k == K_ARAH // 2 else 0.0)
            ph = (xx * np.cos(a) + yy * np.sin(a)) / per + gelombang[k] / per * 0.35
            acc += wk * (0.5 + 0.5 * np.cos(2 * np.pi * ph)); ws += wk
            ph_acc += wk * (-xx * np.sin(a) + yy * np.cos(a))      # sepanjang goresan (untuk urutan mencukil)
        st = acc / (ws + 1e-6); sepanjang = ph_acc / (ws + 1e-6)
        # nada: sosok bergradasi halus; latar disederhanakan (kabur + bertingkat) supaya cukilan latar tenang
        gb = cv2.GaussianBlur(g, (0, 0), 5); q = np.clip((gb - 0.18) / 0.7, 0, 1)
        q = np.floor(q * 3 + 0.5) / 3 * 0.85
        tone_f = np.clip((g - 0.08) / 0.84, 0, 1) ** (0.95 + TT)
        tone = tone_f * wfig + q * (1 - wfig)
        putih = (st < tone).astype(np.float32)
        putih[(g > 0.95) & (wfig > 0.5)] = 1
        # kontur & halo
        ln = (Lg[j] < sh.get('garis', 0.42)).astype(np.uint8); ln = cv2.morphologyEx(ln, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        mb = (m > 0.5).astype(np.uint8)
        tepi = cv2.morphologyEx(mb, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
        halo = (cv2.dilate(tepi, np.ones((6, 6), np.uint8)) > 0) & (mb == 0) & (cv2.dilate(tepi, np.ones((3, 3), np.uint8)) == 0)
        if sh.get('halo', True): putih[halo] = 1
        wm = np.zeros((H, W), np.uint8)
        for (bx, by, bw, bh) in WJ.get(j, []):
            cv2.ellipse(wm, (int(bx + bw / 2), int(by + bh * 0.52)), (int(bw * 0.62), int(bh * 0.66)), 0, 0, 360, 1, -1)
        if wm.any():                                     # wajah = bidang cukil rata: goresan sejajar, tanpa mata/mulut/garis dalam
            wmb = cv2.GaussianBlur(wm.astype(np.float32), (0, 0), 2) > 0.5
            mendatar = 0.5 + 0.5 * np.cos(2 * np.pi * (yy + 0.5) / per)          # wajah: goresan lurus mendatar rata (bukan pusaran)
            ln[wmb] = 0; putih[wmb] = (mendatar < 0.6)[wmb]
        putih[ln > 0] = 0; putih[tepi > 0] = 0
        # bintik kecil terisolasi dibuang (cukilan nyata tidak menyisakan remah 1 px)
        putih = cv2.medianBlur((putih * 255).astype(np.uint8), 3).astype(np.float32) / 255
        out.append((putih * 255).astype(np.uint8)); fase.append(sepanjang.astype(np.float16))
    return np.stack(out), np.stack(fase)

def main():
    A = sys.argv[1:]; renc = json.load(open(A[0])); OUT = A[1]; os.makedirs(OUT, exist_ok=True)
    pilih = A[A.index('--shot') + 1] if '--shot' in A else None
    skala = float(A[A.index('--skala') + 1]) if '--skala' in A else 1.0
    T = {}; t0 = time.time(); ms = Mesin(); jam(T, 'muat model', t0)
    for sh in renc['shot']:
        if pilih and sh['nama'] != pilih: continue
        W, H = sh['w'], sh['h']
        t0 = time.time(); F = bingkai(sh, W, H, skala); jam(T, 'bingkai', t0)
        t0 = time.time(); M = ms.matte(F); jam(T, 'matte', t0)
        # informative-drawings butuh sisi kelipatan 4
        t0 = time.time()
        H4, W4 = (F.shape[1] // 4) * 4, (F.shape[2] // 4) * 4
        Lg = ms.garis(np.ascontiguousarray(F[:, :H4, :W4])); Lg = np.stack([cv2.resize(l, (F.shape[2], F.shape[1])) for l in Lg])
        jam(T, 'garis', t0)
        t0 = time.time(); tinta, fase = ukir(F, M, Lg, sh, seed=hash(sh['nama']) % 1000); jam(T, 'ukir', t0)
        np.savez_compressed(os.path.join(OUT, sh['nama'] + '.npz'), tinta=tinta, fase=fase, fps=FPS, m=(M * 255).astype(np.uint8))
        print(sh['nama'], tinta.shape, flush=True)
    print(json.dumps({k: round(v, 1) for k, v in T.items()}))

if __name__ == '__main__':
    main()
