#!/bin/bash
# Pemasang Paket Video Pamitnya Ngantor (Mac Apple Silicon). Aman dijalankan ulang.
#   bash pasang.sh             pasang semua kebutuhan (tanpa Blender)
#   bash pasang.sh --blender   tambah Blender (hanya untuk dunia 02 Studio Kiasan)
#   bash pasang.sh --pindah-agen   pindahkan subagen percobaan lama (pangan-animator, pangan-stok, pangan-periksa) ke cadangan, lalu berhenti
# Memperbarui: proyek, musik, dan SFX di ~/Video-Pamitnya tidak disentuh; skill lama dipindah ke ~/Video-Pamitnya/cadangan dan
# aturan yang sudah dipelajarinya dibawa ke versi baru (gabung-aturan.sh).
set -euo pipefail
VERSI="claude-3"          # versi skill pangan
VERSI_LAIN="claude-1"     # versi empat skill pendukung; dinaikkan hanya bila isinya berubah
SKILL_INI="pangan hyperframes hyperframes-cli hyperframes-registry media-use"
SUMBER="$(cd "$(dirname "$0")" && pwd)"
RUMAH="$HOME/Video-Pamitnya"; TUJUAN="$HOME/.claude/skills"; VENV="$RUMAH/alat/venv"
kata(){ printf '\n== %s\n' "$*"; }
henti(){ printf '\nBERHENTI: %s\n' "$*" >&2; exit 1; }
AGEN="$HOME/.claude/agents"; CADANGAN="$RUMAH/cadangan/$(date +%Y%m%d-%H%M%S)"
agen_lama(){ local a; for a in pangan-animator pangan-stok pangan-periksa; do if [ -f "$AGEN/$a.md" ]; then echo "$a"; fi; done; }

if [ "${1:-}" = --pindah-agen ]; then
  [ -n "$(agen_lama)" ] || { echo "tidak ada subagen percobaan lama"; exit 0; }
  mkdir -p "$CADANGAN/agents"
  for a in $(agen_lama); do mv "$AGEN/$a.md" "$CADANGAN/agents/"; echo "subagen $a dipindah ke $CADANGAN/agents"; done
  exit 0
fi

kata "1/6 Memeriksa Mac"
[ "$(uname -s)" = Darwin ] && [ "$(uname -m)" = arm64 ] || henti "paket ini hanya untuk Mac Apple Silicon (M1 ke atas)."
[ -d "/Applications/Google Chrome.app" ] || henti "Google Chrome belum ada. Pasang dari https://www.google.com/chrome/ lalu ulangi."
sisa=$(df -g "$HOME" | awk 'NR==2{print $4}'); perlu=12
if [ -f "$VENV/.suara-siap" ]; then perlu=3; fi     # pembaruan: unduhan besarnya sudah ada
[ "$sisa" -ge $perlu ] || henti "ruang disk tersisa ${sisa} GB; perlu sedikitnya $perlu GB."
[ -x /opt/homebrew/bin/brew ] && export PATH="/opt/homebrew/bin:$PATH"
command -v brew >/dev/null || henti "Homebrew belum ada. Buka Terminal, jalankan perintah di https://brew.sh/, lalu ulangi."

kata "2/6 Alat dasar (ffmpeg, node, uv, yt-dlp)"
for a in ffmpeg node uv yt-dlp; do command -v "$a" >/dev/null && echo "ada: $a" || brew install "$a"; done
if [ "${1:-}" = --blender ] && ! command -v blender >/dev/null; then brew install --cask blender; fi

# aplikasi Claude membaca PATH dari shell login; baris ini sama dengan yang diminta Homebrew sesudah dipasang
if ! zsh -lc 'command -v ffmpeg && command -v node' >/dev/null 2>&1 && [ -x /opt/homebrew/bin/brew ]; then
  printf '\neval "$(/opt/homebrew/bin/brew shellenv)"\n' >> "$HOME/.zprofile"; echo "Homebrew ditambahkan ke ~/.zprofile"
fi

