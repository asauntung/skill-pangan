#!/usr/bin/env python3
"""Siapkan folder proyek: _bin/ (bahan kerja, boleh dibuang) dan Output/ (hasil render saja).

  python3 skrip/siapkan.py <folder> [--isolasi [0-100]]

- _bin/publik/ = folder publik render: narasi.wav = audio pertama di folder yang sudah diolah preset suara pengguna (skrip/suara.py:
  [Voice Isolation opsional] + EQ grafis + EQ kanal + kompresor 3:1 + −14 LUFS / −1 dBTP; berkas asli tidak disentuh), lainnya SYMLINK: _skill → aset skill,
  aset/<berkas> → setiap gambar/video di folder proyek (dan subfolder aset/ dan gemini/ bila ada).
- Cetak JSON: audio, srt, naskah, daftar aset (nama, jenis, w×h, durasi video), dan berkas yang tampak unduhan Envato.
  Daftar aset juga ditulis ke _bin/aset.json.
- Voice Isolation (bawaan mati): --isolasi [N] atau bidang "isolasi" (true | 0–100) di _bin/rencana-tamsil.json; flag CLI menang.
  Tanpa angka = 75 (75% hasil isolasi + 25% asli). Mengubahnya = jalankan siapkan.py lagi (susun.py memberi GALAT bila tidak cocok).
- Folder proyek milik pengguna: skill hanya menulis _bin/ dan Output/.
"""
import glob, json, os, subprocess, sys

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAMBAR = ('.png', '.jpg', '.jpeg', '.webp', '.gif', '.svg')
VIDEO = ('.mp4', '.mov', '.webm', '.m4v')


def tautkan(src, dst):
    if os.path.islink(dst) or os.path.exists(dst):
        if os.path.islink(dst) and os.readlink(dst) == src:
            return
        os.replace(dst, dst + '.lama') if not os.path.islink(dst) else os.unlink(dst)  # hanya symlink buatan skill yang dilepas
    os.symlink(src, dst)


def probe(p):
    try:
        o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration', '-of', 'json', p],
                                      capture_output=True, text=True).stdout)
        s = o['streams'][0]
        return s.get('width'), s.get('height'), float(o.get('format', {}).get('duration') or 0)
    except Exception:
        return None, None, 0


def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from suara import olah, isolasi_cli, nilai_isolasi
    f = os.path.abspath(next(a for a in sys.argv[1:] if not a.startswith('--') and (os.path.isdir(a) or not a.replace('.', '').isdigit())))   # folder bernama angka (mis. 8400) tetap folder
    binp, out = os.path.join(f, '_bin'), os.path.join(f, 'Output')
    pub = os.path.join(binp, 'publik')
    for d in (binp, out, pub, os.path.join(pub, 'aset')):
        os.makedirs(d, exist_ok=True)
    tautkan(os.path.join(SKILL, 'engine', 'public', '_skill'), os.path.join(pub, '_skill'))
    # beberapa audio di folder = ada revisi: yang terbaru (waktu ubah) dipakai sebagai narasi
    audio = sorted(glob.glob(os.path.join(f, '*.mp3')) + glob.glob(os.path.join(f, '*.wav')) + glob.glob(os.path.join(f, '*.m4a')), key=os.path.getmtime, reverse=True)
    if audio:
        for lama in glob.glob(os.path.join(pub, 'narasi.*')):
            if os.path.islink(lama):
                os.unlink(lama)  # tautan narasi mentah lama diganti narasi olahan
        try:
            if '--isolasi' in sys.argv:
                persen = isolasi_cli(sys.argv)
            else:
                try:
                    minta = json.load(open(os.path.join(binp, 'rencana-tamsil.json'), encoding='utf-8')).get('isolasi')
                except (OSError, json.JSONDecodeError):
                    minta = None  # rencana belum ada: bawaan mati
                persen = nilai_isolasi(minta)
        except ValueError as e:
            sys.exit(f'GALAT: {e}')
        suara = olah(os.path.realpath(audio[0]), os.path.join(pub, 'narasi.wav'), os.path.join(binp, 'narasi-suara.json'), persen)
    aset = []
    kandidat = [p for p in glob.glob(os.path.join(f, '*')) + glob.glob(os.path.join(f, 'aset', '*')) + glob.glob(os.path.join(f, 'gemini', '*')) if os.path.isfile(p)]
    for p in sorted(kandidat):
        e = os.path.splitext(p)[1].lower()
        if e not in GAMBAR + VIDEO:
            continue
        nama = os.path.basename(p)
        tautkan(os.path.realpath(p), os.path.join(pub, 'aset', nama))
        w, h, d = probe(p) if e != '.svg' else (None, None, 0)
        aset.append({'src': f'aset/{nama}', 'jenis': 'video' if e in VIDEO else 'gambar', 'w': w, 'h': h, **({'durasi': round(d, 2)} if e in VIDEO else {})})
    srt = sorted(glob.glob(os.path.join(f, '*.srt')))
    txt = [p for p in sorted(glob.glob(os.path.join(f, '*.txt')))]
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from pustaka import tampak_envato
    json.dump(aset, open(os.path.join(binp, 'aset.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({'folder': f, 'audio': [os.path.basename(x) for x in audio], **({'suara': {k: suara[k] for k in ('isolasi', 'lufs_setelah_eq', 'lufs', 'tp') if k in suara}} if audio else {}), 'srt': [os.path.basename(x) for x in srt],
                      'naskah': [os.path.basename(x) for x in txt], 'aset': aset,
                      'envato': sorted(os.path.basename(p) for p in glob.glob(os.path.join(f, '*')) if tampak_envato(p))}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
