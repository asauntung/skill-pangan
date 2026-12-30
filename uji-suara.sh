#!/bin/bash
# Menguji analisis suara dengan nada buatan. Dengan --bangun, cache hitungannya dibuat ulang dari awal oleh SATU proses:
# dua proses yang membuatnya bersamaan bisa merusaknya, dan sesudah itu analisis selalu berhenti dengan galat 139.
V="$HOME/Video-Pamitnya/alat/venv/bin/python"; K="$(mktemp -d)"; trap 'rm -rf "$K"' EXIT
[ "${1:-}" = --bangun ] && find "$HOME/Video-Pamitnya/alat/venv/lib" -name '*.nb[ic]' -delete
mkdir -p "$K/_bin/publik"
ffmpeg -v error -y -f lavfi -i "aevalsrc='0.4*sin(2*PI*(140+30*sin(3*t))*t)*lt(mod(t,0.6),0.4)':s=48000:d=6" "$K/_bin/publik/narasi.wav" || exit 1
"$V" -c "import json,sys;json.dump({'kata':[{'teks':f'kata{i}','mulai':round(i*.6,2),'selesai':round(i*.6+.4,2)} for i in range(10)]},open(sys.argv[1],'w'))" "$K/_bin/kata.json" || exit 1
"$V" "$HOME/.claude/skills/pangan/skrip/selaras.py" kata "$K" && [ -s "$K/_bin/kata-onset.json" ]
