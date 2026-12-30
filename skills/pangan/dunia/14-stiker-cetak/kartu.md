# Dunia 14 — Stiker Cetak

Benda-benda sebagai cetakan raster hitam-putih bertepi kertas sobek, dan spidol kuning yang mencoret-coretnya. Karakter, API, dan alur:
`_gerak/kartu.md`.

**Naskah**: daftar alasan, daftar kerusakan, "tiga hal", keluhan yang bertambah.

## Watak
- Latar hampir putih (gradien radial) + sepetak kisi biru samar HANYA di belakang blok teks, muncul bersama teksnya.
- Setiap benda melewati `olah.py stiker` (tinta biru malam, kertas gading, tepi sobek). Lebar 780–860 px, satu per kalimat, di tengah bawah.
- Stiker meluncur dari tepi (0,55–0,7 dtk) dengan pecah warna kuning-biru 16 px yang merapat 0,5 dtk.
- Spidol kuning bertugas ganda: stabilo kata kunci dan coretan pada gambarnya (mengisi ember, jejak kaki, melingkari, panah). Coretan digambar
  dengan `drawSVG` sepanjang ucapannya. Garis hitam (retak, lubang) diberi `feDisplacementMap` supaya tidak rata seperti vektor.
- Benda benar-benar rusak: potong stikernya dengan `clipPath` menjadi dua bagian yang berayun dari ujungnya, dan isi lubangnya dengan biru
  malam. Satu benda yang sama boleh mengecil dan menyingkir saat akibatnya masuk.

## Teks
Rata kiri x 102–108, tiga tingkat: kecil 56 px, kunci 88–190 px berstabilo, kecil lagi. `gaya:'huruf'`. Merah hanya untuk kata akibatnya.

## Sambungan
Stiker lama jatuh, terlempar, atau dicabut keluar sesuai kalimatnya; teks kabur 0,16 dtk. Layar boleh kosong ≤ 0,2 dtk.
