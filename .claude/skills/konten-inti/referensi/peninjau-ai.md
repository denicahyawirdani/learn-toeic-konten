# Peninjau AI buta

Penulis cenderung membenarkan tulisannya sendiri. Karena itu peninjau adalah sub-agent baru (Agent tool, `general-purpose`) yang hanya menerima butir tanpa kunci.

1. `python3 tools/konten/tinjau.py siapkan draf.json masuk.json` (tambah `--bahan bahan.json` bila bahannya belum di paket, `--gambar <folder-png>` untuk Part 1). Tiap butir punya `h`: tanda isi butir dan bahannya (Bacaan, Set Dengar, Adegan).
2. Kirim sub-agent dengan prompt ini, dan lampirkan isi `masuk.json`:

   > Kamu peninjau soal bahasa Inggris untuk Pelajar Indonesia (gaya TOEIC). Untuk tiap butir di bawah, tanpa melihat kunci: (a) pilih jawaban yang benar; (b) tentukan apakah ada pilihan LAIN yang juga bisa diterima penutur asli atau guru tata bahasa (termasuk variasi Inggris Amerika/Inggris dan penggunaan informal yang umum). Bersikaplah keras: cari alasan satu pilihan lain bisa benar. Untuk format ERROR, pilih bagian yang salah dan nyatakan jika ada bagian lain yang juga salah. Untuk LISTEN, andalkan teks `say`. Bila butir punya `context` (adegan yang dibaca Pelajar bersama soal), nilai juga: apakah `context` membocorkan jawaban, atau apakah jawaban hanya bisa dipastikan karena `context` memaksanya padahal kalimatnya sendiri menerima pilihan lain? Bila ya, isi `ada_jawaban_lain` true dan jelaskan di `catatan`. Salin `h` tiap butir persis apa adanya; `ada_jawaban_lain` harus true atau false (bukan teks). Keluarkan JSON saja: `[{"n":1,"h":"<salin dari butir>","jawaban":["..."],"ada_jawaban_lain":false,"catatan":"..."}]`. Jangan memperbaiki butir; hanya menilai.

3. Simpan keluarannya ke `hasil.json`, lalu `python3 tools/konten/tinjau.py bandingkan draf.json hasil.json` (dengan `--bahan bahan.json` yang sama seperti di nomor 1). Alat menolak hasil yang `h`-nya tidak cocok dengan butir saat ini ("tinjau ulang"), `ada_jawaban_lain` yang bukan true/false, dan butir berulang. Alat menulis stempel `draf.json.tinjau.json`: hash isi tiap butir yang sejalan beserta isi bahan yang dirujuknya. Dengan `--bahan`, Bacaan, Set Dengar, dan Adegan yang semua Soalnya di draf sejalan dicatat di `bahan.json.tinjau.json`; `bahan.py --tulis` menolak bahan yang tidak tercatat di sana. `tambah.py --tulis` menolak butir yang hash-nya tidak ada di stempel, jadi tinjauan ini tidak bisa dilewati. Pemeriksaan tanpa `--tulis` tetap jalan tanpa stempel.
4. Butir yang ditandai (jawaban beda dari kunci atau ada jawaban lain) dibuang atau ditulis ulang sampai tidak ambigu. Jangan membela butirnya; bila peninjau ragu, buang.
5. Setelah perbaikan, ulangi dari nomor 1 dengan peninjau baru untuk butir yang berubah. Perubahan sekecil apa pun pada butir, atau pada Bacaan, transkrip, atau kisi Adegan yang dirujuknya, membatalkan stempelnya. Kecuali: bila hanya `answer`, `why`, atau `whyWrong` yang berubah (tidak dilihat peninjau, jadi `h` tetap), cukup jalankan `bandingkan` lagi dengan hasil yang sama. `hasil.json` tinjauan ulang cukup berisi butir yang berubah (dengan `n` dari `draf.json` terbaru); butir lain memakai stempel lama. `hasil.json` lama ditolak untuk butir yang sudah diubah. Jangan menulis `hasil.json` atau stempel sendiri: alat tidak bisa membedakannya dari tinjauan sungguhan.

Peninjau yang sama tidak dipakai untuk memeriksa tulisan penulisnya sendiri. Jangan pernah membocorkan `answer`, `why`, atau `whyWrong` ke peninjau.

## Kalibrasi

Bila prompt peninjau diubah, uji dulu dengan campuran butir yang dikenal bermasalah (mis. dari [jebakan-ambigu.md](jebakan-ambigu.md)) dan butir yang jelas benar. Peninjau yang layak menandai jebakan dan tidak menandai butir benar. Kalibrasi pertama (8 butir): 3 jebakan ambigu terdeteksi semua, satu ambiguitas yang tidak direncanakan juga terdeteksi, 2 butir benar tidak ditandai.

