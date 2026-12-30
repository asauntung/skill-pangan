"""Pilot dunia 08 MURAL TEMBOK — 26-PN 122,6–170,64 dtk. Satu sumber: rencana.json (siapkan) + adegan.json (susun + bunyi).
Koordinat = piksel tembok (kanvas 3120×960; satu pandangan kamera 540 lebar). python3 adegan.py"""
import json, os
K = os.path.dirname(os.path.abspath(__file__)); BIN = os.path.dirname(K); EV = os.path.join(BIN, 'envato')
PH = os.path.join(BIN, 'polyhaven')
KON = json.load(open(os.path.join(BIN, 'kata-onset.json')))['kata']
def W(kata, dekat):
    h = [k['mulai_onset'] for k in KON if k['teks'].lower().strip('.,?!"\'') == kata.lower()]
    return min(h, key=lambda t: abs(t - dekat))

DARI, SAMPAI = 122.6, 170.64
S = [0, 640, 1280, 1920, 2560]                      # stasiun kamera di sepanjang tembok
SHOT, MU, ST, RO, KAM, BUNYI = {}, [], [], [], [], []
def shot(nama, klip, mulai, dur, w, h, **kw):
    SHOT[nama] = dict(nama=nama, klip=os.path.join(EV, klip), mulai=mulai, dur=dur, w=w, h=h, **kw); return nama
def mural(t0, nama, x, y, cat=0.6, **kw):
    sh = SHOT[nama]; MU.append(dict(t0=round(t0, 3), shot=nama, kotak=[x, y, sh['w'], sh['h']], cat=cat, **kw))
    BUNYI.append(['semprot', t0, cat, 0])                         # kaleng disemprot selama sosok dicat masuk
def stensil(t0, kotak, baris=None, merah=False, tahan=0.5, **kw):
    ST.append(dict(t0=round(t0, 3), kotak=kotak, baris=baris, merah=merah, tahan=tahan, **kw))
    BUNYI.append(['semprot', t0, tahan, 2])
def rol(t0, kotak, dur=0.7):
    RO.append(dict(t0=round(t0, 3), kotak=kotak, dur=dur)); BUNYI.append(['rol', t0, dur, 0])
def kamera(a, b, x0, x1):
    KAM.append([round(a, 3), round(b, 3), x0, x1]); BUNYI.append(['wus', a, b - a, 0])

# --- shot (detik klip dari lembar kontak) ---
shot('ibnu', 'cukil/gurubesar.mp4', 0.5, 5.0, 480, 540, x=0.36, zoom=1.15, y=0.55)
shot('jemaah', 'cukil/jemaah02.mov', 0.0, 6.0, 520, 250, sosok=False, nada='siluet', x=0.68, y=0.86, zoom=1.5, wajah=False, p=[45, 80])
shot('cap', 'cukil/cap.mp4', 3.0, 4.5, 500, 260, sosok=False, nada='panel', p_panel=[8, 22], tebal=True, garis_skala=2, garis=0.96, x=0.55, y=0.5, zoom=1.4, wajah=False)
shot('auditor', 'mural/auditor.mp4', 3.0, 6.0, 500, 245, sosok=False, nada='panel', p_panel=[8, 22], tebal=True, garis_skala=2, garis=0.96, zoom=1.15, wajah=False)
shot('buku', 'cukil/buku.mp4', 2.0, 5.0, 500, 260, sosok=False, nada='panel', tebal=True, garis_skala=2, garis=0.96, x=0.58, y=0.78, zoom=2.2, wajah=False)
shot('ak1', 'cukil/ahli.mp4', 12.0, 4.0, 126, 270, x=0.235, zoom=1.6, y=0.64)
shot('ak2', 'cukil/gurubesar.mp4', 4.0, 4.0, 126, 270, x=0.45, zoom=1.05, y=0.53)
shot('ak3', 'cukil/meja3.mp4', 15.0, 4.0, 126, 270, x=0.52, zoom=1.43, y=0.5)
shot('ak4', 'mural/akademisi4.mp4', 2.0, 4.0, 126, 270, x=0.52, zoom=2.0, y=0.5)
shot('jaksa', 'cukil/jaksa.mp4', 2.0, 5.0, 126, 270, x=0.375, zoom=1.82, y=0.33)
shot('kursiroda', 'cukil/kursiroda.mp4', 0.0, 6.0, 500, 225, sosok=False, nada='panel', p_panel=[6, 22], tebal=True, garis_skala=2, garis=0.96, wajah=False, x=0.45, zoom=1.35, y=0.6)
shot('buku2', 'cukil/buku.mp4', 8.0, 5.0, 500, 260, sosok=False, nada='panel', tebal=True, garis_skala=2, garis=0.96, x=0.55, y=0.75, zoom=1.9, wajah=False)
shot('majelis', 'cukil/majelis-garuda.jpg', 0, 1, 500, 260, sosok=False, nada='panel', p_panel=[4, 16], tebal=True, wajah=False, y=0.45, garis=0.96, garis_skala=2)
shot('menteri', 'mural/menteri.mp4', 1.0, 6.0, 300, 250, x=0.5, zoom=1.25, y=0.42, wajah=False)

