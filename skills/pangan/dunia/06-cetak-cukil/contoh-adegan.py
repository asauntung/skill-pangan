"""Pilot dunia 06 CETAK CUKIL — 26-PN 50,0–101,5 dtk. Satu sumber untuk rencana.json (ukir) dan adegan.json (susun + bunyi).
python3 adegan.py  → rencana.json, adegan.json di folder ini"""
import json, os
K = os.path.dirname(os.path.abspath(__file__)); BIN = os.path.dirname(K); EV = os.path.join(BIN, 'envato', 'cukil')
KON = json.load(open(os.path.join(BIN, 'kata-onset.json')))['kata']
def W(kata, dekat):
    h = [k['mulai_onset'] for k in KON if k['teks'].lower().strip('.,?!"\'') == kata.lower()]
    return min(h, key=lambda t: abs(t - dekat))

DARI, SAMPAI = 50.0, 101.5
# tata letak (px @540×960): subtitle di y 675–755 → panel di atasnya, plat nama/angka di bawahnya
PENUH, ATAS, BAWAH = [20, 104, 500, 546], [20, 104, 500, 270], [20, 382, 500, 268]   # logo kanan atas di y 48–100
G = [[20, 104, 246, 270], [274, 104, 246, 270], [20, 382, 246, 268], [274, 382, 246, 268]]
PLAT = [20, 786, 500, 112]

def wh(k): return {'w': k[2], 'h': k[3]}
SHOT = {}
def shot(nama, klip, mulai, dur, kotak, **kw):
    SHOT[nama] = dict(nama=nama, klip=os.path.join(EV, klip), mulai=mulai, dur=dur, **wh(kotak), **kw); return nama

ISI, BUNYI = [], []
def isi(id_, kotak, t0, ukir=0.9, gulung=0.35, suara=True, **kw):
    ISI.append(dict(id=id_, kotak=kotak, t0=round(t0, 3), ukir=ukir, gulung=gulung, **kw))
    if suara and kw.get('cetak') != 'tinta':
        BUNYI.append(['rol', t0, gulung, -3 if kotak[2] < 300 else 0])
        BUNYI.append(['cukil', t0 + gulung, ukir, -3 if kotak[2] < 300 else 0])

def plat(id_, t0, baris, **kw):
    isi(id_, PLAT, t0, ukir=0.8, teks={'baris': baris, 'y': kw.pop('y', 0.17)}, **kw)

# --- shot (detik klip dipilih dari lembar kontak) ---
shot('majelis', 'majelis-garuda.jpg', 0, 1, PENUH, latar=1.0, gamma=0.8, clahe=4.5, garis=0.62, wajah=False, y=0.45)
for i, (n, k, m, kw) in enumerate([('g_ahli', 'ahli.mp4', 14.0, dict(x=0.19)), ('g_guru', 'gurubesar.mp4', 1.0, dict(x=0.45)),
                                   ('g_a', 'meja3.mp4', 9.0, dict(x=0.54, zoom=1.4, y=0.4)), ('g_b', 'buku.mp4', 1.0, dict(x=0.47, zoom=1.5, y=0.6, gamma=0.6, clahe=3.5, latar=0.9))]):
    shot(n, k, m, 4.5, G[i], **kw)
shot('ahli', 'ahli.mp4', 12.5, 11.5, PENUH, x=0.19)
shot('jaksa1', 'jaksa.mp4', 1.0, 4.0, BAWAH, x=0.6, zoom=1.6, y=0.42, gamma=0.8)
shot('cap', 'cap.mp4', 5.4, 4.0, BAWAH, x=0.5, zoom=1.2, y=0.4, latar=0.9, wajah=False)
shot('jaksa2', 'jaksa.mp4', 6.0, 7.0, BAWAH, x=0.6, zoom=1.6, y=0.42, gamma=0.8)
shot('jemaah', 'jemaah02.mov', 2.5, 5.0, ATAS, x=0.5, latar=0.8)
shot('ahli2', 'ahli.mp4', 18.0, 3.5, ATAS, x=0.19, zoom=2.0, y=0.4)
shot('ahli_atas', 'ahli.mp4', 17.2, 9.0, ATAS, x=0.19, zoom=2.0, y=0.4)
shot('kursiroda', 'kursiroda.mp4', 0.5, 5.0, BAWAH, x=0.5)
shot('guru', 'gurubesar.mp4', 1.0, 11.0, ATAS, x=0.45, zoom=1.3, y=0.4)
shot('buku', 'buku.mp4', 4.74, 4.5, BAWAH, x=0.5, zoom=3.0, y=0.68, latar=1.0, wajah=False)
shot('map', 'map.mp4', 0.8, 5.0, BAWAH, x=0.5, latar=0.9, wajah=False)

