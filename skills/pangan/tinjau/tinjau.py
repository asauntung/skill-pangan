#!/usr/bin/env python3
"""Alat tinjau /pangan — pratinjau di localhost (Chrome) + catatan bolak-balik dengan agen ("Send Notes").

Semua berkas ada di <folder_proyek>/_bin/tinjau/. Server hanya mendengarkan di 127.0.0.1.

  proksi <folder> <mp4> [--label short-rN]   pasang proksi hasil gerbang (`<proyek>/_kerja/gerbang/proksi.mp4`) sebagai versi
                                             baru short-rN (DISALIN: gerbang berikut menimpa proksinya), simpan 2 proksi terakhir,
                                             nyalakan server, cetak URL. Halaman yang terbuka pindah sendiri ke versi baru.
  tambah <folder> <video> [--label short-vN] tambah versi berupa berkas video yang sudah tetap (render final di Output/: symlink)
  baca   <folder> [--label …]                cetak catatan terbaru yang dikirim pengguna (JSON: id, detik, titik x/y, teks)
  status <folder> '<json items>' [--pesan "..."] [--label …]   balasan per catatan, tampil di halaman di samping catatannya
         items: {"<id>": {"status": "fixed|working|skipped|question", "message": "..."}}
  isolasi <folder> [--persen 75]             pratinjau Voice Isolation: narasi tanpa vs dengan isolasi di isolasi.html
  mulai  <folder>                            pastikan server hidup, cetak URL
  henti  <folder>                            matikan server proyek ini
"""
import argparse, glob, hashlib, json, os, re, shutil, signal, socket, subprocess, sys, time, tempfile, urllib.request

SKILL = os.path.dirname(os.path.abspath(__file__))
SIMPAN_PROKSI = 2  # proksi terbaru yang disimpan (versi lama ikut dibuang dari halaman)



def nomor_terakhir(vers, rasio, huruf):
    """Nomor versi terbesar <rasio>-<huruf>N yang ada (0 bila belum ada): label baru = nomor ini + 1, tidak pernah menimpa versi lama."""
    return max([int(m.group(1)) for v in vers for m in [re.fullmatch(rf'{re.escape(rasio)}-{huruf}(\d+)', v.get('label', ''))] if m] or [0])

def tdir(folder):
    d = os.path.join(os.path.abspath(folder), '_bin', 'tinjau')
    os.makedirs(os.path.join(d, 'versions'), exist_ok=True)
    return d


def rj(p, default):
    try:
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return default


def wj(p, data):
    tmp = p + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    os.replace(tmp, p)


def port_for(folder):
    """Port tetap per proyek, disimpan di proyek itu sendiri (_bin/tinjau/proyek.json); skill tidak menyimpan daftar proyek."""
    pj = rj(os.path.join(tdir(folder), 'proyek.json'), {})
    if pj.get('port'):
        return pj['port']
    return 9400 + int(hashlib.sha1(os.path.abspath(folder).encode()).hexdigest(), 16) % 200


def milik(port, folder):
    """True bila server di port ini menyajikan proyek ini; False bila kosong; None bila dipakai program/proyek lain."""
    try:
        with urllib.request.urlopen(f'http://127.0.0.1:{port}/proyek.json', timeout=1) as r:
            pj = json.loads(r.read().decode('utf-8'))
        return pj.get('folder', os.path.abspath(folder)) == os.path.abspath(folder) and pj.get('proyek') == os.path.basename(os.path.abspath(folder)) or None
    except Exception:
        with socket.socket() as s:
            return None if s.connect_ex(('127.0.0.1', port)) == 0 else False


def alive(port):
    try:
        with urllib.request.urlopen(f'http://127.0.0.1:{port}/proyek.json', timeout=1) as r:
            return r.status == 200
    except Exception:
        return False


