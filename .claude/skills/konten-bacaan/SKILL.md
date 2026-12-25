---
name: konten-bacaan
description: Dipakai bersama konten-inti saat AI membuat Bacaan baru (teks surel, memo, pengumuman, iklan, dan sejenisnya, Part 6 atau Part 7) beserta Soalnya. Tidak untuk Soal teks mandiri atau Set Dengar.
---

# Konten bacaan

Ikuti alur `konten-inti`. Satu tiket ≤ 3 Bacaan lengkap (teks dan semua Soalnya). Alat: `tools/konten/bahan.py` (Bacaan) lalu `tools/konten/tambah.py` (Soal; `--bahan` hanya untuk memeriksa sebelum Bacaan ditulis).

## Langkah 1: acuan
Baca tiga Bacaan lama dengan `part` yang sama di `packs/core.json` (utamakan `kind` yang sama; bila kurang dari tiga, ambil `kind` terdekat) beserta Soalnya (`reading` = id Bacaan). Tiru bentuk dan kedalaman, bukan kalimatnya.

## Langkah 3: draf

**Teks (`readings`)**: tulis sendiri dari nol, tidak menyalin sumber mana pun (lihat [lisensi](../konten-inti/referensi/lisensi.md)). Bahasa Inggris bisnis yang wajar dengan nama, tanggal, dan angka yang konsisten. `id` `r6:<slug>` atau `r7:<slug>`; `title` Indonesia singkat berformat "Email: pengiriman kursi tertunda"; `kind` seperti Bacaan lama; `text` memakai `\n` untuk baris baru.

**Part 6** (80 sampai 130 kata, tepat 4 kosong `[1]` sampai `[4]` berurutan):
- Satu Soal per kosong, tepat 4 Soal. `prompt` persis `Choose the best answer for [n].`, 4 pilihan.
- Campur jenis: sedikitnya satu tata bahasa (kala, bentuk kata, kata depan, kata sambung), satu kosakata, dan, bila wajar, satu kalimat yang melengkapi alur. `concept` tiap Soal adalah Konsep yang diuji.
- Kosong harus bisa dijawab dari teks sekitarnya. Pilihan salah harus salah karena aturan atau konteks yang bisa dijelaskan di `whyWrong`.

**Part 7** (teks 80 sampai 200 kata, 2 sampai 4 Soal): jenis pertanyaan campur: gagasan utama, detail, inferensi, arti kata dalam konteks, dan satu "NOT". `prompt` berbahasa Inggris; jawaban **harus bisa dibuktikan dari teks**, `whyWrong` mengutip bagian teks yang menyingkirkan pilihan itu. Dilarang mengandalkan pengetahuan di luar teks.

**Semua Soal**: `reading` = id Bacaan, `concept` ada, `context` tidak dipakai (Soal yang merujuk Bacaan tidak memilikinya), dan aturan `konten-soal` untuk `why`, `whyWrong`, dan kunci tunggal (pakai [jebakan ambigu](../konten-inti/referensi/jebakan-ambigu.md)).

## Langkah 4 dan 5
- `python3 tools/konten/bahan.py bahan.json` lalu `python3 tools/konten/tambah.py draf.json --bahan bahan.json`.
- Peninjau: `tinjau.py siapkan draf.json masuk.json --bahan bahan.json`. Peninjau menerima teks Bacaan bersama Soal (tanpa kunci); lihat catatan Bacaan di [peninjau-ai.md](../konten-inti/referensi/peninjau-ai.md). Jalankan `bandingkan draf.json hasil.json --bahan bahan.json` supaya bahannya ikut distempel; tanpa itu `bahan.py --tulis` menolak.

## Langkah 6 dan 7
Tulis dulu `bahan.py bahan.json --tulis`, lalu `tambah.py draf.json --tulis` tanpa `--bahan`. Sumber luar dicatat lewat kunci `credits` di `bahan.json`. `periksa.sh` (lewat `lengkap.py`) menolak Part 6 yang kosongnya tidak semua punya Soal.
