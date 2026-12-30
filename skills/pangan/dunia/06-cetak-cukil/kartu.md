# Dunia 06 — Cetak Cukil

`PY` = isi `SKILL/engine/.python`.

Cukilan kayu (linocut) bergerak: tinta hitam di kertas krem + SATU tinta merah, tradisi poster cukil kritik sosial Indonesia. Setiap
kalimat digambar HARFIAH dari footage stok orang yang MELAKUKAN isinya (bersaksi di mikrofon, bertanya, menekan cap, membalik buku
hukum, menyerahkan map, mendorong kursi roda), dicukil ulang per bingkai. Footage tidak pernah tampil mentah.
Beda dari 03 (garis arang tipis tumbuh di kertas) dan 05 (lukisan berwarna, satu shot penuh per kalimat): bidang hitam tebal yang
DICUKIL, beberapa panel sekaligus di satu lembar cetak.

## Watak
- Satu lembar cetak 9:16 berisi 1–4 PANEL (balok) yang bertahan; tata letak: PENUH, ATAS+BAWAH (≈16:9, cocok untuk footage
  horizontal), kisi 2×2; plat nama/angka di bawah subtitle. Panel di atas y 104 (logo), subtitle di antara panel dan plat.
- Panel bercerita SERENTAK: penanya di atas + penjawab di bawah, "empat ahli" = empat panel, "tiga berbeda" = tiga panel jadi merah.
  Pergantian hanya pada gagasan baru (± satu per kalimat), tanpa geser/zoom kamera.
- Isi baru = keadaan berubah dalam tiga tahap: GULUNG (rol tinta menyapu panel jadi hitam utuh, menutup isi lama, 0,35 dtk) →
  UKIR (alur pahat per baris 5 px memanjang dari kiri dengan awal acak, 0,6–1,1 dtk, selesai pada kata kuncinya) → gambar bergerak
  8 fps ditahan. Ganti tata letak: rol menyapu di atas isi kotak lama (`bawah`), sela kertas 8 px di atas panel yang menumpang (`sela`).
- MERAH = balok kedua: bidang putih panel jadi merah disapu rol (kata pembeda/penekanan), huruf plat jadi merah saat cap ditekan.
  KIKIS = plat/panel dicukil habis (aturan yang dinyatakan "tidak harus/tidak berlaku").
- Cukilan: sosok = goresan mengikuti bentuk (tangen struktur, EMA antarbingkai), latar = goresan mendatar bertingkat (tenang), kontur
  sosok tinta + halo putih. Terang → goresan putih lebar, gelap → hitam utuh. Tinta tidak rata + bintik kertas, merah salah daftar 1 px.
- Wajah aktor stok (YuNet) = elips goresan mendatar rata tanpa mata/mulut: tidak terbaca sebagai potret tokoh nyata.
- Teks layar hanya plat nama (NAMA KAPITAL + peran · lembaga) dan angka dari naskah ("92 : 8") yang dicukil. Subtitle `--sub-pelat`.

## Bahan
Footage Envato lewat MCP (verifikasi `get_item` + 4 bingkai). Terbukti: ahli berjas di meja pers bermikrofon (latar putih polos =
cukilan bersih), pria beruban profil berbicara, tangan menekan cap, tangan membalik buku hukum (potong rapat: palu/timbangan Barat di
luar), tangan menyerahkan map di latar abu polos, lansia mendorong kursi roda, jemaah berihram di Arafah. Ruang sidang = foto meja
majelis + Garuda Pancasila (Wikimedia, domain publik) menggantikan lambang asing (inpaint lingkaran → tempel). Stok "jemaah lansia
berhijab/berpeci" praktis tidak ada. Latar polos/terang terukir paling terbaca; kayu gelap kontras rendah = bidang kabur (perlu
`gamma` < 1, `clahe` 4–4,5, `garis` 0,6). Shot tanpa sosok: `latar 0.9–1.0`, `wajah: false`, hanya untuk benda close-up yang mengisi bingkai (cap, buku, map,
meja majelis); lanskap/foto udara tanpa sosok tidak dipakai (dicukil penuh, terbaca footage berfilter).

## Bunyi (`komposit.py --dunia cukil --adegan adegan.json`)
Hanya tindakan yang terlihat: rol menyapu = kertas bergeser lembut, ukir/kikis = pahat kayu (rekaman pahat kayu di `_bin/sfx-zip/cukil/`,
potongan satu goresan diregang sepanjang ukir; WATAK (0,05, 0,6, 2,6)), cap = cap karet pada bingkai tekan footage, halaman
dibalik, map = kertas dipilah. Gemuruh hanya di belokan (`belok`). Musik: investigasi gelap, turun sebelum belokan (`--henti`).

## Mesin (51,5 dtk video @540 px: ukir 197 dtk + susun 34 dtk + komposit 14 dtk ≈ 4,1 mnt; koreksi tata waktu/panel ≈ 50 dtk)
Venv `~/Video-Pamitnya/alat/venv` (BiRefNet_lite, informative-drawings opensketch, OpenCV + YuNet — sama dengan dunia 05).
`V=~/Video-Pamitnya/alat/venv/bin/python; K=<proyek>/_bin/cukil; HF_HUB_OFFLINE=1`
1. Footage: Envato MCP → diagnosis tepat → `download_stock_item` sekali per item → langsung `05-rotoskop-lukis/ambil.sh <proyek>/_bin/envato/cukil
   <nama> <url>` (URL berumur pendek: ambil SEGERA sesudah tiap panggilan; foto/SFX juga). Lembar kontak 8 bingkai per klip.
2. Salin `ukir.py susun.py contoh-adegan.py` ke `$K/` (yang terakhir → `adegan.py`). Isi `shot()` (klip, mulai, dur, kotak, x/y/zoom
   untuk potong ke rasio panel, `gamma`, `clahe`, `garis`, `latar`, `wajah`) dan `isi()` / `plat()` (kotak, t0 dari `W('kata', detik)`
   = onset akustik `kata-onset.json`, `ukir`, `bawah`, `sela`, `merah`, `kikis`, `off`). Bunyi rol + pahat otomatis per isi; cap/halaman
   ditambah di BUNYI pada detik tindakannya di footage. `$PY $K/adegan.py` → rencana.json + adegan.json (tambah `belok`).
3. `$V $K/ukir.py $K/rencana.json $K/npz [--shot nama]` (npz per shot; ukur ulang hanya shot yang berubah).
4. Still: `$V $K/susun.py $K/adegan.json $K/npz x.mp4 --still t,t,… --keluar-still $K/st`; penuh:
   `$V $K/susun.py $K/adegan.json $K/npz <proyek>/_bin/tinjau-src/cukil-gambar.mp4`.
5. `$PY SKILL/dunia/komposit.py <proyek> <gambar.mp4> <keluar.mp4> --dunia cukil --adegan $K/adegan.json --dari <dtk> --sampai <dur>
   --kata-sampai <dur−0,1> --sub-pelat --terang --musik <wav> --henti a,b --stem` + `selaras.py cek` + `lihat.py lembar`.
Final 1080 px BELUM dibangun: `ukir.py --skala 2` sudah ada, tetapi `susun.py` masih bekerja di 540×960 (kotak, periode goresan,
sela, tepi) — skala ganda harus ditambahkan di susun sebelum render final pertama; komposit menskalakan 540 → 1080 untuk pratinjau.
