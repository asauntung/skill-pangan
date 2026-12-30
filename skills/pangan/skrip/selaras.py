"""Selaras: analisis audio dengan librosa (adopsi github.com/librosa/librosa + metode beat-sync & uji balik dari
github.com/Vincentwei1021/video-shotcraft, Apache-2.0). Jalankan dengan python venv earshot:
  E=$(cat ~/.claude/skills/pangan/engine/.earshot)

  $E selaras.py kata <folder>                 waktu kata Whisper → onset akustik terdekat (±0,12 dtk) + kata yang DITEKAN narator
                                              → <folder>/_bin/kata-onset.json; cetak kata tertekan
  $E selaras.py kunci <folder> <kata> [...]   onset akustik tiap kemunculan kata kunci (untuk keyframe & SFX)
  $E selaras.py musik <wav> [--mulai s --sampai s]
                                              grid ketukan musik (beat_track + fit kuadrat terkecil t_i = t0 + i·T, cek ½×/2×)
                                              → BPM, t0, sisa; daftar awal birama (tempat belokan/pergantian enak jatuh)
  $E selaras.py cek <mp4> <bunyi.json> [--stem wav]
                                              UJI BALIK: transien terukur di audio hasil render vs rencana SFX → galat (bingkai 30 fps);
                                              bunyi.json ditulis komposit.py (_bin/komposit/bunyi.json). Lulus ≤ 3 bingkai, ideal ≤ 1,5.
"""
import sys, os, json, subprocess
import numpy as np, librosa

SR = 22050

def muat(p, mulai=0.0, sampai=None):
    y, sr = librosa.load(p, sr=SR, mono=True, offset=mulai, duration=None if sampai is None else sampai - mulai)
    return y

def onset_waktu(y, delta=0.07):
    env = librosa.onset.onset_strength(y=y, sr=SR, hop_length=256)
    on = librosa.onset.onset_detect(onset_envelope=env, sr=SR, hop_length=256, units='time', backtrack=True, delta=delta)
    return np.asarray(on), env

def narasi(folder):
    b = os.path.join(folder, '_bin')
    p = os.path.join(b, 'publik', 'narasi.wav')
    if not os.path.exists(p):
        sys.exit('narasi.wav belum ada: jalankan siapkan.py dulu')
    return p, json.load(open(os.path.join(b, 'kata.json')))['kata']