def start(folder):
    d = tdir(folder)
    port = port_for(folder)
    shutil.copyfile(os.path.join(SKILL, 'review.html'), os.path.join(d, 'review.html'))  # selalu versi terbaru
    shutil.copyfile(os.path.join(SKILL, 'isolasi.html'), os.path.join(d, 'isolasi.html'))
    jalan = milik(port, folder)
    for _ in range(200):  # port dipakai proyek/program lain → port bebas berikutnya di 9400–9599
        if jalan is not None:
            break
        port = 9400 + (port - 9400 + 1) % 200
        jalan = milik(port, folder)
    pj = rj(os.path.join(d, 'proyek.json'), {})
    if pj.get('port') != port or pj.get('folder') != os.path.abspath(folder):
        wj(os.path.join(d, 'proyek.json'), {**pj, 'proyek': os.path.basename(os.path.abspath(folder)), 'folder': os.path.abspath(folder), 'port': port})
    if not jalan:
        p = subprocess.Popen([sys.executable, os.path.join(SKILL, 'serve.py'), d, str(port)],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        with open(os.path.join(d, 'server.pid'), 'w') as f:
            f.write(str(p.pid))
        for _ in range(30):
            if alive(port):
                break
            time.sleep(0.1)
    return f'http://localhost:{port}/review.html'


def probe(video):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=width,height,r_frame_rate', '-of', 'json', video],
                         capture_output=True, text=True).stdout
    s = json.loads(out)['streams'][0]
    n, dn = s['r_frame_rate'].split('/')
    return s['width'], s['height'], round(int(n) / int(dn), 3)


def cmd_tambah(a):
    d = tdir(a.folder)
    video = os.path.abspath(a.video)
    w, h, fps = probe(video)
    rasio = a.rasio or ('short' if h > w else 'wide')
    vers = rj(os.path.join(d, 'versions.json'), [])
    label = a.label or f"{rasio}-v{1 + nomor_terakhir(vers, rasio, 'v')}"
    link = os.path.join(d, 'versions', label + os.path.splitext(video)[1])
    if os.path.lexists(link):
        os.remove(link)
    os.symlink(video, link)  # symlink: tidak menggandakan video di disk
    vers = [v for v in vers if v['label'] != label]
    vers.insert(0, {'label': label, 'file': os.path.relpath(link, d), 'rasio': rasio,
                    'w': w, 'h': h, 'fps': fps, 'ts': int(time.time())})
    wj(os.path.join(d, 'versions.json'), vers)
    print(json.dumps({'label': label, 'rasio': rasio, 'url': start(a.folder)}, ensure_ascii=False))


def cmd_proksi(a):
    """Proksi gerbang → versi short-rN (salinan). Catatan & balasan versi lama tetap (per label), halaman pindah ke versi baru."""
    d = tdir(a.folder)
    src = os.path.abspath(a.mp4)
    if not os.path.isfile(src):
        sys.exit(f'Tidak ada proksi: {src} (jalankan rakit.py gerbang dulu)')
    w, h, fps = probe(src)
    rasio = 'short' if h > w else 'wide'
    vers = rj(os.path.join(d, 'versions.json'), [])
    label = a.label or f"{rasio}-r{1 + nomor_terakhir(vers, rasio, 'r')}"
    out = os.path.join(d, 'versions', label + '.mp4')
    shutil.copyfile(src, out)
    vers = [v for v in vers if v['label'] != label]
    vers.insert(0, {'label': label, 'jenis': 'proksi', 'file': os.path.relpath(out, d), 'rasio': rasio,
                    'w': w, 'h': h, 'fps': fps, 'ts': int(time.time())})
    lama = [x for x in vers if x.get('jenis') == 'proksi'][SIMPAN_PROKSI:]
    for x in lama:
        p = os.path.join(d, x['file'])
        if os.path.isfile(p) and not os.path.islink(p):
            os.remove(p)
    vers = [x for x in vers if x not in lama]
    wj(os.path.join(d, 'versions.json'), vers)
    print(json.dumps({'label': label, 'url': start(a.folder)}, ensure_ascii=False))


def cmd_baca(a):
    d = tdir(a.folder)
    name = 'feedback_latest.json' if not a.label else f'feedback_{a.label}.json'
    data = rj(os.path.join(d, name), None)
    if not data:
        sys.exit('Belum ada catatan yang tertulis.')
    notes = []
    for n in sorted(data.get('notes') or [], key=lambda n: n['t']):
        m, s = divmod(n['t'], 60)
        notes.append({'id': n['id'], 't': n['t'], 'mmss': f'{int(m)}:{s:04.1f}', 'x': n.get('x'), 'y': n.get('y'),
                      'text': n['text'], **({'answer': n['answer']} if n.get('answer') else {})})
    print(json.dumps({'label': data.get('label'), 'version': data.get('version'), 'rasio': data.get('rasio'),
                      'ditulis': data.get('ditulis'), 'notes': notes}, indent=1, ensure_ascii=False))


