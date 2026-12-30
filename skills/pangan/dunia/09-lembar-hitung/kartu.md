# Dunia 09 — Lembar Hitung

`PY` = isi `SKILL/engine/.python`.

Kertas kerja penghitung: setiap kalimat digambar HARFIAH dengan foto asli orangnya, uang yang dihitung sungguhan, barang yang
disebut, dan garis hubungan yang tumbuh lalu putus. Satu lembar besar, kamera pindah bagian pada gagasan baru. Dipakai saat tokoh
naskah harus tampil dengan wajah aslinya (dunia 03, 05–08 menstilisasi wajah) dan isi naskah adalah siapa menerima/memakai uang
berapa, untuk barang apa, dan apakah ada aliran ke orang lain. Beda dari tampilan "foto di bidang gelap + kartu kutipan berstabilo":
latar terang, tanpa kartu kutipan, yang bercerita adalah bundel dan garis.

## Watak
- Kertas krem (#f3efe6) bergaris buku besar halus yang ikut bergeser dengan kamera; tinta #1e2126; aksen HANYA merah merek
  (#D54038) dan kuning merek (#F7C714). Hijau hanya pada pita bundel uang.
- ORANG = foto asli berwarna dalam cetakan berbingkai putih + bayangan, wajah utuh (kepala dan dagu tidak terpotong), tanpa
  stilisasi/sensor; nama di bawahnya, peran satu kata ("saksi"), "Foto: <media>" di bawah sudut kanan foto. Foto tanpa sumber yang
  diketahui tampil tanpa kredit dan DILAPORKAN ke pengguna. Identitas orang di foto dipastikan ke pengguna sebelum diberi nama.
- UANG = bundel (`bd`): 1 bundel = satuan tetap yang ditulis di layar ("= USD10.000"); jumlah bundel = nilai ÷ satuan (dihitung
  dengan kode, sisa dibulatkan). Bundel TERBANG satu per satu dari sumbernya ke petak (`alir`), penghitung angka berlebar tetap
  (`mono`) naik bersama yang sudah mendarat. Bagian yang "dipakai sendiri" MEMERAH satu per satu lalu pindah ke kelompoknya. Angka
  yang hanya dituduhkan/didengar = bundel KOSONG bergaris putus (keadaan 2) yang tidak pernah terisi. Tumpukan tanpa angka
  bersumber tidak diberi legenda satuan dan dilaporkan.
- BARANG = foto stok berlabel "Ilustrasi" (tanpa nama orang, tanpa "Envato") + nomor barang bukti dan sebutannya dari dokumen;
  bundel merah terbang masuk ke foto saat barangnya disebut.
- "TIDAK" = garis hitam tumbuh dari saksi ke arah tokoh, berhenti sebelum sampai, dicoret ✕ merah (`garis` + `silang`), satu garis
  per kata kerja naskah ("menyerahkan uang", "melaporkan", "berkomunikasi"). Tidak ada garis yang menyentuh foto tokoh.
- Dokumen = lembar putih bergaris tepi merah (`lembar`): kutipan disalin PERSIS dari sumber + "hlm. N"; kata kunci tebal merah
  bergaris bawah. Daftar nama: hanya nama yang disebut naskah yang terbaca, sisanya baris tanpa nama, kecuali daftar lengkapnya
  sudah dicocokkan dengan totalnya.
- Kutipan ucapan = serif miring merah (Instrument Serif) + penuturnya; tanda berlatar kuning/merah (`label`) untuk status pendek.
- Tiap bagian diberi kop kecil (kotak merah + huruf renggang) yang menyebut jenis sumbernya (SURAT TUNTUTAN, KETERANGAN SAKSI).
- Gerak bermassa (QUART keluar-masuk, mendarat cubic-out), tanpa pantul. Kamera: diam di satu bagian, pindah 0,95 dtk (mulai 0,5 dtk
  sebelum detik potong) ke bagian berikutnya; bagian tersusun zigzag (kanan/bawah bergantian). 4–5 bagian per menit.
- Kata kunci yang harus dibaca (nama yang muncul, coret pada jawaban) diberi ≥ 1,2 dtk terlihat utuh sebelum kamera pindah: munculkan
  pada kata PERTAMA kalimatnya, dan bila perlu tunda detik potong ke kalimat berikutnya.
- Tata letak 1080×1920: isi tiap bagian di y 250–1330 (mesin menurunkannya 110 px), kop di y 170, kanan atas kosong untuk logo,
  subtitle `--sub-pelat --sub-y 1470`.

## Bahan
Foto tokoh: foto berita/resmi berkredit (dipotong 4:5, lebar ≥ 460 px; ≤ 300 px tampil lunak, pakai ukuran kecil). Stok Envato
lewat MCP untuk barang dan 1–2 klip ilustrasi (tangan membuka dokumen, rapat) yang diputar di jendela berlabel "Ilustrasi"; klip
diambil 15 fps selebar 1280 px ke `vd/`, `vr/` (`f_001.jpg…`). Gambar ke `img/<nama>.jpg`.

## Bunyi (`komposit.py --dunia hitung --adegan bunyi.json`)
`bunyi.json`: `{"dari": 0, "sampai": DUR, "belok": <detik belokan>, "bunyi": [[jenis, t, dur?, ±dB?], …]}`. Jenis: `kartu` (foto
mendarat), `hitung` (kertas dipilah sepanjang bundel mengalir), `gores` (pena sepanjang garis/ketikan baris), `coret` (✕),
`cap` (kata putus bertanda), `halaman` (lembar dokumen masuk), `wus` (kamera pindah, mulai di detik potong − 0,5, dur 0,95).
Musik harus ≥ durasi video (sambung dulu bila pendek); narasi tidak dipudarkan.

## Mesin (175 dtk video: tangkap ±220 dtk di 540 maupun 1080 px + komposit ±60 dtk; satu putaran koreksi ±5 mnt)
`K=<proyek>/_bin/hitung`
1. Salin `contoh-adegan.js` → `$K/adegan.js`: isi `DUR`, `ASET` (nama gambar + jumlah bingkai tiap klip), `ST[i] = t => {…}`
   per bagian (pembantu: `T`, `ketik`, `mono`, `kop`, `foto`, `orang`, `bd`, `alir`, `garis`, `silang`, `lembar`, `kotakPutus`,
   `label`, `pihk`; waktu `P(t, t0, dur)` / `E(…)` dari onset akustik `kata-onset.json`), `POS`, `CUT`.
2. Still: `node SKILL/dunia/_web/tangkap.mjs $K/st --halaman SKILL/dunia/09-lembar-hitung --data $K --still t,t,…` (±1 dtk).
3. Penuh: `$PY SKILL/dunia/jalan.py node SKILL/dunia/_web/tangkap.mjs <proyek>/_bin/tinjau-src/hitung-gambar.mp4 --halaman … --data $K
   [--lebar 1080 untuk final]`.
4. `$PY SKILL/dunia/komposit.py <proyek> <gambar.mp4> <keluar.mp4> --dunia hitung --adegan $K/bunyi.json --sampai <DUR>
   --kata-sampai <DUR−0,06> --sub-baris <baris tangan> --sub-pelat --sub-y 1470 --terang --musik <wav ≥ DUR> --henti a,b --stem`
   lalu `selaras.py cek` + `lihat.py lembar/strip`.
Kekurangan diketahui: bunyi `kartu` (kertas bergeser) terukur 2–4 bingkai lebih awal dari gambarnya; foto produk berlatar putih
menyatu dengan bingkai cetakan; bagian berisi sedikit unsur menyisakan kertas kosong di separuh bawah.
