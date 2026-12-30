#!/usr/bin/env python3
"""Olah narasi dengan preset suara pengguna (padanan rantai Final Cut Pro-nya, "Pamitnya Ngantor"), dipanggil skrip/siapkan.py.

  python3 skrip/suara.py <masuk.mp3|wav|m4a> <keluar.wav> [--isolasi [0-100]]   olah satu berkas (berkas pengguna tidak pernah ditimpa)

Rantai (urut seperti preset FCP):
0. Voice Isolation OPSIONAL, bawaan MATI: hanya bila diminta (rencana "isolasi": true | 0–100, atau --isolasi [N]; tanpa angka = 75).
   Mesin: DeepFilterNet (alat/isolasi/deep-filter, biner lokal tanpa internet, delay STFT dikompensasi `-D`). N = campuran basah/kering:
   N% suara hasil isolasi + (100 − N)% suara asli, dicampur sejajar waktu (tanpa geser/delay).
1. EQ grafis (pita oktaf): 0 dB 32 Hz, 0 dB 64 Hz, +3 dB 128 Hz, +2 dB 256 Hz, +1 dB 512 Hz.
2. EQ kanal: high-pass 80 Hz 24 dB/oktaf (Butterworth orde 4 = dua biquad Q 0,541 + 1,307), peak +1,7 dB 125 Hz dan +3 dB 2,5 kHz (Q 1,0).
3. Kompresor sedang: rasio 3:1, attack 10 ms, release 150 ms, threshold −24 dB, knee lunak. Agar perilakunya sama untuk mp3 sekeras
   apa pun, suara lebih dulu disetel ke −20 LUFS (penguatan murni) sebelum masuk kompresor; "auto gain" = langkah 4.
4. Normalisasi EBU R128 dua lintasan: −14 LUFS terintegrasi, true peak −1 dBTP (linear).
Keluaran WAV 48 kHz 16-bit, jumlah kanal sama dengan sumber. Hasil disimpan ulang hanya bila sumber, resep, atau isolasi berubah (sidik di
<keluar>.json, atau di berkas `catat` yang diberikan pemanggil).
"""
import hashlib, json, os, re, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import antrean  # noqa: E402  Mac 16 GB: satu pekerjaan berat sekaligus

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEEP_FILTER = os.path.join(SKILL, 'alat', 'isolasi', 'deep-filter')
ISOLASI_BAWAAN = 75
LUFS, TP, PRA = -14.0, -1.0, -20.0
EQ_GRAFIS = [(32, 0), (64, 0), (128, 3), (256, 2), (512, 1)]
RANTAI_NADA = ','.join([f'equalizer=f={f}:t=o:w=1:g={g}' for f, g in EQ_GRAFIS] + [
    'highpass=f=80:t=q:w=0.541', 'highpass=f=80:t=q:w=1.307',
    'equalizer=f=125:t=q:w=1.0:g=1.7', 'equalizer=f=2500:t=q:w=1.0:g=3'])
KOMPRESOR = 'acompressor=threshold=-24dB:ratio=3:attack=10:release=150:knee=4'
RESEP = hashlib.md5(f'{RANTAI_NADA}|{KOMPRESOR}|{PRA}|{LUFS}|{TP}'.encode()).hexdigest()[:10]


def nilai_isolasi(v):
    """Rencana/CLI → persen basah 0–100 (0 = mati). true = 75; false/None = 0. Nilai lain → ValueError."""
    if v is None or v is False:
        return 0
    if v is True:
        return ISOLASI_BAWAAN
    if isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 100:
        return int(round(v))
    raise ValueError(f'isolasi harus true/false atau angka 0–100, bukan {v!r}')


