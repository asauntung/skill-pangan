#!/bin/bash
# Memeriksa pemasangan tanpa mengubah apa pun.
[ -x /opt/homebrew/bin/brew ] && export PATH="/opt/homebrew/bin:$PATH"
R="$HOME/Video-Pamitnya"; T="$HOME/.claude/skills"; V="$R/alat/venv/bin/python"; gagal=0
cek(){ local n="$1"; shift; if "$@" >/dev/null 2>&1; then echo "SIAP   $n"; else echo "BELUM  $n"; gagal=1; fi; }
cek "Google Chrome" test -d "/Applications/Google Chrome.app"
for a in ffmpeg ffprobe node npx yt-dlp; do cek "$a" command -v $a; done
cek "skill pangan (versi claude-3)" test -f "$T/pangan/SKILL.md" -a -f "$T/pangan/alat/pratinjau.py" -a "$(cat "$T/pangan/.paket" 2>/dev/null)" = claude-3
for a in hyperframes hyperframes-cli hyperframes-registry media-use; do cek "skill $a" test -f "$T/$a/SKILL.md"; done
cek "alat terbaca dari aplikasi Claude" zsh -lc "command -v ffmpeg && command -v node"
cek "logo Pamitnya Ngantor" test -s "$T/pangan/engine/public/_skill/logo-pamitnya-ngantor.png"
cek "bunyi dasar" test -f "$R/Pustaka/sfx/010-whoosh/whoosh.flac"
cek "pustaka Python" "$V" -c "import mlx_whisper, librosa, scipy, PIL, cv2, torch, torchvision, transformers, timm, kornia, einops, vtracer"
cek "analisis suara" bash "$(cd "$(dirname "$0")" && pwd)/uji-suara.sh"
cek "mesin web pangan" test -d "$T/pangan/dunia/_web/node_modules/puppeteer-core"
cek "model Whisper" env HF_HUB_OFFLINE=1 "$V" -c "from huggingface_hub import snapshot_download as s; s('mlx-community/whisper-large-v3-turbo')"
cek "model pemotong gambar" env HF_HUB_OFFLINE=1 "$V" -c "from huggingface_hub import snapshot_download as s; s('ZhengPeng7/BiRefNet_lite')"
cek "bobot garis tinta" test -s "$R/alat/informative-drawings/checkpoints/model/opensketch_style/netG_A_latest.pth"
cek "HyperFrames" npx --yes hyperframes@0.9.19 --version
[ -n "$(ls -A "$R/Pustaka/musik" 2>/dev/null)" ] || echo "CATATAN folder musik masih kosong: $R/Pustaka/musik"
command -v blender >/dev/null || echo "CATATAN Blender belum ada (hanya untuk dunia 02): bash pasang.sh --blender"
if [ -s "$R/cadangan/PERLU-DIGABUNG.md" ]; then echo "CATATAN ada aturan dari versi lama yang belum digabung: $R/cadangan/PERLU-DIGABUNG.md"; fi
for a in pangan-animator pangan-stok pangan-periksa; do if [ -f "$HOME/.claude/agents/$a.md" ]; then echo "CATATAN subagen $a dari percobaan lama tidak lagi dipakai (bash pasang.sh --pindah-agen)"; fi; done
echo "CATATAN sambungan Envato diperiksa di aplikasi Claude: Settings > Connectors"
[ $gagal = 0 ] && echo "SEMUA SIAP" || { echo "ADA YANG BELUM: jalankan lagi bash pasang.sh"; exit 1; }
