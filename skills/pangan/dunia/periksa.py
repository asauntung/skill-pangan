"""PERIKSA — pemeriksa pratinjau: menunjuk DETIK yang perlu dilihat agen sebelum pengguna menonton. Bukan penilai mutu.
Metode dari look.py (motionmaxxing, github.com/Tejashmakwana/motionmaxxing, Apache-2.0) dan tempo.py (Cinetic,
github.com/Leonxlnx/cinetic, MIT); kode ditulis sendiri untuk short 9:16 bernarasi.

  $E periksa.py <video.mp4> [--lembar cek.jpg] [--sub-y 1350] [--diam 3] [--penutup 1.5]      ($E = isi SKILL/engine/.earshot)
Yang ditandai:
  DIAM     gambar di luar subtitle praktis tidak berubah ≥ --diam detik (kedip goresan/butir kecil tetap dihitung diam)
  TIPIS    ≥ 10 dtk hanya bagian kecil gambar yang berubah (wajar bila stabilo/panah/hitungan mengikuti narasi);
           hanya ditulis bila tidak berisi DIAM. Daftar DIAM/TIPIS = 12 terpanjang.
  KOSONG   > 3 bingkai berturut-turut satu warna rata
  PENUTUP  gambar akhir diam lebih lama dari --penutup detik
  SUARA    loudness di luar −14 ±1,5 LUFS, puncak > −1 dBTP, ekor senyap > 0,5 dtk
--sub-y = nilai yang sama dengan komposit.py (piksel dari 1920); pita subtitle di situ diabaikan. --lembar = tiap baris satu tanda DIAM/TIPIS: awal, tengah, akhir.
Keluar 0 = selesai (ada tanda atau tidak), 1 = berkas tidak terbaca.
"""
import argparse, os, re, subprocess, sys
from collections import deque
from concurrent.futures import ThreadPoolExecutor
import numpy as np

W, H, F = 216, 384, 10          # ukuran dan laju analisis
BEDA = 14                       # selisih luma yang dihitung sebagai perubahan (di atas butir film/kompresi)
R_DIAM, R_TIPIS = 0.007, 0.02   # bagian gambar yang berubah dibanding 1 dtk sebelumnya


def gambar(f, fps, luar):
    """Dibaca mengalir. U[k] = bagian gambar (di luar subtitle) yang berubah antara k/F dan k/F + 1 dtk; rata[i] = bingkai i satu warna."""
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-an', '-vf', f'scale={W}:{H}:flags=area,format=gray',
                          '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    U, rata, lalu, ambil = [], [], deque(maxlen=F), 0
    while len(b := p.stdout.read(W * H)) == W * H:
        g = np.frombuffer(b, np.uint8).reshape(H, W); kecil = g[::4, ::4]
        if len(rata) == int(ambil * fps / F):            # bingkai cuplikan ke-`ambil`
            x = g[luar].astype(np.int16)
            if len(lalu) == F: U.append((np.abs(x - lalu[0]) > BEDA).mean())
            lalu.append(x); ambil += 1
        rata.append(kecil.std() < 1.5 and int(kecil.max()) - int(kecil.min()) < 8)
    if p.wait() or len(rata) < 2: sys.exit('GAGAL: gambar tidak terbaca')
    return np.array(U), np.array(rata)


def suara(f, dur):
    e = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-nostats', '-i', f, '-vn', '-af', 'silencedetect=n=-50dB:d=0.3,ebur128=peak=true',
                        '-f', 'null', '-'], capture_output=True, text=True).stderr
    s = e[e.rfind('Summary:'):]
    a, b = re.search(r'I:\s+(-?[\d.]+) LUFS', s), re.search(r'Peak:\s+(-?[\d.]+) dBFS', s)
    if not a or not b: return None, None, 0.0
    m = re.findall(r'silence_start: (-?[\d.]+)', e); akhir = re.findall(r'silence_end: ([\d.]+)', e)
    ekor = dur - float(m[-1]) if m and (len(akhir) < len(m) or float(akhir[-1]) >= dur - 0.1) else 0.0
    return float(a[1]), float(b[1]), ekor


