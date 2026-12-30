#!/bin/bash
# buat.sh: membuat ulang semua tekstur di folder ini dari nol (hanya ffmpeg, tanpa berkas luar).
# Pakai: bash buat.sh   (menimpa berkas .jpg/.png di folder ini)
set -e
cd "$(dirname "$0")"
awan() { # <nama> <warna> <kekuatan 0-1> <benih>
  ffmpeg -v error -y -f lavfi -i "color=c=$2:s=1080x1920" \
    -f lavfi -i "color=c=gray:s=54x96,noise=alls=100:allf=u:all_seed=$4" \
    -filter_complex "[1]scale=1080:1920:flags=bicubic,gblur=sigma=60,format=gbrp[n];[0]format=gbrp[c];[c][n]blend=all_mode=softlight:all_opacity=$3,noise=alls=5:allf=u,format=yuvj420p" \
    -frames:v 1 -q:v 2 "$1"
}
awan alas.jpg        '#25449B' 0.55 1
awan kertas-krem.jpg '#F5F1E6' 0.30 2
awan kertas-abu.jpg  '#E5E1DA' 0.40 3
awan kertas-putih.jpg '#F6F6F4' 0.25 4
awan papan-malam.jpg '#121D47' 0.55 5
# kertas remuk: bidang-bidang datar bersudut dari derau yang dikuantisasi
ffmpeg -v error -y -f lavfi -i "color=c=gray:s=27x48,noise=alls=100:allf=u:all_seed=6" \
  -vf "format=yuv420p,scale=1080:1920:flags=bicubic,gblur=sigma=26,lutyuv=y='trunc(val/18)*18',gblur=sigma=2.5,lutyuv=y='222+val*0.11':u=128:v=128,noise=alls=4:allf=u,format=yuvj420p" \
  -frames:v 1 -q:v 2 kertas-remuk.jpg
# butir film: derau abu-abu, enam bingkai berbeda
for i in 0 1 2 3 4 5; do
  ffmpeg -v error -y -f lavfi -i "color=c=gray:s=540x960" -vf "noise=alls=60:allf=u:all_seed=$((i*7919+11)),format=gray" -frames:v 1 "butir$i.png"
done
echo selesai
