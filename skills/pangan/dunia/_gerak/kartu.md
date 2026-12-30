# Mesin dunia gerak (dipakai dunia 11–19)

`PY` = isi `SKILL/engine/.python`.

Halaman web di Chrome headless yang waktunya dikendalikan dari luar, digerakkan GSAP, direkam dengan blur gerak sungguhan. Satu video =
satu dunia = satu `adegan.js`. Baca kartu ini + kartu dunianya + `contoh-adegan.js` dunia itu sebelum menulis adegan.

## Karakter Pamitnya Ngantor (sama di semua dunia 11–19)
Diambil dari logo: panel kuning, huruf biru, satu dasi merah. Watak dunia datang dari bahan, cahaya, dan geraknya; warnanya selalu ini.

| warna | kode | tugas |
|---|---|---|
| kuning | `#F8C715`, terang `#FFDC2E` | penekanan: stabilo, kata kunci, satu benda terpenting |
| biru | `#284593` | bidang, alas, panel, bilah |
| biru malam | `#0C1633`, `#152350` | pengganti hitam; tulisan di latar terang `#121C3A` |
| merah dasi | `#D4122A` | satu hal yang menentukan: tambahan, coretan, sosok pembeda |
| gading | `#F6F1E4` | kertas |

- Di `dunia.js` tersedia sebagai `WARNA.*`. Warna lain hanya dari benda nyata (kayu, perak, kulit, tanah liat).
- Huruf: Plus Jakarta Sans (`PJS`), Instrument Serif (`Serif`, juga miring), Amiri untuk Arab. Logo dipasang mesin (kanan atas).
- Teks bergerak menampilkan SELURUH narasi frasa demi frasa dan menggantikan subtitle; jangan ditambah subtitle. Pengecualian: dunia 13
  (subtitle tetap, teks besar hanya angka). Kata kecil ≥ 56 px, kata kunci 90–220 px, isi teks di x 100–980, mulai y ≥ 215 di sisi kanan
  (logo), kosongkan y > 1720.
- Setiap kalimat digambar harfiah: benda yang disebut hadir dan BERUBAH pada kata kuncinya (patah, bertambah, jatuh, melebur). Jumlah di
  gambar sama dengan angkanya.
- Benda datang cepat lalu mengendap (`expo.out` 0,5–0,75 dtk), pergi lebih cepat (`power3.in` 0,2–0,45 dtk), tanpa pantul pegas. Di antaranya
  kamera bergeser sangat pelan (≤ 4 %).
- Sahabat Nabi, para nabi, dan ahlul bait tidak digambar, termasuk siluet dan tangannya: kisahnya dibawa benda, tempat, dan
  halaman kitab. Tidak ada lingkaran cahaya di belakang kepala siapa pun (terbaca halo).
- Orang dari foto stok diberi tulisan kecil "ilustrasi" di kiri bawah; foto arsip diberi tahun + pembuatnya; footage tempat masa kini di
  kalimat tentang masa lalu diberi "rekaman masa kini".
- Teks Arab disalin dari berkas kitab (Maktabah Syamilah), tidak diketik dari ingatan.
- Tidak dipakai: ikon orang, sosok garis, ornamen pojok (bintang, daun), asterisk, logo merek lain.

## Thumbnail (JPG terpisah)
Setiap render final disertai `Output/<nama>-thumbnail.jpg` (1080×1920) di folder yang sama dengan mp4-nya. Detik 0 video bebas: pembuka
dirancang untuk gerak dan narasi, tidak perlu menjadi cover.
- Tulis `_bin/gerak/thumbnail.js` (API sama dengan `adegan.js`, `mulai({dari:0,sampai:1}, …)`, teks `gaya:'utuh', t:0`), lalu
  `node $G/rekam.mjs <folder> --thumbnail <folder>/Output/<nama>-thumbnail.jpg`.
- Isi: SATU benda atau sosok utama dari dunia videonya, besar dan tajam, ditambah kalimat kail 3–8 kata dari judul naskah. Kata kunci
  ≥ 150 px, dan kalimatnya terbaca saat gambar dikecilkan ke lebar 200 px.
- Kail dan benda berada di y 260–1660 supaya tidak terpotong di kisi profil. Aturan sahabat, "ilustrasi", kredit foto, dan batas klaim tetap berlaku.
- Bila bahan kerjanya sudah dibersihkan, latarnya diambil dari bingkai mp4 final. Lihat JPG-nya sebelum melapor.

