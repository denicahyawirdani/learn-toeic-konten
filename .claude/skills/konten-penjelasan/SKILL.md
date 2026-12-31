---
name: konten-penjelasan
description: Dipakai bersama konten-inti saat AI membuat Konsep baru (termasuk kosakata dan jenis kata) atau menulis ulang penjelasan Konsep yang ada (tujuan, contoh, ringkasan, petunjuk cek, istilah, Entri Grammar), dan menambah Entri Kata. Tidak untuk Soal.
---

# Konten penjelasan (Konsep, Entri Grammar, Entri Kata)

Ikuti alur `konten-inti`; skill ini mengisi langkah 1 dan 3. Satu tiket = satu Konsep baru, satu Konsep yang ditulis ulang, atau ≤ 10 Entri Kata dari satu Kelompok Pembeda.

Di luar cakupan (berhenti dan laporkan): `vocab.json` (penjelasan istilah Kelas Kata, Peran Kata, dan bentuk kata), `kamus.json` besar dan `review/` (pipeline Kamus di repo app), `periksa` (latihan tulis berbasis regex), dan mengubah `id`, `prereq`, `name`, atau `bab` Konsep lama. `kunci` Konsep lama diubah lewat `ubah_konsep` (kriteria di bawah, tinjauan penjelasan wajib).

## Konsep baru

Alat: `tools/konten/bahan.py` dengan kunci `concepts`. Konsep baru dirilis hanya bila Soalnya cukup. Jadi tiket Konsep baru selalu diikuti tiket `konten-soal` sampai 100 Soal (lihat peringatan `lengkap.py`); jangan menyebut Konsep "siap rilis" sebelum itu.

1. **Acuan**: baca tiga Konsep lama di `packs/core.json` yang paling dekat (bab sama, atau prasyarat yang sama) untuk melihat bidang, panjang, dan skalanya. Jangan meniru pembuka `tujuan`-nya: Konsep lama umumnya dibuka dengan definisi ("Dipakai untuk ..."), sedangkan yang diminta di sini contoh dulu, baru istilah (polanya di "Menulis `tujuan`"). Cek graf: Konsep baru berdiri di atas Prasyarat yang benar-benar dibutuhkan (ADR-0001: graf, bukan urutan linear). Selesai bila kamu bisa menyebut Prasyarat dan alasannya dalam satu kalimat.
2. **Bab**: pakai nama `bab` yang sudah ada kecuali ada alasan kuat; Pelajar melihat Bab.
3. **Tulis** `name` (Indonesia + Inggris dalam kurung), `tujuan`, `contoh` (3 sampai 6, `note` menjelaskan apa yang terjadi), `cek` (satu pertanyaan 3 pilihan dengan `hint`), `ringkas`, `kunci` (3 sampai 5 kata yang **muncul** di `name` atau `ringkas`; validator mengecek), `istilah` (tiap istilah `id` Indonesia, `en`, `arti`), dan `gram` (`title`, `alias` berisi kata pencarian, `ex` pasangan [kalimat, catatan]).
   Sumber luar yang dipakai dicatat lewat kunci `credits` di `bahan.json` yang sama (lihat [lisensi](../konten-inti/referensi/lisensi.md)); jalankan `kemiripan.py bahan.json sumber.txt`.
4. **Periksa**: `bahan.py bahan.json` (tanpa `--tulis`) sampai tidak ada MASALAH.

## Kata kunci (`kunci`) Ringkasan

