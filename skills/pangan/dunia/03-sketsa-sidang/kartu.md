# Dunia 03 — Sketsa Sidang

`PY` = isi `SKILL/engine/.python`.

Gaya sketsa wartawan pengadilan: setiap kalimat digambar HARFIAH (siapa bersaksi, siapa bertanya, siapa menjawab; meja majelis,
kursi saksi, mikrofon, amplop, telepon) dan tergores tinta tepat pada kata kerjanya. Satu lembar kertas yang terus bertambah, bukan
slide. Penonton MELIHAT isi kalimat, bukan abstraksinya.

## Watak
- Kertas sketsa krem-abu (#ebe6dc, butir halus), tinta arang (#25221e), SATU aksen merah (#b3302a) hanya untuk benda kunci (amplop
  fee/uang, coretan ✕, panah kontak, keterangan benda).
- Ruang sidang = Tipikor Indonesia: meja majelis tiga kursi + Garuda Pancasila di dinding (lambang asing dihapus dari foto, Garuda
  dari Wikimedia Commons, domain publik); saksi di tengah menghadap majelis; jaksa berdiri di sisi. Tanpa bendera/lambang asing.
- Wajah tokoh nyata TIDAK digambar mirip potret: sosok dari belakang/samping, atau hanya tangan; nama ditulis tangan (Caveat) sebagai
  keterangan sketsa (nama + peran: "Ketua Umum Himpuh · saksi jaksa"). Andaian (pertanyaan hipotetis) = garis lebih tipis/putus.
- Gerak: garis tumbuh dari ujungnya (urutan goresan geodesik, atas→bawah) selama 1,3–2 dtk; kertas sosok menutup garis di
  belakangnya SESUDAH garisnya tumbuh; "tidak/jelas tidak" = coret ✕ merah pada bendanya; kontak = panah merah tulisan tangan.
- Kamera: hanya turun pelan di atas kertas (pusat goresan aktif ±40 % tinggi bingkai), menyingkap panel berikutnya. Tanpa zoom.
- Subtitle: `--sub-pelat`. Bunyi: pena di kertas sepanjang goresan, goresan pendek untuk tulisan tangan, tegas untuk coret, desis
  kertas saat panel baru. Musik: dokumenter tegang bercello, turun sebelum belokan ("Lalu apakah …").

## Bahan
Foto stok Envato lewat Envato MCP (SKILL.md "Aset Envato"; verifikasi get_item — foto Barat/bendera asing/dolar tidak dipakai).
Kosakata yang terbukti: meja majelis kosong 3 kursi, jaksa berdiri dari belakang, tangan di depan mikrofon, amplop cokelat berpindah
tangan, tangan menolak amplop, pria Asia menelepon (samping), pria duduk dari belakang.

## Mesin (pratinjau 51 dtk: tangkap 65 dtk + komposit ±30 dtk)
Sekali pasang: `cd SKILL/dunia/_web && npm i`; venv sketsa `~/Video-Pamitnya/alat/venv` (torch, scipy,
vtracer) + bobot informative-drawings di `alat-luar/informative-drawings/checkpoints/model/` (Google Drive repo, MIT).
`V=~/Video-Pamitnya/alat/venv/bin/python; K=<proyek>/_bin/sketsa`
1. Foto → garis: `$V garis.py <proyek>/_bin/envato/<nama>.jpg $K/<nama> --lebar 1400` (gaya opensketch; ±4 dtk/foto).
2. Sosok: `swift SKILL/alat/potong_subjek_kotak.swift <foto> $K/<nama>-potong.png <x> <y>` → salin "kotak" ke elemen.json.
3. `$V prep.py $K <elemen.json>` → `$K/tex/<nama>.png` (R tinta, G urutan goresan, B aksen, A kertas penutup) + meta.json.
4. Adegan: salin `contoh-susun.py` ke `$K/susun.py`, isi elemen/keterangan/garis/kamera dari naskah (waktu `W()` = onset
   akustik `kata-onset.json`), `$PY $K/susun.py <proyek>` → `$K/adegan.json`.
5. Still: `node SKILL/dunia/_web/tangkap.mjs $K/uji --halaman SKILL/dunia/03-sketsa-sidang --data $K --still t,t,…` (±1 dtk);
   penuh: `node … tangkap.mjs <proyek>/_bin/tinjau-src/sketsa-gambar.mp4 --halaman … --data $K [--lebar 1080 untuk final]`.
6. `$PY SKILL/dunia/komposit.py <proyek> <gambar.mp4> <keluar.mp4> --dunia sketsa --adegan $K/adegan.json --dari <dtk>
   --sampai <durasi> --sub-pelat --terang --musik <wav> --henti a,b`.
