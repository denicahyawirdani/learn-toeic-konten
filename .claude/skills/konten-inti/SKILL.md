---
name: konten-inti
description: Wajib dipakai setiap kali AI menambah atau mengubah Konten di Repo Konten (Konsep, Soal, Templat, Bacaan, Set Dengar, Adegan, entri Kamus). Berisi alur kerja, aturan mutu, lisensi, dan batas otomatis. Pakai bersama skill jenis Konten yang cocok.
---

# Konten inti

Semua perubahan pada `packs/` oleh AI mengikuti skill ini. Jangan melewatinya, jangan mengarang alur lain. Istilah mengikuti `GLOSSARY.md` repo app: Konten, Konsep, Soal, Templat, Bacaan, Set Dengar, Adegan, Format Tugas, Paket Konten.

Pakai skill jenis Konten yang cocok di samping ini:
- `konten-soal`: Soal teks (termasuk kosakata dan jenis kata).
- `konten-penjelasan`: Konsep baru, penjelasan Konsep, Entri Grammar, Entri Kata.
- `konten-bacaan`: Bacaan (Part 6 dan 7) beserta Soalnya.
- `konten-dengar`: Soal dengar (Part 2, 3, 4) dan audionya.
- `konten-adegan`: Adegan (gambar) dan Soal Part 1.

Jenis lain (Templat, `kamus.json`, `periksa`): berhenti dan laporkan ke pengguna, jangan improvisasi.

## Tujuan yang dijaga

App ini membuat Pelajar paham, bukan hafal. Karena itu: (1) Penguasaan hanya dihitung dari Soal yang belum pernah dilihat, jadi bank harus besar dan tiap Soal ber-ID permanen (ADR-0002); (2) penjelasan mengikuti metode di [referensi/metode-penjelasan.md](referensi/metode-penjelasan.md), termasuk aturan V1 sampai V3 di [referensi/bentuk-kata-kerja.md](referensi/bentuk-kata-kerja.md); (3) kunci jawaban selalu tunggal dan benar.

## Alur (satu tiket, tanpa berhenti di tengah)

Satu tiket hanya satu batas: ≤ 60 Soal teks, atau ≤ 25 Soal dengar, atau ≤ 3 Bacaan lengkap, atau satu Konsep penjelasan penuh. Sisa dikerjakan di tiket berikutnya, bukan dipaksakan masuk.