## Susunan proyek
`<folder>/_bin/gerak/adegan.js` dan `<folder>/_bin/gerak/aset/`. `siapkan.py`, `transkrip.py`, dan `selaras.py kata` dijalankan lebih dulu
(mesin membaca `_bin/kata-onset.json` dan `_bin/publik/narasi.wav`).

`G` = `SKILL/dunia/_gerak`; `V` = python venv sketsa (`~/Video-Pamitnya/alat/venv/bin/python`).
1. Bahan: foto stok berlatar polos → `HF_HUB_OFFLINE=1 $V $G/potong.py <aset> nama=<foto>:<tinggi maks> …` (±1 dtk/foto) → olahan `$V $G/olah.py
   <aset> hp|siluet|warnai|perak|stiker|tembus|hem <nama>`. Footage → `ffmpeg … fps=24,scale=…,crop=… aset/<nama>/f_%03d.jpg`.
2. Still sambil menulis: `node $G/rekam.mjs <folder> --still 3.2,7.5` atau `--still semua --jarak 1.5` (±2 dtk) →
   `$V $G/lembar.py <jpg> <folder>/_bin/gerak/keluar/still`.
3. Pratinjau, satu perintah: `$PY SKILL/alat/pratinjau.py <folder> <folder>/_bin/tinjau-src/<dunia>-rN.mp4 --potong 3-4.5,12-13` (540 px, ±1 dtk per detik video + ±10 dtk).
   Berurutan dalam satu giliran antrean: `rekam.mjs` per potongan (disambung tanpa disandi ulang) → `suara.py` → lembar kontak seluruh video (`lihat.py`, tiap 1,5 dtk) → lembar rapat tiap rentang `--potong` (`lembar.py`, 12 bingkai/dtk) → `periksa.py`.
   Chrome headless bisa keluar sendiri sesudah ±30 dtk (`Unable to capture screenshot`, `Target closed`): rekaman panjang tidak dijalankan langsung dengan `rekam.mjs`; skrip ini mengulang dan
   memecah potongannya sendiri, dan mencetak tiap kegagalan yang diulang.
   Berhenti pada tahap pertama yang gagal, juga bila ada `kata tidak ketemu`, `teks tanpa waktu`, atau `BERKAS TIDAK ADA`. `--potong` diisi rentang semua potongan cepat (yang berdekatan digabung menjadi satu rentang supaya lembarnya sedikit); SEMUA lembar yang disebut di akhir
   keluarannya wajib dilihat (dibuka dalam satu langkah) dan setiap tanda dinilai. Log: `<folder>/_bin/log/`. Dunia 13: `--sub-y 1610`.
   Hanya bunyi atau musik yang berubah: `node $G/rekam.mjs <folder> --still 1` (memperbarui daftar bunyi), lalu perintah yang sama dengan `--tanpa-rekam`.
4. Final (hanya sesudah pengguna menyatakan final): `$PY SKILL/alat/pratinjau.py <folder> <folder>/Output/<nama>-short-vN.mp4 --final` (1080 px, ukuran dijaga ≤ 95 MB), di latar belakang.

Perintah atau bacaan yang tidak saling bergantung dikirim dalam satu langkah: kartu ini + kartu dunia + `contoh-adegan.js`, beberapa olahan bahan, still + lembarnya, dan lembar-lembar kontak.

## Isi adegan.js
```js
mulai({dari:0, logoOp:.8}, () => {          // sampai: detik akhir (bawaan: akhir narasi)
  window.MUSIK = {f:'<folder lagu>/<berkas>.wav', db:-19, mulai:0};   // lagu dari ~/Video-Pamitnya/Pustaka/musik/
  latar('kertas-krem.jpg');                 // berkas aset/tekstur, warna, atau gradien
  const t = W('tempayan', 68);              // onset kata "tempayan" yang terdekat dengan detik narasi 68 → detik lokal
  const e = gb('tempayan.png', {cx:540, cy:900, h:500});
  buka(e, t-.1); tutup(e, t+3); bunyi('tempayan', t, {db:-14});
  teks('di atas kepalanya', {x:540, y:300, px:56, b:600, al:'tengah', kira:68.7});
});
```
- `W(kata, kira)` detik lokal; `teks(s, {x,y,px,b,al,kira|t,gaya,stabilo,warna,grad,fam,it})` memunculkan tiap kata pada onsetnya; `kira` = detik
  narasi kata pertamanya. `gaya`: `blur` (bawaan), `huruf` (naik per huruf), `besar` (dari raksasa kabur), `diam` (langsung utuh pada ucapannya), `utuh` (tampak sejak
  awal, untuk thumbnail), `acak`.
