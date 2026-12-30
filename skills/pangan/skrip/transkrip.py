#!/usr/bin/env python3
"""Waktu per kata narasi: mp3 (+ .srt dan/atau naskah .txt bila ada) → _bin/kata.json (+ _bin/<nama>.srt bila tidak ada SRT).

  <python-whisper> skrip/transkrip.py <folder> [--audio X.mp3] [--srt X.srt] [--naskah X.txt] [--paksa]

Python yang dipakai: isi berkas engine/.python (punya mlx_whisper; model whisper-large-v3-turbo sudah di cache HF).
- Teks milik naskah/SRT (ejaan benar), waktu milik audio (Whisper word timestamps), diselaraskan dengan difflib.
- Kata pertama sesudah jeda digeser ke akhir jedanya (`geser_jeda`: Whisper menaruhnya di dalam hening); waktu asli di `mulai_asr`.
- Kata naskah tanpa padanan audio diberi waktu taksiran (dibagi rata di antara tetangga) dan ditandai "taksiran": true.
- Tanpa SRT/naskah: teks = hasil Whisper, SRT dibuat per kalimat (maks ±12 kata/7 detik).
Hasil Whisper mentah di-cache di _bin/asr-<hash>.json (tidak ditranskripsi ulang kecuali --paksa).
"""
import argparse, difflib, glob, hashlib, json, os, re, subprocess, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import antrean  # noqa: E402  Mac 16 GB: satu pekerjaan berat sekaligus

MODEL = 'mlx-community/whisper-large-v3-turbo'


def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    return re.sub(r'[^\w]', '', s, flags=re.U).replace('_', '')