0. **Peta dan posisi.** Jalankan `python3 tools/konten/peta.py` dan pilih apa yang dibuat menurut [referensi/peta-dan-posisi.md](referensi/peta-dan-posisi.md): tugas kosong → ambil rekomendasi teratas tanpa bertanya; tugas menyebut topik → `--cari` dan `--kontras`; kosakata → `--kamus`. Selesai bila kamu bisa menyebut Konsep, subtopik, kebutuhan Format, pita `diff`, dan prasyarat transitifnya.
1. **Baca konteks.** Baca `GLOSSARY.md` dan `docs/adr/` di repo app bila repo itu ada di sesi; bila tidak, andalkan aturan di skill ini. Lihat Konsep sasaran di `packs/core.json`: nama, prasyarat, contoh Soal lama yang sudah ada untuk meniru Format Tugas dan skala `diff`. Selesai bila kamu bisa menyebut tiga acuan: tiga Soal lama untuk tugas Soal, tiga Konsep lama untuk tugas penjelasan, atau tiga Bacaan atau Set Dengar lama untuk tugas itu.
2. **Cari sumber (opsional).** Aturan di [referensi/lisensi.md](referensi/lisensi.md). Sumber yang dipakai wajib tercatat di `credits` paket lewat kunci `credits` di `bahan.json`: `[{"name": "...", "license": "...", "url": "https://..."}]`.
3. **Tulis draf** ke berkas JSON di folder `review/konten/<slug>/` (di luar `packs/`; `<slug>` = nama singkat tiket). Satu `draf.json` boleh berisi Soal mandiri saja atau Soal yang merujuk `bahan.json` yang sama; bila campur, pecah jadi dua draf dan jalankan `tambah.py` dan `tinjau.py` untuk masing-masing. Format dan aturan butir ada di skill jenis Konten. Selesai bila jumlah butir sesuai batas tiket.
4. **Periksa sendiri** dengan `python3 tools/konten/tambah.py draf.json` (tanpa `--tulis`). Perbaiki semua MASALAH. Bila ada sumber luar: jalankan juga `tools/konten/kemiripan.py` untuk `draf.json` dan untuk `bahan.json`. Bila draf merujuk bahan yang belum di paket: `bahan.py bahan.json` dulu, lalu `tambah.py draf.json --bahan bahan.json`. Selesai bila keluarannya "0 masalah" dan tidak ada kalimat yang terlalu mirip.
5. **Tinjau AI buta.** Wajib sub-agent baru yang tidak melihat kunci jawaban. Cara persisnya di [referensi/peninjau-ai.md](referensi/peninjau-ai.md). `tinjau.py bandingkan` menulis stempel `draf.json.tinjau.json` berisi hash isi tiap butir yang sejalan beserta Bacaan, Set Dengar, dan Adegan yang dirujuknya; `tambah.py --tulis` menghitung ulang hash itu dan menolak yang tidak cocok. Bila ada `bahan.json`, pakai `--bahan bahan.json` di `siapkan` dan `bandingkan`: Bacaan, Set Dengar, dan Adegan yang semua Soalnya sejalan distempel di `bahan.json.tinjau.json`. Konsep baru, `ubah_konsep`, dan Entri Kata ditinjau dengan prompt "Penjelasan", lalu distempel dengan `tinjau.py penjelasan bahan.json temuan.json` (semua temuan harus sudah ditangani). Butir yang ditandai dibuang atau ditulis ulang, lalu ulangi langkah 4 dan 5 untuk butir itu; mengubah apa pun di sebuah butir (juga `why` atau `diff`) atau di bahannya membatalkan stempelnya, dan `hasil.json` lama ditolak lewat tanda `h`. Jangan menulis atau mengedit stempel dengan tangan. Selesai bila `tinjau.py bandingkan` melapor semua butir sejalan, dan `tinjau.py penjelasan` menulis stempel bila ada penjelasan.
   **Bila kamu tidak punya alat Agent** (mis. kamu sendiri sub-agent yang dijalankan per tiket): jangan melewati langkah ini dan jangan menilai tulisanmu sendiri. Jalankan `tinjau.py siapkan`, commit draf dan `masuk.json` di branch dengan status "menunggu tinjauan AI buta", lalu berhenti dan laporkan ke sesi yang memanggilmu. Sesi tingkat atas (yang punya alat Agent) menjalankan langkah 5, lalu lanjut ke langkah 6.
6. **Tulis ke paket**: urutannya `bahan.py bahan.json --tulis` (bila ada Bacaan, Set Dengar, Adegan, Konsep baru, `credits`, atau `pensiun`), lalu `tambah.py draf.json --tulis` **tanpa** `--bahan`, karena bahannya sudah ada di paket (`--bahan` hanya untuk memeriksa di langkah 4; bersama `--tulis` ditolak). Keduanya butuh stempel langkah 5 di samping berkasnya (`credits` dan `pensiun` tidak). Salin baris "stempel tinjauan cocok" yang dicetak keduanya ke PR. Setelah berhasil, hapus folder `review/konten/<slug>/` dari commit.
7. **Validasi**: `tools/konten/periksa.sh` (tambah `--audio` bila menyentuh Set Dengar atau Adegan). Ia menjalankan validator, `lengkap.py` (kelengkapan Bacaan, Set Dengar, Adegan, dan jumlah Soal per Konsep), dan pemeriksaan format. Selesai bila semua baris OK; peringatan `lengkap.py` (< 100 Soal) dilaporkan di PR, bukan diabaikan. Jangan mengedit `packs/core.json` dengan tangan atau cara lain; format file ditulis `json.dumps(..., ensure_ascii=False, indent=2) + "\n"`.
8. **Commit** di branch `claude/<topik>-<angka>` dengan pesan yang menyebut jumlah, Konsep, dan penanda: *"Dibuat dan ditinjau AI, BELUM ditinjau manusia"* bila langkah 5 selesai; bila belum, tulis *"Dibuat AI, BELUM ditinjau buta dan BELUM ditinjau manusia"*. Jangan menulis "ditinjau AI" tanpa langkah 5. Akhiri dengan baris atribusi dari sistem. Push.
9. **Buka PR** dengan ringkasan standar dari [referensi/ringkasan-pr.md](referensi/ringkasan-pr.md), akhiri komentar GitHub dengan "— Claude Code". Berhenti di sini.

