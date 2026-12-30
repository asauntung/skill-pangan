# Suara /pangan

- **Narasi** selalu diolah preset kanal (`skrip/suara.py`, dijalankan `siapkan.py`): EQ, kompresor 3:1, −14 LUFS. Berkas asli tidak disentuh.
- **Musik**: satu lagu per video dari `~/Video-Pamitnya/Pustaka/musik/` (satu folder per lagu), −19…−20 dB di bawah narasi, berbunyi sampai video selesai. Napas di belokan dibuat dengan
  menurunkannya sebentar, tidak dikosongkan. Bila folder musik masih kosong, ajukan 2–3 lagu dokumenter dari Envato; tanpa lagu, video tetap bisa dirender.
- **SFX** ada untuk setiap gerak yang terlihat, dan hanya untuk itu. Jenisnya sedikit dan dipakai ulang; bunyi yang sama menandai gerak yang sama.
- **Sinkron lebih penting daripada keterdengaran**: bunyi mulai di bingkai geraknya dan berakhir bersamanya. Goresan dan bunyinya satu kesatuan.
- Panjang bunyi = panjang gerak: dipotong dan dipudarkan, tidak dibiarkan sepanjang klipnya. Tanpa klik per kata, tanpa ding.
- **Pustaka SFX** `~/Video-Pamitnya/Pustaka/sfx/NNN-nama/` berisi bunyi dasar buatan sintesis (dibuat ulang kapan saja dengan `bash bahan/buat-bunyi.sh <folder>` dari paket). Untuk mengganti sebuah bunyi dengan rekaman Envato: taruh `.flac`-nya di folder bernomor sama
  dan pindahkan yang lama keluar dari folder itu (mesin mengambil berkas pertama menurut abjad). Untuk satu video saja: `_bin/gerak/bunyi/<jenis>.wav`.

## Pakem suara
Angka di bawah dibawa dari pakem kanal. Di jalur dunia, level tiap bunyi ditulis di `komposit.py` (dunia 02–09) atau di `BUNYI`/`MUSIK` adegan (dunia 11–19, `_gerak/suara.py`); pakem ini patokan saat menyetelnya.

