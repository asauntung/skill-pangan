#!/usr/bin/env python3
"""PRATINJAU dunia gerak (11–19) sekali jalan: rekam → suara → lembar kontak → periksa. Berhenti pada tahap pertama yang gagal.

  $PY pratinjau.py <folder proyek> <keluar.mp4> [--potong a-b,a-b] [--sub-y 1350] [--pekerja 4] [--tanpa-rekam] [--final]
    --potong       rentang detik potongan cepat: tiap rentang satu lembar rapat (lembar.py, 12 bingkai/dtk)
    --sub-y        diteruskan ke periksa.py (dunia bersubtitle tetap: letak subtitlenya)
    --tanpa-rekam  gambar.mp4 yang ada dipakai lagi (hanya bunyi/musik berubah, atau gambarnya direkam dengan cara lain)
    --final        1080 px + suara.py --final; HANYA sesudah pengguna menyatakan final
Lembar: <folder>/_bin/periksa/<nama mp4>-{lembar,potong-N,tanda}.jpg. Log tiap tahap: <folder>/_bin/log/<nama mp4>-<tahap>.log.
Yang dicetak: ringkasan tiap tahap, semua peringatan, semua tanda periksa.py, dan jalur lembar yang WAJIB dilihat.
Rekam berjalan per potongan pendek dengan Chrome baru tiap potongan (Chrome headless bisa keluar sendiri sesudah ±30 dtk), lalu disambung
tanpa disandi ulang. Potongan yang gagal karena Chrome mati diulang sekali, lalu dibagi dua; galat adegan langsung gagal tanpa diulang.
Seluruh rangkaian memegang satu giliran antrean pekerjaan berat. Keluar 0 = semua tahap selesai (tanda tetap harus dinilai), selain itu gagal.
"""
import argparse, glob, json, os, re, shutil, signal, subprocess, sys, tempfile, time

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = SK + '/dunia/_gerak'
V = open(SK + '/engine/.python').read().strip()
sys.path.insert(0, SK + '/skrip')
import antrean

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('folder'); ap.add_argument('keluar'); ap.add_argument('--potong', default=''); ap.add_argument('--sub-y')
ap.add_argument('--pekerja'); ap.add_argument('--tanpa-rekam', action='store_true'); ap.add_argument('--final', action='store_true')
a = ap.parse_args()
F, MP4 = os.path.abspath(a.folder), os.path.abspath(a.keluar)
K = F + '/_bin/gerak/keluar'; GAMBAR = K + '/gambar.mp4'
NAMA = os.path.splitext(os.path.basename(MP4))[0]
LOG, LBR = F + '/_bin/log', F + '/_bin/periksa'
if not MP4.endswith('.mp4'): sys.exit('GAGAL: berkas keluaran harus .mp4')
if not os.path.exists(F + '/_bin/gerak/adegan.js'): sys.exit('GAGAL: tidak ada ' + F + '/_bin/gerak/adegan.js')
POTONG = []
for r in filter(None, a.potong.split(',')):
    m = re.fullmatch(r'\s*(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)\s*', r)
    if not m or float(m[1]) >= float(m[2]): sys.exit(f'GAGAL: --potong "{r}" bukan rentang detik a-b')
    POTONG.append((m[1], m[2]))
# Peringatan mesin yang selalu dibereskan sebelum pratinjau, walau perekamnya sendiri keluar 0.
WAJIB_BERES = re.compile(r'kata tidak ketemu|teks tanpa waktu|BERKAS TIDAK ADA|GALAT:')
JEJAK = re.compile(r'\s*(at .+|[{}\]]+|cause: .*|Node\.js v.*)$')      # jejak tumpukan Node: cukup di log


def gagal(tahap, sebab, log=None, baris=()):
    print(f'✗ {tahap} GAGAL: {sebab}')
    for b in baris: print('  ' + b)
    if log: print('  log: ' + log)
    print('Berhenti di sini; tahap sesudahnya tidak dijalankan.')
    sys.exit(1)


