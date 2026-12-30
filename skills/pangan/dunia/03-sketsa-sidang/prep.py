"""PRAPROSES Sketsa Sidang: garis sketsa (garis.py) → tekstur RGBA per elemen untuk halaman goresan.
R = tinta (0–255), G = urutan goresan (0–250; 255 = tanpa tinta) — tiap garis tersambung tumbuh dari ujung atasnya (jarak geodesik),
garis-garis berurutan atas→bawah; B = aksen (benda kunci, mis. amplop); A = isi kertas (siluet penutup lapisan di belakangnya).
python prep.py <dir_kerja> <elemen.json>   (venv sketsa: numpy, scipy, pillow)
dir_kerja berisi <nama>-garis.png (garis.py) dan <nama>-potong.png (alat/potong_subjek_kotak.swift); foto asli di <dir_kerja>/../envato/.
elemen.json: {"<nama>": {"hapus_lingkaran": [cx, cy, r]?, "siluet": [x0, y0, w, h]?, "aksen": "amplop"?}, …}
  hapus_lingkaran = buang lambang asing (pecahan lebar/tinggi; r pecahan lebar) — ganti dengan lapisan sendiri (Garuda Pancasila);
  siluet = kotak hasil potong_subjek_kotak (tinta hanya di dalam sosok + kertas penutup); aksen = warna benda kunci dari foto."""
import json, os
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

import sys
D = os.path.abspath(sys.argv[1]); ENV = os.path.join(D, '..', 'envato'); CFG = json.load(open(sys.argv[2]))
LB = 1400

def tinta(nama):
    g = np.asarray(Image.open(os.path.join(D, nama + '-garis.png')).convert('L')).astype(np.float32)
    t = np.clip((235 - g) / 175, 0, 1)                  # garis gelap → 1, kertas → 0 (sapuan tipis dibuang)
    return t

def urutan(t, ambang=0.12):
    m = t > ambang
    lab, n = ndi.label(m, structure=np.ones((3, 3)))
    if n == 0: return np.full(t.shape, 255, np.uint8)
    idx = ndi.find_objects(lab); ukuran = ndi.sum(m, lab, range(1, n + 1))
    # garis diurutkan dari atas ke bawah (sedikit miring kiri→kanan) seperti tangan menggambar
    kunci = sorted(range(n), key=lambda i: idx[i][0].start + 0.35 * idx[i][1].start)
    rank = np.full(t.shape, -1.0, np.float32); total = float(ukuran.sum()); kum = 0.0
    H, Wd = t.shape
    for i in kunci:
        sl = idx[i]; sub = lab[sl] == i + 1
        ys, xs = np.nonzero(sub)
        k0 = np.argmin(ys * 4 + xs); sy, sx = ys[k0], xs[k0]
        dist = np.full(sub.shape, -1, np.int32); dist[sy, sx] = 0; q = deque([(sy, sx)])
        while q:
            y, x = q.popleft(); dd = dist[y, x] + 1
            for yy in (y - 1, y, y + 1):
                if yy < 0 or yy >= sub.shape[0]: continue
                for xx in (x - 1, x, x + 1):
                    if 0 <= xx < sub.shape[1] and sub[yy, xx] and dist[yy, xx] < 0:
                        dist[yy, xx] = dd; q.append((yy, xx))
        mx = max(1, dist.max()); lok = np.where(dist >= 0, dist / mx, 0)
        bobot = ukuran[i] ** 0.8                        # garis panjang mendapat waktu lebih, tapi tidak sebanding penuh
        rank[sl][sub] = (kum + lok[sub] * bobot)
        kum += bobot * 0.85                             # tumpang tindih: garis berikutnya mulai sebelum yang ini selesai
    rank = rank / max(1e-6, rank.max())
    out = np.where(rank >= 0, np.round(rank * 250), 255).astype(np.uint8)
    # sapuan sangat tipis di sekitar garis ikut urutan garis terdekat
    jauh = out == 255
    if jauh.any():
        _, (iy, ix) = ndi.distance_transform_edt(jauh, return_indices=True)
        dekat = out[iy, ix]; ok = ndi.distance_transform_edt(jauh) < 3
        out = np.where(jauh & ok, dekat, out)
    return out

def aksen_amplop(nama, shape):
    im = Image.open(os.path.join(ENV, nama + '.jpg')).convert('HSV').resize((shape[1], shape[0]))
    h, s, v = [np.asarray(c).astype(np.float32) for c in im.split()]
    m = (h > 14) & (h < 34) & (s > 70) & (v > 110)        # kertas amplop cokelat-kuning
    m = ndi.binary_opening(m, iterations=2); m = ndi.binary_closing(m, iterations=6)
    lab, n = ndi.label(m)
    if n: m = lab == (1 + int(np.argmax(ndi.sum(m, lab, range(1, n + 1)))))
    return ndi.binary_dilation(m, iterations=3)

def siluet(nama, kotak, shape, lebar_tambahan=0):
    """masker sosok (Vision) dipetakan ke koordinat sketsa"""
    H, Wd = shape; x0, y0, w, h = kotak
    p = Image.open(os.path.join(D, nama + '-potong.png')).getchannel('A')
    bx, by, bw, bh = int(x0 * Wd), int(y0 * H), max(1, int(w * Wd)), max(1, int(h * H))
    full = Image.new('L', (Wd, H), 0); full.paste(p.resize((bw, bh)), (bx, by))
    m = np.asarray(full) > 100
    return ndi.binary_dilation(m, iterations=6)

def simpan(nama, t, rank, aksen=None, isi=None, kotak=None):
    H, Wd = t.shape
    R = (t * 255).astype(np.uint8); G = rank.copy(); B = np.zeros_like(R) if aksen is None else (aksen * 255).astype(np.uint8)
    A = np.full_like(R, 0) if isi is None else (ndi.gaussian_filter(isi.astype(np.float32), 2) * 255).astype(np.uint8)
    if isi is not None:                                  # tinta hanya di dalam sosok
        R = np.where(isi, R, 0).astype(np.uint8); G = np.where(isi, G, 255).astype(np.uint8)
    if kotak:
        y0, y1, x0, x1 = kotak; R, G, B, A = [c[y0:y1, x0:x1] for c in (R, G, B, A)]
    Image.fromarray(np.dstack([R, G, B, A]), 'RGBA').save(os.path.join(D, 'tex', nama + '.png'))
    return {'w': int(R.shape[1]), 'h': int(R.shape[0])}

os.makedirs(os.path.join(D, 'tex'), exist_ok=True); META = {}
for nama, c in CFG.items():
    t = tinta(nama); H, Wd = t.shape; info = {}
    if c.get('hapus_lingkaran'):
        cx, cy, r = c['hapus_lingkaran']; yy, xx = np.mgrid[0:H, 0:Wd]
        t[(xx - cx * Wd) ** 2 + (yy - cy * H) ** 2 < (r * Wd * 1.12) ** 2] = 0; info['lambang'] = [cx, cy, r]
    if c.get('siluet'):
        m = siluet(nama, c['siluet'], t.shape); ys, xs = np.nonzero(m); kt = (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1)
        info.update(simpan(nama, t, urutan(np.where(m, t, 0)), isi=m, kotak=kt))
    else:
        a = aksen_amplop(nama, t.shape) if c.get('aksen') == 'amplop' else None
        info.update(simpan(nama, t, urutan(t), aksen=a))
    META[nama] = info
json.dump(META, open(os.path.join(D, 'tex', 'meta.json'), 'w'), indent=1)
print(META)
