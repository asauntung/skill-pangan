"""Komposit pilot: bingkai 3D + subtitle satu baris tenang + logo + butir film + campuran suara → mp4.
python3 komposit.py <folder_proyek> <dir_bingkai> <keluar.mp4> [--sampai 55.8]
Subtitle: potong biasa (tanpa pop, tanpa per kata), maks ±34 karakter, dipecah di tanda baca.
Opsi (nilai = bawaan):
  --dunia NAMA           WAJIB: studio, sketsa, rotoskop, cukil, mural, hitung, pindai, papan
  --adegan <json>        waktu + jenis bunyi dari dunia (semua dunia kecuali studio); isinya punya "dari"
  --sampai 55.8          panjang keluaran (dtk) · --dari 0  mulai dari detik narasi ini · --kata-sampai (sampai−1,6)  subtitle berhenti di sini
  --musik <wav>          musik latar · --musik-mulai 0  detik awal di berkas musik · --henti 40.15,40.85  rentang musik turun sebelum belokan
  --sub-y 1350           letak subtitle · --sub-pelat  pelat gelap tembus · --sub-gelap  teks gelap · --sub-gelap-rentang a,b  gelap hanya di [a, b)
  --sub-baris <json>     baris subtitle disusun tangan [[t0, t1, teks], …] · --kering  cetak baris subtitle lalu berhenti (tanpa render)
  --terang               tanpa vinyet, butir film lebih halus · --stem  simpan stem SFX (_bin/komposit/sfx-stem.wav) untuk selaras.py cek"""
import json, os, sys, subprocess, glob, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PROJ, FR, KELUAR = sys.argv[1:4]
SAMPAI = float(sys.argv[sys.argv.index('--sampai') + 1]) if '--sampai' in sys.argv else 55.8
BIN = os.path.join(PROJ, '_bin')
TMP = os.path.join(BIN, 'komposit'); os.makedirs(TMP, exist_ok=True)
HURUF = os.path.expanduser('~/.claude/skills/pangan/hf/huruf/PlusJakartaSans-SemiBold.ttf')
LOGO = os.path.expanduser('~/.claude/skills/pangan/engine/public/_skill/logo-pamitnya-ngantor.png')
PUSTAKA = os.path.expanduser('~/Video-Pamitnya/Pustaka')
FPS = 30

# ---- baris subtitle: per frasa; frasa panjang dibelah seimbang, tidak memisahkan angka-satuan / nama ----
DARI = float(sys.argv[sys.argv.index('--dari') + 1]) if '--dari' in sys.argv else 0.0   # potongan dimulai di detik narasi ini
BATAS_KATA = float(sys.argv[sys.argv.index('--kata-sampai') + 1]) if '--kata-sampai' in sys.argv else SAMPAI - 1.6
K = [dict(k, mulai=k['mulai'] - DARI, selesai=k['selesai'] - DARI) for k in json.load(open(os.path.join(BIN, 'kata.json')))['kata']
     if DARI - 0.05 <= k['mulai'] and k['mulai'] - DARI < BATAS_KATA]
SATUAN = {'persen', '%', 'tahun', 'bulan', 'hari', 'miliar', 'juta', 'triliun', 'ribu', 'rupiah', 'orang', 'banding', 'desember'}
PENGANTAR_ANGKA = {'banding', 'rp', 'pasal', 'ayat', 'nomor', 'no', 'tahun', 'sekitar'}
LEKAT = {'rekomendasi', 'satu', 'suara', 'agama', 'tahun', 'bulan', 'persen', 'desember', 'haji', 'haji.', 'hukum.', 'khusus.', 'banding', 'terdapat'}
frasa, cur = [], []
for i, k in enumerate(K):
    cur.append(k)
    nxt = K[i + 1] if i + 1 < len(K) else None
    gelar = re.fullmatch(r"[A-Z]\.|Prof\.|Dr\.|Ir\.|H\.|KH\.|St\.", k['teks']) is not None   # inisial/gelar melekat ke nama sesudahnya
    if not gelar and (k['teks'].endswith(('.', ',', '?', '!', '"', ':')) or not nxt or nxt['mulai'] - k['selesai'] > 0.35):
        frasa.append(cur); cur = []
