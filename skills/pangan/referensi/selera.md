# Selera Pamitnya Ngantor (aturan hidup)

Keadaan terkini saja: aturan yang dikoreksi diganti di tempat, tanpa tanggal atau riwayat.

## Gambar
- Gambar nyata membawa makna: foto dan footage adalah isi utama kalimat yang menyebut tokoh, tempat, benda, atau peristiwa. Ikon, sosok orang, dan benda kisah yang digambar kode terbaca kekanak-kanakan.
- Gambar diambil dari kata kerja kalimatnya (apa yang terjadi) dan lolos uji tanpa suara. Zoom atau geser gambar diam tidak terhitung animasi.
- Foto dan footage tampil dengan warna aslinya, kecuali medium dunianya memang mengubahnya atau hitam-putih itu bermakna (arsip, masa lalu).
- Tempat nyata tampil sebagai foto/footage nyata, tidak sebagai kotak skema. Hasil pencarian stok bisa salah tempat: cocokkan judul dan deskripsinya dengan kalimat.
- Potongan orang bertepi halus tanpa pendaran latar; periksa di atas latar terang DAN gelap.
- Footage berita yang kecil atau berbanner tidak dibesarkan penuh layar; pakai foto diam beresolusi tinggi.
- Pembesaran harus bermaksud: mendekat ke satu hal lalu TINGGAL di sana. Membesar lalu langsung mengecil tanpa alasan terasa jelek.
- Tidak dipakai: bintang/asterisk, ornamen pojok, pita diagonal, tanda tanya raksasa tambahan, bukaan clip-path kanan-kiri pada foto.

## Gerak
- Gerak bermassa tanpa pantul pegas. Unsur yang lahir dari satu benda pergi bersama benda itu; tidak ada sisa babak lama.
- Benda datang ≤ 0,6 dtk sesudah kalimatnya mulai. Bingkai akhir tidak buram dan tidak kosong.
- Satu titik fokus per saat, dekat tengah layar: mata yang harus melompat-lompat membuat penonton lelah.

## Teks
- Teks layar tidak mengulang kata yang sedang tampil di subtitle. Label kertas dibuat pas dengan teksnya. Tulisan yang ditempel di benda berada di depan bendanya.
- Angka "0 riwayat" atau klaim ketiadaan membawa batas pencariannya ("di kitab yang dibaca").
- Kutipan Arab mengikuti redaksi dan kitab di bahan riset naskahnya bila ada; tanyakan bahannya sebelum mencari sendiri.
- Komentar warganet: nama akun dan foto profil disamarkan.

## Cara kerja
- Rencana ditulis utuh di chat lebih dulu, persetujuan menyusul.
- Cacat yang bisa dilihat sendiri dibereskan sebelum pratinjau sampai ke pengguna.

## Short bantahan dengan klip asli bersuara
Berlaku ketika naskah menyandingkan pernyataan sebuah lembaga dengan fakta sidang dan memuat penanda `[KLIP: berkas, awal–akhir]`.
- Orang yang diulas terlihat dan terdengar mengucap lewat klip aslinya; narasi tidak memparafrasekan ucapan yang klipnya diputar. Narasi yang hanya menceritakan ulang ucapan terasa seperti karangan narator.
- Durasi total termasuk klip 2–3 menit. Hitung sebelum membangun: panjang mp3 narasi + panjang semua klip + ±0,7 dtk jeda per klip. Bila lewat 3 menit, laporkan ke pengguna sebelum mengerjakan gambar; jangan memangkas klip sendiri.
- Satu tempat baca di layar. Kutipan ucapan klip dan teks narasi tampil bergantian di pelat yang sama; panel lain hanya gambar. Subtitle yang tampil bersama teks animasi membuat penonton bingung karena ada dua teks.
- Sampul detik nol dirancang sesuai judul (bombastis dan layak diklik), tertanam di tiga bingkai pertama, dan sudah terpasang di pratinjau pertama karena pengguna menilainya dari sana.
- Benda yang disebut naskah (uang, palu, mobil, buku undang-undang) memakai footage asli Envato; benda yang digambar kode terbaca kekanak-kanakan. Gambar Kakbah tidak dibelah untuk menggambarkan pembagian kuota; pakai dua kelompok jemaah berdampingan.
- Penanda waktu di naskah adalah perkiraan. Titik potong digeser ke awal dan akhir kalimat yang terdengar, lalu ujung klip didengarkan: klip yang memenggal suku kata terakhir atau memuat ekor kata dari kalimat sebelumnya langsung terdengar cacat. Catat titik potong akhirnya di `klip/sumber.json`.
- Setiap klip dicek sebelum dipasang: potongannya ditranskrip ulang dan penuturnya dicocokkan dengan bingkai gambar. Suara wartawan yang bertanya bukan ucapan pejabat, jadi diberi label penutur sendiri. Teks ucapan di layar ditulis menurut yang terdengar; transkrip mesin dan subtitle tertanam stasiun TV sering memotong ujung pertanyaan, dan kutipan dari berkas putusan bisa berbeda satu kata dari ucapan hakim.
- Whisper pada potongan pendek (±20 dtk) berhalusinasi ("Terima kasih"). Transkripsi ulang memakai jendela ±45 dtk dengan `initial_prompt` dan `condition_on_previous_text=False`.
- Teks, grafis, dan tag nama tertanam stasiun TV dipotong keluar dari jendela klip, dan letaknya diperiksa di tiap potongan karena kamera bisa mendekat di tengah video. Berkas potongan dari media kadang tertutup grafis; versi bersih biasanya ada di video utuhnya.
- Rekaman sidang satu sudut lebar dipotong hanya ke penutur (hakim, ahli, saksi). Wajah pihak lain di meja sebelah dibiarkan di luar bingkai.
- Rekaman sidang berukuran besar yang harus diunduh pengguna diminta di pesan pertama beserta tautannya, lalu semua bagian lain dikerjakan sambil menunggu. Berkasnya dipindahkan (bukan disalin) dari Downloads ke folder kerja dan dibuang sesudah final dirender.
- Sebelum pratinjau: `ffmpeg freezedetect=n=-60dB:d=2.5` untuk gambar beku, dan lembar bingkai dinilai sendiri (wajah yang salah, layar kosong, teks ganda, stok tidak relevan). Lembar bingkai dan cek suara dijalankan terpisah dari render supaya tidak kena batas waktu 10 menit.
