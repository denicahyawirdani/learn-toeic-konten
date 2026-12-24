---
name: konten-soal
description: Dipakai bersama konten-inti saat AI membuat Soal teks baru (pilihan ganda, cari kesalahan, "kenapa?", susun kalimat, ketik jawaban) untuk Konsep mana pun, termasuk kosakata dan jenis kata. Tidak untuk Soal dengar, Bacaan, Adegan, atau Templat.
---

# Konten soal (Soal teks)

Ikuti alur di `konten-inti`; skill ini mengisi langkah 1 dan 3 (acuan dan draf). Satu tiket ≤ 60 Soal untuk satu Konsep.

Di luar cakupan skill ini: Soal LISTEN (pakai `konten-dengar`), Soal yang bergantung Bacaan (`konten-bacaan`), Templat (`templates` di paket; berhenti dan laporkan), dan Konsep baru (`konten-penjelasan`).

Sebelum menulis, ikuti langkah 0 `konten-inti` ([peta-dan-posisi.md](../konten-inti/referensi/peta-dan-posisi.md)): `peta.py` menentukan Konsep, subtopik, kontras kata (do/does/did, doesn't, dst.), Format, dan pita `diff`. Soal "kenapa memakai A bukan B" memakai Format WHY.

## Langkah 1: acuan

Dari `packs/core.json`, untuk Konsep sasaran: baca nama Konsep dan `tujuan`, lalu 3 Soal lama (`bank`) dengan Format Tugas berbeda. Catat skala `diff` Konsep itu. Jangan meniru kalimatnya; tiru bentuk, panjang, dan kedalaman alasannya.

## Langkah 3: menulis draf

Satu butir = satu objek di berkas JSON (format lengkap di kepala `tools/konten/tambah.py`). Jangan menulis `id`; alat yang memberi.

**Format Tugas dan sebaran** (acuan bank sekarang; sesuaikan bila Konsepnya menuntut):
- `MCQ` ± 55%: kalimat dengan titik kosong `____`, 3 sampai 4 pilihan.
- `ERROR` ± 10%: `prompt` berbentuk `Mana bagian yang salah? "kalimat"`. `options` adalah potongan nyata dari kalimat itu (bukan placeholder), `answer` satu potongan yang salah. Pastikan hanya satu potongan salah.
- `WHY` ± 10%: pertanyaan "Kenapa ...?" dengan 3 pilihan alasan; satu alasan benar.
- `REWRITE` ± 5%: `Mana kalimat yang benar? Posisi: <konteks Indonesia>`, 3 kalimat lengkap.
- `TYPE`: jarang, hanya bila jawabannya satu kata yang jelas; `options` dikosongkan, `whyWrong` tidak dipakai.
- Soal LISTEN tidak dibuat di sini.

**Kesulitan (`diff`)**: 850–950 dasar, 1000–1100 menengah, 1150–1300 sulit. Jangan di bawah 850 atau di atas 1550. Sebar merata; jangan mengisi semuanya satu angka.

**Posisi kunci**: alat mengacak `options`, jadi tulis kunci di mana saja; tetapi pengecoh harus masuk akal, bukan kata asal.

**Isi wajib**:
- Satu jawaban benar. Setelah menulis, baca ulang tiap pilihan salah memakai kalimat penuh dan cari alasan ia benar. Cek [jebakan ambigu](../konten-inti/referensi/jebakan-ambigu.md). Ragu, buang.
- `why`: kenapa kunci benar, memakai [metode penjelasan](../konten-inti/referensi/metode-penjelasan.md) (bandingkan dulu, baru istilah dua bahasa). Panjang cukup sampai paham.
- `whyWrong`: tepat satu alasan per pilihan salah, spesifik pada kalimat itu. Bukan "salah" atau "tidak tepat".
- Nomor V (V1 sampai V3; V4 dan V5 dilarang) di `why` atau `whyWrong`: tiap teks harus menjelaskannya sendiri dalam bentuk `V3 (bentuk ketiga atau past participle, ...)`, karena Pelajar membaca satu alasan saja. `tambah.py` menolak butir yang melanggar. Daftar V1 sampai V3 di [bentuk-kata-kerja.md](../konten-inti/referensi/bentuk-kata-kerja.md).
- `context`: satu kalimat adegan Indonesia ("Di ruang rapat: ..."), tidak membocorkan jawaban. Variasikan tempat dan pelakunya.
- Tidak ada kalimat kembar dengan Soal lama atau Templat; alat memeriksanya. Tulis konteks dunia kerja TOEIC (kantor, hotel, bandara, pabrik, bank), bukan topik pribadi.

**Kosakata dan jenis kata** (Konsep `vocab_*`, `wordforms`, `wordfamily`, `paraphrase`, `collocations`):
- Kosakata: pengecoh adalah sinonim dekat atau kata mirip bentuk (affect/effect, fare/fee, raise/rise). `whyWrong` menjelaskan arti pengecoh itu dan kenapa tidak cocok di kalimat ini.
- Jenis kata: pengecoh adalah bentuk lain dari akar yang sama. `whyWrong` menyebut perannya ("kata sifat (adjective), bukan kata keterangan (adverb)") dan posisi titik kosong yang menuntut peran lain.
- Kolokasi dan phrasal verb: kunci harus pasangan yang diterima luas; hindari variasi dialek.
- Pakai kosakata TOEIC bisnis yang nyata; jangan kata langka.

## Langkah 4: pemeriksaan sendiri

Jalankan `tambah.py` tanpa `--tulis`. Alat memeriksa: Konsep ada, jawaban ada di pilihan, `whyWrong` tepat satu per pilihan salah, `why` dan `context` ada, tidak ada kalimat kembar. Alat tidak bisa memeriksa kebenaran bahasanya; itu tugas langkah 5 di `konten-inti`.
