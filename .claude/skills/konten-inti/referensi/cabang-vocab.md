# Cabang Vocab: apa yang dibaca app, apa yang kamu tulis

Cabang Vocab di tab Belajar **tidak punya soal tertulis**. Soal, Paket Kata, dan alasannya dihitung app dari data Paket Konten yang sudah kamu buat. Jadi menambah kosakata tidak butuh mengubah app: cukup lengkapi data di bawah ini lewat alur konten biasa (ADR-0004: analisis ditulis dan diperiksa lebih dulu, tanpa AI saat berjalan).

| Paket (otomatis) | Muncul bila | Soal yang dihasilkan | Data yang dipakai |
|---|---|---|---|
| Pilih kata yang tepat, per Kelompok Pembeda (`pembeda:<id>`) | Kelompok Pembeda punya ≥2 kata | Kalimat contoh dikosongkan, pilih kata; setelah menjawab tampil arti, nuansa, formalitas tiap kata | `contrasts`: `words[].w, meaning, nuance, formality, ex` |
| Pilih kata yang tepat, per kelompok Kamus (`kelompok:<g>`) | ≥2 entri Kamus berbagi `group` yang bukan id Kelompok Pembeda | Sama, alasannya hanya arti tiap kata | Kamus: `group`, `ex`, `id` |
| Bentuk kata (`bentuk:<cls>`) | ≥2 kata ber-Bentuk Kata untuk Kelas Kata itu | Pilih bentuk yang benar di kalimat (mis. knife → knives) | `forms`: `forms[].key, form, ex` |
| Arti dan pemakaian kata (`arti:<cls>`) | ≥4 entri Kamus berkelas itu | Terjemahan Inggris → Indonesia, pengecoh dari kelas sama | Kamus: `id`, `cls` |

## Yang harus kamu jaga

- **Kamus**: tiap entri wajib `cls` dan arti (`id`) ringkas. Dua kata sekelas jangan punya arti yang sama persis, karena app membuang pengecoh yang berarti sama dengan jawaban, tetapi arti yang hanya mirip masih bisa membingungkan.
- **Kalimat contoh**: harus memuat kata atau bentuk turunannya; kalau tidak, soal isian untuk kata itu dilewati.
- **Bentuk Kata**: tiap bentuk perlu `ex` (kalimat Inggris, terjemahan). Bentuk tanpa contoh tidak menjadi soal.
- **Kelompok Pembeda**: ini satu-satunya sumber alasan "kenapa pakai kata ini". Makin banyak kelompok ber-`nuance` dan `formality` yang jelas, makin berguna Cabang Vocab. Kata di grup Kamus biasa tidak mendapat penjelasan nuansa.
- Kemajuan tiap kata (Kata Dikuasai) disimpan per kata di perangkat Pelajar. **Jangan mengubah ejaan kata (`w`) yang sudah dirilis**; itu kunci kemajuan.
- Cabang Vocab tidak menyentuh Level maupun Penguasaan Konsep, jadi menambah kata tidak mengubah hitungan Konsep.

## Konsep `vocab_*`, `paraphrase`, `collocations`, `wordfamily`

Tetap Konsep di cabang Konsep (Pelajaran, Soal, Ringkasan). Hanya jalur latihan kata massal yang ada di cabang Vocab.

## Pembuktian

Tes `VocabPathTest.kontrakKontenDinamisKataBentukDanKelompokBaruMuncul` di repo app menambah kata, Bentuk Kata, dan kelompok ke paket dan memastikan paket baru muncul tanpa kode baru.