Pelajar harus menyebut minimal 2 kata kunci dalam ringkasannya, jadi kata kunci adalah bukti ia memahami **inti Konsep**. Kriteria:
1. **Istilah Konsep, bukan kata sehari-hari.** Buruk: `rencana`, `janji`, `perkiraan`, `hasil`, `paket`, `arti`, `tipe`, `konteks`, `foto`. Baik: `will`, `masa depan`, `passive voice`, `kalimat pasif`, `to infinitive`.
2. **Sulit muncul kebetulan** di kalimat tentang topik lain, dan **sulit dihindari** oleh penjelasan yang benar.
3. **Padanan satu kelompok** ditulis `"jamak / plural"`: dihitung SATU kata kunci, terpenuhi bila salah satu padanan dipakai. Tiap padanan harus ada di `name` atau `ringkas`. Jangan menaruh padanan dua bahasa sebagai dua kata kunci terpisah, karena menyalin judul Konsep akan memenuhi dua.
4. **Menyalin judul tidak boleh cukup**: validator menolak bila judul Konsep sendiri memenuhi 2 kata kunci. Nama-nama di judul digabung dalam satu kelompok; kata kunci lain berasal dari isi `ringkas`. Satu frasa juga tidak boleh memenuhi dua kata kunci (mis. `pronoun` di dalam `possessive pronoun`): validator menolaknya.
5. 4 sampai 5 kata kunci; tiap kata kunci muncul di `name` atau `ringkas` (validator mengecek).
Tinjauan penjelasan wajib untuk setiap perubahan `kunci`, termasuk temuan `berat` soal kata kunci terlalu sempit (frasa kaku) dan terlalu longgar. `lengkap.py` (bagian dari `periksa.sh` dan CI) menolak kata kunci kata sehari-hari tunggal (daftar `SEHARI`; tambahkan kata baru ke sana bila menemukannya), kata kunci yang termuat di kata kunci lain, dan Konsep dengan kurang dari 2 istilah. Tambahkan kata ke `SEHARI` itu bagian dari "Belajar dari temuan".
Konsep yang punya `periksa` (kalimat contoh Inggris) memakai kalimat itu sebagai satu-satunya tugas di langkah Ringkasan; `kunci`-nya tetap diisi dengan kriteria yang sama.

## Menulis ulang Konsep lama

Gunakan kunci `ubah_konsep` di `bahan.py`: hanya `tujuan`, `contoh`, `ringkas`, `hint`, `gram_ex`, `istilah`, `kunci` yang boleh diubah. `ringkas` tetap memuat semua `kunci` lama. `gram_ex` mengganti contoh Entri Grammar; mengubah `contoh` saja tidak menyentuh Entri Grammar, jadi isi `gram_ex` bila keduanya harus berubah. Jangan menambah atau menghapus Soal di tiket ini.

## Menulis `tujuan` (inti pekerjaan)

Ikuti [metode penjelasan](../konten-inti/referensi/metode-penjelasan.md) tanpa pengecualian. Paket belum punya Konsep yang bisa dijadikan contoh pola ini, jadi ikuti contoh pendek berikut:

> "I enjoy working here." dan "I want to work here." Dua-duanya punya dua kata kerja (verb) berurutan, tetapi kata kerja keduanya beda bentuk: working dan to work.
>
> Yang menentukan adalah kata kerja pertama. Enjoy membicarakan kegiatan yang memang kamu alami, jadi kegiatannya diperlakukan seperti benda: working. Want membicarakan hal yang belum terjadi: to work.
>
> Bentuk -ing yang berperan seperti kata benda (noun) ini disebut gerund, dan to + bentuk dasar disebut to-infinitive.

Urutannya:
1. Dua kalimat atau situasi yang mirip tetapi beda fungsi, disusun berdampingan.
2. Apa yang sebenarnya terjadi dan kenapa, dengan bahasa sehari-hari. Satu ide per paragraf.
3. Baru istilah, dua bahasa, dijelaskan artinya. V1, V2, V3 selalu dijelaskan.
4. Kapan memilih Konsep ini dibanding Konsep lain (Tujuan menurut GLOSSARY) dan jebakan yang diuji di soal TOEIC.
5. Aturan yang punya pengecualian ditulis "umumnya" atau "hampir selalu". Pengecualian yang kamu **tidak yakin**, jangan ditulis sebagai aturan; masukkan ke bagian "Keraguan akurasi" di PR supaya manusia memutuskan.

