---
name: konten-dengar
description: Dipakai bersama konten-inti saat AI membuat Soal dengar baru dan audionya, yaitu tanya-jawab (Part 2), percakapan (Part 3), dan monolog (Part 4). Tidak untuk Soal gambar (konten-adegan) atau Soal teks.
---

# Konten dengar

Ikuti alur `konten-inti`. Satu tiket ≤ 25 Soal dengar. Alat: `tambah.py` (Part 2 dan Soal Part 3/4), `bahan.py` (Set Dengar Part 3/4), `audio.sh` (audio), `periksa.sh --audio`.

## Aturan teks yang dibacakan (TTS)
Semua `say`, `lines[].text`, serta pilihan jawaban Part 1 dan Part 2 dibacakan mesin (pilihan Part 3 dan 4 hanya tampil sebagai teks, jadi boleh memakai angka). Karena itu: tulis angka, jam, dan uang dengan kata (`eleven forty-five`, `ten dollars`); tanpa simbol `$ % & / @ #` (alat menolaknya); kalimat pendek dan lisan; hindari singkatan yang ambigu dan nama yang sulit dilafalkan. Pakai `Man`/`Woman`/`Speaker`.

## Part 2: tanya-jawab (Soal `LISTEN` dengan `say`)
- `concept` = Konsep yang diuji (mis. `simplepresent` untuk Does/Do, `past` untuk Did, `modals` untuk Would); bila tidak menguji tata bahasa tertentu pakai `paraphrase`. `context` wajib untuk Part 2.
- `say` = satu pertanyaan atau ajakan; `options` = tiga tanggapan (kunci satu). `prompt` persis `Listen and choose the best response. (Dengarkan lalu pilih tanggapan yang paling tepat.)`, `part` 2.
- Beragam pola: Wh-question, yes/no, tag/usul, tawaran, pernyataan. Kunci boleh tidak langsung (khas TOEIC).
- Pengecoh harus jelas **tidak** menjawab: salah jenis jawaban (Where dijawab jam), salah kala atau subjek (Does dijawab "Yes, he did"), atau mengulang kata kunci tanpa menjawab. Jangan buat pengecoh yang bisa dibaca sebagai jawaban sopan atau menghindar.
- Pasangan pembeda bunyi (`don't`/`doesn't`/`didn't`) boleh dibuat dengan `prompt` `Dengarkan, lalu pilih kalimat yang kamu dengar.`; pilihannya hampir sama, hanya satu yang persis `say`.

## Part 3 dan 4: Set Dengar
- Part 3: `lines` 4 sampai 8 baris bergantian `Man`/`Woman`, id `l3:<slug>`. Part 4: satu baris `Speaker` (monolog 50 sampai 90 kata: pengumuman, pesan suara, iklan), id `l4:<slug>`. `scene` null.
- Tiap Set Dengar punya 3 Soal (minimal 2): `listen` = id, tanpa `context`, jawabannya **bisa dibuktikan dari transkrip**, `whyWrong` mengutip bagian yang menyingkirkan pilihan. Soal berbahasa Inggris dengan 4 pilihan. Variasi: tujuan, detail, inferensi, tindakan berikutnya.
- Tulis Set Dengar lewat `bahan.py --tulis` (kunci `listens`) sebelum Soalnya; `tambah.py --tulis` lalu jalan tanpa `--bahan`. Sumber luar dicatat lewat kunci `credits` di `bahan.json`.

## Audio (langkah 7 tambahan)
Setelah `--tulis`: `tools/konten/audio.sh` (mengekstrak klip lama, hanya membuat klip baru; butuh unduh model dari github.com, pip, dan ffmpeg). Lalu `tools/konten/periksa.sh --audio`. Bila unduhan atau pip diblokir jaringan, berhenti dan laporkan. Jangan melewati audio dan jangan mengedit `audio.bin` dengan tangan. `packs/audio.bin` ikut di-commit; sebutkan di ringkasan PR bahwa berkas itu dibangun ulang.

## Peninjau (langkah 5)
Peninjau menerima transkrip dan pertanyaan (tanpa kunci). Untuk Part 2, ia memilih tanggapan terbaik dan menandai bila dua tanggapan sama-sama masuk akal. Lihat [peninjau-ai.md](../konten-inti/referensi/peninjau-ai.md). Jalankan `bandingkan draf.json hasil.json --bahan bahan.json` supaya bahannya ikut distempel; tanpa itu `bahan.py --tulis` menolak.
