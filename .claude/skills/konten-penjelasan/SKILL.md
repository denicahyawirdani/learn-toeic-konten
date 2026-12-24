---
name: konten-penjelasan
description: Dipakai bersama konten-inti saat AI membuat Konsep baru (termasuk kosakata dan jenis kata) atau menulis ulang penjelasan Konsep yang ada (tujuan, contoh, ringkasan, petunjuk cek, istilah, Entri Grammar), dan menambah Entri Kata. Tidak untuk Soal.
---

# Konten penjelasan (Konsep, Entri Grammar, Entri Kata)

Ikuti alur `konten-inti`; skill ini mengisi langkah 1 dan 3. Satu tiket = satu Konsep baru atau satu Konsep yang ditulis ulang.

Di luar cakupan (berhenti dan laporkan): `kamus.json` besar dan `review/` (pipeline Kamus di repo app), `periksa` (latihan tulis berbasis regex), dan mengubah `id`, `prereq`, `kunci`, `name`, atau `bab` Konsep lama.

## Konsep baru

Alat: `tools/konten/bahan.py` dengan kunci `concepts`. Konsep baru dirilis hanya bila Soalnya cukup. Jadi tiket Konsep baru selalu diikuti tiket `konten-soal` sampai 100 Soal (lihat peringatan `lengkap.py`); jangan menyebut Konsep "siap rilis" sebelum itu.

1. **Acuan**: baca tiga Konsep lama di `packs/core.json` yang paling dekat (bab sama, atau prasyarat yang sama) dan salah satu hasil tulis ulang yang baik (mis. `gerundinf`, `modals`). Cek graf: Konsep baru berdiri di atas Prasyarat yang benar-benar dibutuhkan (ADR-0001: graf, bukan urutan linear). Selesai bila kamu bisa menyebut Prasyarat dan alasannya dalam satu kalimat.
2. **Bab**: pakai nama `bab` yang sudah ada kecuali ada alasan kuat; Pelajar melihat Bab.
3. **Tulis** `name` (Indonesia + Inggris dalam kurung), `tujuan`, `contoh` (3 sampai 6, `note` menjelaskan apa yang terjadi), `cek` (satu pertanyaan 3 pilihan dengan `hint`), `ringkas`, `kunci` (3 sampai 5 kata yang **muncul** di `name` atau `ringkas`; validator mengecek), `istilah` (tiap istilah `id` Indonesia, `en`, `arti`), dan `gram` (`title`, `alias` berisi kata pencarian, `ex` pasangan [kalimat, catatan]).
   Sumber luar yang dipakai dicatat lewat kunci `credits` di `bahan.json` yang sama (lihat [lisensi](../konten-inti/referensi/lisensi.md)); jalankan `kemiripan.py bahan.json sumber.txt`.
4. **Periksa**: `bahan.py bahan.json` (tanpa `--tulis`) sampai tidak ada MASALAH.

## Menulis ulang Konsep lama

Gunakan kunci `ubah_konsep` di `bahan.py`: hanya `tujuan`, `contoh`, `ringkas`, `hint`, `gram_ex`, `istilah` yang boleh diubah. `ringkas` tetap memuat semua `kunci` lama. `gram_ex` mengganti contoh Entri Grammar; mengubah `contoh` saja tidak menyentuh Entri Grammar, jadi isi `gram_ex` bila keduanya harus berubah. Jangan menambah atau menghapus Soal di tiket ini.

## Menulis `tujuan` (inti pekerjaan)

Ikuti [metode penjelasan](../konten-inti/referensi/metode-penjelasan.md) tanpa pengecualian. Bentuk yang terbukti (lihat Konsep `gerundinf`):
1. Dua kalimat atau situasi yang mirip tetapi beda fungsi, disusun berdampingan.
2. Apa yang sebenarnya terjadi dan kenapa, dengan bahasa sehari-hari. Satu ide per paragraf.
3. Baru istilah, dua bahasa, dijelaskan artinya. V1, V2, V3 selalu dijelaskan.
4. Kapan memilih Konsep ini dibanding Konsep lain (Tujuan menurut GLOSSARY) dan jebakan yang diuji di soal TOEIC.
5. Aturan yang punya pengecualian ditulis "umumnya" atau "hampir selalu". Pengecualian yang kamu **tidak yakin**, jangan ditulis sebagai aturan; masukkan ke bagian "Keraguan akurasi" di PR supaya manusia memutuskan.

Penjelasan berbahasa Indonesia ("kamu", ngobrol, tanpa slang); contoh dan istilah dalam bahasa Inggris. Panjang tidak dibatasi (alat meminta ≥ 400 karakter); ukurannya apakah Pelajar paham.

## Entri Kata dan Kelompok Pembeda

Kunci `dict` di `bahan.py`. `group` harus sudah ada di Kelompok Pembeda (`groups`); kelompok baru tidak dibuat oleh skill ini (berhenti dan laporkan). `concept` diisi id Konsep yang ada atau null. Isi `use` dan `diff` menjelaskan beda dengan kata kelompoknya, memakai metode yang sama.

Sebelum langkah 5, periksa tulisanmu dengan [daftar periksa](referensi/daftar-periksa.md). Daftar itu berisi pola kesalahan yang ditemukan peninjau pada uji pertama skill ini.

## Peninjau AI (langkah 5)

Tempelkan semua teks yang akan ditulis (`tujuan`, `contoh`, `ringkas`, `cek` atau `hint`, `istilah`, contoh Entri Grammar, dan isi Entri Kata) langsung ke prompt sub-agent. Simpan temuannya ke `temuan.json`, tangani, lalu jalankan `tinjau.py penjelasan bahan.json temuan.json`; tanpa stempelnya `bahan.py --tulis` menolak (langkahnya di "Stempel penjelasan", [peninjau-ai.md](../konten-inti/referensi/peninjau-ai.md)). Bila kamu tidak punya alat Agent, commit draf di `review/konten/<slug>/` dengan `STATUS.md` "menunggu tinjauan AI buta" dan berhenti (aturan `konten-inti` langkah 5); jangan menulis ke paket.

Peninjau tidak menjawab soal; ia **menilai penjelasan**. Gunakan prompt "penjelasan" di [peninjau-ai.md](../konten-inti/referensi/peninjau-ai.md). Minta peninjau memberi tingkat keparahan tiap temuan (`berat` = menyesatkan atau salah, `ringan` = kurang lengkap). Ulangi tinjauan (dengan peninjau baru) sampai tidak ada temuan `berat`. Dalam uji skill ini putaran pertama menghasilkan puluhan temuan dan putaran kedua jauh lebih sedikit; satu putaran tidak cukup. Setiap pernyataan yang ditandai tidak akurat, terlalu mutlak, atau berisi istilah tanpa penjelasan diperbaiki. Pernyataan yang ditandai ragu dan tidak bisa kamu pastikan dikeluarkan dari teks dan dilaporkan di PR.