def detik_srt(t):
    h, m, rest = t.split(':'); s, ms = rest.replace('.', ',').split(',')
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def fmt_srt(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'


def baca_srt(p):
    blok = re.split(r'\n\s*\n', open(p, encoding='utf-8-sig').read().strip())
    out = []
    for b in blok:
        ln = [x for x in b.strip().split('\n') if x.strip()]
        if len(ln) < 2:
            continue
        i = 1 if '-->' in ln[1] else 0
        a, z = [x.strip() for x in ln[i].split('-->')]
        out.append({'no': len(out) + 1, 'mulai': detik_srt(a), 'selesai': detik_srt(z), 'teks': ' '.join(ln[i + 1:]).strip()})
    return out


def whisper(audio, cache):
    if os.path.exists(cache):
        return json.load(open(cache))
    import mlx_whisper  # noqa
    with antrean.giliran('whisper ' + os.path.basename(audio)):
        r = mlx_whisper.transcribe(audio, path_or_hf_repo=MODEL, language='id', word_timestamps=True, verbose=None)
    kata = [{'teks': w['word'].strip(), 'mulai': round(w['start'], 3), 'selesai': round(w['end'], 3)}
            for seg in r['segments'] for w in seg.get('words', []) if w['word'].strip()]
    json.dump({'model': MODEL, 'kata': kata}, open(cache, 'w'), ensure_ascii=False)
    return {'model': MODEL, 'kata': kata}


def selaraskan(ref, asr):
    """ref: list teks; asr: list {teks,mulai,selesai}. Kembalikan list kata ref bertimestamp."""
    a = [norm(x) for x in ref]; b = [norm(x['teks']) for x in asr]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    waktu = [None] * len(ref)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                waktu[i1 + k] = (asr[j1 + k]['mulai'], asr[j1 + k]['selesai'])
        elif tag == 'replace' and j2 > j1:
            # bagi rentang audio pengganti rata ke kata ref (mis. angka ditulis vs diucapkan)
            t0, t1 = asr[j1]['mulai'], asr[j2 - 1]['selesai']
            n = i2 - i1
            for k in range(n):
                waktu[i1 + k] = (t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n)
    out = []
    for i, t in enumerate(ref):
        out.append({'teks': t, 'mulai': None, 'selesai': None, 'taksiran': waktu[i] is None})
        if waktu[i]:
            out[-1]['mulai'], out[-1]['selesai'] = round(waktu[i][0], 3), round(waktu[i][1], 3)
    # isi taksiran di antara tetangga
    i = 0
    while i < len(out):
        if out[i]['mulai'] is None:
            j = i
            while j < len(out) and out[j]['mulai'] is None:
                j += 1
            t0 = out[i - 1]['selesai'] if i > 0 else 0.0
            t1 = out[j]['mulai'] if j < len(out) else (t0 + 0.35 * (j - i))
            n = j - i
            for k in range(n):
                out[i + k]['mulai'] = round(t0 + (t1 - t0) * k / n, 3)
                out[i + k]['selesai'] = round(t0 + (t1 - t0) * (k + 1) / n, 3)
            i = j
        else:
            i += 1
    return out


def geser_jeda(kata, audio):
    """Kata pertama sesudah jeda: Whisper sering menaruh awalnya di awal atau di dalam jeda (hening), sehingga teks dan gambar
    ketukan baru muncul sampai ±1 dtk sebelum narator bicara. Jeda diukur dari audio (silencedetect, ambang = puncak − 33 dB,
    ≥ 0,3 dtk); kata yang (a) mulainya di dalam jeda, atau (b) mulainya ≤ 0,6 dtk sebelum jeda, tidak berakhiran tanda baca
    (bukan kata penutup kalimat) dan berjarak > 0,9 dtk ke kata berikutnya, digeser ke AKHIR jeda. Waktu asli disimpan di
    `mulai_asr`. → jumlah kata yang digeser."""
    try:
        o = subprocess.run(['ffmpeg', '-hide_banner', '-i', audio, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
        puncak = float(re.search(r'max_volume: (-?[0-9.]+) dB', o).group(1))
        o = subprocess.run(['ffmpeg', '-hide_banner', '-i', audio, '-af', f'silencedetect=noise={puncak - 33:.1f}dB:d=0.3', '-f', 'null', '-'], capture_output=True, text=True).stderr
        aw = [float(x) for x in re.findall(r'silence_start: (-?[0-9.]+)', o)]
        ak = [float(x) for x in re.findall(r'silence_end: (-?[0-9.]+)', o)]
    except Exception as e:
        print(f'PERINGATAN: jeda narasi tidak terukur ({e}); waktu kata tidak dikoreksi.', file=sys.stderr)
        return 0
    n = 0
    for i, k in enumerate(kata[:-1]):
        if k.get('taksiran') or k['mulai'] is None:
            continue
        t, tn = k['mulai'], kata[i + 1]['mulai']
        for a_, b_ in zip(aw, ak):
            if a_ <= 0.05:   # hening pembuka: kata pertama memang mulai sesudahnya, ditangani Whisper
                continue
            if not (a_ - 0.6 <= t < b_ and tn >= b_):
                continue
            if i and kata[i - 1]['mulai'] >= a_ - 0.25:
                continue
            if t >= a_ - 0.05 or (tn - t > 0.9 and k['teks'][-1:] not in '.,?:;!'):
                k['mulai_asr'] = t
                k['mulai'] = round(b_, 3)
                k['selesai'] = max(k['selesai'] or 0, round(b_ + 0.12, 3))
                n += 1
            break
    return n


def buat_entri(kata):
    """Kelompokkan kata jadi entri SRT per kalimat (maks 12 kata / 7 dtk)."""
    entri, cur = [], []
    for k in kata:
        cur.append(k)
        akhir = re.search(r'[.!?…]["”)]?$', k['teks'])
        if akhir or len(cur) >= 12 or (cur[-1]['selesai'] - cur[0]['mulai']) > 7:
            entri.append(cur); cur = []
    if cur:
        entri.append(cur)
    return [{'no': i + 1, 'mulai': e[0]['mulai'], 'selesai': e[-1]['selesai'], 'teks': ' '.join(x['teks'] for x in e)} for i, e in enumerate(entri)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder'); ap.add_argument('--audio'); ap.add_argument('--srt'); ap.add_argument('--naskah'); ap.add_argument('--paksa', action='store_true')
    a = ap.parse_args()
    f = os.path.abspath(a.folder)
    binp = os.path.join(f, '_bin'); os.makedirs(binp, exist_ok=True)
    audio = a.audio or next(iter(sorted(glob.glob(os.path.join(f, '*.mp3')) + glob.glob(os.path.join(f, '*.wav')) + glob.glob(os.path.join(f, '*.m4a')), key=os.path.getmtime, reverse=True)), None)  # terbaru = revisi
    if not audio:
        sys.exit('Tidak ada berkas audio (.mp3/.wav/.m4a) di folder.')
    nama = os.path.splitext(os.path.basename(audio))[0]
    srt = a.srt or (os.path.join(f, nama + '.srt') if os.path.exists(os.path.join(f, nama + '.srt')) else next(iter(glob.glob(os.path.join(f, '*.srt'))), None))
    naskah = a.naskah
    if not naskah:
        # nama.txt dulu; bila tidak ada, satu-satunya .txt di folder (mis. 19-PN.mp3 + 19-PN-hal-yang-memberatkan.txt).
        # Jangan pernah diam-diam jatuh ke teks Whisper bila ada naskah: Whisper menulis "Yaqut" sebagai "Yakut".
        txt = sorted(glob.glob(os.path.join(f, '*.txt')))
        if os.path.exists(os.path.join(f, nama + '.txt')):
            naskah = os.path.join(f, nama + '.txt')
        elif len(txt) == 1:
            naskah = txt[0]
        elif len(txt) > 1 and not srt:
            sys.exit(f'Ada {len(txt)} berkas .txt dan tidak ada yang bernama {nama}.txt: tunjuk naskahnya dengan --naskah.')
    h = hashlib.sha1(open(audio, 'rb').read()).hexdigest()[:16]
    cache = os.path.join(binp, f'asr-{h}.json')
    if a.paksa and os.path.exists(cache):
        os.rename(cache, cache + '.lama')
    asr = whisper(audio, cache)['kata']
    durasi = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', audio], capture_output=True, text=True).stdout.strip() or 0)

    if srt:
        entri = baca_srt(srt)
        ref, idx = [], []
        for e in entri:
            for w in e['teks'].split():
                ref.append(w); idx.append(e['no'])
        kata = selaraskan(ref, asr)
        for k, n in zip(kata, idx):
            k['entri'] = n
        # waktu entri SRT dipertahankan (milik pengguna); kata taksiran dijepit ke rentang entrinya
        for k in kata:
            e = entri[k['entri'] - 1]
            if k['taksiran']:
                k['mulai'] = max(e['mulai'], min(k['mulai'], e['selesai']))
                k['selesai'] = max(k['mulai'], min(k['selesai'], e['selesai']))
        sumber = 'srt'
    elif naskah:
        ref = open(naskah, encoding='utf-8').read().split()
        kata = selaraskan(ref, asr)
        entri = buat_entri(kata)
        sumber = 'naskah'
    else:
        kata = [dict(k, taksiran=False) for k in asr]
        entri = buat_entri(kata)
        sumber = 'whisper'
        print('PERINGATAN: tidak ada naskah/SRT — teks layar = hasil dengar Whisper (ejaan nama bisa salah, mis. "Yakut"). '
              'Taruh naskah .txt di folder atau pakai --naskah, lalu jalankan ulang.', file=sys.stderr)
    if sumber != 'srt':
        no = 0
        for e in entri:
            for k in kata:
                if e['mulai'] <= k['mulai'] <= e['selesai'] and 'entri' not in k:
                    k['entri'] = e['no']
        srt_out = os.path.join(binp, nama + '.srt')
        with open(srt_out, 'w', encoding='utf-8') as o:
            for e in entri:
                o.write(f"{e['no']}\n{fmt_srt(e['mulai'])} --> {fmt_srt(e['selesai'])}\n{e['teks']}\n\n")
    digeser = geser_jeda(kata, audio)
    data = {'versi': 2, 'audio': os.path.basename(audio), 'srt': os.path.basename(srt) if srt else nama + '.srt (dibuat di _bin)',
            'naskah': os.path.basename(naskah) if naskah else None, 'sumber_teks': sumber, 'bahasa': 'id', 'fps': 30,
            'durasiDetik': round(durasi, 3), 'jumlahKata': len(kata), 'jumlahTaksiran': sum(k['taksiran'] for k in kata), 'jumlahGeserJeda': digeser,
            'entri': entri, 'kata': [dict(k, i=i) for i, k in enumerate(kata)]}
    json.dump(data, open(os.path.join(binp, 'kata.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: data[k] for k in ('audio', 'srt', 'naskah', 'sumber_teks', 'durasiDetik', 'jumlahKata', 'jumlahTaksiran', 'jumlahGeserJeda')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