def jalan(tahap, perintah, hasil=None, semua=False):
    """Satu tahap: keluaran penuh ke log, ringkasannya dicetak. hasil = berkas yang harus baru ditulis tahap ini."""
    log, t0 = f'{LOG}/{NAMA}-{tahap}.log', time.time()
    with open(log, 'wb') as h:
        try: kode = subprocess.call(perintah, stdout=h, stderr=subprocess.STDOUT)
        except OSError as e: h.write(f'tidak bisa dijalankan: {e}\n'.encode()); kode = 127
    baris = [b.split('\r')[-1].rstrip()[:300] for b in open(log, encoding='utf-8', errors='replace').read().split('\n')]
    baris = [b for i, b in enumerate(baris) if b.strip() and not JEJAK.match(b) and b not in baris[:i]]      # tiap pekerja mengulang peringatan yang sama
    if kode: gagal(tahap, f'kode keluar {kode}', log, [b for b in baris[:-20] if WAJIB_BERES.search(b)][:20] + baris[-20:])
    beres = [b for b in baris if WAJIB_BERES.search(b)]
    if beres: gagal(tahap, 'peringatan ini dibereskan dulu', log, beres)
    if hasil and not (os.path.exists(hasil) and os.path.getsize(hasil) and os.path.getmtime(hasil) >= t0 - 2):
        gagal(tahap, 'berkas hasilnya tidak ditulis: ' + hasil, log, baris[-20:])
    print(f'✓ {tahap} {time.time() - t0:.0f} dtk')
    for b in baris if semua else baris[-20:]: print('  ' + b)
    if not semua and len(baris) > 20: print(f'  … {len(baris) - 20} baris sebelumnya di {log}')
    sys.stdout.flush()


FPS = 30                                  # laju rekam.mjs
INCAR, AWAL, PALING = 10, 5, 12           # dtk kerja yang diincar per proses; panjang potongan pertama dan terpanjang (dtk video)
TERKECIL, MAKS_GAGAL, BATAS = 15, 12, 90  # bingkai potongan terkecil yang masih dibagi; jatah gagal per video; dtk sebelum satu proses dihentikan
CHROME_MATI = re.compile(r'capture screenshot|(Target|Session|Connection|Page|Browser)\b.{0,20}(closed|crashed|disconnected)|detached|'
                         r'context was destroyed|Failed to launch the browser|ECONNRESET|socket hang up|timed out|ms exceeded', re.I)


def rekam_sekali(i0, i1, h, pekerja=None):
    """Satu proses rekam.mjs untuk bingkai [i0, i1). Hasil: (kode keluar, keluarannya). Chrome sisa milik proses ini saja yang ditutup."""
    tmp = tempfile.mkdtemp(prefix='pratinjau-', dir='/tmp')          # profil Chrome dibuat di sini, jadi jalurnya menandai Chrome milik proses ini
    perintah = ['node', G + '/rekam.mjs', F, '--dari', repr(i0 / FPS), '--sampai', repr(i1 / FPS)] + (['--lebar', '1080'] if a.final else [])
    if pekerja or a.pekerja: perintah += ['--pekerja', str(pekerja or a.pekerja)]
    h.write(f'\n== bingkai {i0}-{i1}: {" ".join(perintah)}\n'); h.flush()
    p = subprocess.Popen(perintah, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env={**os.environ, 'TMPDIR': tmp}, encoding='utf-8', errors='replace')
    try:
        try: teks = p.communicate(timeout=BATAS)[0]; kode = p.returncode
        except subprocess.TimeoutExpired:
            p.kill(); subprocess.call(['pkill', '-9', '-f', tmp + '/'])
            teks = (p.communicate()[0] or '') + f'\ntimed out: dihentikan sesudah {BATAS} dtk'; kode = 124
    finally:
        if p.poll() is None: p.kill()
        subprocess.call(['pkill', '-9', '-f', tmp + '/'])
        for _ in range(3):
            shutil.rmtree(tmp, ignore_errors=True)
            if not os.path.exists(tmp): break
            time.sleep(.3)
    h.write(teks); h.flush()
    return kode, teks


def bingkai(f):
    q = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of',
                        'default=nw=1:nk=1', f], capture_output=True, text=True).stdout.split()
    return int(q[0]) if q and q[0].isdigit() else 0


# Penyambungan ffmpeg membulatkan waktu (±0,7 ms per sambungan): cap waktu dikunci lagi ke kisi 30 fps, gambarnya disalin apa adanya.
KISI = f'setts=pts=round(PTS*TB*{FPS})/(TB*{FPS}):dts=round(DTS*TB*{FPS})/(TB*{FPS}):duration=1/(TB*{FPS})'


