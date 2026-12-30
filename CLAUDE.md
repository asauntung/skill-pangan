# Paket Video Pamitnya Ngantor

Folder ini memasang skill video `pangan` ke `~/.claude/skills/` di Mac Apple Silicon. Pemakainya seorang editor video yang tidak terbiasa dengan Terminal, jadi jelaskan setiap langkah dengan kalimat biasa dan kerjakan sendiri semua yang bisa dikerjakan.

## Bila diminta "pasang paket ini"

1. Sampaikan bahwa pemasangan pertama mengunduh sekitar 3–4 GB, lalu jalankan `bash pasang.sh > pasang.log 2>&1` di latar belakang. Unduhannya bisa lebih lama dari batas waktu perintah biasa, dan beberapa menit tanpa keluaran itu wajar.
2. Bila skrip berhenti, baca akhir `pasang.log`. Baris BERHENTI menyebut apa yang kurang. Homebrew meminta kata sandi Mac, jadi tunjukkan perintahnya dan biarkan editor memasangnya sendiri di Terminal.
3. Setelah perbaikan, jalankan ulang skrip yang sama. Bagian yang sudah terpasang dilewati.
4. Pemasangan berhasil bila `bash periksa.sh` mencetak SEMUA SIAP. Jangan menyatakan selesai sebelum itu.
5. Tutup dengan dua langkah yang harus dilakukan editor: menyambungkan Envato (README.md, bagian "Menyambungkan Envato") dan memulai sesi baru di folder proyek video, karena skill baru dikenali di sesi baru.

## Bila diminta "perbarui paket ini"

Jalankan langkah yang sama dengan pemasangan. Unduhan besar yang sudah ada dilewati. Sesudah skrip selesai, baca `pasang.log` dan bereskan tiga hal ini:

- **Baris "aturan dibawa"**: sebutkan ke editor bahwa aturan yang sudah dipelajari skill ikut pindah, dan berapa berkas.
- **Baris "PERLU DIGABUNG"**: daftarnya ada di `~/Video-Pamitnya/cadangan/PERLU-DIGABUNG.md`. Bandingkan tiap berkas dengan `diff` antara versi di cadangan dan versi terpasang. Pindahkan aturan yang ditambahkan editor ke berkas barunya, dan pertahankan cara kerja versi baru. Perubahan pada kode mesin tidak disalin: jelaskan ke editor apa bedanya, lalu tanyakan. Sesudah semuanya beres, pindahkan `PERLU-DIGABUNG.md` ke folder cadangan versi itu dan laporkan apa yang digabung.
- **Baris "SUBAGEN LAMA"**: subagen itu berasal dari percobaan yang dibatalkan. Tawarkan memindahkannya ke cadangan, dan jalankan `bash pasang.sh --pindah-agen` hanya sesudah editor setuju.

Isi `~/Video-Pamitnya/` selain folder `cadangan/` adalah milik editor dan tidak diubah.

## Bila diminta "kembalikan pangan versi lama dari cadangan"

Tunjukkan folder yang ada di `~/Video-Pamitnya/cadangan/` beserta tanggalnya dan minta editor memilih. Pindahkan skill yang terpasang ke folder cadangan baru, lalu salin `pangan` dari cadangan pilihannya ke `~/.claude/skills/`.

## Bila diminta "periksa pemasangan paket"

Jalankan `bash periksa.sh`, lalu jelaskan setiap baris BELUM beserta cara membereskannya.

## Batas

Bila `pasang.sh` tetap gagal pada langkah yang sama setelah diulang sekali, berhenti dan berikan editor 30 baris terakhir `pasang.log` untuk diteruskan ke pemilik paket. Mengubah skrip atau memasang alat pengganti membuat Mac editor berbeda dari yang sudah diuji.

## Bila pemilik paket meminta skill ini diubah

- Setiap perubahan pada `skills/pangan/` disertai kenaikan `VERSI` di `pasang.sh` dan nomor versi di `periksa.sh`, karena versi yang sama tidak ditimpa di Mac editor. Perubahan pada empat skill pendukung menaikkan `VERSI_LAIN`.
- Sebelum menaikkan versi, simpan sidik versi yang sudah dibagikan ke `asal/<versi>.sha256` (baris `sha256  jalur-dari-skills/pangan`). Tanpa itu, `gabung-aturan.sh` tidak bisa membedakan aturan milik editor dari isi bawaan.
