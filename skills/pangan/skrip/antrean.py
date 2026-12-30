"""Antrean pekerjaan berat skill video: paling banyak SATU pekerjaan berat sekaligus di Mac ini.

Dua pekerjaan berat bersamaan (video, model AI, Whisper, gerbang suara, render) menghabiskan RAM, macOS lalu sibuk menukar
memori ke SSD, dan seluruh Mac membeku. Satu berkas kunci dipakai bersama, jadi sesi yang satu menunggu sesi yang lain.

  import antrean; antrean.ambil("cinemagraph")      # dipegang sampai proses selesai
  with antrean.giliran("render"): ...                # dipegang selama blok saja

Kunci dilepas otomatis saat proses selesai ATAU mati (flock), jadi antrean tidak bisa macet permanen. Proses anak mewarisi
giliran lewat variabel lingkungan, sehingga skrip berat yang memanggil skrip berat lain tidak menunggu dirinya sendiri.
Yang menunggu menulis "menunggu antrean berat" ke stderr beserta pekerjaan yang sedang berjalan.

RENDER (semua skill): setiap render HyperFrames (final dan proksi) dibungkus `dingin(cmd)`. BAWAAN CEPAT: 2 pekerja Chrome,
prioritas rendah biasa (pilot 69 dtk 60 fps: 3 menit). Mode dingin hanya bila pengguna memintanya (`dingin(cmd, cepat=False)`
atau env RENDER_DINGIN=1): 1 pekerja + QoS latar macOS `taskpolicy -b`; terukur ±9× lebih lama (pilot: 27 menit), jadi
tidak pernah bawaan. Pengguna mengutamakan produktivitas.

Ditulis untuk Python 3.9 (Python Whisper).
"""
import contextlib, fcntl, os, sys, time

KUNCI = "/tmp/claude-pekerjaan-berat.lock"
ENV = "CLAUDE_ANTREAN_BERAT"
_dipegang = None


def _kunci(nama):
    f = open(KUNCI, "a+")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        f.seek(0)
        siapa = f.read().strip() or "pekerjaan berat lain"
        print(f"menunggu antrean berat ({nama}); sedang berjalan: {siapa}", file=sys.stderr, flush=True)
        t0 = time.time()
        fcntl.flock(f, fcntl.LOCK_EX)
        print(f"giliran {nama} didapat sesudah {time.time() - t0:.0f} dtk", file=sys.stderr, flush=True)
    f.seek(0)
    f.truncate()
    f.write(f"{nama} (pid {os.getpid()}, sejak {time.strftime('%H:%M:%S')})\n")
    f.flush()
    return f


def ambil(nama):
    """Pegang giliran sampai proses ini selesai."""
    global _dipegang
    if _dipegang is not None or os.environ.get(ENV):
        return
    _dipegang = _kunci(nama)
    os.environ[ENV] = str(os.getpid())


@contextlib.contextmanager
def giliran(nama):
    """Pegang giliran selama blok with saja (untuk skrip yang hanya sebagian kerjanya berat)."""
    if _dipegang is not None or os.environ.get(ENV):
        yield
        return
    f = _kunci(nama)
    os.environ[ENV] = str(os.getpid())
    try:
        yield
    finally:
        os.environ.pop(ENV, None)
        f.close()


def dingin(cmd, cepat=None):
    """Perintah render HyperFrames → versi cepat (bawaan) atau dingin (cepat=False / RENDER_DINGIN=1); --workers di cmd diganti."""
    if cepat is None:
        cepat = not os.environ.get("RENDER_DINGIN")
    c, i = [], 0
    while i < len(cmd):
        if cmd[i] in ("--workers", "-w"):
            i += 2
            continue
        if str(cmd[i]).startswith("--workers="):
            i += 1
            continue
        c.append(cmd[i])
        i += 1
    if cepat:
        return ["nice", "-n", "10", *c, "--workers", "2"]
    return ["taskpolicy", "-b", *c, "--workers", "1"]
