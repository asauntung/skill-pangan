#!/usr/bin/env python3
"""QC video jadi: lembar kontak + ukuran isi layar per adegan, langsung dari mp4 proksi (atau final).

  python3 alat/qc_video.py <folder> <rasio> [--versi short-r5] [--mp4 path]

Membaca `_bin/props-<rasio>.json` (waktu adegan) dan proksi terbaru `_bin/tinjau/versions/<rasio>-rN.mp4`.
Per adegan diambil satu bingkai MAPAN (MUNDUR frame sebelum adegan berikutnya datang, saat semua isi sudah mendarat),
plus bingkai terakhir sebelum tirai tutup. Keluaran di `_bin/tinjau/qc/`:
  <versi>-kontak.png  lembar kontak (kiri→kanan, atas→bawah = adegan 1…n, sel terakhir = bingkai akhir video);
                      garis merah = kotak dalam 10%. WAJIB dilihat agen sebelum URL pratinjau diserahkan.
  <versi>-qc.json     angka per adegan.
Temuan (dicetak satu baris per adegan; target 0):
  TEPI    (tidak dicatat lagi: benda boleh keluar zona) isi menetap di luar kotak dalam (di luar logo, tanpa hook); latar diukur sebagai median semua bingkai mapan per sel,
          jadi tekstur/ornamen latar apa pun gugur; objek yang sengaja terpotong tepi (masuk sudut, tangan dari bawah) dinilai mata
  KOSONG  awal adegan tanpa isi (hanya latar + logo) ≥ KOSONG_MIN dtk: teks/peraga terlambat atau transisi meninggalkan panggung kosong
  PENDEK  adegan < ADEGAN_MIN detik
  AKHIR   kata terakhir selesai < AKHIR_MIN frame sebelum tirai tutup (penutup tak sempat terbaca)
  KEDIP   satu bingkai berbeda dari kedua tetangganya sementara kedua tetangga itu saling mirip (lapisan hilang/muncul sebingkai,
          isi lama tersisa sebingkai sesudah potong): selalu cacat, kecuali di jendela penutup kilat/negatif/putih/kelopak/glitch/rgb/bocor.
          Lonjakan selisih biasa TIDAK dilaporkan: di /pangan stempel menghantam, peraga muncul, dan potong keras sengaja melonjak
  DIAM    ≥ DIAM_MIN dtk tanpa perubahan yang terlihat (selisih bingkai berurutan < ambang; napas idle dan grain latar di bawahnya):
          penonton butuh sesuatu yang baru tiap 2–4 dtk (gerak, singkapan, potong, reaksi). Hook (sampul diam) dan tahan akhir
          sesudah kata terakhir tidak dihitung.
Ukuran: bingkai diperkecil 10× (rata-rata luas); sel "berisi" = selisih terang dari latar (median per sel) ≥ AMBANG dan rapat
(≥ RAPAT dari 9 sel 3×3) sehingga garis kisi dan titik simpulnya gugur. Kartu putih ikut terhitung lewat tepi + bayangannya.
  RUANG MATI  bingkai mapan adegan diisi terlalu sedikit (blok < RUANG_BLOK tinggi, lebar < RUANG_LEBAR, atau pita kosong
          > RUANG_CELAH): subjek dan teks harus mengisi bingkai 9:16 rapat; ruang mati dalam waktu = DIAM.
Angka ini penyaring kasar: temuan dan lembar kontak tetap dinilai dengan mata (latar bertekstur bisa mengacaukan ukurannya).
"""
import argparse, glob, json, os, subprocess, sys

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
LATAR = 243           # W.latar #F3F3F3
AMBANG = 10           # selisih terang per sel (bingkai 1/10)
# RUANG MATI (ketentuan pengguna: tidak ada ruang kosong yang sia-sia; acuan mengisi bingkai rapat):
RUANG_BLOK = 0.70     # isi (subjek + teks) membentang < 70% tinggi kotak dalam
RUANG_LEBAR = 0.55    # atau < 55% lebarnya
RUANG_BLOK_STILL = 0.75  # still diukur dari piksel tepi (huruf, tepi foto, bayangan) yang sedikit melebarkan isi: ambang lebih ketat
RUANG_CELAH = 0.30    # atau ada pita kosong > 30% tinggi kotak dalam di antara isi
SKALA = 10
AMBANG_TEPI = 70       # di luar kotak dalam hanya isi pekat yang dihitung (bayangan kartu lembut, gugur)
TEPI_LONGGAR = 2       # sel (= 20 px short) kelonggaran bayangan di luar kotak dalam
RAPAT = 5             # sel tetangga berbeda (termasuk diri) dalam 3×3 agar dihitung isi
MUNDUR = 18           # bingkai mapan = mulai berikutnya − MUNDUR (adegan berikutnya mulai dirender TUMPANG 15 f lebih awal)
BLOK_MIN = 0.70       # tinggi blok isi / tinggi kotak dalam
ISI_MIN = 0.12        # sel berisi / luas kotak dalam
CELAH_MAKS = 0.15     # pita kosong di dalam blok isi / tinggi kotak dalam
ADEGAN_MIN = 1.5      # detik (ketukan /pangan 1,5–4 dtk)
KOSONG_LAMA = 1.0     # detik awal tiap adegan yang dipindai (10 bingkai/dtk)
KOSONG_ISI = 0.004    # pecahan sel berisi di bawah ini = panggung kosong (hanya latar + logo)
KOSONG_MIN = 0.3      # detik kosong berturut-turut yang dilaporkan
AKHIR_MIN = 45        # frame antara kata terakhir selesai dan tirai tutup mulai
KEDIP_MIN = 1.5       # selisih terang rata-rata (bingkai 108×192) bingkai itu terhadap TIAP tetangganya
KEDIP_RASIO = 0.35    # … sementara selisih kedua tetangga satu sama lain ≤ rasio ini × selisih terkecil di atas
KEDIP_JEDA = 8        # bingkai di sekitar batas bersambung kilat/negatif/putih/kelopak yang dilewati (kedip memang disengaja)
DIAM_AMBANG = 0.1     # selisih terang rata-rata (108×192) di bawah ini = tidak ada perubahan yang terlihat (mis. kartu kutipan mati)
DIAM_MIN = 4.0        # detik diam berturut-turut yang dilaporkan
ZONA = {'short': {'w': 1080, 'h': 1920, 'dalam': (108, 192, 972, 1728), 'logo': (818, 96, 1008, 214)}}


