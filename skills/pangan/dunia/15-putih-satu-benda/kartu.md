# Dunia 15 — Putih Satu Benda

Studio putih bersih dengan satu benda berwarna asli, satu bab biru untuk sumbernya, dan satu bab gelap untuk angkanya. Karakter, API, dan
alur: `_gerak/kartu.md`.

**Naskah**: satu benda dan satu angka, persentase, "sekian dari setiap sekian".

## Watak
- **Putih**: gradien putih ke abu sangat muda di lantai, titik raster biru samar di belakang benda. Benda tumbuh dari titik kecil di lantai
  bersama bayangannya (skala 0,03 → 1, 0,75 dtk `expo.out`), lebar 600–680 px. Kembarannya datang dari kiri-kanan.
- Benda berongga dibuat dua lapis (belakang + bibir depan lewat `clipPath`) supaya isinya benar-benar masuk.
- "Diambil", "dipotong", "menembus" = baji biru melesat dari kiri bawah di belakang benda (0,42 dtk) dan bagian yang diambil ikut arahnya.
- **Biru**: enam bilah tegak menutup dari tengah ke tepi (0,42 dtk). Di atasnya selembar halaman sumber dengan kutipan asli; angkanya
  distabilo pada kata yang menyebutnya.
- **Gelap**: seluruh jumlah digambar satu per satu di kanvas (1.000 = 25 × 40 titik), bagiannya menyala kuning satu per satu lalu terangkat.
  Hasilnya angka 400 px berpendar kuning.

## Teks
Rata tengah di atas benda (y 215–560), `gaya:'huruf'`, kecil 56 px + kunci 88–200 px.

## Sambungan
Tiap bab punya pintunya sendiri (baji, bilah, redup); tidak dipakai dua kali.
