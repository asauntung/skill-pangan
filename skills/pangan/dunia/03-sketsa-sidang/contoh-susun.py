"""SUSUN Sketsa Sidang → adegan.json. Satu lembar kertas panjang (lebar 1080 desain); setiap kalimat menggoreskan gambarnya
HARFIAH pada kata kerjanya; kamera turun pelan mengikuti goresan yang sedang tumbuh. Koreksi = ubah di sini, tangkap ulang (±1 mnt).
python3 susun.py <folder_proyek>"""
import json, os, sys
PROJ = sys.argv[1]; BIN = os.path.join(PROJ, '_bin')
K = json.load(open(os.path.join(BIN, 'kata-onset.json')))['kata']
def W(kata, rencana):
    h = [k['mulai_onset'] for k in K if k['teks'].lower().strip('.,?!"\'') == kata.lower()]
    d = min(h, key=lambda t: abs(t - rencana)) if h else rencana
    return round(d if abs(d - rencana) < 2 else rencana, 2)
DARI, SAMPAI = 59.0, 110.3
M = json.load(open(os.path.join(BIN, 'sketsa', 'tex', 'meta.json')))
def tinggi(nama, lebar): return lebar * M[nama]['h'] / M[nama]['w']

# elemen: gambar (tex), letak kiri-atas (x, y) + lebar desain, mulai gores (t0) + lama (dur)
E = []
def el(id_, tex, x, y, w, t0, dur, gelap=1.0, cermin=0, andaian=0):
    E.append({'id': id_, 'tex': tex, 'x': x, 'y': y, 'w': w, 'h': round(tinggi(tex, w)), 't0': t0, 'dur': dur, 'gelap': gelap,
              'cermin': cermin, 'andaian': andaian})
T = {k: W(k.split('#')[0], v) for k, v in {
    'budi': 59.31, 'himpuh': 60.90, 'dihadirkan#1': 61.50, 'ditanya': 62.67, 'fee': 65.86, 'diserahkan': 66.95, 'pernah': 70.21,
    'ahmad': 71.06, 'dihadirkan#2': 73.14, 'menerangkan': 74.44, 'urusan': 78.02, 'satu-satunya': 80.35, 'hubungi': 81.96,
    'agus': 84.10, 'perintah': 87.31, 'tidak': 88.74, 'menteri': 90.48, 'lalu': 91.32, 'uang': 94.12, 'prof': 95.85,
    'dihadirkan#4': 98.58, 'staf': 101.48, 'menerima': 102.30, 'tanpa': 103.11, 'dipersalahkan': 107.09, 'jawabannya': 108.14,
    'jelas': 109.33}.items()}

# P1 ruang sidang Tipikor: meja majelis, Garuda Pancasila, saksi dari belakang, jaksa berdiri
el('majelis', 'majelis', 40, 120, 1000, DARI - 0.6, 3.0, 1.0)
lx, ly, lr = M['majelis']['lambang']; gw = 210
el('garuda', 'garuda', round(40 + lx * 1000 - gw / 2), round(120 + ly * 666 - 0.55 * tinggi('garuda', gw)), gw, DARI + 0.9, 1.8)
el('budi', 'saksi', 380, 560, 300, T['budi'], 1.6)
el('jaksa1', 'jaksa', 760, 620, 270, T['dihadirkan#1'] - 0.1, 1.3, 1.5)
# P2 amplop fee: diserahkan → "Tidak pernah" = coret merah
el('amplop1', 'amplop', 60, 1240, 960, T['fee'] - 0.2, 1.9)
# P3 Ahmad Taufik (saksi kedua) + tangan di mikrofon: "menerangkan"
el('taufik', 'saksi', 50, 2000, 270, T['ahmad'], 1.4, 1.0, cermin=1)
el('mik1', 'mikrofon', 300, 1990, 740, T['menerangkan'] - 0.2, 1.8)
# P4 menelepon: satu-satunya orang Kemenag yang ia hubungi
el('telepon', 'telepon', 640, 2640, 330, T['satu-satunya'] - 0.1, 1.7)
# P5 perintah: tangan menolak — "tidak pernah menerimanya"
el('tolak', 'tolak', 40, 3330, 1000, T['perintah'] - 0.1, 1.6)
# P6 ahli: Prof. Romli dihadirkan jaksa, ditanya jaksa sendiri
el('romli', 'saksi', 330, 4120, 290, T['prof'], 1.5)
el('jaksa2', 'jaksa', 680, 4150, 260, T['dihadirkan#4'] - 0.3, 1.3, 1.5)
# P7 andaian: staf khusus menerima uang (garis lebih tipis) → "Jelas tidak." = coret merah
el('amplop2', 'amplop', 60, 4760, 960, T['staf'] - 0.1, 1.9, 0.75, andaian=1)
# P8 jawaban ahli: tangan di mikrofon
el('mik2', 'mikrofon', 160, 5460, 760, T['jawabannya'] - 0.2, 1.5)