def cmd_status(a):
    d = tdir(a.folder)
    fb = rj(os.path.join(d, 'feedback_latest.json'), {})
    label = a.label or fb.get('label')
    if not label:
        sys.exit('Label tidak diketahui; beri --label "<Proyek> · <versi>".')
    p = os.path.join(d, 'claude_status.json')
    cur = rj(p, {})
    items = cur.get('items', {}) if cur.get('label') == label else {}
    items.update(json.loads(a.items) if a.items else {})
    out = {'label': label, 'items': items, 'pesan': a.pesan if a.pesan is not None else cur.get('pesan', '')}
    wj(p, out)
    print(f'status ditulis: {len(items)} catatan · label {label}')


def cmd_isolasi(a):
    """Narasi proyek lewat skrip/suara.py dua kali (isolasi 0 dan N) → _bin/tinjau/isolasi/{tanpa,dengan-N}.m4a + isolasi.json."""
    sys.path.insert(0, os.path.join(os.path.dirname(SKILL), 'skrip'))
    from suara import olah, nilai_isolasi
    f = os.path.abspath(a.folder)
    audio = sorted(glob.glob(os.path.join(f, '*.mp3')) + glob.glob(os.path.join(f, '*.wav')) + glob.glob(os.path.join(f, '*.m4a')), key=os.path.getmtime, reverse=True)  # terbaru = revisi
    if not audio:
        sys.exit('Tidak ada narasi (mp3/wav/m4a) di folder proyek')
    persen = nilai_isolasi(a.persen)
    d = os.path.join(tdir(f), 'isolasi')
    os.makedirs(d, exist_ok=True)
    hasil = {}
    for nama, p in (('tanpa', 0), (f'dengan-{persen}', persen)):
        wav = os.path.join(d, nama + '.wav')
        olah(os.path.realpath(audio[0]), wav, os.path.join(d, nama + '.json'), p)
        m4a = os.path.join(d, nama + '.m4a')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'aac', '-b:a', '192k', m4a], check=True)
        os.remove(wav)
        hasil[nama.split('-')[0]] = f'isolasi/{nama}.m4a'
    wj(os.path.join(tdir(f), 'isolasi.json'), {'proyek': os.path.basename(f), 'persen': persen, **hasil})
    print(json.dumps({'url': start(f).replace('review.html', 'isolasi.html'), 'persen': persen}, ensure_ascii=False))


def cmd_mulai(a):
    print(start(a.folder))


def cmd_henti(a):
    d = tdir(a.folder)
    try:
        pid = int(open(os.path.join(d, 'server.pid')).read())
        os.kill(pid, signal.SIGTERM)
        os.remove(os.path.join(d, 'server.pid'))
        print('server dihentikan')
    except Exception:
        print('server tidak berjalan')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('proksi'); s.add_argument('folder'); s.add_argument('mp4'); s.add_argument('--label'); s.set_defaults(f=cmd_proksi)
    s = sub.add_parser('tambah'); s.add_argument('folder'); s.add_argument('video'); s.add_argument('--label'); s.add_argument('--rasio', choices=['short']); s.set_defaults(f=cmd_tambah)
    s = sub.add_parser('baca'); s.add_argument('folder'); s.add_argument('--label'); s.set_defaults(f=cmd_baca)
    s = sub.add_parser('status'); s.add_argument('folder'); s.add_argument('items', nargs='?', default=''); s.add_argument('--pesan'); s.add_argument('--label'); s.set_defaults(f=cmd_status)
    s = sub.add_parser('isolasi'); s.add_argument('folder'); s.add_argument('--persen', type=float, default=75); s.set_defaults(f=cmd_isolasi)
    s = sub.add_parser('mulai'); s.add_argument('folder'); s.set_defaults(f=cmd_mulai)
    s = sub.add_parser('henti'); s.add_argument('folder'); s.set_defaults(f=cmd_henti)
    a = ap.parse_args()
    a.f(a)
