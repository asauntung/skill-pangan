#!/usr/bin/env python3
"""KONTEKS — berapa token konteks sesi utama ini, dibaca dari transkrip sesi yang sedang berjalan (angka pemakaian dari API).

  python3 konteks.py [--serah 320000] [--batas 512000]
Keluaran satu baris: LANJUT (masih lega) atau SERAH (tulis _bin/serah.md lalu tawarkan pindah sesi). Dipakai /pangan.
"""
import glob, json, os, sys

A = sys.argv
op = lambda n, d: int(A[A.index(n) + 1]) if n in A else d
SERAH, BATAS = op('--serah', 320_000), op('--batas', 512_000)
sid = os.environ.get('CLAUDE_CODE_SESSION_ID', '')
f = glob.glob(os.path.expanduser(f'~/.claude/projects/*/{glob.escape(sid)}.jsonl')) if sid else []
if not f:
    sys.exit('KONTEKS tidak terbaca (transkrip sesi tidak ditemukan): nilai sendiri dari panjang sesi; bila sudah dua putaran koreksi, serahkan.')
pakai = 0
with open(f[0], encoding='utf-8', errors='replace') as h:
    for baris in h:
        if '"usage"' not in baris and 'compact_boundary' not in baris:
            continue
        try:
            o = json.loads(baris)
        except ValueError:
            continue
        if o.get('isSidechain'):
            continue
        if o.get('subtype') == 'compact_boundary':
            pakai = 0                      # angka sebelum compact tidak berlaku lagi
        u = (o.get('message') or {}).get('usage') if o.get('type') == 'assistant' else None
        if u:
            pakai = sum(u.get(k) or 0 for k in ('input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens', 'output_tokens')) or pakai
if not pakai:
    print('KONTEKS belum ada angka (baru saja diringkas otomatis atau sesi baru): LANJUT')
else:
    print(f"KONTEKS {pakai // 1000} ribu dari {BATAS // 1000} ribu token: {'SERAH' if pakai >= SERAH else 'LANJUT'}")