def bingkai(mp4, detik, w, h):
    """Bingkai abu-abu w×h (sudah diperkecil) pada detik tertentu → list baris."""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{detik:.3f}', '-i', mp4, '-frames:v', '1', '-vf', f'scale={w}:{h}:flags=area',
                        '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True)
    b = r.stdout
    if len(b) < w * h:
        return None
    return [b[y * w:(y + 1) * w] for y in range(h)]


def deret(mp4, detik, lama, w, h, fps=10):
    """Bingkai abu-abu w×h tiap 1/fps dtk dari detik selama lama dtk."""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{detik:.3f}', '-t', f'{lama:.3f}', '-i', mp4, '-vf', f'fps={fps},scale={w}:{h}:flags=area',
                        '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True)
    b, n = r.stdout, w * h
    return [[b[i + y * w:i + (y + 1) * w] for y in range(h)] for i in range(0, len(b) - n + 1, n)]


def selisih(mp4, geser):
    """Selisih terang rata-rata bingkai i dan i+geser (bingkai diperkecil 108×192) untuk semua i, lewat ffmpeg (tanpa numpy)."""
    log = mp4 + f'.selisih{geser}.txt'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-filter_complex',
                    f'[0:v]scale=108:192:flags=area,format=gray,split[a][b];[b]trim=start_frame={geser},setpts=PTS-STARTPTS[c];'
                    f'[a]setpts=PTS-STARTPTS[a2];[a2][c]blend=all_mode=difference:shortest=1,signalstats,'
                    f'metadata=print:key=lavfi.signalstats.YAVG:file={log}', '-f', 'null', '-'], capture_output=True)
    try:
        return [float(x.split('=')[1]) for x in open(log) if 'YAVG' in x]
    finally:
        if os.path.exists(log):
            os.remove(log)