Jangan berhenti di antara langkah 3 sampai 9 untuk meminta izin. Berhenti hanya bila ada hal yang benar-benar di luar skill (jenis Konten tanpa skill, sumber berlisensi tidak jelas, validator gagal dua kali tanpa sebab yang bisa kamu perbaiki): laporkan, jangan menebak.

## Menjalankan tiket lewat sub-agent

Sesi tingkat atas yang membagi pekerjaan ke sub-agent harus membuat folder kerja dari branch kerja, bukan dari `main`: `git worktree add -b <branch> <folder> <branch-kerja>`, lalu memberi sub-agent folder itu. Opsi isolasi bawaan bisa membuat worktree dari `main`, sehingga `CLAUDE.md` dan skill ini tidak ada di sana (ini terbukti pada uji pertama skill). Salin isi `CLAUDE.md` ke prompt sub-agent bila sesinya tidak memuatnya otomatis.

Jangan menjalankan dua tiket paralel untuk Konsep yang sama. `tambah.py` memberi ID `<konsep>:u<N>` dari nomor terbesar di paket folder itu, jadi dua folder kerja memberi ID yang sama ke dua Soal berbeda, padahal ID permanen (ADR-0002). Tiket untuk Konsep yang sama dikerjakan berurutan: yang kedua mulai dari branch yang sudah memuat hasil yang pertama. Tiket untuk Konsep berbeda boleh paralel.

## Batas yang tidak boleh dilewati

- Merge ke `main` dan rilis tag (`vN` lewat tab Actions) hanya manusia. Jangan dispatch workflow.
- Jangan menutup atau mengubah issue yang butuh tinjauan manusia (mis. #50), dan jangan menyebut Konten sebagai "sudah ditinjau manusia". Penanda yang boleh dipakai: **ditinjau AI**. Penanda **ditinjau manusia** hanya dari pengguna.
- ID lama tidak pernah diubah atau dipakai ulang. Soal buruk dipensiunkan, tidak dihapus: kunci `pensiun` di `bahan.json`, `[{"id": "<id Soal>", "alasan": "..."}]`, lalu `bahan.py --tulis`. Alat menandai Soal itu `"retired": true` dan `"status": "retired"` (yang dibaca app adalah `status`). Salin alasannya ke PR. Pensiunkan hanya bila tugas memintanya atau Soal itu terbukti salah; selain itu laporkan sebagai temuan.
- Jangan mengubah validator, skema, atau `tools/content-tool`. Validator harus sama dengan app (ADR-0003).
- Bila ragu soal akurasi tata bahasa, buang butirnya. Jangan menyederhanakan sampai salah.
- Jangan menyalin soal ujian berhak cipta (mis. ETS) dalam bentuk apa pun.

## Belajar dari temuan

Setiap kali peninjau AI atau validator menemukan pola kesalahan baru, tambahkan satu baris ke [referensi/jebakan-ambigu.md](referensi/jebakan-ambigu.md) di PR yang sama.
