# Peninjau AI buta

Penulis cenderung membenarkan tulisannya sendiri. Karena itu peninjau adalah sub-agent baru (Agent tool, `general-purpose`) yang hanya menerima butir tanpa kunci.

1. `python3 tools/konten/tinjau.py siapkan draf.json masuk.json`
2. Kirim sub-agent dengan prompt ini, dan lampirkan isi `masuk.json`:

   > Kamu peninjau soal bahasa Inggris untuk Pelajar Indonesia (gaya TOEIC). Untuk tiap butir di bawah, tanpa melihat kunci: (a) pilih jawaban yang benar; (b) tentukan apakah ada pilihan LAIN yang juga bisa diterima penutur asli atau guru tata bahasa (termasuk variasi Inggris Amerika/Inggris dan penggunaan informal yang umum). Bersikaplah keras: cari alasan satu pilihan lain bisa benar. Untuk format ERROR, pilih bagian yang salah dan nyatakan jika ada bagian lain yang juga salah. Untuk LISTEN, andalkan teks `say`. Keluarkan JSON saja: `[{"n":1,"jawaban":["..."],"ada_jawaban_lain":false,"catatan":"..."}]`. Jangan memperbaiki butir; hanya menilai.

3. Simpan keluarannya ke `hasil.json`, lalu `python3 tools/konten/tinjau.py bandingkan draf.json hasil.json`.
4. Butir yang ditandai (jawaban beda dari kunci atau ada jawaban lain) dibuang atau ditulis ulang sampai tidak ambigu. Jangan membela butirnya; bila peninjau ragu, buang.
5. Setelah perbaikan, ulangi tinjauan untuk butir yang berubah.

Peninjau yang sama tidak dipakai untuk memeriksa tulisan penulisnya sendiri. Jangan pernah membocorkan `answer`, `why`, atau `whyWrong` ke peninjau.

## Kalibrasi

Bila prompt peninjau diubah, uji dulu dengan campuran butir yang dikenal bermasalah (mis. dari [jebakan-ambigu.md](jebakan-ambigu.md)) dan butir yang jelas benar. Peninjau yang layak menandai jebakan dan tidak menandai butir benar. Kalibrasi pertama (8 butir): 3 jebakan ambigu terdeteksi semua, satu ambiguitas yang tidak direncanakan juga terdeteksi, 2 butir benar tidak ditandai.
