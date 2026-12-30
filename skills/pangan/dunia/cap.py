"""CAP MESIN — bukti bahwa gambar.mp4 keluar dari mesin dunia lukis (05 rotoskop, 06 cukil, 08 mural), bukan footage
mentah atau footage yang hanya diberi filter warna. Mesin dunia memanggil tulis(); komposit.py memanggil periksa() dan berhenti
dengan GALAT bila cap tidak ada, dunianya lain, atau berkasnya diubah sesudah keluar dari mesin.
  python3 cap.py rangkai <dir_shot> <keluar.mp4> <dunia>   rangkai gambar/NN.mp4 (rotoskop) → 30 fps + cap"""
import json, os, sys, glob, subprocess, tempfile

DUNIA_LUKIS = {'rotoskop', 'cukil', 'mural'}

def _sidik(p):
    st = os.stat(p); return f'{st.st_size}-{int(st.st_mtime)}'

def tulis(p, dunia, mesin):
    json.dump({'dunia': dunia, 'mesin': mesin, 'sidik': _sidik(p)}, open(p + '.cap.json', 'w'))

def periksa(p, dunia):
    if dunia not in DUNIA_LUKIS: return None
    c = p + '.cap.json'
    if not os.path.isfile(p) or not os.path.exists(c):
        return (f'GALAT: {p} tidak punya cap mesin dunia {dunia}. Gambar dunia lukis wajib keluar dari mesinnya; footage mentah atau '
                f'footage berfilter tidak dipakai. Ganti bahan atau dunia, bukan grade warna.')
    j = json.load(open(c))
    if j['dunia'] != dunia: return f'GALAT: cap {j["dunia"]} ≠ --dunia {dunia}'
    if j['sidik'] != _sidik(p): return f'GALAT: {p} diubah sesudah keluar dari mesin dunia (cap tidak cocok)'
    return None

def rangkai(A):
    d, keluar, dunia = A[0], A[1], A[2]
    shot = sorted(glob.glob(os.path.join(d, '[0-9][0-9].mp4')))
    for s in shot:
        g = periksa(s, dunia)
        if g: sys.exit(g)
    with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as f:
        for s in shot: f.write(f"file '{os.path.abspath(s)}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f.name, '-vf', 'fps=30', '-c:v', 'libx264',
                    '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', keluar], check=True)
    os.unlink(f.name); tulis(keluar, dunia, 'cap.py rangkai'); print(keluar, len(shot), 'shot')

if __name__ == '__main__':
    {'rangkai': rangkai}[sys.argv[1]](sys.argv[2:])
