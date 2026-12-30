"""Tekstur ukiran untuk Studio Kiasan 30-PN: angka & label di permukaan logam (angka dari naskah/laporan BPK)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
HF = os.path.expanduser('~/.claude/skills/pangan/hf/huruf/')
F = lambda uk, b='ExtraBold': ImageFont.truetype(HF + f'PlusJakartaSans-{b}.ttf', uk)
IS = lambda uk: ImageFont.truetype(HF + 'InstrumentSerif-Italic.ttf', uk)
def ukir(nama, w, h, baris, latar=(0, 0, 0, 0)):
    """alfa = huruf; warna terang (dipakai juga sebagai emisi saat menyala)"""
    im = Image.new('RGBA', (w, h), latar); d = ImageDraw.Draw(im)
    for (xy, s, f, anchor) in baris:
        d.text(xy, s, font=f, fill=(255, 246, 228, 255), anchor=anchor)
    im.save(os.path.join(OUT, nama))
ukir('muka-622.png', 2000, 900, [((1000, 470), '622', F(760), 'mm')])
# angka lengkap per digit (dinyalakan satu-satu): simpan juga posisi tiap karakter
s = 'Rp622.090.207.166,41'
f = F(300); im = Image.new('RGBA', (4200, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
x = 60; pos = []
for ch in s:
    w = d.textlength(ch, font=f); d.text((x, 210), ch, font=f, fill=(255, 246, 228, 255), anchor='lm'); pos.append((x, x + w)); x += w
im.save(os.path.join(OUT, 'angka-lengkap.png'))
open(os.path.join(OUT, 'angka-lengkap.txt'), 'w').write('\n'.join(f'{a:.0f} {b:.0f}' for a, b in pos) + f'\nlebar {x + 60:.0f}')
for nama, angka, ket in (('bag1', '438,22', 'SELISIH 313 TRAVEL'), ('bag2', '39,95', 'KUOTA PETUGAS'), ('bag3', '143,92', 'FEE PERCEPATAN')):
    ukir(f'{nama}.png', 1400, 700, [((700, 300), angka, F(300), 'mm'), ((700, 505), 'MILIAR', F(90, 'Bold'), 'mm'), ((700, 625), ket, F(80, 'SemiBold'), 'mm')])
for nama, teks in (('jemaah', 'JEMAAH'), ('penyelenggara', 'PENYELENGGARA'), ('kas', 'KAS NEGARA')):
    ukir(f'{nama}.png', 1800, 360, [((900, 180), teks, F(200, 'Bold'), 'mm')])
print('tekstur', sorted(os.listdir(OUT)))
