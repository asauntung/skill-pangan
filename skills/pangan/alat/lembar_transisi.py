#!/usr/bin/env python3
"""Lembar bedah transisi untuk video acuan atau hasil /pangan (dijalankan dengan isi engine/.python).

  lembar <video> <keluar/> [--fps 8] [--detik 10]   lembar kontak berlabel waktu, satu PNG per <detik> dtk
  rapat  <video> <t0> <t1> <keluar.png>            SEMUA bingkai asli di antara t0–t1 (maks 48), berlabel nomor bingkai + waktu
  sinyal <video>                                    calon batas: lonjakan beda bingkai (potong/sapu) dan lembah detail (blur/pudar/kosong)
"""
import subprocess, sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def info(v):
    o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
        'stream=width,height,r_frame_rate:format=duration', '-of', 'json', v], capture_output=True, text=True).stdout)
    s = o['streams'][0]; a, b = s['r_frame_rate'].split('/')
    return s['width'], s['height'], float(a) / float(b), float(o['format']['duration'])

def bingkai(v, w, h, fps=None, ss=None, t=None):
    vf = ([f'fps={fps}'] if fps else []) + [f'scale={w}:{h}']
    cmd = ['ffmpeg', '-v', 'error'] + (['-ss', str(ss)] if ss is not None else []) + ['-i', v] + (['-t', str(t)] if t else []) \
        + ['-vf', ','.join(vf), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)

FONT = None
def huruf(n):
    for p in ['/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/System/Library/Fonts/Helvetica.ttc']:
        if os.path.exists(p): return ImageFont.truetype(p, n)
    return ImageFont.load_default()

def kisi(fr, label, kol, w, h):
    bar = 16
    baris = (len(fr) + kol - 1) // kol
    img = Image.new('RGB', (kol * w, baris * (h + bar)), (20, 20, 20))
    d = ImageDraw.Draw(img); f = huruf(12)
    for i, (x, l) in enumerate(zip(fr, label)):
        X, Y = (i % kol) * w, (i // kol) * (h + bar)
        img.paste(Image.fromarray(x), (X, Y + bar))
        d.text((X + 3, Y + 1), l, fill=(255, 220, 80), font=f)
    return img

def lembar(v, out, fps=8, detik=10):
    W, H, _, dur = info(v)
    w = 120; h = round(w * H / W / 2) * 2
    os.makedirs(out, exist_ok=True)
    nama = os.path.splitext(os.path.basename(v))[0]
    fr = bingkai(v, w, h, fps=fps)
    per = int(fps * detik); hasil = []
    for s in range(0, len(fr), per):
        lab = [f'{(s + i) / fps:.3f}' for i in range(len(fr[s:s + per]))]
        p = os.path.join(out, f'{nama}-s{s // per + 1:02d}.png')
        kisi(fr[s:s + per], lab, 10, w, h).save(p); hasil.append(p)
    print(json.dumps({'video': v, 'durasi': round(dur, 3), 'lembar': hasil, 'fps_lembar': fps}))

def rapat(v, t0, t1, out):
    W, H, fps, _ = info(v)
    t0 = max(0.0, t0); n = min(48, int(round((t1 - t0) * fps)) + 1)
    w = 160; h = round(w * H / W / 2) * 2
    fr = bingkai(v, w, h, ss=t0, t=n / fps + 0.01)[:n]
    lab = [f'#{round(t0 * fps) + i} {t0 + i / fps:.3f}' for i in range(len(fr))]
    kisi(fr, lab, 8, w, h).save(out)
    print(json.dumps({'png': out, 'bingkai': len(fr), 'fps_asli': round(fps, 3)}))

def sinyal(v):
    W, H, fps, _ = info(v)
    w = 72; h = round(w * H / W / 2) * 2
    g = bingkai(v, w, h).astype(float).mean(axis=3)
    beda = np.r_[0, np.abs(np.diff(g, axis=0)).mean(axis=(1, 2))]
    detail = np.abs(np.diff(g, axis=2)).mean(axis=(1, 2))
    med = np.median(beda) + 1e-6; dmed = np.median(detail) + 1e-6
    calon = []
    for i in range(1, len(g) - 1):
        if beda[i] > 6 * med and beda[i] >= beda[i - 1] and beda[i] >= beda[i + 1]:
            calon.append({'t': round(i / fps, 3), 'jenis': 'lonjakan', 'kuat': round(beda[i] / med, 1)})
        if detail[i] < 0.55 * dmed and detail[i] <= detail[i - 1] and detail[i] <= detail[i + 1]:
            calon.append({'t': round(i / fps, 3), 'jenis': 'lembah', 'kuat': round(detail[i] / dmed, 2)})
    print(json.dumps({'fps': round(fps, 3), 'calon': calon}))

if __name__ == '__main__':
    a = sys.argv[1:]
    opsi = {a[i][2:]: float(a[i + 1]) for i in range(len(a)) if a[i].startswith('--')}
    pos = [x for i, x in enumerate(a) if not x.startswith('--') and not (i and a[i - 1].startswith('--'))]
    if pos[0] == 'lembar': lembar(pos[1], pos[2], opsi.get('fps', 8), opsi.get('detik', 10))
    elif pos[0] == 'rapat': rapat(pos[1], float(pos[2]), float(pos[3]), pos[4])
    elif pos[0] == 'sinyal': sinyal(pos[1])
    else: print(__doc__)
