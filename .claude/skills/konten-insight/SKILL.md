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
6. **Commit** di branch `claude/insight-<topik>-<angka>`; klaim hanya yang benar ("Dibuat dan ditinjau AI" bila langkah 5 selesai). Buka PR dengan ringkasan standar dari [ringkasan-pr](../konten-inti/referensi/ringkasan-pr.md), akhiri komentar GitHub dengan "— Claude Code". Berhenti di sini; rilis dilakukan manusia lewat workflow rilis.

## Aturan tetap

- Penjelasan Indonesia, nada "kamu" yang mengobrol; kalimat contoh Inggris; istilah selalu dua bahasa ("kata depan (preposition)").
- Bahasan wajib berjudul `Indonesia (English)`, seperti nama Konsep.
- Jangan mengubah `id` Bab atau Bahasan yang sudah dirilis: id dipakai untuk kemajuan "sudah dibaca" di perangkat Pelajar.
- Jangan menulis soal atau tebak-tebakan di dalam halaman; latihan ada di Konsep.
- Aturan dengan pengecualian umum ditulis "umumnya" atau "hampir selalu".
- Tambah satu baris ke [jebakan-ambigu](../konten-inti/referensi/jebakan-ambigu.md) setiap kali peninjau menemukan pola salah baru.