def kata(folder):
    p, K = narasi(folder)
    y = muat(p)
    on, _ = onset_waktu(y)
    rms = librosa.feature.rms(y=y, hop_length=256)[0]; tr = librosa.times_like(rms, sr=SR, hop_length=256)
    db = 20 * np.log10(rms + 1e-9)
    f0, vo, _ = librosa.pyin(y, fmin=70, fmax=400, sr=SR, hop_length=256)
    out = []
    for i, k in enumerate(K):
        a, z = k['mulai'], k['selesai']
        dekat = on[(on > a - 0.12) & (on < a + 0.12)]
        mo = float(dekat[np.argmin(abs(dekat - a))]) if len(dekat) else a
        m = (tr >= a) & (tr < max(z, a + 0.05))
        e = float(np.percentile(db[m], 90)) if m.any() else -80.0
        f = f0[m]; f = f[~np.isnan(f)]
        out.append({**k, 'mulai_onset': round(mo, 3), 'energi_db': round(e, 1), 'nada_hz': round(float(np.median(f)), 1) if len(f) else None})
    # tekanan: energi & nada di atas lingkungan ±3 dtk (z-skor gabungan)
    for i, k in enumerate(out):
        tet = [x for x in out if abs(x['mulai'] - k['mulai']) < 3 and x is not k]
        if len(tet) < 4: k['tekan'] = 0.0; continue
        E = np.array([x['energi_db'] for x in tet]); zE = (k['energi_db'] - E.mean()) / (E.std() + 1e-6)
        N = np.array([x['nada_hz'] for x in tet if x['nada_hz']])
        zN = (k['nada_hz'] - N.mean()) / (N.std() + 1e-6) if (k['nada_hz'] and len(N) > 3) else 0.0
        k['tekan'] = round(float(0.6 * zE + 0.4 * zN), 2)
    json.dump({'kata': out}, open(os.path.join(folder, '_bin', 'kata-onset.json'), 'w'), ensure_ascii=False, indent=1)
    geser = [abs(k['mulai_onset'] - k['mulai']) for k in out]
    print(f'{len(out)} kata · geser onset rata-rata {np.mean(geser) * 1000:.0f} ms, maks {np.max(geser) * 1000:.0f} ms')
    top = sorted(out, key=lambda k: -k['tekan'])[:max(5, len(out) // 12)]
    print('DITEKAN:', ' · '.join(f"{k['teks']}@{k['mulai_onset']:.2f}({k['tekan']:+.1f})" for k in sorted(top, key=lambda k: k['mulai'])))

def kunci(folder, kata_kunci):
    po = os.path.join(folder, '_bin', 'kata-onset.json')
    if not os.path.exists(po): kata(folder)
    K = json.load(open(po))['kata']
    for kk in kata_kunci:
        hit = [k for k in K if k['teks'].lower().strip('.,?!"\'') == kk.lower()]
        print(f'{kk:16s}', ' '.join(f"{k['mulai_onset']:.2f}" for k in hit) or '-')

def musik(p, mulai=0.0, sampai=None):
    y = muat(p, mulai, sampai)
    yp = librosa.effects.percussive(y)
    _, beats = librosa.beat.beat_track(y=yp, sr=SR, tightness=400, units='time')
    if len(beats) < 8:
        print('ketukan terlalu sedikit: musik tanpa denyut tetap (underscore) — pakai frasa/energi, bukan grid'); return
    best = None
    env = librosa.onset.onset_strength(y=yp, sr=SR, hop_length=256); te = librosa.times_like(env, sr=SR, hop_length=256)
    for kali in (0.5, 1.0, 2.0):
        b = beats[::2] if kali == 0.5 else (np.sort(np.r_[beats, (beats[:-1] + beats[1:]) / 2]) if kali == 2.0 else beats)
        i = np.arange(len(b)); A = np.vstack([i, np.ones_like(i)]).T
        (T, t0), *_ = np.linalg.lstsq(A, b, rcond=None)
        grid = t0 + np.arange(int((te[-1] - t0) / T)) * T
        skor = float(np.mean(np.interp(grid, te, env)))       # energi transien di titik grid
        sisa = float(np.abs(b - (t0 + i * T)).max())
        if best is None or skor > best[0]: best = (skor, T, t0, sisa, kali)
    skor, T, t0, sisa, kali = best
    print(f'BPM {60 / T:.2f} (×{kali}) · t0 {t0 + mulai:.3f} dtk · sisa maks {sisa * 1000:.0f} ms '
          f'{"(grid tepercaya)" if sisa <= 0.015 else "(denyut longgar: gunakan sebagai panduan)"}')
    birama = [round(t0 + mulai + 4 * n * T, 2) for n in range(int(((sampai or (len(y) / SR + mulai)) - mulai - t0) / (4 * T)) + 1)]
    print('awal birama:', ' '.join(f'{b:.2f}' for b in birama))

def cek(mp4, rencana, stem=None):
    R = json.load(open(rencana))
    src = stem
    if not src:
        src = os.path.join(os.path.dirname(rencana), 'cek-audio.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-vn', '-ac', '1', '-ar', str(SR), src], check=True)
    y = muat(src)
    on, env = onset_waktu(y, delta=0.04)
    print(f'{"t rencana":>9} {"terukur":>8} {"galat":>7}  berkas')
    gal = []
    for e in R:
        if any(k in e['nama'].lower() for k in ('whoosh', 'rumble', 'riser', 'glass_slide')):
            print(f"{e['t']:9.2f} {'·':>8} {'·':>7}  {e['nama'][:40]}  (bunyi mengembang tanpa transien: dinilai telinga, bukan onset)"); continue
        t = e['t']; d = on[(on > t - 0.25) & (on < t + 0.25)]
        if not len(d): print(f'{t:9.2f} {"—":>8} {"—":>7}  {e["nama"]}  (tidak terdeteksi: tertutup narasi/musik?)'); continue
        m = float(d[np.argmin(abs(d - t))]); g = (m - t) * 30; gal.append(g)
        tanda = 'OK' if abs(g) <= 1.5 else ('lulus' if abs(g) <= 3 else 'PERBAIKI')
        print(f'{t:9.2f} {m:8.2f} {g:+6.1f}f  {e["nama"][:40]}  {tanda}')
    if gal:
        g = np.array(gal)
        print(f'rata-rata {g.mean():+.2f} bingkai (|maks| {np.abs(g).max():.1f}); '
              + ('GESER SISTEMATIS: periksa offset keluaran audio, jangan ubah titik satu per satu' if abs(g.mean()) > 1 and np.std(g) < 0.8 else ''))

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    def opsi(n, d=None): return float(a[a.index(n) + 1]) if n in a else d
    if a[0] == 'kata': kata(a[1])
    elif a[0] == 'kunci': kunci(a[1], a[2:])
    elif a[0] == 'musik': musik(a[1], opsi('--mulai', 0.0), opsi('--sampai'))
    elif a[0] == 'cek': cek(a[1], a[2], a[a.index('--stem') + 1] if '--stem' in a else None)
    else: sys.exit(__doc__)
