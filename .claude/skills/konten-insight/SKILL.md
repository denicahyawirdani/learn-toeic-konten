---
name: konten-insight
description: Dipakai bersama konten-inti saat AI menulis atau memperbaiki Insight, yaitu buku ajar baca-saja di tab Belajar (Bab, Bahasan, halaman bertahap): apa itu kelas kata, setiap tense, struktur kalimat, cara membaca kalimat panjang, dengan contoh dua bahasa. Menulis ke packs/insight.json. Tidak untuk Soal (konten-soal), Pelajaran sebuah Konsep (konten-penjelasan), atau Kamus.
---

# Konten Insight (buku ajar baca-saja)

Ikuti alur `konten-inti`; skill ini mengisi langkah menulis dan memeriksa. Satu tiket = satu Bab baru, atau 1 sampai 5 Bahasan. Insight **mengajar, tidak menilai**: tanpa Soal, tanpa cek paham, tanpa nilai. Kontrak data dan batas: [referensi/insight.md](referensi/insight.md). Cara menjelaskan: [metode-penjelasan](../konten-inti/referensi/metode-penjelasan.md) (berlaku penuh, termasuk dilarang V1/V2/V3 tanpa penjelasan, dan di Insight dilarang sama sekali; validator menolaknya).

Insight berbeda dari Pelajaran sebuah Konsep: Pelajaran ringkas dan hidup di dalam alur latihan; Insight adalah buku yang runtut dari nol, boleh panjang, satu ide per halaman.

## Langkah

1. **Peta.** Baca `packs/insight.json` (Bab dan Bahasan yang sudah ada) dan daftar Konsep di `packs/core.json`. Pilih Bahasan yang belum ada dari kurikulum di [referensi/insight.md](referensi/insight.md). Jangan menulis ulang Bahasan yang sudah ada kecuali tiketnya meminta.
2. **Rancang halaman.** Satu Bahasan = 3 sampai 8 halaman. Urutan yang baik: (1) apa itu, dengan dua kalimat pembanding; (2) cara bekerjanya; (3) pola dan contoh; (4) jebakan umum bagi Pelajar Indonesia; (5) ringkasan. Satu ide per halaman.
3. **Tulis** langsung ke `packs/insight.json` (pertahankan urutan Bab). Contoh dua bahasa dengan `note` yang menjelaskan apa yang terjadi. Tandai bagian kalimat lewat `marks` bila contohnya tentang struktur. Isi `practice` bila ada Konsep latihannya (id harus ada di `core.json`) dan `parts` bila membantu Part TOEIC tertentu.
4. **Periksa mesin.** `tools/content-tool/bin/content-tool validate packs/*.json` sampai tidak ada MASALAH. Validator memeriksa judul dua bahasa, tanda ada di kalimat, peran dikenal, tautan Konsep, id unik, dan tanpa V1/V2/V3.
5. **Tinjau buta.** Wajib sub-agent baru yang hanya melihat halaman (tanpa catatan Anda) dan berperan sebagai Pelajar yang belum tahu: apakah tiap halaman paham tanpa istilah yang belum dijelaskan, apakah ada kalimat Inggris yang salah atau terjemahan yang meleset, apakah ada klaim yang terlalu mutlak ("selalu") padahal punya pengecualian. Perbaiki semua temuan, lalu ulangi langkah 4. Cara menjalankan sub-agent: [peninjau-ai](../konten-inti/referensi/peninjau-ai.md).
6. **Katalog.** `python3 tools/konten/katalog.py --tulis`; ikutkan `README.md`.
7. **Commit** di branch `claude/insight-<topik>-<angka>`; klaim hanya yang benar ("Dibuat dan ditinjau AI" bila langkah 5 selesai). Buka PR dengan ringkasan standar dari [ringkasan-pr](../konten-inti/referensi/ringkasan-pr.md), akhiri komentar GitHub dengan "— Claude Code". Berhenti di sini; rilis dilakukan manusia lewat workflow rilis.

## Menulis banyak Bahasan sekaligus (alur yang terbukti)

Satu Bab penuh (4 sampai 5 Bahasan, 30 sampai 40 halaman) terlalu besar untuk satu penulis. Alur yang dipakai untuk mengisi 5 Bab, 39 Bahasan, 305 halaman:

1. **Tetapkan kerangka dulu**: id dan judul Bab, id dan judul Bahasan, urutan, dan Konsep `practice` yang direncanakan. Id Bab tetap; judul Bab boleh diubah ("Tense (verb tenses)" jadi "Kala kata kerja (tense)": judul Bab tetap `Indonesia (English)` seperti Bahasan).
2. **Satu penulis per 4 sampai 5 Bahasan**, paralel, masing-masing menulis fragmen `review/insight/tN/bab.json` berbentuk `{"insight":[{Bab dengan hanya Bahasannya}]}`. Penulis tidak menyentuh `packs/`, tidak memakai folder scratchpad bersama, dan tidak menjalankan `validate` ke `packs/`. Beri tiap penulis konvensi di bawah.
3. **Peninjau buta per fragmen**, sub-agent baru yang hanya membaca `tN/bab.json` (bukan catatan penulis, bukan `tinjau*.md` sebelumnya) dan menulis `tN/tinjau.md` (putaran berikutnya `tinjau-2.md`, `tinjau-3.md`, ...) dengan temuan WAJIB atau SARAN dan satu baris `VERDIK: LOLOS` atau `VERDIK: PERLU PERBAIKAN`. Peninjau tidak mengedit berkas. Peninjau dijalankan oleh sesi tingkat atas (sub-agent tidak punya alat Agent).
4. **Penulis yang sama memperbaiki** (kirim jalur `tinjau.md` lewat SendMessage; penulis sudah paham konteks). Terapkan semua WAJIB dan SARAN yang murah dan aman. Tolak saran yang melanggar aturan buku (mis. peninjau meminta daftar V1/V2/V3). Halaman yang tak bisa dipecah karena Bahasan sudah 8 halaman: biarkan dan catat.
5. **Putaran berikutnya memakai peninjau baru** (bukan yang sama; yang sama sudah terbiasa). Biasanya 3 sampai 4 putaran. Berhenti bila putaran terakhir tanpa WAJIB. Perbaikan WAJIB di putaran terakhir yang diterapkan tanpa tinjau ulang penuh disebut jujur di PR.
6. **Gabung** fragmen ke `packs/insight.json` dengan skrip: Bab berid sama digabung, urut Bab dari kerangka, `json.dump(ensure_ascii=False, indent=2)` + newline. Jalankan `validate packs/*.json`, periksa semua `marks.text` ada di `en`, dan cari `V1|V2|V3`.
7. Jalankan `python3 tools/konten/katalog.py --tulis` dan ikutkan `README.md` (katalog Insight dan jumlah halaman tampil di sana).

