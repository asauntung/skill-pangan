#!/bin/bash
# Membawa aturan yang sudah dipelajari dari skill pangan lama ke versi baru. Dipanggil pasang.sh sebelum versi lama dipindah ke cadangan.
#   bash gabung-aturan.sh <skill lama> <skill baru> <sidik versi lama | -> <berkas laporan>
# Sidik = sha256 berkas asli versi itu (folder asal/), jadi yang terbaca hanya perubahan milik pemakai:
#   berkas buatan pemakai, dan catatan (.md / contoh adegan) yang tidak diubah versi baru  → disalin ke versi baru
#   berkas yang diubah pemakai dan juga diubah versi baru, atau kode mesin yang diubah       → ditulis di laporan untuk digabung
# Skill lama hanya dibaca. Laporan hanya ditulis bila ada yang perlu digabung.
set -euo pipefail
LAMA="$1"; BARU="$2"; SIDIK="$3"; LAPORAN="$4"
sidik(){ shasum -a 256 "$1" | cut -d' ' -f1; }
asli(){ [ "$SIDIK" = - ] || awk -v p="$1" 'substr($0,67)==p{print substr($0,1,64); exit}' "$SIDIK"; }
bawa(){ mkdir -p "$BARU/$(dirname "$1")"; cp -p "$LAMA/$1" "$BARU/$1"; echo "aturan dibawa: $1"; }
lapor(){ printf '%s\n' "- $1 ($2)" >> "$LAPORAN"; echo "PERLU DIGABUNG: $1 ($2)"; }

while IFS= read -r -d '' f; do
  p="${f#"$LAMA"}"; while [ "${p#/}" != "$p" ]; do p="${p#/}"; done
  b="$(asli "$p")"; l="$(sidik "$f")"; n=""
  [ -f "$BARU/$p" ] && n="$(sidik "$BARU/$p")"
  [ "$l" = "$b" ] && continue
  [ "$l" = "$n" ] && continue
  if [ -n "$b" ]; then
    case "$p" in *.md|dunia/*/contoh-*) catatan=1;; *) catatan=0;; esac
    if [ "$n" = "$b" ] && [ $catatan = 1 ]; then bawa "$p"
    elif [ "$n" = "$b" ]; then lapor "$p" "kode mesin yang diubah di versi lama; tidak disalin"
    elif [ -z "$n" ]; then lapor "$p" "berkas ini tidak ada lagi di versi baru"
    else lapor "$p" "berubah di versi lama dan versi baru"; fi
  elif [ -n "$n" ]; then lapor "$p" "isinya berbeda dengan versi baru"
  elif [ "$SIDIK" != - ]; then bawa "$p"
  else
    # versi lama tidak dikenal: yang pasti milik pemakai hanya dunia baru dan catatan pemakaian
    d="$(printf '%s' "$p" | cut -d/ -f1-2)"
    case "$p" in
      pemakaian/*) bawa "$p";;
      dunia/[0-9]*) if [ -e "$BARU/$d/.dunia-lama" ] || [ ! -d "$BARU/$d" ]; then mkdir -p "$BARU/$d"; touch "$BARU/$d/.dunia-lama"; bawa "$p"; else lapor "$p" "tidak ada di versi baru"; fi;;
      *.md) lapor "$p" "tidak ada di versi baru";;
    esac
  fi
done < <(find "$LAMA/" \( -name node_modules -o -name __pycache__ -o -name .cache \) -prune -o -type f \
          ! -name .DS_Store ! -name .paket ! -name .dunia-lama ! -path '*/engine/.python' ! -path '*/engine/.earshot' -print0)
find "$BARU" -name .dunia-lama -delete
