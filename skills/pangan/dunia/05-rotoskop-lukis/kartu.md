# Dunia 05 — Rotoskop Lukis

`PY` = isi `SKILL/engine/.python`.

Dokumenter animasi rotoskop: footage stok Envato tentang ORANG YANG MELAKUKAN isi kalimat (menandatangani, mengumumkan, menyerahkan
amplop, membuka amplop, menelepon, berjalan pergi) dilukis ulang menjadi lukisan bergerak. Footage tidak pernah tampil mentah.
Medium: bidang warna datar bergaris tinta.

## Watak
- Satu kalimat/klausa = satu shot (3–9 dtk), potong keras di batas kalimat. Kamera = kamera footage (boleh ikut gerak yang ada).
- Gerak 12 fps ditahan ("on twos"); latar dilukis SEKALI per shot bila kamera diam, per bingkai bila kamera bergerak.
- Palet hangat-redup dikunci per shot (k-means Lab, saturasi ×0,62, ditarik ke jingga, hitam diangkat, sedikit krem) + butir kertas.
- Garis tinta: informative-drawings (hanya goresan tegas; arsir tipis dibuang) + kontur sosok dari matte.
- SATU aksen merah (#b3302a) hanya untuk benda kunci (amplop/uang yang berpindah tangan), selaras dunia 03. Bila warna benda ≈ kulit
  (kraft) dan tangan tidak tertangkap matte, aksen DITIADAKAN di shot itu (lebih baik tanpa aksen daripada jari merah).
- Wajah aktor stok: bidang warna rata (2–3 bidang) tanpa mata/mulut/garis dalam; utamakan footage dari belakang/samping/tangan saja.
- Ruang & orang Indonesia/Asia (kemeja putih, jas, hijab); tolak footage bergaya Barat/AS (pin VOTE, bendera AS, wajah kaukasia
  untuk tokoh Indonesia) — cek `get_item` + bingkai.
- Tiap shot berisi orang/benda yang BERBUAT (matte tertangkap). Lanskap/foto udara tanpa sosok tidak dipakai: palet terkunci di atas
  lanskap hanya terbaca footage berfilter.
- Subtitle `--sub-pelat` (latar berganti terang/gelap antarshot).

## Bunyi (`komposit.py --dunia rotoskop --adegan rencana.json`)
Foley HANYA untuk tindakan yang TERLIHAT di footage, pada detiknya (kunci `bunyi` per shot: pena, map, geser, kertas, jatuh).
Potongan antarshot TANPA bunyi (desir di potongan terdengar seperti kuas padahal tidak ada gerak).
Gemuruh hanya di belokan (`belok`). Musik: intrik pelan yang waspada, turun sebelum belokan.

## Mesin (pratinjau 37 dtk: lukis ±245 dtk + rangkai 5 dtk + komposit 15 dtk ≈ 4,5 mnt; batas 5 mnt)
Venv `~/Video-Pamitnya/alat/venv` (uv): torch MPS, transformers<5, timm, kornia, einops, opencv; bobot `ZhengPeng7/BiRefNet_lite` (MIT, cache
HF), informative-drawings (dunia 03), YuNet `alat-luar/yunet/face_detection_yunet_2023mar.onnx` (opencv_zoo, MIT).
`V=~/Video-Pamitnya/alat/venv/bin/python; K=<proyek>/_bin/rotoskop; HF_HUB_OFFLINE=1`
1. Footage: Envato MCP → diagnosis tepat → `download_stock_item` sekali per item → `ambil.sh <proyek>/_bin/envato/rotoskop <nama> <url>`
   (proksi ≤1440p, ProRes asli ke Trash). Lihat isi: `lihat.py lembar <proksi> <jpg> --tiap 1`.
2. `rencana.json` (salin `contoh-rencana.json`): per shot `klip, t (detik narasi), mulai, dur, x, [zoom, y] (aksi kecil di footage
   lebar → zoom 1,4–1,6 ke area tangan), latar diam|gerak, k, [aksen], [bunyi]`; `dari`, `sampai`, `belok`.
   Aksen = rotoskop sungguhan: `poli` = poligon bingkai kunci [[t,[[x,y]…]]…] (pecahan bingkai, longgar; diinterpolasi) + `xy`/`t` sampel
   warna benda + `kulit`/`kulit_t` sampel kulit + `rasio`; merah hanya di dalam poligon yang lebih dekat warna benda daripada kulit.
   Poligon ditulis dari `$PY bingkai_grid.py rencana.json <n> t1,t2,… <jpg>` (bingkai potong 9:16 bergrid).
3. `$V lukis.py $K/rencana.json $K/gambar [--shot n]` → `gambar/NN.mp4` + waktu per tahap. Matte BiRefNet 512 px batch 4 dengan
   `torch.mps.empty_cache()` tiap batch (tanpa itu memori MPS menumpuk → swap, 5× lebih lambat).
   Shot yang tangan/sosoknya tidak tertangkap matte → `latar: gerak` (kalau tidak, sosok jadi hantu di plat latar).
4. Rangkai: `$PY SKILL/dunia/cap.py rangkai $K/gambar <proyek>/_bin/tinjau-src/rotoskop-gambar.mp4 rotoskop` (concat 30 fps +
   cap mesin; shot tanpa cap ditolak), lalu
   `$PY SKILL/dunia/komposit.py <proyek> <gambar.mp4> <keluar.mp4> --dunia rotoskop --adegan $K/rencana.json --dari <dtk>
   --sampai <dur> --sub-pelat --terang --musik <wav> --henti a,b --stem` + `selaras.py cek`.
Final: `--lebar 1080` (lukis ±4× lebih lama).
