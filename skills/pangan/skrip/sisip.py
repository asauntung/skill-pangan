#!/usr/bin/env python3
"""sisip.py — sisipkan potongan SUARA ASLI tokoh (video YouTube/rekaman) ke narasi /pangan.

    python3 SKILL/skrip/sisip.py <folder>          (membaca <folder>/_bin/sisip-rencana.json)

Rencana (JSON):
    {"video": "_bin/youtube/x.mp4",                 # sumber, 1080×1920 atau lainnya
     "pangkas": "900:500:40:330",                   # crop ffmpeg w:h:x:y untuk footage di kartu (di atas watermark/teks tertanam)
     "sisip": [{"titik": 32.28, "potong": [[142.45, 145.55]]},          # titik = detik di narasi ASLI (di jeda antarkalimat)
               {"titik": 106.90, "potong": [[124.75, 131.02], [133.70, 136.88]]}],   # beberapa potong = potong keras
     "ganti": {"adu": "aduk"},                      # pembetulan kata Whisper untuk teks layar
     "proyek": "<nama proyek HyperFrames>"}

Hasil: _bin/publik/narasi-sisip.wav + <proyek>/assets/narasi-sisip.m4a (jeda 0,35 dtk sebelum dan sesudah tiap sisipan; suara
sisipan high-pass 90 Hz + loudnorm −15 LUFS, pudar 40/60 ms), footage hitam-putih tanpa suara _bin/publik/aset/<video>-sb<n><m>.mp4,
dan _bin/sisip.json (durasi tiap sisipan, waktu kata kutipan di garis waktu baru, klip footage). Di bangun.py:
    T, SIS = sisipan()        # T(t) = detik narasi asli → narasi-sisip; SIS[n]['kata'], SIS[n]['klip']
    tulis(DUR, narasi='assets/narasi-sisip.m4a')
"""
import json, os, subprocess, sys

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(SKILL, 'skrip'))
JEDA = 0.35


def ff(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)


def main():
    fo = os.path.abspath(sys.argv[1])
    B = os.path.join(fo, '_bin')
    R = json.load(open(os.path.join(B, 'sisip-rencana.json')))
    V = os.path.join(fo, R['video'])
    nama = os.path.splitext(os.path.basename(V))[0]
    NAR = os.path.join(B, 'publik', 'narasi.wav')
    TMP = os.path.join(B, 'sisip-tmp'); os.makedirs(TMP, exist_ok=True)
    pr = R.get('proyek')   # nama proyek HyperFrames (atau path); narasi-sisip.m4a ditaruh di assets/-nya
    if pr and not os.path.isabs(os.path.expanduser(pr)):
        pr = os.path.join(os.path.expanduser('~/Documents/HyperFrames'), pr)
    # transkrip kata potongan (Whisper, cache)
    asr_p = os.path.join(B, 'youtube', f'{nama}-asr.json')
    if not os.path.exists(asr_p):
        import transkrip
        ff('-i', V, '-vn', '-ac', '1', '-ar', '16000', f'{TMP}/{nama}.wav')
        transkrip.whisper(f'{TMP}/{nama}.wav', asr_p)
    ASR = json.load(open(asr_p))['kata']
    ganti = R.get('ganti', {})
    crop = R.get('pangkas')
    vf = (f'crop={crop},' if crop else '') + 'hue=s=0,eq=contrast=1.12'

    bagian, info, prev, geser = [], [], 0.0, 0.0
    ff('-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', str(JEDA), f'{TMP}/jeda.wav')
    for n, s in enumerate(R['sisip']):
        p = s['titik']
        ff('-i', NAR, '-ss', str(prev), '-to', str(p), '-c:a', 'pcm_s16le', f'{TMP}/n{n}.wav'); bagian += [f'{TMP}/n{n}.wav', f'{TMP}/jeda.wav']
        mulai_sb = p + geser + JEDA
        tl, kata, klip = 0.0, [], []
        for m, (a, z) in enumerate(s['potong']):
            ff('-ss', str(a), '-to', str(z), '-i', V, '-vn', '-ac', '1', '-ar', '48000',
               '-af', f'highpass=f=90,afade=t=in:d=0.04,loudnorm=I=-15:TP=-2:LRA=7,afade=t=out:st={z - a - 0.06:.2f}:d=0.06', f'{TMP}/s{n}{m}.wav')
            bagian.append(f'{TMP}/s{n}{m}.wav')
            out = os.path.join(B, 'publik', 'aset', f'{nama}-sb{n}{m}.mp4')
            ff('-ss', str(a), '-to', str(z), '-i', V, '-an', '-vf', vf, '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', out)
            klip.append(dict(berkas=os.path.basename(out), t=round(mulai_sb + tl, 3), d=round(z - a, 3)))
            for w in ASR:
                if a - 0.02 <= w['mulai'] < z - 0.05:
                    kata.append(dict(k=ganti.get(w['teks'], w['teks']), t=round(mulai_sb + tl + w['mulai'] - a, 3), e=round(mulai_sb + tl + min(w['selesai'], z) - a, 3)))
            tl += z - a
        bagian.append(f'{TMP}/jeda.wav')
        d = JEDA * 2 + tl
        info.append(dict(titik=p, durasi=round(d, 3), mulai=round(p + geser, 3), sb_mulai=round(mulai_sb, 3), sb_akhir=round(mulai_sb + tl, 3), klip=klip, kata=kata))
        geser += d; prev = p
    ff('-i', NAR, '-ss', str(prev), '-c:a', 'pcm_s16le', f'{TMP}/akhir.wav'); bagian.append(f'{TMP}/akhir.wav')
    open(f'{TMP}/daftar.txt', 'w').write(''.join(f"file '{x}'\n" for x in bagian))
    out = os.path.join(B, 'publik', 'narasi-sisip.wav')
    ff('-f', 'concat', '-safe', '0', '-i', f'{TMP}/daftar.txt', '-c:a', 'pcm_s16le', out)
    if pr:
        ff('-i', out, '-c:a', 'aac', '-b:a', '192k', os.path.join(pr, 'assets', 'narasi-sisip.m4a'))
    D = round(dur(out), 3)
    json.dump(dict(sisip=info, durasi=D), open(os.path.join(B, 'sisip.json'), 'w'), ensure_ascii=False, indent=1)
    print('durasi', D)
    for i in info:
        print(i['titik'], '→', i['sb_mulai'], i['sb_akhir'], ' '.join(k['k'] for k in i['kata']))


if __name__ == '__main__':
    main()
