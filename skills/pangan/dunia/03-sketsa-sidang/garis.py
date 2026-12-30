"""Foto → garis sketsa (informative-drawings, MIT, github.com/carolineec/informative-drawings) → SVG path (vtracer, MIT).
Pengolahan FOTO STOK yang sudah ada (bukan gambar generatif).
python garis.py <foto> <keluar_tanpa_ekstensi> [--gaya opensketch_style|contour_style] [--lebar 1400] [--ambang 150]"""
import sys, os
import numpy as np, torch
from PIL import Image, ImageOps
AL = os.path.expanduser('~/Video-Pamitnya/alat/informative-drawings'); sys.path.insert(0, AL)
from model import Generator
A = sys.argv[1:]; SRC, OUT = A[0], A[1]
op = lambda n, d: A[A.index(n) + 1] if n in A else d
GAYA, LB, AMBANG = op('--gaya', 'opensketch_style'), int(op('--lebar', 1400)), int(op('--ambang', 150))
dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
G = Generator(3, 1, 3); G.load_state_dict(torch.load(os.path.join(AL, 'checkpoints/model', GAYA, 'netG_A_latest.pth'), map_location='cpu')); G.eval().to(dev)
im = ImageOps.exif_transpose(Image.open(SRC)).convert('RGB'); w, h = im.size; s = LB / w
im = im.resize((LB // 4 * 4, int(h * s) // 4 * 4), Image.LANCZOS)
x = torch.from_numpy(np.asarray(im)).permute(2, 0, 1).float().div(127.5).sub(1).unsqueeze(0).to(dev)
with torch.no_grad(): y = G(x)[0, 0].clamp(0, 1).cpu().numpy()
g = Image.fromarray((y * 255).astype(np.uint8)); g.save(OUT + '-garis.png')
# biner (tinta) → SVG path
b = g.point(lambda v: 0 if v < AMBANG else 255).convert('L'); b.save(OUT + '-tinta.png')
import vtracer
c = vtracer.Config(clustering='bw', mode='spline', filter_speckle=6, corner_threshold=60, length_threshold=4.0, splice_threshold=45, path_precision=2)
c.convert_file(OUT + '-tinta.png', OUT + '.svg')
print('ok', OUT, im.size, os.path.getsize(OUT + '.svg') // 1024, 'KB svg')