def isolasi(masuk, keluar, persen):
    """Voice Isolation DeepFilterNet: persen% hasil isolasi + sisa% asli, sejajar waktu → keluar (WAV 48 kHz)."""
    with tempfile.TemporaryDirectory(prefix='isolasi-') as d:
        kering = os.path.join(d, 'kering.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', masuk, '-ar', '48000', '-c:a', 'pcm_s16le', kering], check=True)
        with antrean.giliran('deepfilter ' + os.path.basename(masuk)):
            subprocess.run([DEEP_FILTER, '-D', '-o', os.path.join(d, 'basah'), kering], check=True, capture_output=True)
        basah = os.path.join(d, 'basah', 'kering.wav')
        w = persen / 100
        # basah dipadatkan/dipangkas ke panjang kering agar sejajar sampel demi sampel; amix tanpa normalisasi = campuran linear
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', basah, '-i', kering, '-filter_complex',
                        f'[0:a]apad[b];[b][1:a]amix=inputs=2:duration=shortest:weights={w} {1 - w}:normalize=0',
                        '-ar', '48000', '-c:a', 'pcm_s16le', keluar], check=True)


def _ukur(masuk, af):
    """→ dict hasil loudnorm print_format=json untuk rantai af."""
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', masuk, '-af', f'{af},loudnorm=I={LUFS}:TP={TP}:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True, errors='replace').stderr
    return json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}', o)[-1])


def olah(masuk, keluar, catat=None, isolasi_persen=0):
    """Olah masuk → keluar (WAV); → dict ringkasan. Dilewati bila keluar sudah dari sumber, resep, dan isolasi yang sama."""
    persen = nilai_isolasi(isolasi_persen)
    st = os.stat(masuk)
    sidik = {'sumber': os.path.realpath(masuk), 'ukuran': st.st_size, 'ubah': int(st.st_mtime), 'resep': RESEP, 'isolasi': persen}
    catat = catat or keluar + '.json'
    try:
        if os.path.exists(keluar) and json.load(open(catat))['sidik'] == sidik:
            return json.load(open(catat))
    except Exception:
        pass
    os.makedirs(os.path.dirname(os.path.abspath(keluar)), exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='suara-') as d:
        sumber = masuk
        if persen:
            sumber = os.path.join(d, 'isolasi.wav')
            isolasi(masuk, sumber, persen)
        nada = _ukur(sumber, RANTAI_NADA)  # loudness setelah EQ → penguatan pra-kompresor
        pra = PRA - float(nada['input_i'])
        af = f'{RANTAI_NADA},volume={pra:.2f}dB,{KOMPRESOR}'
        u = _ukur(sumber, af)
        akhir = (f"{af},loudnorm=I={LUFS}:TP={TP}:LRA=11:measured_I={u['input_i']}:measured_TP={u['input_tp']}:measured_LRA={u['input_lra']}"
                 f":measured_thresh={u['input_thresh']}:offset={u['target_offset']}:linear=true,aresample=48000")
        tmp = keluar + '.tmp.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sumber, '-af', akhir, '-ar', '48000', '-c:a', 'pcm_s16le', tmp], check=True)
        os.replace(tmp, keluar)
    hasil = {'sidik': sidik, 'isolasi': persen, 'lufs_setelah_eq': float(nada['input_i']), 'penguatan_pra': round(pra, 2), 'lufs': LUFS, 'tp': TP}
    json.dump(hasil, open(catat, 'w'), indent=1)
    return hasil


def isolasi_cli(argv):
    """--isolasi [N] dari argumen → persen (0 bila tidak ada)."""
    if '--isolasi' not in argv:
        return 0
    i = argv.index('--isolasi')
    if i + 1 < len(argv) and re.fullmatch(r'\d+(\.\d+)?', argv[i + 1]):
        return nilai_isolasi(float(argv[i + 1]))
    return ISOLASI_BAWAAN


if __name__ == '__main__':
    arg = [a for a in sys.argv[1:]]
    p = isolasi_cli(arg)
    if '--isolasi' in arg:
        i = arg.index('--isolasi')
        del arg[i:i + (2 if i + 1 < len(arg) and re.fullmatch(r'\d+(\.\d+)?', arg[i + 1]) else 1)]
    if len(arg) != 2:
        sys.exit(__doc__)
    print(json.dumps(olah(arg[0], arg[1], isolasi_persen=p), ensure_ascii=False))
