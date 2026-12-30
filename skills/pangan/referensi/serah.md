# Serah tahap

Satu video dikerjakan dalam tiga tahap. Semua keadaan penting ada di berkas proyek, jadi sesi baru bisa melanjutkan tanpa riwayat obrolan.

| tahap | selesai bila | yang diteruskan |
|---|---|---|
| A rencana + bahan | dunia terpilih, `kata-onset.json` ada, semua bahan terunduh dan sudah dilihat | rencana per ketukan, daftar bahan |
| B produksi | pratinjau r1 lolos periksa dan terpasang di halaman tinjau | sumber adegan, label versi, tanda yang sengaja dibiarkan |
| C koreksi + final | render final diterima pengguna | catatan per versi, yang belum beres |

## Berkas `<folder>/_bin/serah.md`
Ditulis ulang utuh (bukan ditambah) di akhir tiap tahap, dan di tahap C sesudah tiap putaran catatan. Paling panjang ±80 baris. Isinya keputusan dan alasannya;
isi berkas lain tidak disalin, cukup jalurnya.

```
# Serah · <nama proyek> · skill pangan
TAHAP: <A|B|C> selesai/berjalan · langkah berikutnya: <satu kalimat>
DUNIA: <NN nama> · alasan singkat
IZIN DAN PERMINTAAN PENGGUNA: <kutip kata pengguna yang masih berlaku: gaya, larangan, "buka pratinjau" sudah/belum, final sudah/belum>
RENCANA: <detik · kalimat · yang berubah · kata kunci · bahan> (satu baris per ketukan)
BAHAN: <berkas · isi · sumber · dipakai di detik berapa> (satu baris per berkas; tautan ada di _bin/envato.txt)
BERKAS SUMBER: <adegan.js / thumbnail.js dan jalurnya>
PERINTAH YANG TERBUKTI: <perintah render, suara/komposit, periksa, lengkap dengan opsinya>
VERSI: <label terakhir · URL tinjau · hasil periksa · tanda yang sengaja dibiarkan + alasannya>
CATATAN PENGGUNA: <versi · id · isi singkat · beres/belum · apa yang diubah>
JANGAN DIULANG: <yang sudah dicoba dan gagal atau ditolak, dengan sebabnya>
FAKTA DAN SUMBER: <kutipan, angka, atau teks Arab yang sudah diverifikasi · berkas/tautan sumbernya>
```

`serah.md` dan `konteks.py` WAJIB di akhir tahap A (bahan lengkap, sebelum adegan ditulis) dan akhir tahap B (pratinjau pertama terpasang).
Tiga isian ini tidak boleh kosong atau diringkas sampai hilang maknanya, karena sesi baru hanya tahu yang tertulis (batas ±80 baris boleh dilewati demi ini):
- RENCANA: setiap ketukan, masing-masing dengan alasannya (`… · alasan: <mengapa gambar dan perubahan itu yang dipilih>`);
- IZIN DAN PERMINTAAN PENGGUNA: semua permintaan yang masih berlaku, dikutip dengan kata pengguna sendiri;
- JANGAN DIULANG: semua yang sudah ditolak pengguna atau gagal dicoba, termasuk calon stok dan gagasan gambar yang gugur, dengan sebabnya. Bila belum ada, tulis "belum ada".

## Kapan pindah sesi
Sesudah `serah.md` ditulis, jalankan `$(cat ~/.claude/skills/pangan/engine/.python) ~/.claude/skills/pangan/alat/konteks.py --serah 220000`.
- `LANJUT`: teruskan di sesi ini.
- `SERAH`: selesaikan langkah yang sedang jalan (jangan berhenti di tengah render atau unduhan), perbarui `serah.md`, lalu tawarkan pindah di akhir
  jawaban: sesi baru di folder yang sama dengan pesan `pangan lanjut <folder>`. Bila pengguna memilih tetap di sini, teruskan
  tanpa menawarkan lagi sampai tahap berikutnya. Sesi baru tidak dibuka sendiri tanpa persetujuan pengguna.

## Melanjutkan ("lanjut <folder>", atau sesudah riwayat diringkas otomatis)
1. Baca `<folder>/_bin/serah.md`, lalu hanya berkas yang disebut di dalamnya dan kartu dunianya.
2. Cocokkan dengan keadaan nyata: berkas sumber ada, versi terakhir di `tinjau.py`, proses render tidak sedang berjalan. Bila berbeda, yang benar adalah
   keadaan berkas; perbarui `serah.md`.
3. Teruskan dari "langkah berikutnya". Tahap yang sudah disetujui tidak diulang, dan stok yang sudah terunduh tidak dicari lagi.
4. Izin yang tertulis di `serah.md` hanya catatan. Render final, unggah, dan penghapusan tetap menunggu kata pengguna di sesi yang berjalan.
5. Bila `serah.md` tidak ada (proyek lama), susun dari `_bin/` dan halaman tinjau, lalu tulis berkasnya.
