# Paket Video Pamitnya Ngantor (untuk Claude)

Isi paket: skill **pangan** (short Pamitnya Ngantor) dan logo Pamitnya Ngantor yang sudah terpasang di dalamnya. Berkas logonya juga ada di folder `logo/`.

## Yang harus sudah ada
- Aplikasi Claude untuk Mac dengan langganan berbayar (tab Code tidak ada di paket gratis)
- Google Chrome
- Homebrew. Bila belum ada, buka Terminal dan jalankan perintah di https://brew.sh/ (kata sandi Mac akan diminta)
- Ruang disk kosong minimal 12 GB

## Memasang (cukup sekali)
1. Di halaman GitHub ini, klik tombol hijau **Code** → **Download ZIP**. Klik dua kali hasil unduhannya, lalu pindahkan foldernya ke Documents.
2. Buka aplikasi Claude, pilih tab **Code**, lalu pilih folder paket ini.
3. Ketik: **pasang paket ini**
4. Izinkan Claude menjalankan `pasang.sh`, lalu tunggu sampai ia melaporkan **SEMUA SIAP**.

## Memperbarui (untuk yang sudah pernah memasang)
1. Selesaikan dulu video yang sedang dikerjakan atau dirender, lalu tutup sesi Claude-nya.
2. Unduh paket ini lagi: tombol hijau **Code** → **Download ZIP**. Klik dua kali hasil unduhannya, lalu pindahkan foldernya ke Documents. Folder paket yang lama boleh dihapus.
3. Buka aplikasi Claude, pilih tab **Code**, lalu pilih folder paket yang **baru**.
4. Ketik: **perbarui paket ini**
5. Tunggu sampai Claude melaporkan **SEMUA SIAP**, lalu mulai sesi baru di folder proyek video.

Yang terjadi pada milik Anda:
- Proyek, musik, dan SFX di `Video-Pamitnya/` tidak disentuh.
- Skill versi lama tidak dihapus. Ia dipindah ke `Video-Pamitnya/cadangan/`.
- Aturan yang sudah dipelajari skill dari catatan Anda dibawa ke versi baru. Bila ada yang tidak bisa digabung otomatis, Claude memberi tahu Anda dan menggabungkannya bersama Anda.
- Python, model Whisper, dan alat lain yang sudah ada tidak diunduh ulang.

Yang baru di versi ini:
- Pratinjau dunia 11–19 dibuat dengan satu perintah, dan rekamannya dibagi menjadi potongan pendek supaya video panjang tidak gagal di tengah jalan.
- Claude menggabungkan langkah yang tidak saling bergantung dan mencari stok lewat satu pembantu saja.
- Stok Envato yang pernah dipakai kini tercatat dengan benar, sehingga tidak diusulkan lagi.

## Menyambungkan Envato
1. Di aplikasi Claude, buka **Settings** → **Connectors**, lalu tambahkan konektor kustom.
2. Isi nama `Envato MCP` dan alamat `https://app.envato.com/api/public/v1/mcp`
3. Klik **Connect**, lalu masuk dengan akun Envato Anda sendiri.

Bila sambungannya gagal, skill tetap bisa dipakai. Claude memberi daftar stok yang dibutuhkan; unduh sendiri dari situs Envato, lalu taruh berkasnya di `_bin/envato/` dalam folder proyek.

## Membuat video pertama
1. Buat folder baru di `Video-Pamitnya/Proyek/` (ada di folder home), lalu masukkan mp3 narasi dan naskahnya (`.txt` atau `.md`).
2. Mulai sesi **baru** di tab Code dan pilih folder itu.
3. Ketik: **pangan, buatkan video dari folder ini**
4. Baca rencana dan daftar stoknya. Bila cocok, ketik: **unduh**
5. Sesudah pratinjau jadi, ketik: **buka pratinjau**. Tulis catatan di halaman itu, tekan **Send Notes**, lalu ketik di Claude: **catatan terkirim**
6. Bila sudah pas, ketik: **final**. Hasilnya ada di folder `Output/`.

Musik ditaruh di `Video-Pamitnya/Pustaka/musik/`, satu folder untuk satu lagu.
## Bila ada masalah
| Gejala | Yang dilakukan |
|---|---|
| Tidak yakin sudah lengkap | buka folder paket ini di tab Code, ketik: **periksa pemasangan paket** |
| Ada baris BELUM | ketik: **pasang paket ini** sekali lagi |
| Claude tidak mengenali "pangan" | mulai sesi baru |
| Claude menawarkan pindah sesi | boleh diterima atau ditolak. Bila diterima, mulai sesi baru di folder yang sama, lalu ketik: **pangan lanjut** |
| Ingin kembali ke versi lama | buka folder paket ini di tab Code, ketik: **kembalikan pangan versi lama dari cadangan** |
| Muncul "menunggu antrean berat" | biarkan, pekerjaan lain sedang berjalan |

Bunyi bawaan paket ini adalah bunyi dasar hasil sintesis. Rekaman dari Envato terdengar lebih baik dan bisa menggantikannya kapan saja.
