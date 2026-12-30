"""Poly Haven (CC0: bebas dipakai komersial, tanpa atribusi) — HDRI, tekstur PBR, model 3D untuk dunia Blender /pangan.
Diadopsi dari integrasi Poly Haven di github.com/ahujasid/mcp-for-blender (GPL-3; kodenya TIDAK disalin — skrip ini memanggil
API publik api.polyhaven.com langsung, tanpa MCP/GUI Blender dan tanpa telemetri).

  python3 polyhaven.py cari <hdris|textures|models> [kategori] [--kata k]   daftar slug (mis. kategori studio, metal, glass)
  python3 polyhaven.py ambil <slug> <folder_keluar> [--res 1k|2k|4k]      unduh: HDRI → .hdr; tekstur → peta diff/rough/nor_gl/disp;
                                                                           model → .blend (+ teksturnya). Cetak path hasil.
Pemakaian di Blender: world HDRI berintensitas RENDAH (0,2–0,4) untuk pantulan logam/kaca; HDRI studio foto berisi jendela
membuat goresan berantakan di kaca (catatan Lemo glass-product) → untuk kaca pakai pita cahaya buatan, HDRI hanya untuk logam/kayu.
Simpan ke <proyek>/_bin/polyhaven/ (storage guard: hanya yang dipakai).
"""
import sys, os, json, urllib.request

UA = {'User-Agent': 'tamsil-skill/1.0'}
API = 'https://api.polyhaven.com'

def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))

def unduh(u, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if os.path.exists(p) and os.path.getsize(p) > 0: return p
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=300) as r, open(p, 'wb') as f:
        f.write(r.read())
    return p

def cari(jenis, kat=None, kata=None):
    d = get(f'{API}/assets?t={jenis}' + (f'&categories={kat}' if kat else ''))
    for slug, v in sorted(d.items(), key=lambda kv: -kv[1].get('download_count', 0)):
        if kata and kata.lower() not in (slug + ' ' + v.get('name', '') + ' ' + ' '.join(v.get('tags', []))).lower(): continue
        print(f"{slug:36s} {v.get('name', '')[:40]:40s} unduh {v.get('download_count', 0)}")

def ambil(slug, keluar, res='1k'):
    info = get(f'{API}/info/{slug}'); f = get(f'{API}/files/{slug}'); out = []
    tipe = {0: 'hdri', 1: 'texture', 2: 'model'}.get(info.get('type'), '?')
    if tipe == 'hdri':
        u = f['hdri'][res]['hdr']['url']; out.append(unduh(u, os.path.join(keluar, os.path.basename(u))))
    elif tipe == 'texture':
        for peta in ('Diffuse', 'Rough', 'nor_gl', 'Displacement', 'AO'):
            if peta in f and res in f[peta]:
                fmt = 'jpg' if 'jpg' in f[peta][res] else list(f[peta][res])[0]
                u = f[peta][res][fmt]['url']; out.append(unduh(u, os.path.join(keluar, slug, os.path.basename(u))))
    elif tipe == 'model':
        b = f['blend'][res]['blend']; out.append(unduh(b['url'], os.path.join(keluar, slug, os.path.basename(b['url']))))
        for rel, v in b.get('include', {}).items(): out.append(unduh(v['url'], os.path.join(keluar, slug, rel)))
    json.dump({'slug': slug, 'nama': info.get('name'), 'pembuat': list(info.get('authors', {})), 'lisensi': 'CC0',
               'sumber': f'https://polyhaven.com/a/{slug}'}, open(os.path.join(keluar, f'{slug}.json'), 'w'), ensure_ascii=False)
    print('\n'.join(out))

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    if a[0] == 'cari': cari(a[1], a[2] if len(a) > 2 and not a[2].startswith('--') else None, a[a.index('--kata') + 1] if '--kata' in a else None)
    elif a[0] == 'ambil': ambil(a[1], a[2], a[a.index('--res') + 1] if '--res' in a else '1k')
    else: sys.exit(__doc__)
