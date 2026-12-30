"""MURAL — dunia 08 MURAL TEMBOK /pangan: animasi stop-motion cat semprot di tembok semen nyata, matahari siang.
  siapkan <rencana.json> <dir_npz> [--shot nama]   footage/foto → label cat per bingkai 8 fps (0 kosong, 1 hitam, 2 abu, 3 putih)
  susun   <adegan.json> <dir_npz> <keluar.mp4> [--still t,t,… --keluar-still dir]
Sosok dicat ulang tiap bingkai (8 fps, stop-motion); bingkai lama ditutup kapur → jejak kapur + bayang cat lama (palimpsest).
Nama/angka/jeruji = stensil: karton ditempel, disemprot, dicabut, cat menetes. Hapus = rol kapur. Kamera = foto stop-motion:
geser sepanjang tembok di 8 fps, getar tripod ±1 px, kedip eksposur. Cahaya: matahari menyamping dari kiri atas (peta normal
tekstur CC0 Poly Haven), bayangan atap + kabel listrik."""
import sys, os, json, subprocess, math
import numpy as np, cv2
W, H, FPS, FPS_CAT = 540, 960, 30, 8
CUKIL = os.path.expanduser('~/.claude/skills/pangan/dunia/06-cetak-cukil')
HUR = os.path.expanduser('~/.claude/skills/pangan/hf/huruf/')
WARNA = {1: (0.115, 0.110, 0.105), 2: (0.40, 0.39, 0.37), 3: (0.93, 0.915, 0.88), 'merah': (0.70, 0.19, 0.16)}

# ---------------- siapkan ----------------
YN = None
def wajah(f):
    global YN
    if YN is None:
        YN = cv2.FaceDetectorYN.create(os.path.expanduser('~/Video-Pamitnya/alat/yunet/face_detection_yunet_2023mar.onnx'), '', (320, 320), 0.55)
    h, w = f.shape[:2]; YN.setInputSize((w, h)); _, d = YN.detect(f)
    return [] if d is None else [tuple(float(v) for v in r[:4]) for r in d]