def di_kisi(f):
    """Setiap bingkai tepat di k/30 dtk, berurutan tanpa celah atau kembar."""
    q = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time', '-of', 'default=nw=1:nk=1', f],
                       capture_output=True, text=True).stdout.split()
    try: w = sorted(map(float, q))
    except ValueError: return False
    return all(abs(x - i / FPS) < 1e-4 for i, x in enumerate(w))


def rekam():
    log, t0, gagal_n, catatan = f'{LOG}/{NAMA}-rekam.log', time.time(), 0, []
    adegan = open(F + '/_bin/gerak/adegan.js', 'rb').read()
    pot = []                                                           # (i0, i1, berkas) sesuai urutan

    def potong(i0, i1, h, pekerja=None):
        """Rekam satu potongan; mengembalikan True bila utuh, False bila Chrome mati. Galat adegan menghentikan skrip."""
        nonlocal gagal_n
        if os.path.exists(GAMBAR): os.remove(GAMBAR)                   # hasil lama tidak boleh terbaca sebagai hasil potongan ini
        kode, teks = rekam_sekali(i0, i1, h, pekerja)
        baris = []
        for b in (b.rstrip()[:300] for b in teks.split('\n')):
            if b.strip() and not JEJAK.match(b) and b not in baris: baris.append(b)
        beres = [b for b in baris if WAJIB_BERES.search(b)]
        if beres: batal('adegannya bermasalah, dibereskan dulu', beres)
        for b in baris:
            if b.startswith('konsol:') and b not in catatan: catatan.append(b)
        n = bingkai(GAMBAR) if os.path.exists(GAMBAR) else 0
        if not kode and n == i1 - i0: return True
        mati = [b for b in baris if CHROME_MATI.search(b)]
        if kode and not mati: batal(f'kode keluar {kode}', baris[-20:])
        gagal_n += 1
        catatan.append(f'! bingkai {i0}-{i1} ({i0 / FPS:.1f}-{i1 / FPS:.1f} dtk) gagal, diulang: ' + (mati[0].strip()[:140] if mati else f'{n} dari {i1 - i0} bingkai'))
        if gagal_n > MAKS_GAGAL: batal(f'Chrome gagal {gagal_n} kali', catatan[-8:])
        return False

    def batal(sebab, baris):
        for f in [x[2] for x in pot] + [GAMBAR, K + '/.sambung.txt', K + '/.sambung.mp4'] + glob.glob(glob.escape(K) + '/.bag*.mp4'):
            if os.path.exists(f): os.remove(f)
        gagal('rekam', sebab, log, [b for b in catatan if b.startswith('!') and b not in baris] + list(baris))

    os.makedirs(K, exist_ok=True)
    with open(log, 'w', encoding='utf-8') as h:
        # Satu bingkai dulu: memeriksa adegan dan menulis bunyi.json (durasi video utuh).
        while not potong(0, 1, h, 1):
            if gagal_n >= 3: batal('Chrome gagal memuat adegan 3 kali', catatan)
        DUR = json.load(open(K + '/bunyi.json'))['dur']; N = round(DUR * FPS)
        i, panjang, atas = 0, AWAL * FPS, PALING * FPS
        while i < N:
            n = min(panjang, N - i)
            if 0 < N - i - n < FPS and atas == PALING * FPS: n = N - i                          # tidak menyisakan ekor < 1 dtk
            for ulang in (1, 2):
                t = time.time(); ok = potong(i, i + n, h)
                if ok: break
            if not ok:
                if n <= TERKECIL: batal(f'bingkai {i}-{i + n} tetap gagal walau sudah dipecah', catatan[-8:])
                panjang = atas = max(TERKECIL, n // 2); continue      # sisa video tidak memakai potongan sepanjang yang gagal
            f = f'{K}/.potong-{len(pot):03d}.mp4'; os.replace(GAMBAR, f); pot.append((i, i + n, f)); i += n
            laju = (time.time() - t) / n                               # dtk kerja per bingkai → potongan berikutnya
            panjang = int(max(TERKECIL, min(atas, 2 * n, INCAR / laju)))
        if open(F + '/_bin/gerak/adegan.js', 'rb').read() != adegan: batal('adegan.js berubah selagi direkam; jalankan lagi', [])
        daftar, hasil = K + '/.sambung.txt', K + '/.sambung.mp4'
        with open(daftar, 'w', encoding='utf-8') as d: d.writelines(f"file '{os.path.basename(x[2])}'\n" for x in pot)
        h.write('\n== sambung\n'); h.flush()
        kode = subprocess.call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', daftar, '-c', 'copy', '-bsf:v', KISI, hasil], stdout=h, stderr=h)
        n = bingkai(hasil) if not kode else 0
        if n != N or abs(durasi(hasil) - N / FPS) > 1e-4 or not di_kisi(hasil): batal(f'sambungan {n} bingkai, {durasi(hasil):.3f} dtk; seharusnya {N} bingkai, {N / FPS:.3f} dtk, tiap bingkai di kisi {FPS} fps', [])
        os.replace(hasil, GAMBAR); os.remove(daftar)
        for x in pot: os.remove(x[2])
        h.write('sambungan pada detik ' + ', '.join(f'{x[0] / FPS:.3f}' for x in pot[1:]) + '\n')
    print(f'✓ rekam {time.time() - t0:.0f} dtk: {len(pot)} potongan, {N} bingkai, {N / FPS:.2f} dtk, Chrome gagal {gagal_n} kali')
    for b in catatan: print('  ' + b)
    sys.stdout.flush()


def durasi(f):
    q = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=duration', '-of', 'default=nw=1:nk=1', f],
                       capture_output=True, text=True)
    try: return float(q.stdout.split()[0])
    except (IndexError, ValueError): return 0.0


