---
name: konten-adegan
description: Dipakai bersama konten-inti saat AI membuat Adegan baru (gambar kisi warna 32x20) beserta Soal gambar (Part 1) dan audionya. Tidak untuk Soal dengar tanpa gambar.
---

# Konten adegan (gambar Part 1)

Ikuti alur `konten-inti`. Satu tiket ≤ 3 Adegan, tiap Adegan punya satu Set Dengar Part 1 dan 1 sampai 2 Soal. Alat: `bahan.py` (Adegan dan Set Dengar), `adegan.py` (render PNG), `tambah.py`, `audio.sh`.

## Acuan (langkah 1 `konten-inti`)
Render Adegan lama (`python3 tools/konten/adegan.py render packs/core.json <folder>`) dan **lihat PNG-nya** (Read pada berkas gambar). Tiru gaya: kisi 32 kolom x 20 baris, latar `.`, satu garis lantai di baris terbawah, 1 sampai 3 objek atau orang berwarna datar tanpa detail wajah.

## Menggambar dan menulis draf (langkah 3)
- `id` `scene:<slug>`, `w` 32, `h` 20, `palette` (huruf ke `#rrggbb`), `rows` 20 string x 32 karakter (`.` = kosong; karakter lain harus ada di palette).
- Gambar sederhana, tindakan harus **terlihat**: "membawa kotak" berarti kotak menempel di tangan; "duduk di kursi" berarti ada kursi. Jangan menggambar yang tidak bisa dibedakan dalam 32x20 (teks, ekspresi, benda kecil).
- `alt` (Indonesia): satu atau dua kalimat yang menjelaskan isi gambar secara objektif (warna, jumlah, posisi).
- Set Dengar: `{"id":"l1:<slug>","part":1,"scene":"scene:<slug>","lines":[]}`.
- Soal (via `tambah.py`, `listen` = id Set Dengar, tanpa `context`): `prompt` `Look at the picture. Which statement best describes it? (Lihat gambar. Pernyataan mana yang paling tepat?)`, 4 pernyataan Inggris pendek (dibacakan, jadi tanpa angka/simbol). Kunci benar dan tunggal; tiap pengecoh **terlihat salah di gambar** (benda lain, jumlah lain, tindakan lain), bukan sekadar tidak disebut. `whyWrong` menunjuk unsur yang terlihat atau tidak ada.

## Memeriksa dengan mata (langkah 4)
1. `python3 tools/konten/bahan.py bahan.json` (ukuran, palette, rows, id).
2. Render: `python3 tools/konten/adegan.py render bahan.json png/` lalu **lihat tiap PNG sendiri**. Bila hasil tidak mirip yang kamu maksud, ubah `rows` dan ulangi. Jangan lanjut dengan gambar yang kamu ragukan.
3. `tambah.py draf.json --bahan bahan.json`.

## Peninjau buta (langkah 5)
`python3 tools/konten/tinjau.py siapkan draf.json masuk.json --bahan bahan.json --gambar png/`. Peninjau membuka PNG dengan alat baca gambar (tanpa melihat `alt` atau kunci), mendeskripsikan apa yang ia lihat, lalu memilih pernyataan terbaik. Sebuah Adegan dibuang atau digambar ulang bila peninjau tidak mengenali objek utamanya atau memilih pernyataan selain kunci. Lihat catatan Adegan di [peninjau-ai.md](../konten-inti/referensi/peninjau-ai.md). Jalankan `bandingkan draf.json hasil.json --bahan bahan.json` supaya bahannya ikut distempel; tanpa itu `bahan.py --tulis` menolak.

## Menulis dan audio (langkah 6 dan 7)
`bahan.py bahan.json --tulis`, `tambah.py draf.json --tulis` (tanpa `--bahan`), lalu audio (`tools/konten/audio.sh`; pernyataan pilihan dibacakan sebagai Narrator) dan `periksa.sh --audio`. Lihat aturan audio di `konten-dengar`.
