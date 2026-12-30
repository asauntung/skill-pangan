"""Jalankan perintah berat lewat antrean bersama skill video (satu pekerjaan berat sekaligus)."""
import sys, subprocess, os
sys.path.insert(0, os.path.expanduser('~/.claude/skills/pangan/skrip'))
import antrean
with antrean.giliran('pangan: ' + ' '.join(sys.argv[1:3])):
    sys.exit(subprocess.call(sys.argv[1:]))