def diam(d1, awal, akhir):
    """Rentang (mulai, lama) dalam detik tanpa perubahan terlihat ≥ DIAM_MIN, di antara `awal` (akhir hook) dan `akhir` (kata
    terakhir selesai), dari d1 = selisih(mp4, 1). Ambang naik bila latar bergerak terus (grain): 2× persentil-20 selisih."""
    if not d1:
        return []
    ambang = max(DIAM_AMBANG, 2 * sorted(d1)[len(d1) // 5])
    hasil, mulai = [], None
    for i, v in enumerate(d1 + [99]):
        t = (i + 1) / FPS
        if v < ambang and awal <= t <= akhir:
            mulai = t if mulai is None else mulai
        else:
            if mulai is not None and t - mulai >= DIAM_MIN:
                hasil.append((round(mulai, 1), round(t - mulai, 1)))
            mulai = None
    return hasil


def kedip(mp4, props, d1=None):
    """Bingkai (@30fps) yang berkedip: beda dari kedua tetangga ≥ KEDIP_MIN, tetangga saling mirip (≤ KEDIP_RASIO)."""
    d1, d2 = d1 or selisih(mp4, 1), selisih(mp4, 2)
    jeda = []
    akhir_hook = (props.get('hook') or {}).get('durasi')
    for s, t in [((props.get('hook') or {}).get('sambung'), akhir_hook)] + [(k.get('sambung'), k['akhir']) for k in props.get('ketukan', [])]:
        if t is not None and str(s or '') in ('kilat', 'negatif', 'putih', 'kelopak', 'glitch', 'rgb', 'bocor'):
            jeda.append(round(t * FPS))
    hasil = []
    for i in range(1, min(len(d1), len(d2) + 1)):
        m = min(d1[i - 1], d1[i])
        if m >= KEDIP_MIN and d2[i - 1] <= KEDIP_RASIO * m and not any(abs(i - j) <= KEDIP_JEDA for j in jeda):
            hasil.append((i, round(m, 1)))
    return hasil


def isi_kasar(px, bg, z):
    """Pecahan sel di kotak dalam yang berbeda dari latar (tanpa logo); ±0 = panggung kosong."""
    w = len(px[0])
    k = z['w'] / w
    x0, y0, x1, y1 = [round(v / k) for v in z['dalam']]
    lg = [round(v / k) for v in z['logo']]
    n = sum(abs(px[y][x] - bg[y][x]) >= AMBANG for y in range(y0, y1) for x in range(x0, x1)
            if not (lg[0] <= x <= lg[2] and lg[1] <= y <= lg[3]))
    return n / ((x1 - x0) * (y1 - y0))


def latar_median(semua):
    """Latar per sel = median semua bingkai mapan: tekstur/ornamen latar yang diam gugur, isi yang berganti tetap terhitung."""
    h, w = len(semua[0]), len(semua[0][0])
    return [[sorted(f[y][x] for f in semua)[len(semua) // 2] for x in range(w)] for y in range(h)]


def ukur(px, z, bg):
    w, h = len(px[0]), len(px)
    k = z['w'] / w
    x0, y0, x1, y1 = [round(v / k) for v in z['dalam']]
    lg = [round(v / k) for v in z['logo']] if z['logo'] else None
    beda = [[abs(v - bg[y][x]) >= AMBANG for x, v in enumerate(r)] for y, r in enumerate(px)]
    # sel berisi = berbeda dari latar DAN rapat (≥ RAPAT dari 9 sel 3×3): garis kisi & titik simpul yang tipis/terpencil gugur
    rapat = [[beda[y][x] and sum(beda[j][i] for j in range(max(0, y - 1), min(h, y + 2)) for i in range(max(0, x - 1), min(w, x + 2))) >= RAPAT
              for x in range(w)] for y in range(h)]
    isi = lambda x, y: rapat[y][x] and not (lg and lg[0] <= x <= lg[2] and lg[1] <= y <= lg[3])
    baris = [sum(isi(x, y) for x in range(x0, x1)) for y in range(y0, y1)]
    kolom = [sum(isi(x, y) for y in range(y0, y1)) for x in range(x0, x1)]
    tinggi, lebar = y1 - y0, x1 - x0
    ys = [i for i, n in enumerate(baris) if n >= 2]
    xs = [i for i, n in enumerate(kolom) if n >= 2]
    # isi di luar kotak dalam (dengan kelonggaran TEPI_LONGGAR sel untuk bayangan kartu) → kotak batasnya dalam px bingkai penuh
    m = TEPI_LONGGAR
    lu = [(x, y) for y in range(h) for x in range(w) if isi(x, y) and abs(px[y][x] - bg[y][x]) >= AMBANG_TEPI and not (x0 - m <= x < x1 + m and y0 - m <= y < y1 + m)]
    luar = len(lu)
    kl = [round(min(p[0] for p in lu) * k), round(min(p[1] for p in lu) * k), round((max(p[0] for p in lu) + 1) * k), round((max(p[1] for p in lu) + 1) * k)] if lu else None
    if not ys:
        return {'isi': 0.0, 'blok': 0.0, 'lebar': 0.0, 'celah': 0.0, 'atas': 1.0, 'bawah': 1.0, 'luar': luar, 'luarKotak': kl}
    celah = cur = 0
    for i in range(ys[0], ys[-1] + 1):
        cur = cur + 1 if baris[i] < 2 else 0
        celah = max(celah, cur)
    return {'isi': round(sum(baris) / (tinggi * lebar), 3), 'blok': round((ys[-1] - ys[0] + 1) / tinggi, 2),
            'lebar': round((xs[-1] - xs[0] + 1) / lebar, 2) if xs else 0.0, 'celah': round(celah / tinggi, 2),
            'atas': round(ys[0] / tinggi, 2), 'bawah': round((tinggi - 1 - ys[-1]) / tinggi, 2), 'luar': luar, 'luarKotak': kl}


def ruang_still(png, rasio='short'):
    """RUANG MATI pada still (render.py --frame) tanpa latar pembanding: isi = sel yang berbeda dari versi kaburnya sendiri (tepi,
    huruf, tekstur foto), sehingga latar halus (kertas, vinyet, gradien) gugur. → (blok tinggi, lebar) pecahan kotak dalam, atau None."""
    z = ZONA[rasio]
    w, h = z['w'] // SKALA, z['h'] // SKALA
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', png, '-filter_complex',
                        f'[0:v]scale={w}:{h}:flags=area,format=gray,split[a][b];[b]boxblur=8:1[c];[a][c]blend=all_mode=difference',
                        '-f', 'rawvideo', '-'], capture_output=True)
    if len(r.stdout) < w * h:
        return None
    px = r.stdout[:w * h]
    x0, y0, x1, y1 = [round(v / SKALA) for v in z['dalam']]
    lg = [round(v / SKALA) for v in z['logo']] if z['logo'] else None
    # ambang 18 / ≥ 3 sel: tepi vinyet dan butir kertas gugur, huruf dan tepi foto tetap terhitung (ditera pada still uji)
    isi = lambda x, y: px[y * w + x] >= 18 and not (lg and lg[0] <= x <= lg[2] and lg[1] <= y <= lg[3])  # noqa: E731
    ys = [y for y in range(y0, y1) if sum(isi(x, y) for x in range(x0, x1)) >= 3]
    xs = [x for x in range(x0, x1) if sum(isi(x, y) for y in range(y0, y1)) >= 3]
    if not ys:
        return 0.0, 0.0
    return round((ys[-1] - ys[0] + 1) / (y1 - y0), 2), round((xs[-1] - xs[0] + 1) / (x1 - x0), 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder'); ap.add_argument('rasio', choices=['short']); ap.add_argument('--versi'); ap.add_argument('--mp4')
    a = ap.parse_args()
    f = os.path.abspath(a.folder)
    props = json.load(open(os.path.join(f, '_bin', f'props-{a.rasio}.json'), encoding='utf-8'))
    if a.mp4:
        mp4, versi = os.path.abspath(a.mp4), os.path.splitext(os.path.basename(a.mp4))[0]
    else:
        vs = sorted(glob.glob(os.path.join(f, '_bin', 'tinjau', 'versions', f'{a.rasio}-r*.mp4')), key=lambda p: int(p.rsplit('-r', 1)[1][:-4]))
        if a.versi:  # label bebas (tinjau.py --label): cari berkasnya langsung, bukan hanya pola <rasio>-r*
            p = os.path.join(f, '_bin', 'tinjau', 'versions', a.versi + '.mp4')
            vs = [p] if os.path.exists(p) else []
        if not vs:
            sys.exit(f'proksi {a.versi or a.rasio + "-r*"}.mp4 tidak ada di _bin/tinjau/versions')
        mp4, versi = vs[-1], os.path.basename(vs[-1])[:-4]
    z = ZONA[a.rasio]
    w, h = z['w'] // SKALA, z['h'] // SKALA
    ad = props['adegan']
    tutup = (props.get('tirai') or {}).get('tutup', 16)
    t0 = (props.get('tirai') or {}).get('tutupMulai', props['durasi'] - tutup)
    titik = [(a_['n'], a_['T'] + ('·' + a_['props']['rupa'] if a_.get('props', {}).get('rupa') else ''), min(a_['mulai'] + a_['durasi'] - MUNDUR, t0 - 4), a_['durasi']) for a_ in ad]
    titik.append(('akhir', 'bingkai akhir', t0 - 2, None))
    hasil, temuan = [], []
    pxs = [bingkai(mp4, fr / FPS, w, h) for _, _, fr, _ in titik]
    sah = [p for (n, _, _, _), p in zip(titik, pxs) if p and n not in ('hook', 'akhir')]
    bg = latar_median(sah) if len(sah) >= 5 else [[LATAR] * w for _ in range(h)]
    for (n, nama, fr, dur), px in zip(titik, pxs):
        u = ukur(px, z, bg) if px else None
        catat = []
        # TEPI tidak dicatat: benda dan animasi boleh keluar safe zone; teks diperiksa di rencana (susun.py, kotak luar)
        if u and isinstance(n, int) and u['isi'] > 0 and (u['blok'] < RUANG_BLOK or u['lebar'] < RUANG_LEBAR or u['celah'] > RUANG_CELAH):
            catat.append(f"RUANG MATI isi hanya {u['blok']:.0%} tinggi × {u['lebar']:.0%} lebar kotak dalam, celah kosong {u['celah']:.0%} — "
                         "besarkan subjek atau taruh teks di ruang kosongnya")
        if dur is not None and dur / FPS < ADEGAN_MIN:
            catat.append(f'PENDEK {dur / FPS:.1f} dtk (min {ADEGAN_MIN:.0f})')
        if isinstance(n, int) and px:
            # KOSONG: awal adegan (KOSONG_LAMA dtk pertama) tanpa isi selama ≥ KOSONG_MIN dtk berturut-turut
            mulai = next(x['mulai'] for x in ad if x['n'] == n)
            deretan = [isi_kasar(p, bg, z) for p in deret(mp4, mulai / FPS, KOSONG_LAMA, w, h)]
            run = best = 0
            for v in deretan:
                run = run + 1 if v < KOSONG_ISI else 0
                best = max(best, run)
            if best / 10 >= KOSONG_MIN:
                catat.append(f'KOSONG panggung tanpa isi {best / 10:.1f} dtk di awal adegan ({mulai / FPS:.2f} dtk) — cek: lembar_transisi rapat')
        hasil.append({'adegan': n, 'tampilan': nama, 'frame': fr, **(u or {}), 'temuan': catat})
        temuan += [f'{n} {nama} f{fr}: {c}' for c in catat]
    d1 = selisih(mp4, 1)
    kata = props.get('kata') or []
    akhir_kata = kata[-1]['selesai'] if kata else props['durasi'] / FPS
    for t, lama in diam(d1, (props.get('hook') or {}).get('durasi', 0), akhir_kata):
        temuan.append(f'diam {t:.1f}–{t + lama:.1f} dtk: DIAM {lama:.1f} dtk tanpa perubahan terlihat — beri aksi/singkapan/reaksi tiap 2–4 dtk')
    for fr, m in kedip(mp4, props, d1):
        temuan.append(f'kedip f{fr} ({fr / FPS:.2f} dtk): KEDIP satu bingkai beda {m} dari kedua tetangganya — cek: lembar_transisi rapat {fr / FPS - 0.2:.2f} {fr / FPS + 0.2:.2f}')
    kata = props.get('kata') or []
    if kata:
        tahan = t0 - round(kata[-1]['selesai'] * FPS)
        if tahan < AKHIR_MIN:
            temuan.append(f'akhir: AKHIR kata terakhir selesai {tahan} f sebelum tirai tutup (min {AKHIR_MIN}); jalankan ulang susun')
    out = os.path.join(f, '_bin', 'tinjau', 'qc')
    os.makedirs(out, exist_ok=True)
    # lembar kontak: bingkai penuh 270 lebar + garis kotak dalam
    kw, kh = 270, 480
    s = kw / z['w']
    bx0, by0, bx1, by1 = [round(v * s) for v in z['dalam']]
    tmp = os.path.join(out, '_sel')
    os.makedirs(tmp, exist_ok=True)
    for i, (_, _, fr, _) in enumerate(titik):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{fr / FPS:.3f}', '-i', mp4, '-frames:v', '1', '-vf',
                        f'scale={kw}:{kh},drawbox=x={bx0}:y={by0}:w={bx1 - bx0}:h={by1 - by0}:color=red@0.6:t=1', os.path.join(tmp, f'{i:03d}.png')])
    kol = 10
    brs = -(-len(titik) // kol)
    kontak = os.path.join(out, f'{versi}-kontak.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '1', '-i', os.path.join(tmp, '%03d.png'), '-vf',
                    f'tile={kol}x{brs}:padding=6:color=black', '-frames:v', '1', kontak])
    for p in glob.glob(os.path.join(tmp, '*.png')):
        os.remove(p)
    os.rmdir(tmp)
    json.dump({'versi': versi, 'mp4': mp4, 'adegan': hasil, 'temuan': temuan}, open(os.path.join(out, f'{versi}-qc.json'), 'w'), ensure_ascii=False, indent=1)
    print(f'{versi}: {len(ad)} adegan · lembar kontak {kontak} ({kol} kolom; sel terakhir = bingkai akhir)')
    for r in hasil:
        if 'blok' in r and r['temuan']:
            print(f"  {str(r['adegan']):>5} {r['tampilan']:<18} blok {r['blok']:.0%} isi {r['isi']:.0%} celah {r['celah']:.0%}" + ('  ← ' + '; '.join(c.split(' ')[0] for c in r['temuan']) if r['temuan'] else ''))
    print(f'TEMUAN {len(temuan)}' + ''.join('\n  ' + t for t in temuan))
    sys.exit(1 if temuan else 0)


if __name__ == '__main__':
    main()
