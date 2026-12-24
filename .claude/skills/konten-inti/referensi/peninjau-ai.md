# Peninjau AI buta

Penulis cenderung membenarkan tulisannya sendiri. Karena itu peninjau adalah sub-agent baru (Agent tool, `general-purpose`) yang hanya menerima butir tanpa kunci.

1. `python3 tools/konten/tinjau.py siapkan draf.json masuk.json`
2. Kirim sub-agent dengan prompt ini, dan lampirkan isi `masuk.json`:

   > Kamu peninjau soal bahasa Inggris untuk Pelajar Indonesia (gaya TOEIC). Untuk tiap butir di bawah, tanpa melihat kunci: (a) pilih jawaban yang benar; (b) tentukan apakah ada pilihan LAIN yang juga bisa diterima penutur asli atau guru tata bahasa (termasuk variasi Inggris Amerika/Inggris dan penggunaan informal yang umum). Bersikaplah keras: cari alasan satu pilihan lain bisa benar. Untuk format ERROR, pilih bagian yang salah dan nyatakan jika ada bagian lain yang juga salah. Untuk LISTEN, andalkan teks `say`. Keluarkan JSON saja: `[{"n":1,"jawaban":["..."],"ada_jawaban_lain":false,"catatan":"..."}]`. Jangan memperbaiki butir; hanya menilai.

3. Simpan keluarannya ke `hasil.json`, lalu `python3 tools/konten/tinjau.py bandingkan draf.json hasil.json`. Alat menulis stempel `draf.json.tinjau.json`: hash isi tiap butir yang sejalan. `tambah.py --tulis` menolak butir yang hash-nya tidak ada di stempel, jadi tinjauan ini tidak bisa dilewati. Pemeriksaan tanpa `--tulis` tetap jalan tanpa stempel.
4. Butir yang ditandai (jawaban beda dari kunci atau ada jawaban lain) dibuang atau ditulis ulang sampai tidak ambigu. Jangan membela butirnya; bila peninjau ragu, buang.
5. Setelah perbaikan, ulangi dari nomor 1 dengan peninjau baru untuk butir yang berubah. Perubahan sekecil apa pun membatalkan stempel butir itu. `hasil.json` tinjauan ulang cukup berisi butir yang berubah (dengan `n` dari `draf.json` terbaru); butir lain memakai stempel lama. Jangan memakai `hasil.json` lama untuk butir yang sudah diubah, dan jangan menulis `hasil.json` atau stempel sendiri: alat tidak bisa membedakannya dari tinjauan sungguhan.

Peninjau yang sama tidak dipakai untuk memeriksa tulisan penulisnya sendiri. Jangan pernah membocorkan `answer`, `why`, atau `whyWrong` ke peninjau.

## Kalibrasi

Bila prompt peninjau diubah, uji dulu dengan campuran butir yang dikenal bermasalah (mis. dari [jebakan-ambigu.md](jebakan-ambigu.md)) dan butir yang jelas benar. Peninjau yang layak menandai jebakan dan tidak menandai butir benar. Kalibrasi pertama (8 butir): 3 jebakan ambigu terdeteksi semua, satu ambiguitas yang tidak direncanakan juga terdeteksi, 2 butir benar tidak ditandai.

## Varian per jenis Konten

Prompt dasar di atas dipakai untuk Soal teks. Untuk jenis lain, tambahkan ini ke prompt (dan tetap tanpa kunci):

- **Bacaan**: butir `masuk.json` memuat `bacaan` (teks). Tambahkan: "Jawab hanya dari teks. Untuk Part 6, nyatakan jika teks dengan jawabanmu tidak koheren, atau jika dua pilihan sama-sama membuat teks wajar. Untuk Part 7, nyatakan jika jawaban tidak bisa dibuktikan dari teks."
- **Dengar (Part 3/4)**: butir memuat `transkrip`. Tambahkan: "Jawab hanya dari transkrip." Untuk Part 2 (hanya `say`): "Pilih tanggapan terbaik; tandai bila dua tanggapan sama-sama bisa menjawab (termasuk menghindar yang sopan)."
- **Adegan (Part 1)**: butir memuat `gambar` (jalur PNG). Tambahkan: "Buka gambar dengan alat baca gambar. Pertama deskripsikan apa yang kamu lihat dalam satu kalimat (di kolom `catatan`, awali dengan `LIHAT:`), lalu pilih pernyataan terbaik. Tandai bila dua pernyataan sama-sama cocok dengan gambar atau objek utama tidak bisa dikenali." Tambahkan juga: "Bila gambar tidak bisa dibuka, tulis `LIHAT: tidak bisa membuka gambar` dan jangan menebak." `bandingkan` menganggap butir dengan catatan seperti itu (atau yang mengaku menebak) belum ditinjau.
- **Penjelasan (tujuan, ringkas, contoh)**: tidak ada kunci. Beri teks penjelasan dan prompt: "Kamu guru bahasa Inggris untuk Pelajar Indonesia level pemula-menengah. Baca penjelasan ini. Daftarkan (a) setiap pernyataan yang tidak akurat atau terlalu mutlak (sebutkan pengecualian yang kamu tahu), (b) istilah yang dipakai tanpa dijelaskan, (c) bagian yang akan membingungkan pemula dan kenapa, (d) contoh yang tidak mendukung klaimnya. Keluarkan JSON: `[{"jenis":"akurasi|istilah|bingung|contoh","kutipan":"...","masalah":"..."}]`, atau `[]` bila tidak ada." Semua temuan ditangani; temuan akurasi yang tidak bisa dipastikan dikeluarkan dari teks dan dilaporkan di PR.
