#!/usr/bin/env python3
"""Catatan Envato terpakai /pangan: unduhan Envato TIDAK disimpan (storage laptop pengguna), hanya dicatat lalu dibuang ke Trash.

  python3 skrip/pustaka.py cari <kata> [<kata> …]   item yang PERNAH dipakai dan judulnya memuat SEMUA kata (Inggris): hindari
                                                    mengusulkannya lagi (aset Envato tiap video harus unduhan baru)
  python3 skrip/pustaka.py catat <folder>           catat tautan (_bin/envato.txt) + judul unduhan Envato di folder proyek ke
                                                    CATATAN, lalu pindahkan unduhannya ke Trash (dipanggil bersih.py; `simpan` = alias)

CATATAN = ~/Video-Pamitnya/Envato-terpakai.md (teks, puluhan KB). Musik dan SFX tetap di Pustaka-Envato/musik dan
Pustaka-Envato/sfx (dipakai mesin), bukan urusan berkas ini. Unduhan Envato dikenali dari pola nama
`<judul>-YYYY-MM-DD-HH-MM-SS-utc.<ext>` (+ render 3D `<Nama>.H03.2k.png`); berkas lain milik pengguna dan tidak disentuh.
"""
import os, re, shutil, sys, time

PUSTAKA = os.path.expanduser('~/Video-Pamitnya/Pustaka')   # hanya musik/ + sfx/
CATATAN = os.environ.get('PANGAN_CATATAN') or os.path.expanduser('~/Video-Pamitnya/Envato-terpakai.md')   # env hanya untuk uji
POLA = re.compile(r'-(\d{4}-\d{2}-\d{2})-\d{2}-\d{2}-\d{2}-utc(\.[A-Za-z0-9]+)?$')
RENDER3D = re.compile(r'\.H\d{2}\.\dk(\.(png|jpg|jpeg|webp))?$', re.I)  # render Envato 3D: "<Nama>.H03.2k.png"
TAUT = re.compile(r'https://app\.envato\.com/(?:search/)?[a-z0-9-]+/([0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})')   # dengan /search/ (situs) atau tanpa (Envato MCP)


def tampak_envato(p):
    n = os.path.basename(p)
    return POLA.search(n) is not None or RENDER3D.search(n) is not None


def judul(nama):
    return RENDER3D.sub('', POLA.sub('', nama)).replace('-', ' ').replace('_', ' ').strip()


def ke_trash(p):
    trash = os.path.expanduser('~/.Trash')
    os.makedirs(trash, exist_ok=True)
    tujuan = os.path.join(trash, os.path.basename(p))
    if os.path.exists(tujuan):
        akar, ext = os.path.splitext(tujuan)
        tujuan = f'{akar} {time.strftime("%H.%M.%S")}{ext}'
    shutil.move(p, tujuan)
    return tujuan


def catat(folder):
    folder = os.path.abspath(folder)
    unduh = sorted(os.path.join(folder, n) for n in os.listdir(folder) if tampak_envato(n))
    taut, sudah = [], 0
    et = os.path.join(folder, '_bin', 'envato.txt')
    if os.path.exists(et):
        ada = open(CATATAN, encoding='utf-8', errors='replace').read() if os.path.exists(CATATAN) else ''
        asing, kenal = [], set()
        for b in open(et, encoding='utf-8', errors='replace').read().splitlines():
            item = list(TAUT.finditer(b))
            if len(re.findall(r'https?://[^\s)]*envato\.com/', b)) > len(item):
                asing.append(b.strip())
            baru = [m for m in item if m.group(1) not in kenal]
            kenal.update(m.group(1) for m in item)
            baru = [m for m in baru if m.group(1) not in ada]
            if baru:   # satu item: barisnya utuh (judul · tautan · kegunaan); beberapa: tautannya saja
                taut += [b.strip().lstrip('-*# ').strip()] if len(item) == 1 else [m.group(0) for m in baru]
        if asing:      # belum ada yang dicatat atau dipindah
            sys.exit('catat GAGAL: tautan Envato ini tidak dikenali, betulkan di _bin/envato.txt dulu:\n  ' + '\n  '.join(asing))
        sudah = len([u for u in kenal if u in ada])
    if not unduh and not taut:
        print(f'catat: {sudah} tautan sudah tercatat sebelumnya, tidak ada yang baru' if sudah else 'catat: tidak ada unduhan Envato atau tautan di proyek ini'); return
    baris = [f'\n## {os.path.basename(folder)} (dibersihkan {time.strftime("%Y-%m-%d")})\n']
    baris += [f'- {u}' for u in taut]
    for p in unduh:
        m = POLA.search(os.path.basename(p))
        baris.append(f'- {judul(os.path.basename(p))}' + (f' · unduh {m.group(1)}' if m else ''))
    if not os.path.exists(CATATAN):
        baris.insert(0, '# Envato yang pernah dipakai\n')
    with open(CATATAN, 'a', encoding='utf-8') as f:
        f.write('\n'.join(baris) + '\n')
    for p in unduh:
        ke_trash(p)
    print(f'catat: {len(taut)} tautan baru ({sudah} sudah tercatat) + {len(unduh)} judul → {CATATAN}; {len(unduh)} unduhan → Trash')


def cari(kata):
    k = [x.lower() for x in kata]
    if not os.path.exists(CATATAN):
        print('cari: belum ada catatan'); return
    hasil = [b[2:].strip() for b in open(CATATAN, encoding='utf-8') if b.startswith('- ') and all(w in b.lower() for w in k)]
    print(f'PERNAH DIPAKAI ({len(hasil)}) — jangan diusulkan lagi:' if hasil else 'Belum pernah dipakai.')
    for h in hasil:
        print('  ', h)


if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] not in ('cari', 'catat', 'simpan'):
        sys.exit(__doc__)
    cari(sys.argv[2:]) if sys.argv[1] == 'cari' else catat(sys.argv[2])