- **Narasi**: diolah preset kanal (`skrip/suara.py`, padanan rantai Final Cut Pro "Pamitnya Ngantor"): EQ grafis 0 dB 32 Hz, 0 dB 64 Hz, +3 dB 128 Hz, +2 dB 256 Hz, +1 dB 512 Hz → high-pass 80 Hz 24 dB/okt, peak +1,7 dB 125 Hz, +3 dB 2,5 kHz → kompresor 3:1 (attack 10 ms, release 150 ms, threshold −24 dB) → −14 LUFS / −1 dBTP. mp3 asli tidak disentuh. Narasi selalu dominan; musik dan SFX dirasakan, bukan diperhatikan. Voice Isolation tidak disertakan di paket ini.
- **Narasi mono = dua kanal penuh**: narasi selalu mono dan diputar L = R pada level penuh (+3 dB dari LUFS berkas mononya). Semua level relatif narasi diukur sebagaimana narasi terdengar di campuran, bukan sebagai berkas mono.
- **Musik: satu lagu**: satu lagu per video tanpa ganti lagu. Level −19 dB relatif narasi yang terdengar (rentang −19…−20), satu aturan untuk semua lagu; −13 terdengar terlalu kencang (bas musik menyamai narasi di 40–120 Hz). Level khusus per lagu hanya bila pengguna memintanya sesudah mendengar. Lagu 88–101 BPM dan lagu berdenyut (perkusi atau pulse stabil) didahulukan daripada pad/drone; lagu digilir antarvideo.
- **Musik berbunyi sampai akhir**: badan lagu utuh sampai kata terakhir, lalu pudar 1,5–2 dtk di akhir video. Napas di belokan dibuat dengan menurunkannya sebentar (`--henti`), tidak mengosongkannya: musik yang nyaris senyap ±2 dtk terdengar seperti "musik berhenti" dan ditolak. Lagu yang habis sebelum video selesai terasa terpotong.
- **Dua lagu hanya atas permintaan pengguna**: lagu kedua dipilih yang serasi dengan narasi dan isi sesudah titik ganti, titik gantinya di belokan makna naskah, potongan di batas bar dengan crossfade, dan akhir lagu kedua jatuh di akhir video.
- **Prinsip SFX**: SFX itu tanda baca. Yang dibatasi JENIS bunyi (palet tetap), bukan jumlah kejadian: bunyi yang sama dipakai setiap kali geraknya muncul, sehingga penonton belajar artinya. Satu keluarga dengan musiknya (musik gelap → lembut, berat, sinematik); tanpa bunyi kartun, game, lonceng, "ting", notifikasi, atau bunyi gembira. Narasi selalu raja.
- **Hierarki level SFX** (dB relatif narasi yang terdengar, diukur pada bagian terkeras klip, bukan LUFS momentary yang membuat klik pendek tampak terlalu pelan): dentuman penekanan (HIT) −8,4 = muncul/pop −8,4 > whoosh berat −10,4 = patah −10,4 > goresan spidol −11,9 > whoosh pendek −12,4 = ketik −12,4; dentuman sub (ALAS) −10,4; riser −11,4; cap/stempel +4 dB dari perannya. Sesudah itu semua SFX turun bersama 3 dB (bus, fader 70 %). Hit dan gerak tidak boleh lebih pelan daripada klik. SFX −20/−24 dB terlalu pelan; desis di atas 6 kHz dibuang.
- **Bunyi panjang berpita lebar** (≥ 0,3 dtk, misalnya rana kamera beruntun) tidak memakai level klik pendek: sasarannya ≥ 10 dB di bawah narasi pada pita 1–6 kHz, dan klipnya selesai sebelum kejadian berikutnya.
- **Lapisan alas + aksen**: pergantian adegan besar = dua lapis di pita berbeda: dentuman sub (0,4–0,6 dtk) memberi bobot, klik/pop/benda yang mendarat jatuh di dalam ekornya dan memberi sinkron yang tajam. Keduanya tidak saling menutupi; yang digugurkan hanya bunyi sepita yang terlalu dekat (dua whoosh ≤ 0,25 dtk = satu gerak, yang berat menang).
- **Panjang bunyi = panjang gerak, bukan panjang klip**: klip dipotong dan dipudarkan sesaat sesudah geraknya selesai. Bunyi yang masih terdengar sesudah gerak selesai = cacat. Goresan dan bunyinya satu kesatuan: mulai dan berhenti di bingkai yang sama; goresan panjang dipecah jadi beberapa goresan ≤ 1,4 dtk.
- **Yang dijajarkan adalah PUNCAK bunyi**: whoosh/hit/riser yang awal berkasnya tepat tetapi puncaknya meleset 0,1–0,3 dtk terasa tidak cocok. Riser dipilih sutradara per momen (akhir hook, klimaks, transisi besar), tidak dipasang otomatis.
- **Selalu sunyi**: kutipan, teks di layar objek/perangkat, potongan langsung (termasuk potongan ke footage), ganti isi, zoom/geser pelan, gerak yang cuma memudar. Whoosh hanya untuk benda yang benar-benar bergerak atau meluncur.
- **Berurutan = bunyi masing-masing**: tiga kartu yang muncul bergiliran masing-masing dapat bunyinya sendiri; versi bergilir (A, B, A, B + geser nada kecil) supaya hidup, dipilih aturan, tidak acak.
- **Angka berjalan** berdetak di setiap perubahan angka sampai angka tampak berhenti, ditutup pop (atau hit bila angka itu penekanan). Benda yang jatuh berbunyi saat MENDARAT. Foto tokoh yang berganti potong keras berbunyi rana kamera.
- **Bersih**: detik 0–0,3 tanpa SFX; bunyi di awal video yang tidak berasal dari gerak dibuang; ekor dentuman tidak terpotong akhir video. Setiap bunyi harus terdengar di speaker ponsel (klip yang hampir sub-bass saja hanya untuk alas).
- **Suara asli tokoh** yang disisipkan ke narasi: high-pass 90 Hz + loudnorm −15 LUFS, pudar 40/60 ms, jeda 0,35 dtk sebelum dan sesudahnya; musik tetap jalan di bawahnya.
- **Mix akhir**: limiter lalu loudnorm −14 LUFS, puncak −1,5 dBTP (mp4 jatuh ≤ −1 dBTP sesudah encode AAC).

## Selera suara (aturan hidup)
Koreksi suara dari pengguna ditulis di sini, sebagai aturan yang berlaku untuk video mana pun.
