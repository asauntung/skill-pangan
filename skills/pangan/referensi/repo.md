# Repo dan alat luar /pangan

Dibaca hanya saat mengadopsi repo baru, membangun dunia baru, atau merawat mesin. Produksi video tidak memerlukannya.

## Repo yang diadopsi (alat luar di `Building/alat-luar/<repo>/`, clone dangkal; lisensi dicek)
| repo | status | yang dipakai | di mana / perintah |
|---|---|---|---|
| librosa (ISC) | diadopsi | onset akustik kata, kata tertekan (energi+nada), grid ketukan musik, uji balik SFX | `skrip/selaras.py kata/kunci/musik/cek` (venv earshot) |
| video-shotcraft (Apache-2.0) | sebagian | METODE: grid ketukan = fit kuadrat terkecil t0+i·T (bukan tempo beat_track), cek ½×/2×; uji balik audio hasil render (≤3 bingkai, geser sistematis = offset keluaran); SFX dari bahan nyata, bukan bip | `selaras.py musik` + `cek`; komposit `--stem`, `bunyi.json`. Kode Remotion tidak dipakai (mesin /pangan = Blender + ffmpeg) |
| react-three-rapier (MIT) + Rapier (`@dimforge/rapier2d-compat`, Apache-2.0) | diadopsi | benda bermassa disimulasikan, bukan di-keyframe. Dunia web: Rapier 2D dipasang di `_web` (dipanggang di halaman saat muat, langkah 1/120 dtk, deterministik → bisa dicari maju-mundur); Blender: Bullet (kaku) + Mantaflow (cairan) | web: `_gaya-sesekali/pindai-sinar-x/index.html` (isi jatuh ke wadah); Blender: `dunia/fisika.py` `dunia_kaku`/`kaku`/`bakar_kunci`; `cairan_*`/`panggang` (Mantaflow: berat, hanya bila cairan inti kiasan) |
| mcp-for-blender (GPL-3 sejak 2.4) | sebagian | gagasan aset Poly Haven (CC0) langsung ke Blender; MCP-nya TIDAK dipasang (butuh GUI Blender + telemetri opt-in; produksi /pangan headless) dan kodenya tidak disalin | `alat/polyhaven.py cari/ambil` (HDRI, tekstur, model CC0); `studio.py … hdri <file> [kuat]` (pantulan baja Studio Kiasan, opt-in) |
| lemo-opuscar (kode MIT, dokumen CC BY-NC; film buatan sendiri boleh komersial) | sebagian | rujukan gaya: `styles/<slug>/STYLE.md` dibaca sebagai CALON DUNIA (bukan disalin); putaran tinjau lembar kontak + strip aksi | `dunia/lihat.py` |
| pixelfx (MIT) | sebagian | metode "draft, render, look, refine" (lihat dulu, baru kirim); 244 efek piksel TIDAK dipakai (gaya game/kartun = kekanak-kanakan untuk /pangan) | `dunia/lihat.py` |
| motionmaxxing (Apache-2.0) + Cinetic (MIT) | metode | menunjuk detik yang gambarnya diam, bingkai kosong, penutup terlalu lama, dan suara di luar batas; patokan gerak, laju potongan, dan aturan tata letaknya TIDAK dipakai (dibuat untuk film iklan aplikasi) | `dunia/periksa.py` (kode sendiri, tidak memerlukan clone) |
| informative-drawings (MIT) | diadopsi | foto stok → garis sketsa tinta (gaya opensketch), ±4 dtk/foto di MPS; per bingkai video ±0,17 dtk di 540 px; BUKAN gambar generatif | `03-sketsa-sidang/garis.py`, `05-rotoskop-lukis/lukis.py` (venv `~/Video-Pamitnya/alat/venv`) |
| vtracer (MIT) | sebagian | garis → SVG path (`garis.py` menulis .svg); halaman memakai urutan goresan raster karena jalur isi vtracer menggambar garis ganda | `garis.py` |
| vivus (MIT) | metode | gores bertahap ala stroke-dashoffset → diterapkan sebagai urutan goresan geodesik per piksel di shader (bisa dicari maju-mundur) | `03-sketsa-sidang/prep.py` + `index.html` |
| Anime2Sketch (MIT) | tidak | cadangan; informative-drawings sudah cukup tajam, gaya anime tidak cocok | — |
| GSAP + DrawSVG (lisensi standar tanpa biaya) | diadopsi | linimasa yang bisa dicari maju-mundur, garis yang tergambar | `dunia/_gerak/gsap/`, `dunia.js` |
| three.js (MIT) | diadopsi | perender halaman dunia web (ortho/perspektif, shader); ditangkap Chrome headless (puppeteer-core) | `dunia/_web/` (`tangkap.mjs`); benda krom dunia 19 lewat `_gerak/rekam.mjs` |
| BiRefNet (ZhengPeng7, MIT) | diadopsi | matte sosok per bingkai (BiRefNet_lite, 512 px, MPS fp16, batch 4 + empty_cache) | `05-rotoskop-lukis/lukis.py` |
| OpenCV (Apache-2.0) + YuNet (opencv_zoo, MIT) | diadopsi | bilateral + k-means palet terkunci per shot, kuantisasi, median; YuNet deteksi wajah → bidang rata | `lukis.py`; model `alat-luar/yunet/` |
| rembg (MIT) | tidak | cadangan matte; BiRefNet cukup | — |
| RobustVideoMatting (GPL-3) | tidak | hanya boleh dipakai lokal sebagai alat bila matte berkedip; belum perlu, kode tidak disalin | — |
| ebsynth | tidak | lisensi tidak jelas + lambat | — |
| pmndrs/postprocessing (Zlib), simplex-noise.js (MIT) | tidak | cahaya tembus, pendar, butir dihitung langsung di numpy/OpenCV (lebih cepat, satu mesin dengan dunia 06) | — |
| (metode sendiri, tanpa repo baru) | diadopsi | dunia 06: cukilan berarah = tensor struktur OpenCV + goresan sinus 8 arah dibobot (latar mendatar bertingkat), alur pahat acak per baris untuk animasi mencukil; memakai ulang BiRefNet, informative-drawings, YuNet | `06-cetak-cukil/ukir.py`, `susun.py` |
| (metode sendiri, dunia 08) | diadopsi | mural stop-motion: cat 3 nada terkunci per shot + garis informative-drawings dihitung 2× lalu diambang sebagai cakupan tinta (panel garis), kapur menutup bingkai lama (palimpsest), stensil karton + tetes, rol kapur, cahaya matahari dari peta normal Poly Haven; memakai ulang `Mesin`/`bingkai` dunia 06 | `08-mural-tembok/mural.py` |
| Poly Haven tekstur (CC0) | diadopsi | tembok plester semen + noda lumut (diff + nor_gl 2k) | `alat/polyhaven.py ambil plastered_wall_04 / concrete_wall_003` |
| lemo `security-xray` (calon dunia) | gaya sesekali | citra tembus per bahan (akumulasi tebal×kerapatan float aditif, warna palsu dua-energi), konsol operator | `dunia/_gaya-sesekali/pindai-sinar-x` (tangkap 75 dtk per 59 dtk) |
| spark, potree, sigma.js, 3d-force-graph | tidak | awan titik & graf terbaca abstrak, tidak menggambar isi kalimat | — |
| manim (MIT) | belum | diagram matematika presisi; /pangan belum punya naskah yang menuntut diagram/rumus. Dipasang (venv terpisah + cairo/pango) bila dunia diagram dibangun | — |
| video-talkcraft (PolyForm Noncommercial) | tidak | LISENSI: pemakaian komersial toolkit (kanal bermonetisasi) wajib izin penulis → kartu resep & kode tidak dipasang; hanya prinsip umum sinematografi yang sudah lazim | — (minta izin Vincent Wei bila ingin dipakai) |
