#!/bin/bash
# buat-bunyi.sh: membuat bunyi dasar /pangan dari nol dengan sintesis ffmpeg (tanpa rekaman dari luar).
# Pakai: bash buat-bunyi.sh [folder-tujuan]   (bawaan: folder sfx/ di sebelah skrip ini)
set -e
T="${1:-$(cd "$(dirname "$0")" && pwd)/sfx}"
# b <folder> <nama> <durasi> <rumus> <saring> <mulai-pudar> <lama-pudar>
b() { mkdir -p "$T/$1"; ffmpeg -v error -y -f lavfi -i "aevalsrc='$4':s=44100:d=$3" -af "$5,afade=t=out:st=$6:d=$7,alimiter=limit=0.89,aformat=channel_layouts=stereo" -sample_fmt s32 "$T/$1/$2.flac"; }
b 002-boom boom 2.6 '0.9*sin(2*PI*(55*t-8*t*t))*exp(-1.6*t)+0.3*(random(0)*2-1)*exp(-30*t)' 'lowpass=f=300' 2.210 0.390
b 010-whoosh whoosh 0.44 '0.7*(random(0)*2-1)*pow(sin(PI*t/0.44),2)' 'highpass=f=400,lowpass=f=3000' 0.374 0.066
b 072-riser riser 2.3 '0.5*(random(0)*2-1)*pow(t/2.3,2)+0.3*sin(2*PI*(200*t+300*t*t))*(t/2.3)' 'highpass=f=200' 1.955 0.345
b 086-naik naik 1.1 '0.5*sin(2*PI*(300*t+400*t*t))*sin(PI*t/1.1)' 'anull' 0.935 0.165
b 108-marker-pen-draw marker 1.35 '0.5*(random(0)*2-1)*pow(0.5+0.5*sin(2*PI*9*t),2)*min(1,t*20)*min(1,(1.35-t)*10)' 'highpass=f=2500' 1.147 0.203
b 115-gesek gesek 0.7 '0.6*(random(0)*2-1)*sin(PI*t/0.7)' 'highpass=f=800,lowpass=f=4000' 0.595 0.105
b 124-ketik ketik 0.09 '(random(0)*2-1)*exp(-120*t)+0.5*sin(2*PI*1800*t)*exp(-80*t)' 'highpass=f=500' 0.076 0.013
b 127-ketuk-kayu ketuk-kayu 0.22 '0.8*sin(2*PI*620*t)*exp(-28*t)+0.3*sin(2*PI*1350*t)*exp(-40*t)+0.3*(random(0)*2-1)*exp(-200*t)' 'anull' 0.187 0.033
b 128-langkah langkah 0.2 '0.8*sin(2*PI*140*t)*exp(-30*t)+0.4*(random(0)*2-1)*exp(-60*t)' 'lowpass=f=1500' 0.170 0.030
b 140-riser-hook riser-hook 1.8 '0.5*(random(0)*2-1)*pow(t/1.8,2)+0.35*sin(2*PI*(150*t+350*t*t))*(t/1.8)' 'highpass=f=150' 1.530 0.270
b 202-foto-ganti foto-ganti 0.26 '0.7*(random(0)*2-1)*exp(-18*t)' 'highpass=f=1500' 0.221 0.039
b 203-rana-kamera rana-kamera 0.32 '0.8*(random(0)*2-1)*(exp(-150*t)+gte(t,0.18)*exp(-150*(t-0.18)))' 'highpass=f=800' 0.272 0.048
b 213-whoosh-lembut whoosh-lembut 0.95 '0.6*(random(0)*2-1)*pow(sin(PI*t/0.95),2)' 'highpass=f=150,lowpass=f=1500' 0.807 0.142
b 214-halaman-buku halaman-buku 0.95 '0.6*(random(0)*2-1)*pow(sin(PI*t/0.95),3)*(0.6+0.4*sin(2*PI*23*t))' 'highpass=f=1000,lowpass=f=6000' 0.807 0.142
b 216-gemuruh gemuruh 2.8 '(0.8*(random(0)*2-1)+0.5*sin(2*PI*45*t))*sin(PI*t/2.8)' 'lowpass=f=150' 2.380 0.420
b 219-koin koin 0.9 '0.4*(sin(2*PI*2600*t)+0.7*sin(2*PI*4150*t)+0.4*sin(2*PI*6300*t))*exp(-6*t)+0.3*(random(0)*2-1)*exp(-300*t)' 'anull' 0.765 0.135
b 220-kertas-sobek kertas-sobek 0.8 '0.7*(random(0)*2-1)*(0.5+0.5*sin(2*PI*37*t+3*sin(2*PI*11*t)))*sin(PI*t/0.8)' 'highpass=f=1200' 0.680 0.120
b 221-kayu-patah kayu-patah 0.4 '(random(0)*2-1)*(exp(-25*t)+gte(t,0.05)*0.7*exp(-30*(t-0.05)))*0.6+0.6*sin(2*PI*380*t)*exp(-20*t)' 'anull' 0.340 0.060
b 222-tempayan tempayan 0.7 '0.8*sin(2*PI*180*t)*exp(-9*t)+0.4*sin(2*PI*410*t)*exp(-12*t)+0.3*(random(0)*2-1)*exp(-80*t)' 'lowpass=f=2000' 0.595 0.105
b 223-air-dituang air-dituang 2.4 '0.6*(random(0)*2-1)*(0.5+0.5*sin(2*PI*(13+5*sin(2*PI*0.7*t))*t))*sin(PI*t/2.4)' 'highpass=f=800,lowpass=f=3000' 2.040 0.360
echo "bunyi dasar dibuat di $T"
