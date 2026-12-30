#!/usr/bin/env python3
"""Penjaga storage /pangan. Tidak pernah menghapus permanen: semuanya DIPINDAH ke ~/.Trash.

  python3 alat/bersih.py proyek <folder>            daftar yang akan dibuang dari proyek (tidak memindahkan apa pun)
  python3 alat/bersih.py proyek <folder> --hapus    jalankan: unduhan Envato dicatat (Envato-terpakai.md) lalu Trash, sisanya buatan skill → Trash
  python3 alat/bersih.py skill [--hapus]            sampah skill: cache bundel, entri uji, cache npm

PROYEK (setelah render final dinyatakan selesai oleh pengguna) — TANPA pengecualian selain:
  - Output/*.mp4 (video final) dan Output/*-thumbnail*.jpg — tetap;
  - berkas milik pengguna di folder proyek (mp3, srt, txt, gambar yang ia kumpulkan sendiri) — tidak disentuh;
  - unduhan Envato (pola nama …-YYYY-MM-DD-HH-MM-SS-utc.*) — judul + tautan (_bin/envato.txt) dicatat ke Envato-terpakai.md
    (skrip/pustaka.py catat), lalu berkasnya ke Trash: pustaka gambar/video tidak disimpan (storage); musik/SFX tetap.
  Selain itu semua buatan skill dibuang: _bin/ seluruhnya (rencana, props, proksi, potongan, tinjau, proyek kerja hf-*), sisa Output lain,
  dan proyek HyperFrames buatan skill di ~/Documents/HyperFrames/ (dikenali dari assets/.tamsil-rakit yang menunjuk folder ini, atau assets/tamsil.js; servernya dihentikan).
SKILL — tidak pernah menyentuh SKILL.md, engine/src, skrip/, alat/, tinjau/, referensi/, pemakaian/, engine/inti, engine/node_modules (selain .cache).
"""
import os, re, shutil, subprocess, sys, time

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.path.join(SKILL, 'engine')
HOME = os.path.expanduser('~')
sys.path.insert(0, os.path.join(SKILL, 'skrip'))
from pustaka import tampak_envato, CATATAN  # noqa: E402


def ukuran(p):
    try:
        return int(subprocess.run(['du', '-sk', p], capture_output=True, text=True).stdout.split()[0]) * 1024
    except Exception:
        return 0


def pratinjau_hf(p):
    """Proyek pratinjau HyperFrames buatan skill: dikenali dari assets/tamsil/tamsil.js atau assets/tamsil.js."""
    return any(os.path.exists(os.path.join(p, 'assets', *b)) for b in (('tamsil', 'tamsil.js'), ('tamsil.js',), ('.tamsil-rakit',)))


def ke_trash(p):
    if pratinjau_hf(p):  # proyek pratinjau HyperFrames: hentikan servernya dulu
        subprocess.run(['npx', '--yes', 'hyperframes@0.9.19', 'preview', p, '--stop'], capture_output=True)
    trash = os.path.join(HOME, '.Trash')
    os.makedirs(trash, exist_ok=True)
    nama = os.path.basename(p.rstrip('/'))
    tujuan = os.path.join(trash, nama)
    if os.path.lexists(tujuan):
        akar, ext = os.path.splitext(nama)
        tujuan = os.path.join(trash, f'{akar} {time.strftime("%H.%M.%S")}{ext}')
        n = 2
        while os.path.lexists(tujuan):   # dua berkas bernama sama dalam detik yang sama: jangan masuk ke folder yang sudah ada
            tujuan = os.path.join(trash, f'{akar} {time.strftime("%H.%M.%S")}-{n}{ext}'); n += 1
    shutil.move(p, tujuan)
    return tujuan


def calon_proyek(f):
    out = []
    b = os.path.join(f, '_bin')
    if os.path.lexists(b):
        out.append(b)
    hf = os.path.join(HOME, 'Documents', 'HyperFrames', os.path.basename(os.path.abspath(f)))
    if pratinjau_hf(hf):
        out.append(hf)
    # proyek rakit dengan --nama lain: dikenali dari penanda yang menunjuk folder ini
    akar = os.path.join(HOME, 'Documents', 'HyperFrames')
    for nama in (os.listdir(akar) if os.path.isdir(akar) else []):
        pp = os.path.join(akar, nama)
        try:
            if pp != hf and open(os.path.join(pp, 'assets', '.tamsil-rakit')).read().strip() == os.path.abspath(f):
                out.append(pp)
        except OSError:
            pass
    o = os.path.join(f, 'Output')
    if os.path.isdir(o):
        out += [os.path.join(o, x) for x in os.listdir(o) if not (x.endswith('.mp4') and not x.endswith(('.sedang.mp4', '.fs.mp4'))) and not re.search(r'-thumbnail[^/]*\.jpg$', x)]
    return out


def calon_skill():
    out = [os.path.join(ENG, 'node_modules', '.cache'), os.path.join(HOME, '.npm', '_cacache')]
    uji = os.path.join(ENG, 'src', '_uji')
    if os.path.isdir(uji):
        out.append(uji)
    return [p for p in out if os.path.lexists(p)]


def tampil(daftar):
    for p, n in daftar:
        print(f'{n / 1048576:>9.1f} MB  {p}')
    print(f'{sum(n for _, n in daftar) / 1048576:>9.1f} MB  TOTAL')


def main():
    a = sys.argv[1:]
    hapus = '--hapus' in a
    a = [x for x in a if x != '--hapus']
    if a[:1] == ['proyek'] and len(a) == 2:
        f = os.path.abspath(a[1])
        envato = sorted(os.path.join(f, x) for x in os.listdir(f) if tampak_envato(x))
        daftar = [(p, ukuran(p)) for p in calon_proyek(f)]
        print(f'Unduhan Envato → dicatat di {CATATAN} lalu Trash: {len(envato)} berkas')
        for p in envato:
            print('   ', os.path.basename(p))
        print('Buatan skill → Trash:')
        tampil(daftar)
        if hapus:
            subprocess.run([sys.executable, os.path.join(SKILL, 'tinjau', 'tinjau.py'), 'henti', f], capture_output=True)
            if subprocess.run([sys.executable, os.path.join(SKILL, 'skrip', 'pustaka.py'), 'catat', f]).returncode:   # + tautan _bin/envato.txt
                sys.exit('BERHENTI: stok belum tercatat, jadi _bin tidak dipindah.')
            for p, _ in daftar:
                print('→ Trash:', ke_trash(p))
            print('INGATKAN PENGGUNA: bahan proyek ini sudah di Trash; jumlah stok yang dicatat ada di baris "catat:" di atas. '
                  'Kosongkan Trash untuk mengembalikan ruang disk.')
    elif a[:1] == ['skill']:
        daftar = [(p, ukuran(p)) for p in calon_skill()]
        if not daftar:
            print('Bersih: tidak ada sampah skill.'); return
        tampil(daftar)
        if hapus:
            for p, _ in daftar:
                print('→ Trash:', ke_trash(p))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
