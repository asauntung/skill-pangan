#!/bin/zsh
# ambil.sh <folder_keluar> <nama> <url_unduhan_envato>: unduh footage berlisensi (URL dari download_stock_item, berumur pendek)
# → proksi H.264 ≤1440p (cukup untuk potong 9:16 + lukis) → berkas asli (ProRes besar) ke Trash.
D=$1; N=$2; U=$3; mkdir -p "$D"
curl -sfL -o "$D/$N.asli" "$U" || { echo "GAGAL unduh $N"; exit 1; }
ffmpeg -v error -y -i "$D/$N.asli" -an -vf "setparams=color_trc=bt709,scale='if(gt(ih,iw),-2,min(2560,iw))':'if(gt(ih,iw),min(1920,ih),-2)'" \
  -c:v libx264 -crf 15 -preset fast -pix_fmt yuv420p "$D/$N.mp4" && mv "$D/$N.asli" ~/.Trash/"$N-$(date +%s).asli"
ffprobe -v error -show_entries stream=width,height,duration -of csv=p=0 "$D/$N.mp4"; du -h "$D/$N.mp4" | cut -f1