def rentang(m):
    t = np.flatnonzero(np.diff(np.r_[False, m, False].astype(np.int8)))
    return list(zip(t[::2], t[1::2]))                    # [awal, akhir)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video'); ap.add_argument('--lembar'); ap.add_argument('--sub-y', type=int, default=1350)
    ap.add_argument('--diam', type=float, default=3); ap.add_argument('--penutup', type=float, default=1.5)
    a = ap.parse_args()
    q = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=avg_frame_rate:format=duration', '-of',
                        'default=nw=1:nk=1', a.video], capture_output=True, text=True)
    if q.returncode: sys.exit('GAGAL: ' + q.stderr.strip())
    laju, dur = q.stdout.split()[:2]; dur = float(dur); x, y = map(float, laju.split('/')); fps = x / y
    luar = np.ones(H, bool); luar[int(a.sub_y / 1920 * H):int((a.sub_y / 1920 + 0.15) * H)] = False
    with ThreadPoolExecutor(2) as ex:
        g, s = ex.submit(gambar, a.video, fps, luar), ex.submit(suara, a.video, dur)
        (U, rata), (lufs, puncak, ekor) = g.result(), s.result()
    tanda = [('KOSONG', i / fps, j / fps, f'{j - i} bingkai rata') for i, j in rentang(rata) if j - i > 3]
    diam = [(i / F, (j - 1) / F + 1) for i, j in rentang(U < R_DIAM)]
    akhir = 0.0
    if diam and diam[-1][1] >= dur - 0.25: akhir = dur - diam[-1][0]
    if akhir > a.penutup: tanda.append(('PENUTUP', dur - akhir, dur, f'diam {akhir:.1f} dtk'))
    D = [(p, r) for p, r in diam if r - p >= a.diam and not (akhir > a.penutup and r >= dur - 0.25)]
    tipis = [(i / F, (j - 1) / F + 1) for i, j in rentang(U < R_TIPIS)]
    L = [('DIAM', p, r) for p, r in D] + [('TIPIS', p, r) for p, r in tipis if r - p >= 10 and not any(p < y and x < r for x, y in D)]
    tanda += [(k, p, r, f'{r - p:.1f} dtk') for k, p, r in sorted(L, key=lambda t: t[1] - t[2])[:12]]
    if lufs is None: tanda.append(('SUARA', 0, dur, 'tidak ada suara'))
    else:
        if abs(lufs + 14) > 1.5: tanda.append(('SUARA', 0, dur, f'{lufs:.1f} LUFS'))
        if puncak > -1.0: tanda.append(('SUARA', 0, dur, f'puncak {puncak:.1f} dBTP'))
        if ekor > 0.5: tanda.append(('SUARA', dur - ekor, dur, f'ekor senyap {ekor:.1f} dtk'))
    print(f'{os.path.basename(a.video)}  {dur:.1f} dtk  {"-" if lufs is None else f"{lufs:.1f} LUFS, puncak {puncak:.1f} dBTP"}  → {len(tanda)} tanda, DIAM {sum(r - p for p, r in D) / dur:.0%} durasi')
    for k, p, r, ket in sorted(tanda, key=lambda t: t[1]): print(f'  {k:8}{p:6.1f}–{r:5.1f}  {ket}')
    if a.lembar:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lihat
        T = [t for k, p, r, _ in sorted(tanda, key=lambda t: t[1]) if k in ('DIAM', 'TIPIS', 'PENUTUP') for t in (p + 0.1, (p + r) / 2, r - 0.2)]
        if T: lihat.kisi([round(t, 2) for t in T], a.video, a.lembar, 180, 6)


if __name__ == '__main__': main()