def siapkan(A):
    sys.path.insert(0, CUKIL)
    import ukir
    ukir.FPS = FPS_CAT
    renc = json.load(open(A[0])); OUT = A[1]; os.makedirs(OUT, exist_ok=True)
    pilih = A[A.index('--shot') + 1] if '--shot' in A else None
    ms = ukir.Mesin()
    for sh in renc['shot']:
        if pilih and sh['nama'] != pilih: continue
        w, h = sh['w'], sh['h']
        F = ukir.bingkai(sh, w, h, skala=sh.get('skala_hitung', 1))
        F = np.stack([cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA) for f in F]) if F.shape[2] != w else F
        M = ms.matte(F) if sh.get('sosok', True) else np.ones(F.shape[:3], np.float32)
        gs = sh.get('garis_skala', 1)                          # garis dihitung di resolusi lebih tinggi → lebih rinci & tipis
        F2 = F if gs == 1 else ukir.bingkai(sh, w, h, skala=gs)
        H4, W4 = max(8, (F2.shape[1] // 4) * 4), max(8, (F2.shape[2] // 4) * 4)
        Fg = F2 if (H4, W4) == F2.shape[1:3] else np.stack([cv2.resize(f, (W4, H4)) for f in F2])
        Lg = ms.garis(np.ascontiguousarray(Fg))
        if gs == 1: Lg = np.stack([cv2.resize(l, (w, h)) for l in Lg])
        else:                                                   # ambang di resolusi tinggi, lalu perkecil sebagai cakupan tinta
            gk = sh.get('garis', 0.96)                      # sketsa tipis-pucat: kegelapan garis → cakupan tinta, lalu perkecil
            Lg = np.stack([1 - np.clip(cv2.resize(np.clip((gk - l) / 0.3, 0, 1), (w, h), interpolation=cv2.INTER_AREA) * 3.0, 0, 1) for l in Lg])
            sh = dict(sh, garis=0.5)
        lab = cat(F, M, Lg, sh)
        np.savez_compressed(os.path.join(OUT, sh['nama'] + '.npz'), lab=lab, fps=FPS_CAT)
        print(sh['nama'], lab.shape, flush=True)

def cat(F, M, Lg, sh):
    """→ lab (n,h,w) uint8: 0 tembok, 1 hitam, 2 abu, 3 putih. Ambang nada DIKUNCI per shot (tidak berkedip)."""
    n, h, w = F.shape[:3]
    clahe = cv2.createCLAHE(sh.get('clahe', 2.5), (6, 6))
    G = []
    for j in range(n):
        g = cv2.cvtColor(cv2.bilateralFilter(F[j], 9, 50, 9), cv2.COLOR_BGR2GRAY)
        g = clahe.apply(g).astype(np.float32) / 255
        G.append(g ** sh.get('gamma', 1.0))
    G = np.stack(G)
    rng = np.random.default_rng(len(sh['nama']) * 7)
    if sh.get('sosok', True):
        mk = M > 0.5
    else:                                                       # panel tanpa sosok: tepi cat tidak rata (bidang disemprot)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.minimum.reduce([xx, w - 1 - xx, yy, h - 1 - yy])
        tepi = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 6) * 9
        mk = np.repeat(((d + tepi) > 10)[None], n, 0)
    isi = G[mk] if mk.any() else G.ravel()
    p1, p2 = np.percentile(isi, sh.get('p', [33, 72]))
    out = []
    for j in range(n):
        g = cv2.GaussianBlur(G[j], (0, 0), 1.2)
        lab = np.where(g <= p1, 1, np.where(g <= p2, 2, 3)).astype(np.uint8)
        if sh.get('nada') == 'panel':                         # panel tanpa sosok: bidang putih dasar + garis hitam tebal + bayangan
            q1, q2 = np.percentile(isi, sh.get('p_panel', [14, 38]))
            lab = np.where(g <= q1, 1, np.where(g <= q2, 2, 3)).astype(np.uint8)
        if sh.get('nada') == 'siluet': lab[lab > 1] = 0           # siluet: hanya bagian gelap yang dicat (kerumunan senja)
        lab = cv2.medianBlur(lab, 5)
        m = mk[j].astype(np.uint8)
        if sh.get('sosok', True):
            m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        ln = (Lg[j] < sh.get('garis', 0.45)).astype(np.uint8)
        halus = sh.get('garis_skala', 1) > 1                # garis resolusi tinggi sudah bersih: jangan dibuka (jadi putus-putus)
        if not halus: ln = cv2.morphologyEx(ln, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        nn, cc, st, _ = cv2.connectedComponentsWithStats(ln, 8)
        ln[np.isin(cc, np.where(st[:, cv2.CC_STAT_AREA] < sh.get('min_garis', 6 if halus else 18))[0])] = 0
        if sh.get('wajah', True):
            for (bx, by, bw, bh) in wajah(F[j]):
                wm = np.zeros((h, w), np.uint8)
                cv2.ellipse(wm, (int(bx + bw / 2), int(by + bh * 0.58)), (int(bw * 0.48), int(bh * 0.52)), 0, 0, 360, 1, -1)
                wb = (wm > 0) & (m > 0)
                ln[wb] = 0
                lab[wb] = 3 if np.median(G[j][wb]) > p1 else 2      # wajah = bidang rata tanpa mata/mulut
        if sh.get('tebal'): ln = cv2.dilate(ln, np.ones((2, 2), np.uint8))
        lab[ln > 0] = 1
        if sh.get('sosok', True):
            tepi = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
            lab[tepi > 0] = 1
        lab[m == 0] = 0
        out.append(lab)
    return np.stack(out)

# ---------------- susun ----------------
def ease(u): u = min(1.0, max(0.0, u)); return 8 * u ** 4 if u < 0.5 else 1 - 8 * (1 - u) ** 4      # QUART in-out

def tembok(AD, WW):
    """albedo (H,WW,3) + cahaya (H,WW,3): plester semen + noda lumut, plin, trotoar; matahari dari kiri atas"""
    T = AD['tembok']
    def baca(p, sk):
        im = cv2.imread(p, cv2.IMREAD_COLOR).astype(np.float32) / 255
        s = int(im.shape[1] * sk); return cv2.resize(im, (s, s), interpolation=cv2.INTER_AREA)
    sk = T.get('skala', 1.15)
    D, N, N2 = baca(T['diff'], sk), baca(T['nor'], sk), baca(T['noda'], sk)
    def bentang(im, geser=0):                          # dua ubin dengan sambungan lunak, potong ke H×WW
        s = im.shape[1]; ov = 320
        out = np.zeros((H, WW, 3), np.float32); wsum = np.zeros((H, WW, 1), np.float32)
        x = -geser
        while x < WW:
            a = max(0, x); b = min(WW, x + s)
            if b > a:
                wt = np.ones(b - a, np.float32)
                r = np.arange(a, b) - x
                wt = np.minimum(wt, np.clip(r / ov, 0.02, 1)); wt = np.minimum(wt, np.clip((s - r) / ov, 0.02, 1))
                out[:, a:b] += im[:H, r] * wt[None, :, None]; wsum[:, a:b, 0] += wt[None]
            x += s - ov
        return out / np.maximum(wsum, 1e-3)
    dif = bentang(D)[..., ::-1]; nor = bentang(N)[..., ::-1]; noda = bentang(N2, 700)[..., ::-1]
    nd = noda / (cv2.GaussianBlur(noda, (0, 0), 60) + 1e-3)
    alb = dif * (1 + T.get('noda_kuat', 0.55) * (np.clip(nd, 0.3, 1.6) - 1))
    alb = alb * T.get('terang', 1.18)
    rng = np.random.default_rng(3)
    yy, xx = np.mgrid[0:H, 0:WW].astype(np.float32)
    lantai = T.get('lantai', 872)
    # plin kotor (cipratan hujan) + kontak tanah
    pl = cv2.GaussianBlur(rng.standard_normal((1, WW)).astype(np.float32), (0, 0), 9)[0] * 10
    plin = np.clip((yy - (lantai - 46 + pl[None])) / 14, 0, 1)
    alb *= (1 - 0.22 * plin)[..., None]
    # trotoar: noda semen digelapkan + dipipihkan
    tr = cv2.resize(noda[:200], (WW, H - lantai)) * 0.62
    alb[lantai:] = tr * np.array([0.95, 0.97, 1.0])
    alb = np.clip(alb, 0, 1)
    # cahaya: normal GL (y ke atas). Matahari kiri atas, menyamping
    n = nor * 2 - 1; n[..., 1] *= 1
    L = np.array(T.get('matahari', [-0.62, 0.50, 0.60]), np.float32); L /= np.linalg.norm(L)
    nb = n / (np.linalg.norm(n, axis=2, keepdims=True) + 1e-6)
    dif_l = np.clip((nb[..., 0] * L[0] + nb[..., 1] * L[1] + nb[..., 2] * L[2]) / L[2], 0, 2)
    kuat = T.get('relief', 1.6)
    sun = 1 + (dif_l - 1) * kuat
    # bayangan atap (diagonal lunak di atas) + dua kabel listrik (lengkung rantai)
    bay = np.zeros((H, WW), np.float32)
    atap = T.get('atap', 46)
    bay[yy < atap + 16 * np.sin(xx / 640) + 0.012 * xx] = 1
    for (y0, a, x0) in T.get('kabel', [[180, 9e-5, 900], [214, 7e-5, 2100]]):
        yk = y0 + a * (xx[0] - x0) ** 2
        for x in range(0, WW, 2):
            cv2.circle(bay, (x, int(yk[x])), 1, 1.0, -1)
    bay = cv2.GaussianBlur(bay, (0, 0), 2.2)
    bay[lantai:] *= 0
    sunrgb = np.array([1.0, 0.955, 0.86], np.float32); langit = np.array([0.52, 0.57, 0.68], np.float32)
    jatuh = 1.04 - 0.10 * (yy / H) - 0.04 * np.sin(xx / 900)          # sinar tidak rata sepanjang tembok
    cah = (sun * jatuh)[..., None] * sunrgb * (1 - bay[..., None] * 0.62) + bay[..., None] * langit * 0.30
    # trotoar menerima matahari datar; kontak tembok-tanah gelap
    cah[lantai:] = sunrgb * 0.95
    kontak = np.exp(-np.clip(yy - lantai, 0, None) / 9) * (yy >= lantai)
    cah *= (1 - 0.45 * kontak)[..., None]
    return alb.astype(np.float32), cah.astype(np.float32)

def huruf_stensil(baris, ukuran):
    """teks stensil: PJS ExtraBold, spasi lebar, jembatan mendatar di tengah huruf → mask float"""
    from PIL import Image, ImageDraw, ImageFont
    im_b = []
    for b in baris:
        f = ImageFont.truetype(HUR + b.get('huruf', 'PlusJakartaSans-ExtraBold.ttf'), b['px'])
        tw = sum(f.getlength(c) + b['px'] * 0.06 for c in b['isi'])
        Wt, Ht = int(tw + 8), int(b['px'] * 1.25)
        a = np.zeros((Ht, Wt), np.float32); x = 2
        bb = f.getbbox('H'); yc = int((bb[1] + bb[3]) / 2); g = max(1, int(b['px'] * 0.06))
        for c in b['isi']:
            im = Image.new('L', (Wt, Ht), 0); ImageDraw.Draw(im).text((x, 0), c, font=f, fill=255)
            ac = np.array(im, np.float32) / 255
            if c.isalpha(): ac[yc - g // 2: yc - g // 2 + g] = 0     # jembatan stensil (huruf; angka utuh agar tetap terbaca)
            a = np.maximum(a, ac); x += f.getlength(c) + b['px'] * 0.06
        ys = np.where(a.max(1) > 0.5)[0]
        if len(ys): a = a[max(0, ys[0] - 1):ys[-1] + 2]
        im_b.append(a)
    Wm = max(a.shape[1] for a in im_b); jarak = 8
    out = np.zeros((sum(a.shape[0] for a in im_b) + jarak * (len(im_b) - 1), Wm), np.float32); y = 0
    for a in im_b:
        x0 = 0 if baris[0].get('rata') == 'kiri' else (Wm - a.shape[1]) // 2
        out[y:y + a.shape[0], x0:x0 + a.shape[1]] = a; y += a.shape[0] + jarak
    return out

def jeruji(w, h, lebar=12, jarak=46, rel=14):
    m = np.zeros((h, w), np.float32)
    for x in range(lebar // 2 + 6, w - 4, jarak): m[:, x - lebar // 2:x + lebar // 2 + 1] = 1
    m[:rel] = 1; m[-rel:] = 1
    return m

def susun(A):
    AD = json.load(open(A[0])); NPZ = A[1]; OUT = A[2]
    still = [float(x) for x in A[A.index('--still') + 1].split(',')] if '--still' in A else None
    dst = A[A.index('--keluar-still') + 1] if '--keluar-still' in A else None
    d0, dur = AD['dari'], AD['sampai'] - AD['dari']
    WW = AD['tembok']['lebar']
    alb0, cah = tembok(AD, WW)
    rng = np.random.default_rng(11)
    def nz(shape, sig, s=1.0): return cv2.GaussianBlur(rng.standard_normal(shape).astype(np.float32), (0, 0), sig) * s
    bintik = np.clip(0.9 + nz((H, WW), 0.8, 0.25), 0.55, 1.08)            # pori tembok: cat semprot tidak rata
    kapur_tex = np.clip(0.82 + nz((H, WW), 1.2, 0.10) + np.repeat(nz((1, WW), 3, 0.25), H, 0), 0.4, 1.0)  # sapuan kuas kapur
    KAPUR = np.array([0.90, 0.89, 0.86], np.float32)
    L = np.zeros((H, WW), np.float32)                 # kepadatan kapur
    G = np.zeros((H, WW), np.float32)                 # bayang cat lama di bawah kapur
    cache = {}
    def lab_shot(n):
        if n not in cache: cache[n] = np.load(os.path.join(NPZ, n + '.npz'))['lab']
        return cache[n]
    MU = AD['mural']; ST = AD.get('stensil', []); RO = AD.get('rol', [])
    for i, m in enumerate(MU):
        m['_urut'] = None; m['_prev'] = None; m['_j'] = -1
        k = m['kotak']; r2 = np.random.default_rng(i + 5)
        m['_urut'] = np.clip(cv2.GaussianBlur(r2.random((k[3], k[2])).astype(np.float32), (0, 0), 7) * 3 - 1
                             + np.linspace(0, 1, k[3])[:, None] * 0.9, 0, None)          # urutan semprot: gumpalan, atas→bawah
        m['_urut'] = (m['_urut'] - m['_urut'].min()) / (np.ptp(m['_urut']) + 1e-6)
    for s in ST:
        if s.get('bentuk') == 'jeruji': s['_m'] = jeruji(s['kotak'][2], s['kotak'][3], **s.get('jeruji', {}))
        else: s['_m'] = huruf_stensil(s['baris'], None)
        hh, ww_ = s['_m'].shape; s['_xy'] = (s['kotak'][0] + (s['kotak'][2] - ww_) // 2 if s.get('tengah', True) else s['kotak'][0], s['kotak'][1])
        r3 = np.random.default_rng(int(s['t0'] * 100))
        bawah = [(x, hh - 1 - np.argmax(s['_m'][::-1, x] > 0.5)) for x in range(ww_) if s['_m'][:, x].max() > 0.5]
        s['_tetes'] = [(bawah[j][0], bawah[j][1], r3.uniform(10, 34), r3.uniform(1.5, 2.6)) for j in
                       r3.choice(len(bawah), min(len(bawah), s.get('tetes', 4)), replace=False)] if bawah else []
    def kamera(t):
        x = AD['kamera'][0][2]
        for (a, b, x0, x1) in AD['kamera']:
            if t >= b: x = x1
            elif t >= a: x = x0 + (x1 - x0) * ease((t - a) / (b - a)); break
        return x
    def frame_mural(m, t):
        """→ lab (h,w) atau None; j = indeks bingkai footage (8 fps ping-pong), urutan semprot saat cat masuk"""
        if t < m['t0']: return None, 0
        lab = lab_shot(m['shot']); n = len(lab)
        cd = m.get('cat', 0.6)
        if t < m['t0'] + cd:                                   # dicat bertahap: garis dulu, lalu bidang
            u = (math.floor((t - m['t0']) * FPS_CAT) + 1) / max(1, round(cd * FPS_CAT))
            l0 = lab[0].copy(); garis_ok = m['_urut'] < u * 1.6; isi_ok = m['_urut'] < (u - 0.35) * 1.6
            l0[(l0 == 1) & ~garis_ok] = 0; l0[(l0 > 1) & ~isi_ok] = 0
            return l0, -1
        tb = m.get('beku')
        tt = min(t, tb) if tb else t
        j = int((tt - m['t0'] - cd) * FPS_CAT * m.get('laju', 1.0)) + m.get('mulai_j', 0)
        if n > 1:
            per = 2 * n - 2; j = j % per; j = j if j < n else per - j
        else: j = 0
        return lab[j], j
    def rol_mask(r, t):
        x, y, w, h = r['kotak']
        if t < r['t0']: return None
        u = min(1.0, (math.floor((t - r['t0']) * FPS_CAT) + 1) / max(1, round(r['dur'] * FPS_CAT)))
        nstroke = r.get('sapuan', max(2, w // 70)); sw = w / nstroke
        m = np.zeros((h, w), np.float32); r4 = np.random.default_rng(int(r['t0'] * 10))
        jalan = u * nstroke
        for s_ in range(nstroke):
            p = min(1.0, max(0.0, jalan - s_))
            if p <= 0: break
            x0 = int(s_ * sw - 6); x1 = int((s_ + 1) * sw + 6)
            yb = int(h * p)
            m[:yb, max(0, x0):min(w, x1)] = 1
        m = cv2.GaussianBlur(m, (0, 0), 2.5)
        tex = np.clip(0.85 + cv2.GaussianBlur(r4.standard_normal((h, w)).astype(np.float32), (0, 0), 1.5) * 0.15, 0, 1)
        return np.clip(m * tex * 1.15, 0, 1)

    def langkah(t):
        """perbarui kapur/bayang untuk bingkai cat t (urut waktu)"""
        nonlocal L, G
        for m in MU:
            lab, j = frame_mural(m, t)
            if lab is None: continue
            x, y, w, h = m['kotak']
            if j >= 0 and j != m['_j'] and m['_prev'] is not None and not (m.get('beku') and t > m['beku']):
                pv = m['_prev']
                cov = cv2.dilate((pv > 0).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
                cov = cv2.GaussianBlur(cov, (0, 0), 2.0)
                Ls = L[y:y + h, x:x + w]
                L[y:y + h, x:x + w] = Ls + (0.93 - Ls) * cov * 0.55 * kapur_tex[y:y + h, x:x + w]
                G[y:y + h, x:x + w] = G[y:y + h, x:x + w] * (1 - 0.6 * cov) + 0.28 * (pv == 1)
            if j >= 0 and j != m['_j']: m['_prev'] = lab; m['_j'] = j
        for r in RO:
            rm = rol_mask(r, t)
            if rm is None: continue
            x, y, w, h = r['kotak']
            L[y:y + h, x:x + w] = np.maximum(L[y:y + h, x:x + w], rm * 0.96 * kapur_tex[y:y + h, x:x + w])
            G[y:y + h, x:x + w] *= (1 - 0.85 * rm)

    def gambar(t, kx):
        x0 = int(round(kx)); sl = slice(x0, x0 + W)
        alb = alb0[:, sl].copy()
        Lv = L[:, sl][..., None]
        alb = alb * (1 - Lv) + KAPUR * Lv
        alb *= (1 - 0.55 * np.clip(G[:, sl], 0, 1))[..., None]
        bt = bintik[:, sl][..., None]
        # rol: hapus cat di wilayahnya (cat lama tembus samar)
        def hapus_untuk(t_benda):
            hp = np.zeros((H, W), np.float32)
            for r in RO:
                if r['t0'] <= t_benda: continue
                rm = rol_mask(r, t)
                if rm is None: continue
                x, y, w, h = r['kotak']; a, b = max(x, x0), min(x + w, x0 + W)
                if b > a: hp[y:y + h, a - x0:b - x0] = np.maximum(hp[y:y + h, a - x0:b - x0], rm[:, a - x:b - x])
            return hp
        hapus = np.zeros((H, W), np.float32)
        for r in []:
            rm = rol_mask(r, t)
            if rm is None: continue
            x, y, w, h = r['kotak']; a, b = max(x, x0), min(x + w, x0 + W)
            if b > a: hapus[y:y + h, a - x0:b - x0] = np.maximum(hapus[y:y + h, a - x0:b - x0], rm[:, a - x:b - x])
        for m in sorted(MU, key=lambda m: m['t0']):
            lab, j = frame_mural(m, t)
            if lab is None: continue
            x, y, w, h = m['kotak']; a, b = max(x, x0), min(x + w, x0 + W)
            if b <= a: continue
            lb = lab[:, a - x:b - x]
            hapus = hapus_untuk(m['t0'])
            for k_ in (2, 3, 1):
                msk = (lb == k_).astype(np.float32)
                if not msk.any(): continue
                msk = cv2.GaussianBlur(msk, (0, 0), 0.7)
                if k_ == 1: msk = np.clip(msk + cv2.GaussianBlur(msk, (0, 0), 2.5) * 0.18, 0, 1)   # kabut semprot hitam
                aa = msk * (0.97 if k_ == 1 else 0.9)
                if m.get('t_hapus') is not None or True:
                    aa = aa * (1 - 0.9 * hapus[y:y + h, a - x0:b - x0])
                warna = WARNA[k_]
                if k_ == 2 and m.get('merah') is not None and t >= m['merah']: warna = WARNA['merah']
                if k_ == 3 and m.get('merah_putih') is not None and t >= m['merah_putih']: warna = WARNA['merah']
                reg = alb[y:y + h, a - x0:b - x0]
                aa = (aa[..., None] * np.clip(bt[y:y + h, a - x0:b - x0], 0, 1.05))
                reg[:] = reg * (1 - aa) + np.array(warna, np.float32) * aa
        kartu = []
        for s in ST:
            if t < s['t0']: continue
            m_ = s['_m']; hh, ww_ = m_.shape; xs, ys = s['_xy']
            n_tahan = max(2, round(s.get('tahan', 0.5) * FPS_CAT))
            k = math.floor((t - s['t0']) * FPS_CAT)
            warna = np.array(WARNA['merah'] if s.get('merah') else WARNA[1], np.float32)
            a, b = max(xs, x0), min(xs + ww_, x0 + W)
            if k < n_tahan:
                u = (k + 1) / n_tahan; kartu.append((s, u))
                isi = m_ * min(1.0, u * 1.1)
            else:
                isi = m_.copy()
                tt = t - s['t0'] - n_tahan / FPS_CAT
                for (tx, ty, panjang, lebar) in s['_tetes']:              # tetes cat memanjang ±1,2 dtk
                    pj = panjang * min(1.0, (math.floor(tt * FPS_CAT) + 1) / (1.2 * FPS_CAT))
                    if pj < 1: continue
                    y1 = int(min(hh - 1, ty + pj))
                    cv2.line(isi, (int(tx), int(ty)), (int(tx), y1), 1.0, max(1, int(lebar)))
                    cv2.circle(isi, (int(tx), y1), int(lebar) + 1, 1.0, -1)
            if b <= a or s.get('hapus') and t >= s['hapus']: continue
            hapus = hapus_untuk(s['t0'])
            isi = cv2.GaussianBlur(isi, (0, 0), 0.6)
            halo = cv2.GaussianBlur(m_, (0, 0), 3.0) * 0.16 * (k >= n_tahan)
            aa = np.clip(isi + halo, 0, 1)[:, a - xs:b - xs] * 0.95
            ys1 = min(H, ys + hh); aa = aa[:ys1 - ys]
            aa = aa * (1 - 0.9 * hapus[ys:ys1, a - x0:b - x0])
            reg = alb[ys:ys1, a - x0:b - x0]
            aa3 = aa[..., None] * np.clip(bt[ys:ys1, a - x0:b - x0], 0, 1.05)
            reg[:] = reg * (1 - aa3) + warna * aa3
        img = alb * cah[:, sl]
        # karton stensil di depan tembok: bayangan jatuh ke kanan-bawah, sisa semprotan di karton
        for (s, u) in kartu:
            m_ = s['_m']; hh, ww_ = m_.shape; xs, ys = s['_xy']; mg = 16
            X0, Y0, X1, Y1 = xs - mg - x0, ys - mg, xs + ww_ + mg - x0, ys + hh + mg
            sh_ = np.zeros((H, W), np.float32)
            cv2.rectangle(sh_, (X0 + 7, Y0 + 8), (X1 + 7, Y1 + 8), 1.0, -1)
            sh_ = cv2.GaussianBlur(sh_, (0, 0), 4)
            img *= (1 - 0.38 * sh_)[..., None]
            kr = np.zeros((H, W), np.float32); cv2.rectangle(kr, (X0, Y0), (X1, Y1), 1.0, -1)
            lub = np.zeros((H, W), np.float32)
            a, b = max(xs, x0), min(xs + ww_, x0 + W)
            if b > a: lub[ys:ys + hh, a - x0:b - x0] = m_[:H - ys, a - xs:b - xs]
            kr = kr * (1 - lub)
            karton = np.array([0.60, 0.47, 0.33], np.float32) * (0.95 + 0.05 * bintik[:, sl][..., None]) * cah[:, sl].mean((0, 1))
            semprot = cv2.GaussianBlur(lub, (0, 0), 7) * 0.55 * u
            warna = np.array(WARNA['merah'] if s.get('merah') else WARNA[1], np.float32)
            karton = karton * (1 - semprot[..., None]) + warna * semprot[..., None] * 1.0
            img = img * (1 - kr[..., None]) + karton * kr[..., None]
        return img

    t_list = still if still else None
    nb = int(round(dur * FPS))
    if still:
        perlu = sorted(still)
    ff = None
    if not still:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-crf', '15', '-preset', 'fast', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    else:
        os.makedirs(dst, exist_ok=True)
    k_akhir = -1; buf = None; si = 0
    k_maks = int((max(still) if still else dur) * FPS_CAT) + 1
    for k in range(0, k_maks + 1):
        t = d0 + k / FPS_CAT
        langkah(t)
        r5 = np.random.default_rng(k)
        jx, jy = r5.integers(-1, 2), r5.integers(-1, 2)
        kx = min(WW - W, max(0, kamera(t) + jx))
        img = gambar(t, kx)
        img = img * (1 + r5.normal(0, 0.012))                          # kedip eksposur foto stop-motion
        img = np.roll(img, jy, 0)
        out8 = np.ascontiguousarray((np.clip(img, 0, 1) * 255).astype(np.uint8)[..., ::-1])   # RGB → BGR
        if still:
            while si < len(perlu) and int(perlu[si] * FPS_CAT) == k:
                cv2.imwrite(os.path.join(dst, f'{perlu[si]:07.2f}.jpg'), out8, [cv2.IMWRITE_JPEG_QUALITY, 92]); si += 1
            continue
        f_mulai = int(math.ceil(k / FPS_CAT * FPS - 1e-6)); f_akhir = min(nb, int(math.ceil((k + 1) / FPS_CAT * FPS - 1e-6)))
        for _ in range(max(0, f_akhir - f_mulai)): ff.stdin.write(out8.tobytes())
        if f_akhir >= nb: break
    if ff:
        ff.stdin.close(); ff.wait()
        sys.path.insert(0, os.path.expanduser('~/.claude/skills/pangan/dunia')); import cap; cap.tulis(OUT, 'mural', 'mural.py susun')
    print('selesai', OUT if not still else dst)

if __name__ == '__main__':
    c = sys.argv[1]
    {'siapkan': siapkan, 'susun': susun}[c](sys.argv[2:])