Penjelasan berbahasa Indonesia ("kamu", ngobrol, tanpa slang); contoh dan istilah dalam bahasa Inggris. Panjang tidak dibatasi (alat meminta ≥ 400 karakter); ukurannya apakah Pelajar paham.

## Entri Kata dan Kelompok Pembeda

Kunci `dict` di `bahan.py`. `group` harus sudah ada di Kelompok Pembeda (`groups`); kelompok baru tidak dibuat oleh skill ini (berhenti dan laporkan). `concept` diisi id Konsep yang ada atau null. `cls` wajib: Kelas Kata dalam bahasa Inggris (noun, verb, adjective, adverb, pronoun, preposition, conjunction, interjection, number, article, determiner, auxiliary verb), sesuai makna yang dijelaskan entri itu; kelas tidak perlu ditulis lagi sebagai awalan `use`. Isi `use` dan `diff` menjelaskan beda dengan kata kelompoknya, memakai metode yang sama.

Sebelum langkah 5, periksa tulisanmu dengan [daftar periksa](referensi/daftar-periksa.md). Daftar itu berisi pola kesalahan yang ditemukan peninjau pada uji pertama skill ini.

## Peninjau AI (langkah 5)

Jalankan `tinjau.py siapkan-penjelasan bahan.json masuk-penjelasan.json` dan beri isinya ke sub-agent baru dengan prompt "Peninjau penjelasan" di [peninjau-ai.md](../konten-inti/referensi/peninjau-ai.md). Simpan keluarannya ke `temuan.json`, tangani, lalu jalankan `tinjau.py penjelasan bahan.json temuan.json`; tanpa stempelnya `bahan.py --tulis` menolak. Bila kamu tidak punya alat Agent, commit draf di `review/konten/<slug>/` dengan `STATUS.md` "menunggu tinjauan AI" dan berhenti (aturan `konten-inti` langkah 5); jangan menulis ke paket.

Peninjau tidak menjawab soal; ia **menilai penjelasan**. Tiap temuan membawa `h` (tanda isi entri) dan `tingkat`: `berat` = menyesatkan atau salah, `ringan` = kurang lengkap. Aturannya:
- `berat` hanya tertutup bila teks entrinya berubah dan ditinjau ulang oleh peninjau baru. Menandainya `ditangani` tanpa mengubah teks ditolak alat.
- `ringan` boleh dipertahankan dengan alasan di `tindakan`; bila teksnya diubah, entri itu ditinjau ulang juga.
- Stempel berlaku per entri dan hanya untuk teks yang `h`-nya ditinjau.

Dalam uji skill ini putaran pertama menghasilkan puluhan temuan dan putaran kedua jauh lebih sedikit; satu putaran tidak cukup. Pernyataan yang ditandai ragu dan tidak bisa kamu pastikan dikeluarkan dari teks dan dilaporkan di PR.

## Pelajaran dari Konsep baru (kurikulum)

- `kunci` Konsep (kata yang harus dimuat ke Soal) harus muncul di `name` atau `ringkas` Konsep itu; validator menolak sebaliknya (mis. `kunci` berisi kata yang tidak ada di nama atau ringkasan).
- Mengubah `bahan.json` Konsep (termasuk `kunci`) mengubah `h`, jadi peninjau penjelasan diulang; tulis `kunci` dari awal.
- Tulis Konsep baru lebih dulu dan terpisah dari Soalnya; menulisnya dua kali ditolak ('id sudah ada'), jadi ulangi hanya `tambah.py` untuk Soal, bukan `bahan.py`.
- Bab baru boleh bila Konsep tidak cocok di modul 1–11 (mis. 'Strategi TOEIC (Part 1-7)' untuk Part 1, strategi pertanyaan, tanggapan, konteks kata). Beri `bab` yang sama persis pada Konsep sesamanya.
- Prasyarat dibuat serendah yang masuk akal supaya Belajar bisa menampilkan Konsep (app memerlukan ≥ 5 Soal tulisan tangan); `peta.py` menandai 'prasyarat belum cukup' sampai prasyaratnya cukup Soal.
