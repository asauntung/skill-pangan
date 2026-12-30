# Dunia 19 — Krom

Satu benda logam mengilap yang dimodelkan sungguhan dan diputar di depan dinding krem. Pantulannya memuat biru dan kuning merek. Karakter, API,
dan alur: `_gerak/kartu.md`.

**Naskah**: pembetulan istilah, "bukan dua tetapi satu", satu benda yang ditimbang maknanya.

## Watak
- Dinding `kertas-krem.jpg` + kisi samar di tengah, `vinyet(.55,'74,64,38',42)`. Bayangan bendanya jatuh di dinding (VSM, radius 11).
- three.js (`import * as THREE from 'three'`), kamera 26° di z 24 (bidang tampak ±6,2 × 11). Krom: `metalness 1, roughness .1, #d9dde6`; aksen emas
  `#F8C715`; lingkungan pantul = kotak lampu putih + bidang biru + bidang kuning + bilah hitam (`lampu` di contoh).
- Benda dimodelkan di kode dari bentuk nyatanya (sapuan jari-jari sepanjang kurva, cincin, tutup dalam), muat utuh di layar.
- Kedatangan: melesat diagonal sambil berputar lalu diam (0,85 dtk). Sesudahnya mengayun sangat pelan (±3°).
- Pembetulan: kata yang salah dicoret merah (0,22 dtk), lalu bendanya sendiri melebur atau berpisah pada kata pembetulnya.
- Yang tak kasatmata (tiupan, suara, pengaruh) = cincin kuning lalu biru yang keluar dari bendanya; jumlahnya sama dengan yang disebut.
- Saat kalimatnya berupa ucapan, benda mundur, kabur 9 px, dan teksnya sendirian di tengah.

## Teks
Kata yang akan dibetulkan raksasa di BELAKANG benda (430 px, gradien biru-abu). Kunci 104–166 px, kecil 56 px.

## Bunyi
`logam` saat benda berhenti atau melebur, `coret` pada coretan, `tiup` pada cincin.