kata "3/6 Memasang skill ke Claude"
mkdir -p "$RUMAH"/{alat,Pustaka/musik,Pustaka/sfx,Proyek} "$TUJUAN"
PERLU="$RUMAH/cadangan/PERLU-DIGABUNG.md"
for s in $SKILL_INI; do
  v="$VERSI_LAIN"; [ "$s" = pangan ] && v="$VERSI"
  ada="$(cat "$TUJUAN/$s/.paket" 2>/dev/null || true)"
  # versi yang sama tidak ditimpa: aturan yang sudah dipelajari skill dari catatan editor ikut terjaga
  if [ "$ada" = "$v" ]; then echo "sudah terpasang: $s"; continue; fi
  if [ "$s" != pangan ] && [ "$ada" = claude-2 ]; then echo "sudah terpasang: $s"; continue; fi     # isinya sama dengan claude-1
  # versi baru disusun lengkap dulu di samping; yang lama baru dipindah sesudah semuanya berhasil
  SUSUN="$RUMAH/cadangan/.susun"; rm -rf "$SUSUN"; mkdir -p "$SUSUN"
  cp -R "$SUMBER/skills/$s" "$SUSUN/$s"
  if [ "$s" = pangan ] && [ -d "$TUJUAN/pangan" ]; then
    sidik=-; case "$ada" in claude-[0-9]*) if [ -f "$SUMBER/asal/$ada.sha256" ]; then sidik="$SUMBER/asal/$ada.sha256"; fi;; esac
    bash "$SUMBER/gabung-aturan.sh" "$TUJUAN/pangan" "$SUSUN/pangan" "$sidik" "$SUSUN/laporan"
  fi
  printf '%s' "$v" > "$SUSUN/$s/.paket"
  if [ -e "$TUJUAN/$s" ] || [ -L "$TUJUAN/$s" ]; then
    mkdir -p "$CADANGAN"; mv "$TUJUAN/$s" "$CADANGAN/"; echo "versi lama $s dipindah ke $CADANGAN"
    if [ -s "$SUSUN/laporan" ]; then
      { printf '\n## Versi lama: %s/%s\n' "$CADANGAN" "$s"; cat "$SUSUN/laporan"; } >> "$PERLU"; echo "daftar yang perlu digabung: $PERLU"
    fi
  fi
  mv "$SUSUN/$s" "$TUJUAN/$s"; rm -rf "$SUSUN"; echo "terpasang: $s"
done
if [ -n "$(agen_lama)" ]; then echo "SUBAGEN LAMA ditemukan dan tidak lagi dipakai: $(agen_lama | tr '\n' ' ')(pindahkan ke cadangan dengan: bash pasang.sh --pindah-agen)"; fi
cp -Rn "$SUMBER/bahan/sfx/." "$RUMAH/Pustaka/sfx/" || true
cp -Rn "$SUMBER/bahan/alat/." "$RUMAH/alat/" || true
touch "$RUMAH/Envato-terpakai.md"
for s in pangan; do for f in .python .earshot; do printf '%s' "$VENV/bin/python" > "$TUJUAN/$s/engine/$f"; done; mkdir -p "$TUJUAN/$s/pemakaian"; done

kata "4/6 Pustaka Python (±1,5 GB)"
[ -x "$VENV/bin/python" ] || uv venv --python 3.12 "$VENV"
uv pip install --python "$VENV/bin/python" -r "$SUMBER/kebutuhan.txt"

echo "Menyiapkan analisis suara (±1 menit)"
[ -f "$VENV/.suara-siap" ] && bash "$SUMBER/uji-suara.sh" >/dev/null 2>&1 || bash "$SUMBER/uji-suara.sh" --bangun || henti "analisis suara gagal disiapkan."
touch "$VENV/.suara-siap"

kata "5/6 Mesin web"
(cd "$TUJUAN/pangan/dunia/_web" && npm ci --no-audit --no-fund)
npx --yes hyperframes@0.9.19 --version

kata "6/6 Model Whisper dan pemotong gambar (±1,7 GB)"
"$VENV/bin/python" - <<'PY'
from huggingface_hub import snapshot_download
for m in ('mlx-community/whisper-large-v3-turbo', 'ZhengPeng7/BiRefNet_lite'):
    print(m, '→', snapshot_download(m))
PY
kata "Selesai. Hasil pemeriksaan:"
bash "$SUMBER/periksa.sh"
