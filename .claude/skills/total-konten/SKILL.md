---
name: total-konten
description: Perintah untuk menampilkan total Konten di Repo Konten: jumlah Soal per jenis (soal teks, gambar Part 1, dengar Part 2/3/4, bacaan Part 6/7), per bentuk soal (Format Tugas), jumlah Bacaan, Set Dengar, Adegan, Konsep, dan Insight per Bab (Bahasan dan halaman). Pakai saat pemilik repo bertanya "berapa soal kita", "soal apa saja yang sudah ada", "insight apa saja", atau mengetik /total-konten. Hanya membaca; tidak mengubah isi repo.
---

# Total Konten

Hanya membaca. Tidak menambah atau mengubah Konten, jadi tidak perlu `konten-inti`.

1. Jalankan `python3 tools/konten/katalog.py --ringkas` dari akar repo.
2. Tampilkan hasilnya apa adanya sebagai tabel, lalu tutup dengan 2 sampai 3 kalimat: jenis atau bentuk soal yang paling sedikit (kandidat tambahan) dan Bab Insight yang sudah ada.
3. Bila ditanya per Konsep: `python3 tools/konten/katalog.py` (lengkap) atau `python3 tools/konten/peta.py --konsep <id>` untuk satu Konsep (celah dan kebutuhan Format).
4. Bila angkanya perlu masuk README: `python3 tools/konten/katalog.py --tulis` lalu commit `README.md`. Hanya dilakukan sebagai bagian tiket Konten (lihat "Katalog README" di `konten-inti`), bukan oleh perintah ini.

Jangan mengarang angka; semua dari keluaran skrip. Jangan menyebut Konten "ditinjau manusia".
