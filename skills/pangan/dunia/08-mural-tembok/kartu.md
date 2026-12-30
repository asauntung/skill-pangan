# Dunia 08 — Mural Tembok

`PY` = isi `SKILL/engine/.python`.

Animasi stop-motion cat semprot di tembok semen nyata di bawah matahari siang (tradisi mural jalanan; gaya film tembok BLU).
Setiap kalimat digambar HARFIAH dari footage/foto stok orang yang berbuat (ahli bicara, jemaah, tangan menekan cap, auditor menulis
buku besar, tangan membaca buku hukum, empat akademisi, jaksa, lansia di kursi roda, majelis + Garuda, menteri dari belakang).
Footage tidak pernah tampil mentah. Pipa sama dengan 05/06 (BiRefNet + informative-drawings); yang baru = medium akhir, cara
ganti adegan, dan kamera. Beda dari 06 (balok hitam-merah di kertas): luar ruang, cat di permukaan bertekstur
yang ikut disinari matahari, gambar lama tidak hilang tetapi ditutup kapur.

## Watak
- Tembok: plester semen abu + noda lumut (Poly Haven CC0 `plastered_wall_04` + `concrete_wall_003`), plin kotor, trotoar di bawah
  y 872. Matahari menyamping dari kiri atas (relief dari peta normal, `relief` 1,6), bayangan atap di tepi atas, dua bayangan kabel
  listrik melengkung. Cat ikut disinari (warna cat × cahaya), berpori (bintik tembok).
- Sosok (matte) = cat 3 nada terkunci per shot (hitam, abu, putih) + garis hitam + kontur; wajah (YuNet) = bidang rata tanpa mata/mulut.
  Gerak 8 fps ping-pong: tiap bingkai DICAT ULANG; bingkai lama ditutup kapur → siluet kapur di belakang sosok + bayang cat lama
  samar (palimpsest). Masuk = dicat bertahap 0,5–0,6 dtk (garis dulu, lalu bidang, gumpalan atas→bawah).
- Panel tanpa sosok (cap, buku besar, buku hukum, kursi roda di balik pagar, majelis + Garuda) = `nada: 'panel'`: bidang putih dasar +
  garis tinta tebal + bayangan sedikit (`p_panel` 4–22). Garis WAJIB `garis_skala 2` + `garis 0.96` (sketsa tipis-pucat diambang
  sebagai cakupan tinta di resolusi tinggi lalu diperkecil); tanpa itu garis putus-putus/hilang dan panel jadi bidang campur aduk.
  Kerumunan senja = `nada: 'siluet'` (hanya yang gelap dicat).
- Nama/angka/jeruji = STENSIL: karton kraft ditempel (bayangan jatuh ke kanan-bawah), disemprot 0,5–0,6 dtk (kabut cat di karton),
  dicabut → huruf tajam + kabut tipis + 4–6 tetes cat memanjang 1,2 dtk. Huruf PJS ExtraBold berjembatan (angka utuh agar terbaca).
  Nama tokoh di bawah subtitle (y ±782), angka di atas/bawah mural.
- Hapus = ROL KAPUR (sapuan tegak kiri→kanan 0,7–0,9 dtk); hanya menutup cat yang dicat SEBELUM rol; mural baru boleh dicat di atasnya.
  "Hanya satu dari empat" = tiga dirol, satu tinggal. Ganti isi di tempat yang sama = rol lalu cat baru.
- MERAH (#b3302a) hanya untuk kata kunci: angka aturan ("8 %"), sosok pembeda (yang sependapat), jeruji pada "dipenjara".
- Kamera = foto stop-motion: diam di satu bagian tembok, geser ke bagian berikutnya pada gagasan baru (QUART 0,9 dtk, langkah 8 fps),
  getar tripod ±1 px, kedip eksposur ±1,2 %. Tanpa zoom. Tata letak dalam satu pandangan: 1–3 mural (atas/bawah), logo kanan atas
  kosong (y < 110), subtitle `--sub-pelat`.

## Bahan
Envato lewat MCP. Terbukti: ahli berjas di meja pers, pria beruban profil (gurubesar), tangan menekan cap, tangan menulis buku besar,
tangan di buku hukum (potong rapat), pria green screen, pria di kantor (potong kepala+bahu, perempuan di depan di luar bingkai),
lansia di kursi roda (panel garis), jemaah senja (siluet), pria berjas dari belakang (latar putih), foto majelis + Garuda (Wikimedia,
domain publik). Deret beberapa orang: potongan dada-kepala 126×270 dengan kepala setinggi sama.

## Bunyi (`komposit.py --dunia mural --adegan adegan.json`)
Hanya tindakan yang terlihat: kaleng semprot sepanjang sosok dicat masuk dan stensil disemprot (rekaman semprot cat di `_bin/sfx-zip/mural/semprot/`,
DIPOTONG bukan diregang), rol cat sepanjang rol kapur (`_bin/sfx-zip/mural/rol/`), whoosh lembut sepanjang geser kamera, gemuruh di
belokan. Gerak stop-motion sosok tanpa bunyi. Musik: dokumenter piano tegang yang ringan, turun sebelum belokan (`--henti`).

## Mesin (48 dtk video @540 px: siapkan 14 shot 112 dtk + susun 15 dtk + komposit 18 dtk = 2,4 mnt; koreksi tata letak/waktu ±32 dtk)
Venv `~/Video-Pamitnya/alat/venv`; `siapkan` memakai ulang `Mesin`/`bingkai` dari `06-cetak-cukil/ukir.py`.
`V=~/Video-Pamitnya/alat/venv/bin/python; K=<proyek>/_bin/mural; HF_HUB_OFFLINE=1`
1. Tembok: `$PY SKILL/alat/polyhaven.py ambil plastered_wall_04 <proyek>/_bin/polyhaven/plastered_wall_04 --res 2k` (+ `concrete_wall_003`).
2. Salin `mural.py` + `contoh-adegan.py` (→ `adegan.py`) ke `$K/`. Koordinat = piksel tembok (kanvas `lebar` 3120 untuk 5
   stasiun berjarak 640; pandangan 540). Isi `shot()` (klip, mulai, dur, w, h, x/y/zoom, `sosok`, `nada`, `p`/`p_panel`, `tebal`,
   `garis_skala`, `garis`, `wajah`), lalu `mural()` / `stensil()` (`bentuk='jeruji'`, `merah`, `tetes`) / `rol()` / `kamera()` dengan
   waktu `W('kata', detik)` (onset akustik); mural yang akan dirol diberi `beku`. `$PY $K/adegan.py` → rencana.json + adegan.json.
3. `$V $K/mural.py siapkan $K/rencana.json $K/npz [--shot nama]`.
4. Still: `$V $K/mural.py susun $K/adegan.json $K/npz x.mp4 --still t,t,… --keluar-still $K/st`; penuh → `_bin/tinjau-src/mural-gambar.mp4`.
5. `$PY SKILL/dunia/komposit.py <proyek> <gambar.mp4> <keluar.mp4> --dunia mural --adegan $K/adegan.json --dari <dtk> --sampai <dur>
   --kata-sampai <dur−0,1> --sub-pelat --terang --musik <wav> --henti a,b --stem` + `selaras.py cek` + `lihat.py lembar`.
Kekurangan diketahui: panel buku besar kurang terbaca; tembok kosong sesaat sebelum cat pertama tiap stasiun; semprot yang bertumpuk
dengan akhir rol meleset ±6 bingkai di uji balik. Final 1080 px belum dibangun (susun bekerja di 540×960).