# --- adegan ---
t = W('persidangan', 50.4)
isi('majelis', PENUH, t - 0.7, ukir=1.1, shot='majelis')
t = W('empat', 52.7)
for i, n in enumerate(['g_ahli', 'g_guru', 'g_a', 'g_b']):
    isi(f'g{i}', G[i], t - 0.3 + 0.14 * i, ukir=0.75, shot=n, bawah='majelis', suara=(i == 0))
t = W('Richo', 54.8)
isi('ahli', PENUH, t - 0.45, ukir=1.0, shot='ahli', bawah=['g0', 'g1', 'g2', 'g3'])
plat('p_richo', t - 0.1, [{'isi': 'DR. RICHO ANDI WIBOWO', 'px': 28}, {'isi': 'ahli hukum administrasi negara · UGM', 'px': 18, 'huruf': 'PlusJakartaSans-SemiBold.ttf'}])
t = W('jaksa', 60.4)
isi('ahli_atas', ATAS, t - 1.0, ukir=0.6, shot='ahli_atas', bawah='ahli', suara=False)
isi('jaksa1', BAWAH, t - 0.75, ukir=0.8, shot='jaksa1', bawah='ahli', sela=True)
t = W('92', 64.56)
isi('cap', BAWAH, W('tunduk', 63.5) - 0.3, ukir=0.7, shot='cap', sela=True)
plat('p_928a', W('porsi', 64.1) - 0.5, [{'isi': '92 : 8', 'px': 66}], y=0.06, merah=t)
BUNYI.append(['cap', t, None])
t = W('ditanya', 67.7)
isi('jaksa2', BAWAH, t - 0.5, ukir=0.8, shot='jaksa2', sela=True)
t = W('keselamatan', 70.1)
isi('jemaah', ATAS, t - 0.4, ukir=0.9, shot='jemaah')
t = W('menjawab', 74.2)
isi('ahli2', ATAS, t - 0.45, ukir=0.8, shot='ahli2')
t = W('keselamatan', 79.3)
isi('kursiroda', BAWAH, t - 0.45, ukir=0.9, shot='kursiroda', sela=True)
t = W('Tiga', 82.95)
b = ['ahli2', 'kursiroda']
for i, n in enumerate(['g_ahli', 'g_guru', 'g_a', 'g_b']):
    isi(f'h{i}', G[i], t - 0.3 + 0.12 * i, ukir=0.6, shot=n, bawah=b, suara=(i == 0), off=1.5)
tb = W('berbeda', 84.85)
for i in (1, 2, 3):
    ISI[-4 + i]['merah'] = round(tb - 0.1 + 0.16 * (i - 1), 3)
BUNYI.append(['rol', tb - 0.1, 0.8, -4])
t = W('Romli', 86.25)
isi('guru', ATAS, t - 0.4, ukir=0.9, shot='guru', bawah=['h0', 'h1'])
plat('p_romli', t, [{'isi': 'PROF. ROMLI ATMASASMITA', 'px': 28}, {'isi': 'guru besar hukum pidana', 'px': 18, 'huruf': 'PlusJakartaSans-SemiBold.ttf'}])
t = W('diatur', 91.6)
isi('buku', BAWAH, t - 0.7, ukir=0.8, shot='buku', bawah=['h2', 'h3'], sela=True)
t = W('diserahkan', 94.66)
isi('map', BAWAH, t - 0.4, ukir=0.7, shot='map', sela=True)
t = W('92', 99.7)
plat('p_928b', W('pembagiannya', 98.3) - 0.4, [{'isi': '92 : 8', 'px': 66}], y=0.06, merah=W('pembagiannya', 98.3) + 0.5,
     kikis=[W('harus', 99.3), 1.9])
BUNYI.append(['cukil', W('harus', 99.3), 1.9, 2])

json.dump({'shot': list(SHOT.values())}, open(os.path.join(K, 'rencana.json'), 'w'), indent=1)
json.dump({'dari': DARI, 'sampai': SAMPAI, 'isi': ISI, 'bunyi': [[b[0], round(b[1], 3)] + b[2:] for b in BUNYI],
           'belok': None}, open(os.path.join(K, 'adegan.json'), 'w'), indent=1)
print(len(SHOT), 'shot ·', len(ISI), 'isi ·', len(BUNYI), 'bunyi')