## Konvensi buku (supaya semua Bab seragam)

- **Istilah dua bahasa pada pemakaian pertama**, termasuk label peran `marks` (objek (object), pelengkap (complement), keterangan (adverbial), pewatas (modifier), penghubung (connector)): jelaskan label sebelum contoh yang memakainya. Istilah yang dipakai berulang (jamak (plural), kata kerja bantu (auxiliary verb), kata kerja utama (main verb)) diberi padanan di tiap Bahasan saat pertama muncul.
- **`marks`**: urutan mengikuti urutan kata di `en`. Tandai frasa nomina utuh ("The careful driver" = `s`), jangan artikel atau angka sendirian. Tempat atau waktu sesudah am/is/are = `a` (pola S-V-A; jelaskan bahwa bagian itu tidak bisa dilepas begitu saja); keadaan (`on sale`, `out of order`, `on leave`) = `c`. There is/are: `There` = `s` (pengisi) dan bendanya yang dibicarakan juga `s`, dengan penjelasan di `body`.
- **Bentuk salah** hanya di `body` atau `note` dengan tanda "Keliru", tidak pernah di `examples`; semua `en` di `examples` benar.
- **Tanpa deretan bentuk kata kerja** seperti send, sent, sent walau dalam kalimat; tunjukkan beda bentuk lewat dua kalimat contoh. V1/V2/V3 juga ditolak validator.
- **Terjemahan**: "akan sedang" dan "akan sudah" tidak alami (jelaskan bahwa Indonesia tidak membedakannya, pakai "saat itu dia sedang ..."). `by` = "menjelang/paling lambat", bukan "pada". "Surel", bukan "e-mail", sesuai `GLOSSARY.md`.
- **Klaim** yang punya pengecualian ditulis "umumnya" atau "biasanya" (kata kerja X selalu butuh objek, `while` selalu diikuti klausa, "tidak punya subjek dan predikat" untuk frasa). Aturan ejaan (menggandakan huruf akhir, buang `e`) dibatasi ke kasus yang benar dan sebut pengecualiannya.
- **Satu gagasan per halaman**; Bahasan 7 sampai 8 halaman (batas 8). Bila temuan meminta memecah halaman tapi sudah 8, gabung atau pangkas halaman lain.

## `practice` dan keterbatasan validator

Validator content-tool memeriksa `practice` hanya terhadap Konsep di **berkas yang sama**. Karena `insight.json` tidak berisi Konsep, `practice` apa pun ditolak oleh `validate` dan `build` (pesan "Konsep latihan tak dikenal"), walau id-nya ada di `core.json`. Selama itu belum diperbaiki di repo app (periksa terhadap gabungan semua paket, bangun ulang content-tool; `tools/content-tool` tidak boleh diubah di sini), **kosongkan `practice`** di `packs/insight.json` dan simpan rencananya di `review/insight/practice-rencana.json` (`{"practice": {"<id Bahasan>": "<id Konsep>"}}`). Setelah validator diperbaiki, isi `practice` dari rencana itu. `parts` tidak terpengaruh.

## Batas pemakaian dan agen yang terputus

Bila agen gagal dengan "weekly limit" atau "5-hour limit" (HTTP 429), pekerjaannya tersimpan. Jangan memulai agen baru untuk hal yang sama: tunggu limit pulih, lalu `SendMessage` ke agen itu (ia melanjutkan dari transkripnya) dan minta ia memeriksa dulu apa yang sudah ia ubah. Peninjau yang terputus tidak meninggalkan hasil yang bisa dipakai kecuali `tinjau*.md` selesai berakhir `VERDIK:`; jalankan peninjau baru.

## Aturan tetap

- Penjelasan Indonesia, nada "kamu" yang mengobrol; kalimat contoh Inggris; istilah selalu dua bahasa ("kata depan (preposition)").
- Bahasan wajib berjudul `Indonesia (English)`, seperti nama Konsep.
- Jangan mengubah `id` Bab atau Bahasan yang sudah dirilis: id dipakai untuk kemajuan "sudah dibaca" di perangkat Pelajar.
- Jangan menulis soal atau tebak-tebakan di dalam halaman; latihan ada di Konsep.
- Aturan dengan pengecualian umum ditulis "umumnya" atau "hampir selalu".
- Tambah satu baris ke [jebakan-ambigu](../konten-inti/referensi/jebakan-ambigu.md) setiap kali peninjau menemukan pola salah baru.