# keterangan tulisan tangan (Caveat): nama + peran; aksen merah untuk benda kunci
KET = [
    {'teks': 'Budi Darmawan', 'sub': 'Ketua Umum Himpuh · saksi jaksa', 'x': 70, 'y': 1095, 't0': T['himpuh'] - 0.4},
    {'teks': 'jaksa', 'sub': '', 'x': 820, 'y': 1000, 't0': T['dihadirkan#1'] + 0.6},
    {'teks': 'fee percepatan', 'sub': '', 'x': 640, 'y': 1300, 't0': T['fee'] + 0.6, 'aksen': 1},
    {'teks': 'Ahmad Taufik', 'sub': 'pengurus Himpuh · saksi jaksa', 'x': 60, 'y': 2520, 't0': T['ahmad'] + 0.5},
    {'teks': "M. Agus Syafi'", 'sub': 'Kemenag · saksi jaksa', 'x': 70, 'y': 2900, 't0': T['agus'] - 0.2},
    {'teks': 'perintah?', 'sub': '', 'x': 640, 'y': 3420, 't0': T['perintah'] + 0.3, 'aksen': 1},
    {'teks': 'Prof. Romli Atmasasmita', 'sub': 'ahli pidana · dihadirkan jaksa', 'x': 60, 'y': 4660, 't0': T['prof'] + 0.4},
    {'teks': 'staf khusus', 'sub': 'andaian dalam pertanyaan jaksa', 'x': 600, 'y': 4800, 't0': T['staf'] + 0.3, 'aksen': 1},
]
# goresan tangan: panah kontak (Budi → Agus), coret ✕ merah
GARIS = [
    {'jenis': 'panah', 'dari': [330, 2930], 'ke': [600, 2900], 't0': T['hubungi'], 'dur': 0.8},
    {'jenis': 'coret', 'pusat': [470, 1560], 'r': 260, 't0': T['pernah'] - 0.2, 'dur': 0.6},
    {'jenis': 'coret', 'pusat': [470, 5080], 'r': 260, 't0': T['jelas'] - 0.15, 'dur': 0.6},
]
# kamera: pusat-y lembar (desain) — turun pelan mengikuti goresan; tiap ketukan menyingkap panel berikutnya
KAM = [(DARI - 1, 820), (T['ditanya'], 880), (T['fee'] - 0.5, 1130), (T['pernah'] + 0.6, 1500), (T['ahmad'] - 0.4, 1900),
       (T['urusan'], 2300), (T['satu-satunya'] - 0.5, 2560), (T['agus'] + 1.2, 2900), (T['perintah'] - 0.6, 3300),
       (T['menteri'] + 0.6, 3620), (T['lalu'] + 0.3, 3800), (T['prof'] - 0.3, 4080), (T['dihadirkan#4'] + 1.0, 4380),
       (T['staf'] - 0.4, 4720), (T['tanpa'] + 1.0, 5000), (T['jawabannya'] - 0.4, 5420), (SAMPAI, 5520)]
json.dump({'dari': DARI, 'sampai': SAMPAI, 'el': E, 'ket': KET, 'garis': GARIS, 'kam': KAM}, open(os.path.join(BIN, 'sketsa', 'adegan.json'), 'w'),
          ensure_ascii=False, indent=1)
print('adegan', len(E), 'elemen ·', {k: v for k, v in T.items()})
