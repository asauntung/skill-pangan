#!/usr/bin/env python3
"""RINGKAS — jalankan perintah yang keluarannya panjang; seluruh keluaran masuk log, yang dicetak hanya baris penting dan ekornya.

  python3 ringkas.py <log> [--ekor 12] -- <perintah> [argumen…]
Kode keluar = kode keluar perintahnya. Rincian dicari dengan grep di berkas log, tanpa mencetak seluruh log. Dipakai /pangan.
"""
import os, re, subprocess, sys

if '--' not in sys.argv or len(sys.argv) < 4:
    sys.exit(__doc__)
i = sys.argv.index('--'); depan, perintah = sys.argv[1:i], sys.argv[i + 1:]
if not depan or not perintah:
    sys.exit(__doc__)
log = os.path.abspath(depan[0]); ekor = int(depan[depan.index('--ekor') + 1]) if '--ekor' in depan else 12
os.makedirs(os.path.dirname(log), exist_ok=True)
with open(log, 'wb') as h:
    try:
        kode = subprocess.call(perintah, stdout=h, stderr=subprocess.STDOUT)
    except OSError as e:
        h.write(f'GAGAL dijalankan: {e}\n'.encode()); kode = 127
teks = open(log, encoding='utf-8', errors='replace').read()
baris = [b.split('\r')[-1].rstrip()[:300] for b in teks.split('\n')]      # bilah kemajuan (\r): hanya keadaan terakhirnya
baris = [b for b in baris if b.strip()]
TANDA = re.compile(r'galat|gagal|peringatan|error|warn|fail|traceback|exception|tidak (ada|ketemu|ditemukan|dikenal|terbaca)|tanpa waktu|diam|kosong|tipis|penutup', re.I)
akhir = baris[-ekor:] if ekor else []
penting = [b for b in baris[:len(baris) - len(akhir)] if TANDA.search(b)]
for b in penting[:25]:
    print('!', b)
if len(penting) > 25:
    print(f'! … {len(penting) - 25} baris bertanda lagi di log')
print('\n'.join(akhir))
print(f'[keluar {kode} · {len(baris)} baris · log: {log}]')
sys.exit(kode)
