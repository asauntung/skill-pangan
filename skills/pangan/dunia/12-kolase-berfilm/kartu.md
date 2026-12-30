# Dunia 12 — Kolase Berfilm

Kolase arsip yang diikat satu lapisan film. Dunianya hitam-putih dan hanya SATU sosok atau benda yang berwarna, yaitu yang dibicarakan.
Karakter, API, dan alur: `_gerak/kartu.md`.

**Naskah**: saksi mata, perjalanan, peristiwa sejarah yang punya foto, tempat, atau naskah.

## Watak
- Lapisan film di atas semuanya: garis pindai 2/6 px, goyang gerbang ±2 px pada 12 kali per detik, kedip ≤ 3,5 %, `butir(.34,12)`.
- Bahan bergantian: potongan foto di kertas abu, foto arsip penuh layar, kertas kosong berisi satu angka, halaman kitab, bidang biru dengan
  kertas sobek. Jangan dua babak berturut-turut dengan bahan yang sama.
- Sosok utama dari belakang, berjubah biru merek (`hue-rotate` dari warna aslinya), berjalan dengan ayun ±10 px. Orang banyak hitam-putih
  dan bergerak sebagai kerumunan menjauh atau mendekat, bukan berdiri.
- Teks Serif miring 84–132 px, `gaya:'diam'`: tiap kata muncul utuh tepat pada ucapannya, tanpa pudar. Kata terpenting kuning, biru, atau merah.
- Halaman kitab: baris aslinya diseleksi seperti di penyunting teks (blok kuning + dua gagang biru, `steps(14)` 1,1 dtk).
- Daftar pendek = label kuning berbayang biru yang menumpuk miring, jarak 0,2 dtk.
- Bidang gambar (bukit, tembok) = kertas sobek lewat `feTurbulence` + `feDisplacementMap`, garis kontur tipis, rute titik merah.

## Sambungan
Potong keras tepat pada kata pertama kalimat baru, 1,5–4 dtk per babak, tanpa efek. Di dalam satu babak boleh satu lompatan kamera (skala
1 → 1,6 dengan kabur 0,2 dtk).

## Bahan
Foto arsip berdomain publik (Wikimedia Commons, museum) didahulukan, dengan keterangan tahun + pembuatnya. Commons dipanggil satu permintaan
sekali jalan (dibatasi bila beruntun).