def belah(b):
    s = ' '.join(x['teks'] for x in b)
    if len(s) <= 38 or len(b) < 4:
        return [b]
    best, skor = None, 1e9
    for c in range(2, len(b) - 1):
        kiri = ' '.join(x['teks'] for x in b[:c])
        if (b[c]['teks'][0].isupper() or b[c]['teks'].startswith(('al-', 'at-', 'asy-', 'an-', 'ar-', 'bin', 'ba\''))) and b[c - 1]['teks'][0].isupper():
            continue
        w_, w0 = b[c]['teks'].lower().strip(',.'), b[c - 1]['teks'].lower().strip(',.')
        if w_ in LEKAT or (w0[:1].isdigit() and w_ in SATUAN) or (w_[:1].isdigit() and w0 in PENGANTAR_ANGKA):
            continue                       # angka-satuan, "92 banding 8", "Pasal 9", "Rp 622" tetap satu baris
        sk = abs(len(kiri) - len(s) / 2)
        if sk < skor: best, skor = c, sk
    return belah(b[:best]) + belah(b[best:]) if best else [b]
baris = []
for b in frasa:
    for x in belah(b):
        if baris and len(' '.join(y['teks'] for y in x)) < 9 and len(' '.join(y['teks'] for y in baris[-1] + x)) <= 40 \
                and x[0]['mulai'] - baris[-1][-1]['selesai'] < 0.35:
            baris[-1] += x
        else:
            baris.append(x)
SUB = []
for j, b in enumerate(baris):
    t0 = b[0]['mulai']
    t1 = baris[j + 1][0]['mulai'] if j + 1 < len(baris) else min(SAMPAI, b[-1]['selesai'] + 0.6)
    t1 = min(t1, b[-1]['selesai'] + 0.7)
    SUB.append((t0, t1, ' '.join(x['teks'] for x in b).rstrip(',')))
if '--sub-baris' in sys.argv:   # baris subtitle disusun tangan [[t0, t1, teks], …] (mis. kutipan tidak dipotong)
    SUB = [tuple(x) for x in json.load(open(sys.argv[sys.argv.index('--sub-baris') + 1]))]