Kalibrasi kedua (prompt dengan `h` dan `context`, 8 butir: 5 bersih, 3 ERROR interaksi dua bagian yang sengaja ambigu): 5 butir bersih tidak ditandai (tidak ada alarm palsu dari `context`); 2 dari 3 ambigu ditandai, 1 (`didn't delivered`) lolos. Jadi peninjau tidak boleh dijadikan satu-satunya penjaga untuk ERROR interaksi dua bagian; penulis wajib menghindarinya (lihat jebakan-ambigu.md), peninjau hanya jaring kedua.

## Varian per jenis Konten

Prompt dasar di atas dipakai untuk Soal teks. Untuk jenis lain, tambahkan ini ke prompt (dan tetap tanpa kunci):

- **Bacaan**: butir `masuk.json` memuat `bacaan` (teks). Tambahkan: "Jawab hanya dari teks. Untuk Part 6, nyatakan jika teks dengan jawabanmu tidak koheren, atau jika dua pilihan sama-sama membuat teks wajar. Untuk Part 7, nyatakan jika jawaban tidak bisa dibuktikan dari teks."
- **Dengar (Part 3/4)**: butir memuat `transkrip`. Tambahkan: "Jawab hanya dari transkrip." Untuk Part 2 (hanya `say`): "Pilih tanggapan terbaik; tandai bila dua tanggapan sama-sama bisa menjawab (termasuk menghindar yang sopan)."
- **Adegan (Part 1)**: butir memuat `gambar` (jalur PNG). Tambahkan: "Buka gambar dengan alat baca gambar. Pertama deskripsikan apa yang kamu lihat dalam satu kalimat (di kolom `catatan`, awali dengan `LIHAT:`), lalu pilih pernyataan terbaik. Deskripsinya minimal 20 karakter dan menyebut siapa atau apa yang terlihat. Tandai bila dua pernyataan sama-sama cocok dengan gambar atau objek utama tidak bisa dikenali." Tambahkan juga: "Bila gambar tidak bisa dibuka, tulis `LIHAT: tidak bisa membuka gambar` dan jangan menebak." `bandingkan` menganggap butir tanpa deskripsi `LIHAT:` yang bermakna, atau dengan catatan seperti itu (juga yang mengaku menebak), belum ditinjau. `siapkan` menolak PNG yang tidak ada atau yang bukan render kisi Adegan yang sekarang.
- **Penjelasan (Konsep baru, `ubah_konsep`, Entri Kata)**: tidak ada kunci. Beri semua teks yang akan ditulis (Konsep baru atau `ubah_konsep`: `tujuan`, `contoh`, `ringkas`, `cek`/`hint`, `istilah`, contoh Entri Grammar; Entri Kata: `id`, `use`, `diff`, `ex`) dan prompt: "Kamu guru bahasa Inggris untuk Pelajar Indonesia level pemula-menengah. Baca penjelasan ini. Daftarkan (a) setiap pernyataan yang tidak akurat atau terlalu mutlak (sebutkan pengecualian yang kamu tahu), (b) istilah yang dipakai tanpa dijelaskan, (c) bagian yang akan membingungkan pemula dan kenapa, (d) contoh yang tidak mendukung klaimnya. Keluarkan JSON: `[{"jenis":"akurasi|istilah|bingung|contoh","kutipan":"...","masalah":"..."}]`, atau `[]` bila tidak ada." Semua temuan ditangani; temuan akurasi yang tidak bisa dipastikan dikeluarkan dari teks dan dilaporkan di PR.

## Stempel penjelasan

`bahan.py --tulis` menolak Konsep baru, `ubah_konsep`, dan Entri Kata tanpa stempel ini.

1. Simpan keluaran peninjau penjelasan ke `temuan.json` apa adanya.
2. Perbaiki teksnya. Di tiap temuan tambahkan `"ditangani": true` dan `"tindakan": "<apa yang diubah, atau alasan dipertahankan>"`. Jangan menghapus temuan.
3. Ulangi dengan peninjau baru sampai tidak ada temuan `berat` (aturan `konten-penjelasan`); yang dipakai alat adalah `temuan.json` putaran terakhir.
4. `python3 tools/konten/tinjau.py penjelasan bahan.json temuan.json`. Bila `temuan.json` berisi `[]` atau semua temuannya sudah ditangani, alat menulis hash tiap entri ke `bahan.json.tinjau.json`. Mengubah entri sesudahnya membatalkan stempelnya.

Alat tidak bisa memastikan bahwa `temuan.json` memang berasal dari peninjau atau bahwa tindakannya benar; itu tanggung jawab sesi yang menjalankannya, dan manusia melihat jumlahnya di PR.
