"""LIHAT — putaran tinjau visual "draft → render → look → refine" (metode pixelfx, github.com/patch-gg/pixelfx, MIT; tata
lembar kontak + strip aksi dari Lemo-Opuscar TECHNIQUE §8, github.com/lemomo-ai/lemo-opuscar, kode MIT). agen MELIHAT dulu
sebelum pengguna menonton: lembar kontak tiap 1–2 dtk (dua kali lewat) + strip 0,2 dtk di setiap aksi kunci (jatuh, mendarat,
tuang, sapuan), lalu memperbaiki, lalu melihat lagi.

  python3 lihat.py lembar <bingkai_dir|mp4> <keluar.jpg> [--tiap 1.5] [--lebar 180]
  python3 lihat.py strip  <bingkai_dir|mp4> <keluar.jpg> <t1,t2,…> [--sebelum 0.4 --sesudah 0.6 --langkah 0.2]
Bingkai dir = f_0001.png… (30 fps, bingkai 1 = t 0).  Label waktu di setiap petak.
"""
import sys, os, glob, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

FPS = 30
HURUF = os.path.expanduser('~/.claude/skills/pangan/hf/huruf/PlusJakartaSans-SemiBold.ttf')

def ambil(src, t, w):
    if os.path.isdir(src):
        p = os.path.join(src, f'f_{round(t * FPS) + 1:04d}.png')
        if not os.path.exists(p): return None
        im = Image.open(p).convert('RGB')
    else:
        tmp = tempfile.mktemp(suffix='.png')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', src, '-frames:v', '1', tmp], check=True)
        if not os.path.exists(tmp): return None
        im = Image.open(tmp).convert('RGB'); os.remove(tmp)
    return im.resize((w, int(w * im.height / im.width)))

def durasi(src):
    if os.path.isdir(src): return (len(glob.glob(os.path.join(src, 'f_*.png'))) - 1) / FPS
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True)
    return float(o.stdout.strip())

def kisi(ts, src, keluar, w, kolom):
    pet = [(t, ambil(src, t, w)) for t in ts]; pet = [(t, p) for t, p in pet if p]
    h = pet[0][1].height; baris = (len(pet) + kolom - 1) // kolom
    im = Image.new('RGB', (kolom * (w + 4) + 4, baris * (h + 4) + 4), (40, 40, 40)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(HURUF, max(11, w // 12))
    for i, (t, p) in enumerate(pet):
        x, y = 4 + (i % kolom) * (w + 4), 4 + (i // kolom) * (h + 4)
        im.paste(p, (x, y)); d.text((x + 4, y + 3), f'{t:.1f}', font=f, fill=(255, 220, 80), stroke_width=2, stroke_fill=(0, 0, 0))
    im.save(keluar, quality=88); print(keluar, len(pet), 'petak')

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 3: sys.exit(__doc__)
    def op(n, d): return float(a[a.index(n) + 1]) if n in a else d
    w = int(op('--lebar', 180))
    if a[0] == 'lembar':
        tiap = op('--tiap', 1.5); D = durasi(a[1])
        kisi([round(k * tiap, 2) for k in range(int(D / tiap) + 1)], a[1], a[2], w, 12)
    elif a[0] == 'strip':
        ts = []
        for t in map(float, a[3].split(',')):
            k = op('--sebelum', 0.4)
            while k >= -op('--sesudah', 0.6) - 1e-6:
                ts.append(round(t - k, 2)); k -= op('--langkah', 0.2)
        kisi(ts, a[1], a[2], w, len(ts) // len(a[3].split(',')))
    else: sys.exit(__doc__)