for d in (LOG, LBR, os.path.dirname(MP4)): os.makedirs(d, exist_ok=True)
E = open(SK + '/engine/.earshot').read().strip()
signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))      # dihentikan dari luar: Chrome sisa tetap ditutup
with antrean.giliran('pratinjau: ' + os.path.basename(F)):
    if a.tanpa_rekam:
        if not os.path.exists(GAMBAR): gagal('rekam', 'belum ada ' + GAMBAR)
        print('– rekam dilewati, memakai gambar.mp4 yang ada')
        if os.path.getmtime(F + '/_bin/gerak/adegan.js') > os.path.getmtime(GAMBAR):
            print('  PERINGATAN: adegan.js lebih baru daripada gambar.mp4; perubahan gambarnya belum terekam')
        if a.final:
            q = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width', '-of', 'default=nw=1:nk=1', GAMBAR],
                               capture_output=True, text=True).stdout.strip()
            if q != '1080': gagal('rekam', f'--final butuh gambar 1080 px, gambar.mp4 yang ada {q or "?"} px')
    else:
        rekam()
    DUR, ada = json.load(open(K + '/bunyi.json'))['dur'], durasi(GAMBAR)
    if abs(ada - DUR) > .25: gagal('rekam', f'gambar.mp4 {ada:.2f} dtk, adegan {DUR:.2f} dtk: rekamannya tidak utuh')
    for x, y in POTONG:
        if float(x) >= DUR: gagal('lembar', f'--potong {x}-{y} di luar durasi {DUR:.1f} dtk')
    jalan('suara', [V, G + '/suara.py', F, MP4] + (['--final'] if a.final else []), MP4)
    LIHAT = [f'{LBR}/{NAMA}-lembar.jpg']
    jalan('lembar', [E, SK + '/dunia/lihat.py', 'lembar', MP4, LIHAT[0]], LIHAT[0])
    for i, (x, y) in enumerate(POTONG, 1):
        LIHAT.append(f'{LBR}/{NAMA}-potong-{i}.jpg')
        jalan(f'potong-{i}', [V, G + '/lembar.py', LIHAT[-1], MP4, '--dari', x, '--sampai', y, '--fps', '12'], LIHAT[-1])
    TANDA = f'{LBR}/{NAMA}-tanda.jpg'
    if os.path.exists(TANDA): os.remove(TANDA)         # lembar tanda lama versi yang sama; periksa.py menulisnya lagi bila ada tanda
    jalan('periksa', [E, SK + '/dunia/periksa.py', MP4, '--lembar', TANDA] + (['--sub-y', a.sub_y] if a.sub_y else []), semua=True)
    if os.path.exists(TANDA): LIHAT.append(TANDA)
print('LIHAT SEMUA lembar ini sebelum melapor atau memasang versi:')
for f in LIHAT: print('  ' + f)
if not POTONG: print('  (potongan cepat belum dilembar: bila ada, buat dengan lembar.py --dari a --sampai b --fps 12, atau pakai --potong)')
print('Mp4: ' + MP4)