- Tanda tangan lengkap semua fungsi ada di "Rujukan API" di bawah; `dunia.js` tidak perlu dibuka.
- `el` kotak, `gb` gambar, `svg` gambar garis (animasikan `drawSVG`), `latar`, `gulir` odometer, `vinyet`, `butir`, `tampil(e,a,b)` jendela tampil
  satu babak, `tl` linimasa GSAP, `kait.push(t => …)` untuk kanvas/three.js.
- Bungkus tiap babak dalam satu `el` 1080×1920 + `tampil`. Teks babak lama ditutup 0,12 dtk sebelum kata pertama babak baru.
- `bunyi(jenis, t, {dur, db})`: wus, gesek, berat, debum, denyut, langkah, ketuk, kilat, potong, kertas, stabilo, coret, naik, gulir, sobek, koin,
  patah, tempayan, tuang, logam, tiup. Jenis lain: taruh `<jenis>.wav` di `_bin/gerak/bunyi/`. Bunyi hanya untuk gerak yang terlihat; benda
  bersuara (koin, patah, tempayan) −10…−17 dB, desir −19…−25 dB, ketukan kecil ≤ −22 dB. Musik −19…−20 dB di bawah narasi.
- Peringatan `kata tidak ketemu`, `teks tanpa waktu`, dan `BERKAS TIDAK ADA` selalu dibereskan sebelum pratinjau.
- `window.SELALU_CEPAT = true` bila gerak cepat dibuat lewat `kait` (perekam hanya mengenali tween pendek).

## Rujukan API (`dunia.js`, nilai = bawaan)
Kanvas 1080×1920; semua waktu `t` = detik lokal (detik narasi − `dari`). Induk (`p`) bawaan = kanvas.
| fungsi | opsi |
|---|---|
| `mulai(o, isi)` | `dari:0`, `sampai` (akhir narasi + 0,5), `logoOp:.62`, `logo:false`; `window.DUR` = panjang video |
| `W(kata, kira)` | detik lokal onset terdekat; meleset > 2,5 dtk = galat "kata tidak ketemu" |
| `el(o)` | `tag:'div'`, `cls`, `html`, `x`, `y`, `w`, `h`, `css:{}`, `p` |
| `gb(src, o)` | letak `cx,cy` (tengah) atau `x,y` (sudut) atau `by` (tepi bawah); `w` atau `h` saja (rasio ikut); `css`, `imgcss`, `p` |
| `latar(src, css)` | berkas aset, `#warna`, atau gradien |
| `teks(s, o)` | `x`, `y`, `px:44`, `b:700`, `c`, `al:'kiri'`/`'tengah'`/`'kanan'` (kanan: `x` = tepi kanan), `fam:'PJS'`/`'Serif'`/`'Amiri'`/`'Tangan'`, `it`, `ls:-.035` (em), `kira` atau `t` (angka + `jeda:.09`, atau larik per kata), `dulu:.04`, `gaya:'blur'`/`'huruf'`/`'naik'`/`'besar'`/`'diam'`/`'utuh'`/`'acak'`, `warna:{kata:'#…'}`, `stabilo:'frasa'`, `stabiloWarna`, `grad:true` atau css gradien, `css`, `p`; hasil `.T` = larik waktu tiap kata |
| `buka(e, t, o)` | `s:1.05` skala awal, `b:22` kabur, `d:.45`, `e:'power2.out'`, `dari:{}`, `ke:{}` |
| `tutup(e, t, o)` | `b:20`, `d:.2`, `ke:{}` |
| `tampil(e, a, b)` | terlihat pada a ≤ t < b (tanpa `b` = sampai akhir) |
| `svg(isi, o)` | `w:1080`, `h:1920`, `vb` (viewBox), `x`, `y`, `p`, `css` |
| `gulir(o)` | `nilai:[…]`, `x` (tengah), `y`, `px`, `t`, `d`, `b:800`, `c`, `fam`, `it`, `ls:-.04`, `e:'power3.inOut'`, `beda:.05` antardigit, `p` |
| `vinyet(kuat, 'r,g,b', mulai)` | `.5`, `'30,28,20'`, `42` (%) |
| `butir(op, fps, mode)` | `.22`, `12`, `'overlay'` |
| `bunyi(jenis, t, {dur, db})` | jenis di atas |
| `kait.push(t => …)` | dipanggil tiap bingkai; `tl` = linimasa GSAP (bawaan `power3.out`, 0,5 dtk) |

`adegan.js` dimuat sebagai modul: `import * as THREE from 'three'` tersedia. `K` = larik `{teks, t}` seluruh narasi (detik narasi).