# --- S1: Prof. Ibnu Sina ---
KAM.append([DARI - 1, DARI - 0.5, S[0], S[0]])
mural(122.75, 'ibnu', S[0] + 30, 120)
stensil(W('Ibnu', 123.4) + 0.25, [S[0] + 20, 782, 500, 80],
        [{'isi': 'PROF. IBNU SINA CHANDRANEGARA', 'px': 25}, {'isi': 'AHLI HUKUM ADMINISTRASI NEGARA', 'px': 17}])
# --- S2: aturan 8 persen, kuota awal; 92 : 8 atau 50 : 50 ---
kamera(W('bahwa', 127.7) - 0.6, W('bahwa', 127.7) + 0.3, S[0], S[1])
mural(W('aturan', 128.0) - 0.1, 'jemaah', S[1] + 10, 250)
stensil(W('8', 128.5) - 0.05, [S[1] + 60, 128, 420, 110], [{'isi': '8 %', 'px': 96}], merah=True, tetes=5)
stensil(W('92', 133.8) - 0.05, [S[1] + 10, 528, 255, 70], [{'isi': '92 : 8', 'px': 54}])
stensil(W('50', 136.2) - 0.05, [S[1] + 275, 528, 255, 70], [{'isi': '50 : 50', 'px': 54}])
# --- S3: kewenangan (cap) · auditor menghitung · bacaan yang sama dengan jaksa ---
kamera(137.55, 138.45, S[1], S[2])
t_bacaan = W('bacaan', 145.0)
mural(W('pelaksanaan', 138.6) - 0.1, 'cap', S[2] + 20, 118, beku=t_bacaan - 0.9)
mural(W('Auditor', 141.2) - 0.1, 'auditor', S[2] + 20, 395)
rol(t_bacaan - 0.9, [S[2] + 14, 112, 512, 272])
mural(t_bacaan - 0.1, 'buku', S[2] + 20, 118)
# --- S4: empat akademisi; hanya satu sependapat dengan jaksa; keselamatan jemaah ---
kamera(W('Tapi', 147.1) - 0.45, W('Tapi', 147.1) + 0.45, S[2], S[3])
t_hanya = W('hanya', 150.7)
for i, n in enumerate(['ak1', 'ak2', 'ak3', 'ak4']):
    mural(W('akademisi', 148.1) - 0.2 + i * 0.22, n, S[3] + 10 + i * 130, 130, cat=0.5, **({} if i == 0 else {'beku': t_hanya - 0.05}))
MU[-4]['merah'] = W('satu', 151.0)
rol(t_hanya - 0.05, [S[3] + 138, 124, 396, 282], dur=0.8)
mural(W('sependapat', 151.6) + 0.1, 'jaksa', S[3] + 140, 130)
mural(W('membenarkan', 153.8) - 0.1, 'kursiroda', S[3] + 20, 418)
# --- S5: tafsir = satu dari beberapa bacaan · hakim menimbang · menteri dipenjara ---
kamera(W('Jadi', 157.4) - 0.45, W('Jadi', 157.4) + 0.45, S[3], S[4])
t_hakim = W('hakim', 163.7)
mural(W('tafsir', 158.1) - 0.1, 'buku2', S[4] + 20, 118, beku=t_hakim - 1.1)
rol(t_hakim - 1.1, [S[4] + 14, 112, 512, 272])
mural(t_hakim - 0.15, 'majelis', S[4] + 20, 118)
mural(W('menteri', 165.9) - 0.1, 'menteri', S[4] + 120, 392)
stensil(W('dipenjara', 166.7) - 0.05, [S[4] + 105, 384, 330, 266], bentuk='jeruji', merah=True, tetes=6, tahan=0.6)

json.dump({'shot': list(SHOT.values())}, open(os.path.join(K, 'rencana.json'), 'w'), indent=1)
json.dump({'dari': DARI, 'sampai': SAMPAI, 'kamera': KAM, 'mural': MU, 'stensil': ST, 'rol': RO,
           'tembok': {'lebar': 3120, 'diff': f'{PH}/plastered_wall_04/plastered_wall_04/plastered_wall_04_diff_2k.jpg',
                      'nor': f'{PH}/plastered_wall_04/plastered_wall_04/plastered_wall_04_nor_gl_2k.jpg',
                      'noda': f'{PH}/concrete_wall_003/concrete_wall_003/concrete_wall_003_diff_2k.jpg'},
           'bunyi': [[b[0], round(b[1], 3)] + b[2:] for b in BUNYI], 'belok': W('Tapi', 147.1),
           'watak': {'semprot': [0.02, 12.0, 0.4, 'potong'], 'rol': [0.0, 22.0, 1.5, 'potong']},
           'gain': {'semprot': 0, 'rol': 0}}, open(os.path.join(K, 'adegan.json'), 'w'), indent=1)
print(len(SHOT), 'shot ·', len(MU), 'mural ·', len(ST), 'stensil ·', len(RO), 'rol ·', len(BUNYI), 'bunyi')
