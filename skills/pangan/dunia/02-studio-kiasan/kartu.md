# Dunia 02 — Studio Kiasan

TAMSIL dalam arti harfiah: gagasan Pamitnya Ngantor (angka, perkara, kebijakan) dijelaskan dengan BENDA KIASAN berat di studio terang.
Mediumnya studio cyclorama abu terang + softbox, benda logam berat (bukan kertas), dan kamera yang mengitari pelan dari sudut rendah.

## Watak
- Lantai melengkung ke dinding (cyclorama) abu 0,80; softbox kunci kiri-atas, isi kanan, pinggir belakang; AgX Base Contrast.
- Benda = baja disikat (logam 1,0, kasar 0,3), ukiran huruf (PJS ExtraBold) gelap yang bisa MENYALA hangat pada kata kuncinya,
  ukuran benda SEBANDING nilai (bagian 70,4 % / 6,4 % / 23,1 % dari 622).
- Gerak fisik: terbelah (garis sambungan), bergeser keluar, menyatu kembali, beredar di lintasan elips antara dua alas;
  angka dibacakan = ukiran tersapu kiri→kanan mengikuti suara, kamera menyusurinya.
- Pertanyaan penutup: lampu studio meredup, satu benda jawaban (brankas KAS NEGARA) yang disembunyikan sejak awal tersorot.
- Subtitle gelap berpendar (`--terang --sub-gelap --sub-y 1420`), tanpa vinyet.

## Kosakata kiasan (contoh)
| gagasan | benda |
|---|---|
| angka total | balok baja berukir angkanya |
| komponen angka | balok terbelah, tiap bagian sebanding nilainya + label |
| diuji / dihitung | berkas cahaya pemindai menyapu benda |
| beredar di antara pihak | benda berputar di lintasan elips melewati alas berlabel pihak |
| milik negara | brankas tertutup, tak tersentuh |
| tafsir yang diperdebatkan | timbangan presisi, ahli = anak timbangan berpelat nama (konsep `_konsep-timbangan.py`) |

## Bunyi (`komposit.py --dunia studio`)
Balok beton berat bergeser sepanjang geser + dentum logam saat mendarat/menyatu; pindaian laser untuk berkas ukur; whoosh lembut di
perpindahan kamera; gemuruh saat studio meredup. Musik: dokumenter investigatif yang tenang.

## Mesin
`studio.py` (Blender Eevee; `pratinjau` 50 % + 16 sampel ±0,3 dtk/bingkai), tekstur ukiran: `contoh-tekstur.py`.

## Alat bersama (opsional)
- Pantulan baja: HDRI studio CC0 dari `alat/polyhaven.py ambil studio_small_09 <proyek>/_bin/polyhaven` →
  `studio.py … hdri <file.hdr> 0.3` (hanya sinar non-kamera; latar abu yang terlihat tetap).
- Fisika: balok yang terbelah lalu BERHAMBURAN/jatuh boleh disimulasikan `dunia/fisika.py` (Bullet, pantul 0) lalu `bakar_kunci`.
- Waktu dari `selaras.py` (onset akustik); belokan studio meredup boleh dijatuhkan di awal birama musik (`selaras.py musik`,
  geser `--musik-mulai`).
