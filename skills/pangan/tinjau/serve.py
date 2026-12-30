#!/usr/bin/env python3
"""Server lokal untuk alat tinjau.

- Melayani folder _bin/tinjau/ dengan dukungan HTTP Range (wajib agar video bisa di-scrub).
- POST /feedback  → menulis catatan ke disk (feedback_<label>.txt/.json + feedback_latest.*)
  supaya agen bisa membacanya saat pengguna bilang "catatan terkirim" / "feedback done".

Pemakaian: python3 serve.py <folder_tinjau> <port>
Hanya mendengarkan di 127.0.0.1.
"""
import functools, http.server, json, os, re, socketserver, sys, threading, time

KUNCI = threading.Lock()  # POST beruntun (Simpan lalu Send) tidak boleh menulis berkas yang sama bersamaan


def tulis(path, isi):
    """Tulis atomik: berkas tidak pernah setengah jadi saat dibaca agen."""
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(isi)
    os.replace(tmp, path)


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def do_POST(self):
        if self.path.split('?')[0].rstrip('/') != '/feedback':
            self.send_response(404); self.end_headers(); return
        try:
            n = int(self.headers.get('Content-Length') or 0)
            data = json.loads(self.rfile.read(n) or b'{}')
        except Exception:
            self.send_response(400); self.end_headers(); return
        data['ditulis'] = time.strftime('%Y-%m-%d %H:%M:%S')
        label = re.sub(r'[^A-Za-z0-9._-]', '_', str(data.get('version') or data.get('label') or 'latest'))
        text = str(data.get('text') or '')
        ok = True
        with KUNCI:
            for base in (f'feedback_{label}', 'feedback_latest'):
                try:
                    tulis(base + '.txt', text)
                    tulis(base + '.json', json.dumps(data, indent=1, ensure_ascii=False))
                except Exception:
                    ok = False
            if data.get('sent'):
                try:
                    with open('terkirim.log', 'a', encoding='utf-8') as f:
                        f.write(f"{data['ditulis']}\t{label}\t{len(data.get('notes') or [])} catatan\n")
                except Exception:
                    pass
        self.send_response(200 if ok else 500)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(b'{"ok":true}' if ok else b'{"ok":false}')

    def do_GET(self):
        path = self.translate_path(self.path)
        rng = self.headers.get('Range')
        if not rng or not os.path.isfile(path):
            return super().do_GET()
        m = re.match(r'bytes=(\d*)-(\d*)', rng)
        size = os.path.getsize(path)
        if not m:
            return super().do_GET()
        a, b = m.group(1), m.group(2)
        if a == '':
            start = max(0, size - int(b)); end = size - 1
        else:
            start = int(a); end = int(b) if b else size - 1
        end = min(end, size - 1)
        if start > end:
            self.send_response(416); self.send_header('Content-Range', f'bytes */{size}'); self.end_headers(); return
        self.send_response(206)
        self.send_header('Content-Type', self.guess_type(path))
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
        self.send_header('Content-Length', str(end - start + 1))
        self.end_headers()
        with open(path, 'rb') as f:
            f.seek(start)
            left = end - start + 1
            try:
                while left > 0:
                    chunk = f.read(min(1 << 20, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def log_message(self, *a):
        pass


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == '__main__':
    root, port = os.path.abspath(sys.argv[1]), int(sys.argv[2])
    os.chdir(root)
    Server(('127.0.0.1', port), functools.partial(Handler, directory=root)).serve_forever()
