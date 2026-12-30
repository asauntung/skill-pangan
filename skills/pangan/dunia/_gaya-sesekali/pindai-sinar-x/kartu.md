# Gaya sesekali — Pindai Sinar-X (BUKAN dunia bawaan)

`PY` = isi `SKILL/engine/.python`.

Gaya ini TIDAK masuk pilihan dunia per video. Pakai hanya sesekali, bila naskahnya memang tentang ISI BARANG yang
diperiksa: penggeledahan, sitaan, barang bukti, isi koper/tas/amplop/kardus, "apa yang ditemukan di dalamnya". Kalimat abstrak
(unsur pasal, tuntutan jaksa, daftar nama, kebijakan) tidak tergambar harfiah lewat kiasan pemindai; untuk itu pakai dunia biasa.

## Watak
- Layar konsol pemindai bagasi. Benda tidak diterangi: citranya terbentuk dari sinar yang MENEMBUS (tebal × kerapatan per bahan).
  Organik (kertas, kulit, kain, plastik) jingga, tipis pucat → tebal cokelat; anorganik ringan (baterai, kaca, aluminium) hijau;
  logam berat biru; sangat rapat hitam. Penajaman tepi + kabur detektor 1 px + derau dan garis baris yang ikut citra.
- Kamera diam (layar). Yang bergerak: ban berjalan (masuk dari atas, keluar di bawah; profil kecepatan trapesium, dengung motor),
  isi yang DIJATUHKAN ke wadah (makin dekat sumber sinar makin besar, lalu mendarat dan bergeser dengan fisika Rapier 2D),
  mode operator (ORGANIK = hanya bahan organik, mis. mencari tumpukan uang; TEMBUS = sapuan energi tinggi menyingkap isi rapat),
  tanda operator (kotak tergores keliling, label pelat gelap beraksen merah, nama disensor bar putih), tombol LOLOS/SITA.
- "Satu per satu" = ban maju satu wadah; tempat periksa di bagian bawah layar, antrean menunggu redup di atas.
- Bingkai konsol gelap atas (bar barang) dan bawah (subtitle tanpa pelat, baris tombol, status ban). Logo kanan atas di bar.

## Bunyi (`komposit.py --dunia pindai --adegan adegan-ekspor.json`)
Dengung ban bagasi + mesin ban DIPOTONG sepanjang ban bergerak (WATAK ke-4 'potong', bukan diregang), wadah bergeser di atas ban,
benda jatuh ke baki = baki plastik (+ denting logam tipis untuk kunci/koin/arloji), amplop/paspor = kertas jatuh, TEMBUS = dengung
lampu sorot, gemuruh di belokan. Musik: investigasi berdenyut minimal, turun sebelum belokan.
Rekaman dari Envato ditaruh di `_bin/sfx-zip/` dengan awalan nama `ban-bagasi`, `ban-mesin`, `baki`, `wadah-geser`, `sorot`, `logam`; yang tidak ada diganti bunyi dasar.

## Mesin (pratinjau 59 dtk: tangkap 75 dtk + komposit ±16 dtk; still ±1,5 dtk)
Mesin web bersama `dunia/_web/` (three.js + `@dimforge/rapier2d-compat`). `K=<proyek>/_bin/pindai`
1. `cp kata-onset.json $K/`; salin `contoh-adegan.js` ke `$K/adegan.js`, isi objek (wadah di ban, isi ber-`induk` + `jatuh`),
   `sabuk` (stasiun), `anot`, `roi`, `mode`, `tembus`, `tombol`, `bar`, `antre` dengan waktu `W('kata', detik)`.
   Benda: `benda.js` (baki, tas, kardus, buku, dompet, ponsel, arloji, kunci, pena, amplop, paspor, bundel, kacamata, koin, struk,
   pengisi, map_, kabel, gumpal); benda baru = bagian 2,5D (kotak/elips/cincin × rata/bantal/cangkang × kerapatan o/i/m).
   Skala benda `sk` (1,3 = terbaca di ponsel; tiga wadah sekaligus muat bila yang teratas boleh terpotong).
2. Still: `node SKILL/dunia/_web/tangkap.mjs $K/uji --halaman SKILL/dunia/_gaya-sesekali/pindai-sinar-x --data $K --still t,t,…`
3. Gambar: `node … tangkap.mjs <proyek>/_bin/tinjau-src/pindai-gambar.mp4 --halaman … --data $K`
4. `node SKILL/dunia/_gaya-sesekali/pindai-sinar-x/ekspor.mjs $K` → `$K/adegan-ekspor.json`, lalu
   `$PY SKILL/dunia/komposit.py <proyek> <gambar.mp4> <keluar.mp4> --dunia pindai --adegan $K/adegan-ekspor.json --sampai <dur>
   --terang --sub-y 1372 --musik <wav> --henti a,b --stem` + `selaras.py cek`.