PELAT = '--sub-pelat' in sys.argv   # pelat gelap tembus di belakang teks putih: terbaca di latar terang, gelap, maupun campuran
f = ImageFont.truetype(HURUF.replace('SemiBold', 'Bold') if PELAT else HURUF, 54 if PELAT else 50)
img_in = []
for j, (t0, t1, s) in enumerate(SUB):
    im = Image.new('RGBA', (1080, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = d.textlength(s, font=f)
    if w > 960:
        f2 = ImageFont.truetype(f.path, int(f.size * 960 / w)); w = d.textlength(s, font=f2)
    else:
        f2 = f
    x = (1080 - w) / 2
    if PELAT:
        bb = d.textbbox((x, 50), s, font=f2)
        ImageDraw.Draw(im).rounded_rectangle((bb[0] - 30, bb[1] - 18, bb[2] + 30, bb[3] + 20), radius=18, fill=(10, 12, 16, 184))
        ImageDraw.Draw(im).text((x, 50), s, font=f2, fill=(250, 248, 243, 255))
        p = os.path.join(TMP, f'sub{j:02d}.png'); im.save(p); img_in.append((p, t0, t1)); continue
    bay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    # subtitle gelap (teks gelap berpendar terang) untuk latar terang; --sub-gelap-rentang a,b = hanya baris yang mulai di [a, b)
    if '--sub-gelap-rentang' in sys.argv:
        ra, rb = map(float, sys.argv[sys.argv.index('--sub-gelap-rentang') + 1].split(','))
        TERANG = ra <= t0 < rb
    else:
        TERANG = '--sub-gelap' in sys.argv
    ImageDraw.Draw(bay).text((x, 52), s, font=f2, fill=(245, 239, 227, 255) if TERANG else (0, 0, 0, 210), stroke_width=10 if TERANG else 0, stroke_fill=(245, 239, 227, 255))
    bay = bay.filter(ImageFilter.GaussianBlur(9))
    im = Image.alpha_composite(bay, im)
    ImageDraw.Draw(im).text((x, 50), s, font=f2, fill=(38, 33, 28, 255) if TERANG else (246, 242, 234, 255))
    p = os.path.join(TMP, f'sub{j:02d}.png'); im.save(p); img_in.append((p, t0, t1))
json.dump(SUB, open(os.path.join(TMP, 'subtitle.json'), 'w'), ensure_ascii=False, indent=1)
if '--kering' in sys.argv:
    [print(f'{a:6.2f}-{b:6.2f} {t}') for a, b, t in SUB]; sys.exit()

lg = Image.open(LOGO).convert('RGBA').resize((190, 119), Image.LANCZOS)
lg.putalpha(lg.getchannel('A').point(lambda v: int(v * 0.55)))
lg.save(os.path.join(TMP, 'logo.png'))

# ---- suara ----
narasi = os.path.join(BIN, 'publik', 'narasi.wav')
def arg(n, d=None): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
_lagu = sorted(glob.glob(os.path.join(PUSTAKA, 'musik', '*', '*.wav')))   # bawaan: lagu pertama di pustaka musik
musik = arg('--musik', _lagu[0] if _lagu else os.path.join(PUSTAKA, 'musik', '(kosong)'))
if not os.path.exists(musik):   # pustaka musik masih kosong: lanjut tanpa musik
    if '--musik' in sys.argv: sys.exit(f'komposit.py: musik tidak ada: {musik}')
    print('PERINGATAN: belum ada musik di', os.path.join(PUSTAKA, 'musik'), '- dirender tanpa musik (pilih lagu dengan --musik <berkas>)')
    musik = os.path.join(TMP, 'hening.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anoisesrc=a=0.00001:r=48000', '-t', '400', '-ac', '2', musik], check=True)
MUSIK_MULAI = float(arg('--musik-mulai', 0))
SUB_Y = int(arg('--sub-y', 1350))
HENTI = [float(x) for x in arg('--henti', '40.15,40.85').split(',')]  # musik turun sesaat sebelum belokan
def sfx(pola):
    g = sorted(glob.glob(os.path.join(PUSTAKA, 'sfx', pola)) + glob.glob(os.path.join(PROJ, pola)))
    return g[0] if g else None
# bunyi dasar dari pustaka (~/Video-Pamitnya/Pustaka/sfx, dibuat bahan/buat-bunyi.sh); berkas di folder proyek dengan pola yang sama didahulukan
CAP, HAL, KRT = sfx('127-ketuk-kayu/*.flac'), sfx('214-halaman-buku/*.flac'), sfx('115-gesek/*.flac')
if '--dunia' not in sys.argv: sys.exit('komposit.py: --dunia wajib diisi (studio, sketsa, rotoskop, cukil, mural, hitung, pindai, papan)')
DUNIA = sys.argv[sys.argv.index('--dunia') + 1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cap
_g = cap.periksa(FR, DUNIA)          # dunia lukis: gambar wajib keluaran mesinnya, bukan footage mentah/berfilter
if _g: sys.exit(_g)
MRK, BOOM = sfx('108-marker-pen-draw/*.flac'), sfx('002-boom*/*.flac')
JATUH = sfx('202-foto-ganti/*.flac')
PILAH = sfx('220-kertas-sobek/*.flac')
WUS = sfx('213-whoosh-lembut/*.flac')
RISER = sfx('072-riser/*.flac')
GEMURUH = sfx('216-gemuruh/*.flac')
# watak tiap berkas: (onset, panjang bagian yang berbunyi) — diukur dari gelombang
WATAK = {KRT: (0.0, 0.6), CAP: (0.0, 0.2), HAL: (0.05, 0.85), MRK: (0.0, 1.3), BOOM: (0.0, 2.5),
         JATUH: (0.0, 0.25), PILAH: (0.0, 0.7), WUS: (0.1, 0.75), GEMURUH: (0.5, 1.9), RISER: (0.0, 2.2)}
_KO = os.path.join(BIN, 'kata-onset.json')   # dari skrip/selaras.py (librosa): onset akustik tiap kata
_KON = json.load(open(_KO))['kata'] if os.path.exists(_KO) else []
def W(kata, ke=0, cadang=None):
    """onset akustik kemunculan ke-`ke` dari `kata`; cadang bila belum dianalisis"""
    h = [k['mulai_onset'] - DARI for k in _KON if k['teks'].lower().strip('.,?!"\'') == kata.lower()]
    if not h: return cadang
    if cadang is not None:   # kemunculan TERDEKAT dengan waktu rencana (kata seperti "lalu" muncul berkali-kali)
        d = min(h, key=lambda t: abs(t - cadang)); return d if abs(d - cadang) < 2.0 else cadang
    return h[ke] if len(h) > ke else cadang
def ev(f, t, db, dur=None):
    """bunyi untuk satu gerak: hentak di t, bagian berbunyi diregang/dipotong sepanjang dur gerak"""
    return (f, t, db, dur)
if DUNIA == 'studio':
    ZP = os.path.join(BIN, 'sfx-zip')
    def cari(pola):
        g = sorted(glob.glob(os.path.join(ZP, '**', pola), recursive=True)); return g[0] if g else None
    GESER, DEBUM, LASER = cari('geser*.wav'), cari('debum*.wav'), cari('laser*.wav')
    for f_, w_ in ((GESER, (0.25, 2.74)), (DEBUM, (0.01, 0.39)), (LASER, (0.29, 2.83))):
        if f_: WATAK[f_] = w_
    GESER = GESER or GEMURUH; DEBUM = DEBUM or BOOM
    BUNYI = [ev(WUS, a, -23, b - a) for a, b in ((3.4, 4.4), (12.0, 12.8), (22.0, 23.2), (34.6, 35.8), (42.0, 43.2), (50.6, 52.4), (54.8, 56.2), (59.2, 61.0))]
    if LASER: BUNYI += [ev(LASER, 5.2, -19, 1.8), ev(LASER, 7.0, -23, 1.6)]
    BUNYI += [ev(DEBUM, 22.65, -21)]
    for t in (25.05, 35.45, 42.54):
        BUNYI += [ev(GESER, t, -14, 1.3), ev(DEBUM, t + 1.3, -20)]
    BUNYI += [ev(GESER, 51.36, -12, 1.34), ev(DEBUM, 52.7, -11), ev(GESER, 55.1, -21, 0.8), ev(GESER, 56.0, -17, 2.9)]
    BUNYI += [ev(GEMURUH, 59.3, -16)]
elif DUNIA == 'pindai':
    # pemindai sinar-X: dengung motor ban SEPANJANG ban berjalan (mulai/henti), benda mendarat di wadah (plastik/kertas/logam
    # menurut bahannya, berurutan seperti jatuhnya), dengung sinar saat TEMBUS menyapu, gemuruh di belokan. Waktu dari adegan-ekspor.json.
    AD = json.load(open(arg('--adegan'))); d0 = AD['dari']; T = lambda x: x - d0
    ZP = os.path.join(BIN, 'sfx-zip')
    def cari(pola):
        g = sorted(x for x in glob.glob(os.path.join(ZP, '**', pola), recursive=True) if '__MACOSX' not in x); return g[0] if g else None
    BAN, BAN2 = cari('ban-mesin*.wav'), cari('ban-bagasi*.wav')
    BAKI, GESER_P = cari('baki*.wav'), cari('wadah-geser*.wav')
    SOROT, LOGAM = cari('sorot*.wav'), cari('logam*.wav')
    for f_, w_ in ((SOROT, (0.06, 1.8)), (LOGAM, (0.10, 0.2)), (BAKI, (0.03, 0.45)), (BAN2, (0.0, 6.0, 3.0, 'potong')), (GESER_P, (0.05, 1.2)),
                   (BAN, (0.0, 6.0, 4.0, 'potong'))):
        if f_: WATAK[f_] = w_
    BUNYI = []
    for sg in AD['sabuk']:
        a_, b_ = max(0.0, T(sg['t0'])), T(sg['t1'])
        if b_ <= 0.05: continue
        if BAN2: BUNYI.append(ev(BAN2, a_, -16, b_ - a_))
        if BAN: BUNYI.append(ev(BAN, a_, -26, b_ - a_))
        if not (BAN or BAN2): BUNYI.append(ev(WUS, a_, -25, b_ - a_))
        if GESER_P and a_ > 1: BUNYI.append(ev(GESER_P, a_ + 0.2, -16, min(1.2, b_ - a_)))   # wadah bergeser di atas ban
    grup = []
    for j in sorted(AD['jatuh'], key=lambda x: x['t']):
        if grup and j['t'] - grup[-1][-1]['t'] < 0.09 and j['induk'] == grup[-1][-1]['induk']: grup[-1].append(j)
        else: grup.append([j])
    for gp in grup:
        t_ = T(gp[0]['t']); n = len(gp); db = -9 + min(4, n - 1) * 1.2
        f_ = BAKI if BAKI and gp[0]['induk'] == 'baki' else JATUH          # jatuh ke baki plastik = bunyi baki; kertas/amplop = kertas jatuh
        BUNYI.append(ev(f_, t_, db))
        if LOGAM and any(x['id'].startswith(('kunci', 'koin', 'arloji')) for x in gp): BUNYI.append(ev(LOGAM, t_, db - 10))   # denting logam tipis
    for tb in AD['tembus']:
        if SOROT: BUNYI.append(ev(SOROT, T(tb['t0']), -18, tb['t1'] - tb['t0']))
    tl = [sg for sg in AD['sabuk'] if sg['t0'] > 50]
    if tl: BUNYI.append(ev(GEMURUH, T(tl[0]['t0']) - 0.3, -16))
elif DUNIA == 'rotoskop':
    # rotoskop lukis: foley HANYA untuk tindakan yang terlihat di footage (pena menulis, map ditutup, amplop bergeser, kertas dibuka)
    # pada detik yang sama dengan gambarnya; gemuruh di belokan. Waktu dari rencana.json (+ 'bunyi' per shot).
    AD = json.load(open(arg('--adegan'))); d0 = AD['dari']; T = lambda x: x - d0
    PETA = {'pena': (MRK, -24), 'map': (HAL, -18), 'geser': (KRT, -17), 'kertas': (PILAH, -20), 'jatuh': (JATUH, -20)}
    BUNYI = []
    # potongan antarshot = potong keras TANPA bunyi (desir di potongan terdengar seperti kuas tanpa gerak di gambar)
    for sh in AD['shot']:
        for b in sh.get('bunyi', []):                       # [jenis, detik dalam shot, durasi]
            f_, db = PETA[b[0]]; BUNYI.append(ev(f_, T(sh['t'] + b[1]), db, b[2] if len(b) > 2 else None))
    if AD.get('belok'): BUNYI.append(ev(GEMURUH, T(AD['belok']) - 0.3, -16))
elif DUNIA == 'cukil':
    # cetak cukil: bunyi HANYA untuk tindakan yang terlihat: rol tinta menyapu balok, pahat mencukil (sepanjang ukiran),
    # cap ditekan, halaman dibalik, map diserahkan (detik dari footage). Waktu & jenis dari adegan.json ('bunyi': [jenis, t, dur]).
    AD = json.load(open(arg('--adegan'))); d0 = AD['dari']; T = lambda x: x - d0
    _c = sorted(glob.glob(os.path.join(BIN, 'sfx-zip', 'cukil', '**', '*.wav'), recursive=True))
    CUKIL = _c[0] if _c else MRK
    if _c: WATAK[CUKIL] = (0.05, 0.6, 2.6)          # (onset, badan, mulai-potong): bagian goresan pahat yang rapat
    PETA = {'cukil': (CUKIL, -19), 'rol': (KRT, -22), 'cap': (CAP, -10), 'halaman': (HAL, -15), 'map': (PILAH, -19),
            'kertas': (KRT, -20), 'jatuh': (JATUH, -19)}
    BUNYI = [ev(PETA[b[0]][0], T(b[1]), PETA[b[0]][1] + (b[3] if len(b) > 3 else 0), b[2] if len(b) > 2 and b[2] else None)
             for b in AD.get('bunyi', [])]
    if AD.get('belok'): BUNYI.append(ev(GEMURUH, T(AD['belok']) - 0.3, -16))
elif DUNIA == 'mural':
    # mural tembok: bunyi HANYA untuk tindakan yang terlihat: kaleng disemprot (sosok dicat masuk, stensil), rol kapur menutup cat,
    # kamera digeser sepanjang tembok (whoosh lembut). Berkas SFX di _bin/sfx-zip/mural/<semprot|rol>/; dipotong, tidak diregang.
    AD = json.load(open(arg('--adegan'))); d0 = AD['dari']; T = lambda x: x - d0
    def _ms(k, cad):
        g_ = sorted(glob.glob(os.path.join(BIN, 'sfx-zip', 'mural', k, '**', '*.wav'), recursive=True)); return g_[0] if g_ else cad
    MS = {'semprot': _ms('semprot', None), 'rol': _ms('rol', KRT)}
    for k_, w_ in AD.get('watak', {}).items():
        if MS.get(k_): WATAK[MS[k_]] = tuple(w_)
    PETA = {'semprot': (MS['semprot'], -21), 'rol': (MS['rol'], -17), 'wus': (WUS, -25), 'cap': (CAP, -12), 'halaman': (HAL, -16)}
    GAIN = AD.get('gain', {})
    BUNYI = [ev(PETA[b[0]][0], T(b[1]), PETA[b[0]][1] + GAIN.get(b[0], 0) + (b[3] if len(b) > 3 else 0), b[2] if len(b) > 2 and b[2] else None)
             for b in AD.get('bunyi', []) if T(b[1]) >= 0]
    if AD.get('belok'): BUNYI.append(ev(GEMURUH, T(AD['belok']) - 0.3, -16))
elif DUNIA == 'hitung':
    # lembar hitung: kertas bergeser saat foto mendarat, kertas dipilah sepanjang bundel dihitung, pena sepanjang garis tumbuh,
    # goresan tegas untuk coret, cap untuk kata putus, whoosh lembut saat kamera pindah bagian. Waktu dari bunyi.json proyek
    # ('bunyi': [jenis, t, dur?, selisih dB?], 'belok': detik belokan).
    AD = json.load(open(arg('--adegan'))); d0 = AD['dari']; T = lambda x: x - d0
    PETA = {'kartu': (KRT, -24), 'hitung': (PILAH, -21), 'gores': (MRK, -25), 'coret': (MRK, -18), 'cap': (CAP, -16),
            'halaman': (HAL, -19), 'wus': (WUS, -25)}
    BUNYI = [ev(PETA[b[0]][0], T(b[1]), PETA[b[0]][1] + (b[3] if len(b) > 3 else 0), b[2] if len(b) > 2 and b[2] else None)
             for b in AD.get('bunyi', [])]
    if AD.get('belok'): BUNYI.append(ev(GEMURUH, T(AD['belok']) - 0.3, -16))
elif DUNIA == 'papan':
    # papan penyelidik: kertas/foto/label mendarat di papan = kertas jatuh lembut; poster/peta = halaman; benda potongan = jatuh;
    # pin ditekan = kertas tipis; segel = cap; spidol/benang = goresan spidol; benda keluar = kertas bergeser. Waktu dari adegan.json.
    AD = json.load(open(arg('--adegan'))); d0 = AD['dari']; T = lambda x: x - d0
    PETA = {'kertas': (KRT, -22), 'halaman': (HAL, -18), 'jatuh': (JATUH, -20), 'pin': (JATUH, -30), 'cap': (CAP, -15),
            'spidol': (MRK, -21), 'benang': (MRK, -27), 'geser': (KRT, -20)}
    BUNYI = [ev(PETA[b[0]][0], T(b[1]), PETA[b[0]][1] + (b[3] if len(b) > 3 else 0), b[2] if len(b) > 2 and b[2] else None)
             for b in AD.get('bunyi', []) if T(b[1]) >= 0]
    if AD.get('belok'): BUNYI.append(ev(GEMURUH, T(AD['belok']) - 0.3, -18))
elif DUNIA == 'sketsa':
    # sketsa sidang: bunyi pena di kertas SEPANJANG goresan (diregang), tulisan tangan = goresan pendek, coret = goresan tegas,
    # panel baru = kertas bergeser lembut. Waktu dari adegan.json (satu sumber dengan gambar).
    AD = json.load(open(arg('--adegan'))); d0 = AD['dari']; T = lambda x: x - d0
    BUNYI = []
    for e in AD['el']:
        BUNYI.append(ev(MRK, T(e['t0']), -25 if e.get('andaian') else -22, e['dur']))
    for k in AD['ket']:
        BUNYI.append(ev(MRK, T(k['t0']), -27, 1.4 if k.get('sub') else 0.7))
    for g in AD['garis']:
        BUNYI.append(ev(MRK, T(g['t0']), -16 if g['jenis'] == 'coret' else -21, g['dur']))
    awal = sorted({round(e['t0'], 1) for e in AD['el'] if e['tex'] in ('amplop', 'mikrofon', 'telepon', 'tolak')})
    BUNYI += [ev(KRT, T(t_) - 0.3, -27, 0.8) for t_ in awal]
else:
    BUNYI = []
BUNYI = [b for b in BUNYI if b[0]]
json.dump([{'t': round(b[1], 3), 'nama': os.path.basename(b[0])} for b in sorted(BUNYI, key=lambda b: b[1])],
          open(os.path.join(TMP, 'bunyi.json'), 'w'), indent=0)

ff = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error'] + (['-i', FR] if FR.endswith('.mp4') else ['-framerate', str(FPS), '-i', os.path.join(FR, 'f_%04d.png')])
for p, _, _ in img_in: ff += ['-i', p]
ff += ['-i', os.path.join(TMP, 'logo.png')]
na = 1 + len(img_in) + 1
ff += ['-i', narasi, '-i', musik]
for b in BUNYI: ff += ['-i', b[0]]
v = '[0:v]scale=1080:1920:flags=lanczos,format=yuv420p,' + ('noise=alls=2:allf=t[v0]' if '--terang' in sys.argv else 'noise=alls=5:allf=t,vignette=angle=PI/5[v0]')
cur = 'v0'
for j, (p, t0, t1) in enumerate(img_in):
    v += f';[{cur}][{j + 1}:v]overlay=0:{SUB_Y}:enable=\'between(t,{t0:.2f},{t1:.2f})\'[v{j + 1}]'; cur = f'v{j + 1}'
v += f';[{cur}][{na - 1}:v]overlay=818:96[vout]'
a = f'[{na}:a]atrim={DARI}:{DARI + SAMPAI},asetpts=N/SR/TB,afade=t=in:d=0.05,afade=t=out:st={SAMPAI - 0.03}:d=0.03[nar]'
a += f';[{na + 1}:a]atrim={MUSIK_MULAI}:{MUSIK_MULAI + SAMPAI},asetpts=N/SR/TB,volume=0.16,' \
     f"volume='if(between(t,{HENTI[0]},{HENTI[1]}),0.12,1)':eval=frame,afade=t=in:d=1.5,afade=t=out:st={SAMPAI - 2}:d=2[mus]"
mix = ['[nar]', '[mus]']
for i, (p, t, db, dur) in enumerate(BUNYI):
    w = WATAK.get(p, (0.0, None)); on, badan = w[0], w[1]
    rantai = [f'atrim=start={w[2]},asetpts=PTS-STARTPTS'] if len(w) > 2 else []
    if dur and len(w) > 3 and w[3] == 'potong':          # bunyi dengung/mesin: dipotong sepanjang gerak (motor naik-turun), tidak diregang
        on2 = on
        rantai += [f'atrim=0:{dur + 0.3:.3f}', 'afade=t=in:d=0.12', f'afade=t=out:st={max(0.1, dur - 0.25):.3f}:d=0.5']
    elif dur and badan:
        tempo = max(0.5, min(2.0, badan / dur))          # gerak lebih panjang -> bunyi diregang, nada tetap
        if abs(tempo - 1) > 0.05: rantai.append(f'atempo={tempo:.3f}')
        on2 = on / tempo
        rantai += [f'atrim=0:{on2 + dur + 0.12:.3f}', f'afade=t=out:st={on2 + dur - 0.1:.3f}:d=0.22']
    else:
        on2 = on
        if badan: rantai += [f'atrim=0:{on + badan + 0.25:.3f}', f'afade=t=out:st={on + badan - 0.05:.3f}:d=0.3']
    mulai = max(0, t - on2)
    rantai += [f'adelay={int(mulai * 1000)}|{int(mulai * 1000)}', f'volume={db}dB']
    a += f';[{na + 2 + i}:a]' + ','.join(rantai) + f'[s{i}]'; mix.append(f'[s{i}]')
a += f";{''.join(mix)}amix=inputs={len(mix)}:normalize=0,alimiter=limit=0.79,loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
ff += ['-filter_complex', v + ';' + a, '-map', '[vout]', '-map', '[aout]', '-t', str(SAMPAI),
       '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
       '-movflags', '+faststart', KELUAR]
os.makedirs(os.path.dirname(os.path.abspath(KELUAR)), exist_ok=True)
subprocess.run(ff, check=True)
if '--stem' in sys.argv and BUNYI:   # stem SFX saja → selaras.py cek <mp4> bunyi.json --stem
    fs = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error']
    for b in BUNYI: fs += ['-i', b[0]]
    st = a.split(';[' + str(na + 2) + ':a]', 1)[1] if BUNYI else ''
    st = '[' + str(na + 2) + ':a]' + st.split(';' + ''.join(mix))[0] if st else ''
    st = re.sub(r'\[(\d+):a\]', lambda m_: f'[{int(m_.group(1)) - na - 2}:a]', st)
    fs += ['-filter_complex', st + ';' + ''.join(f'[s{i}]' for i in range(len(BUNYI))) + f'amix=inputs={len(BUNYI)}:normalize=0[o]',
           '-map', '[o]', '-t', str(SAMPAI), os.path.join(TMP, 'sfx-stem.wav')]
    subprocess.run(fs, check=True)
print(json.dumps({'keluar': KELUAR, 'subtitle': len(SUB), 'sfx': len(BUNYI)}))
