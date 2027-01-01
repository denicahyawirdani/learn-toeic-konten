---
name: konten-soal
description: Dipakai bersama konten-inti saat AI membuat Soal teks baru (pilihan ganda, cari kesalahan, "kenapa?", susun kalimat, ketik jawaban) untuk Konsep mana pun, termasuk kosakata dan jenis kata, atau memperbaiki penjelasan (why, whyWrong, context) atau Konsep Soal lama. Tidak untuk Soal dengar, Bacaan, Adegan, atau Templat.
---

# Konten soal (Soal teks)

Ikuti alur di `konten-inti`; skill ini mengisi langkah 1 dan 3 (acuan dan draf). Satu tiket ≤ 60 Soal. Tiket kontras boleh melintasi Konsep (mis. do/does di `simplepresent`, did/didn't di `past`) dalam satu `draf.json`; total tetap ≤ 60.

Di luar cakupan skill ini: Soal LISTEN (pakai `konten-dengar`), Soal yang bergantung Bacaan (`konten-bacaan`), Templat (`templates` di paket; berhenti dan laporkan), dan Konsep baru (`konten-penjelasan`).

Sebelum menulis, ikuti langkah 0 `konten-inti` ([peta-dan-posisi.md](../konten-inti/referensi/peta-dan-posisi.md)): `peta.py` menentukan Konsep, subtopik, kontras kata (do/does/did, doesn't, dst.), Format, dan pita `diff`. Soal "kenapa memakai A bukan B" memakai Format WHY.

## Langkah 1: acuan

Dari `packs/core.json`, untuk Konsep sasaran: baca nama Konsep dan `tujuan`, lalu 3 Soal lama (`bank`) dengan Format Tugas berbeda. Catat skala `diff` Konsep itu. Jangan meniru kalimatnya; tiru bentuk, panjang, dan kedalaman alasannya.

## Langkah 3: menulis draf

Satu butir = satu objek di berkas JSON (format lengkap di kepala `tools/konten/tambah.py`). Jangan menulis `id`; alat yang memberi.

**Format Tugas dan sebaran** (acuan bank sekarang; sesuaikan bila Konsepnya menuntut):
- `MCQ` ± 55%: kalimat dengan titik kosong `____`, 3 sampai 4 pilihan.
- `ERROR` ± 10%: `prompt` berbentuk `Mana bagian yang salah? "kalimat"`. `options` adalah potongan nyata dari kalimat itu, kata utuh (bukan placeholder, bukan `does` dari `doesn't`), `answer` satu potongan yang salah. Pastikan hanya satu potongan salah. Jangan pakai ERROR untuk kesalahan dua bagian yang saling bergantung (kata bantu + kata kerja, subjek + kata kerja); pakai REWRITE atau MCQ (lihat jebakan-ambigu.md).
- `WHY` ± 10%: pertanyaan "Kenapa ...?" dengan 3 pilihan alasan; satu alasan benar.
- `REWRITE` ± 5%: `Mana kalimat yang benar? Posisi: <konteks Indonesia>`, 3 kalimat lengkap.
- `TYPE`: jarang, hanya bila jawabannya satu kata yang jelas; `answer` wajib diisi; `options` dan `whyWrong` tidak dipakai (alat menolaknya bila terisi).
- Soal LISTEN tidak dibuat di sini.

**Kesulitan (`diff`)**: ikuti pita Konsep dari `peta.py --konsep ID`, bukan skala tetap; sepertiga bawah pita = mudah, tengah = sedang, atas = sulit, dengan sasaran 30/45/25 persen (lihat [peta-dan-posisi.md](../konten-inti/referensi/peta-dan-posisi.md)). Alat menolak `diff` di luar 850–1550, tetapi 850 hanya wajar bila pita Konsep itu mulai dari 850 (kedalaman 0). Jangan mengisi semuanya satu angka.

**Posisi kunci**: alat mengacak `options`, jadi tulis kunci di mana saja; tetapi pengecoh harus masuk akal, bukan kata asal.

**Isi wajib**:
- Satu jawaban benar. Setelah menulis, baca ulang tiap pilihan salah memakai kalimat penuh dan cari alasan ia benar. Cek [jebakan ambigu](../konten-inti/referensi/jebakan-ambigu.md). Ragu, buang.
- `why`: kenapa kunci benar, memakai [metode penjelasan](../konten-inti/referensi/metode-penjelasan.md) (bandingkan dulu, baru istilah dua bahasa). Panjang cukup sampai paham.
- `whyWrong`: tepat satu alasan per pilihan salah, spesifik pada kalimat itu. Bukan "salah" atau "tidak tepat"; alat menolak alasan yang hanya mengulang kata atau tidak menyebut hal konkret, dan peninjau alasan (langkah 5b) menilai isinya.
- Nomor V (V1 sampai V3; V4 dan V5 dilarang) di teks mana pun (`prompt`, `context`, pilihan, `why`, `whyWrong`): tiap teks harus menjelaskannya sendiri dalam bentuk `V3 (bentuk ketiga atau past participle, ...)`, karena Pelajar membaca satu alasan saja. `tambah.py` menolak butir yang melanggar. Daftar V1 sampai V3 di [bentuk-kata-kerja.md](../konten-inti/referensi/bentuk-kata-kerja.md).
- `context`: satu kalimat adegan Indonesia ("Di ruang rapat: ..."), tidak membocorkan jawaban. Variasikan tempat dan pelakunya.
- Tidak ada kalimat kembar dengan Soal lama atau Templat; alat memeriksanya. Tulis konteks dunia kerja TOEIC (kantor, hotel, bandara, pabrik, bank), bukan topik pribadi.

**Kosakata dan jenis kata** (Konsep `vocab_*`, `wordforms`, `wordfamily`, `paraphrase`, `collocations`):
- Kosakata: pengecoh adalah sinonim dekat atau kata mirip bentuk (affect/effect, fare/fee, raise/rise). `whyWrong` menjelaskan arti pengecoh itu dan kenapa tidak cocok di kalimat ini.
- Jenis kata: pengecoh adalah bentuk lain dari akar yang sama. `whyWrong` menyebut perannya ("kata sifat (adjective), bukan kata keterangan (adverb)") dan posisi titik kosong yang menuntut peran lain.
- Kolokasi dan phrasal verb: kunci harus pasangan yang diterima luas; hindari variasi dialek.
- Pakai kosakata TOEIC bisnis yang nyata; jangan kata langka.

## Langkah 4: pemeriksaan sendiri

Jalankan `tambah.py` tanpa `--tulis`. Alat memeriksa: Konsep ada, jawaban ada di pilihan, `whyWrong` tepat satu per pilihan salah, `why` dan `context` ada, `diff` 850–1550, aturan nomor V, tidak ada kunci asing, tidak ada kalimat kembar dengan bank, Templat, atau butir lain (REWRITE: pilihan yang sama dengan posisi berbeda juga kembar; kalimat yang sama atau hampir sama di format lain, mis. MCQ yang dijadikan REWRITE atau ERROR, juga kembar). `--tulis` juga butuh stempel tinjauan buta dan stempel tinjauan alasan (langkah 5 dan 5b).

## Soal lama

- Penjelasannya kurang atau keliru, soalnya benar: ganti `why`, `whyWrong`, atau `context` lewat kunci `ubah_soal` di `bahan.json` (langkahnya di "Mengubah penjelasan Soal lama" di `konten-inti`). Aturan "Isi wajib" di atas berlaku.
- Soal dan kuncinya benar, tetapi menguji Konsep lain dari tag-nya: pindahkan lewat kunci `ubah_tag` di `bahan.json` (langkahnya di "Memindahkan Soal ke Konsep yang benar" di `konten-inti`). Tanya: aturan apa yang harus diketahui Pelajar untuk memilih kunci? Itulah Konsepnya, bukan kata yang kebetulan muncul di kalimat.
- Soalnya sendiri salah (`prompt`, pilihan, kunci): pensiunkan lewat kunci `pensiun` di `bahan.json`, bukan dihapus atau diedit (lihat "Batas" di `konten-inti`).

Alat tidak bisa memeriksa kebenaran bahasanya; itu tugas langkah 5 di `konten-inti`.

## Pelajaran dari tiket besar (kurikulum 18 Konsep)

- **Istilah dua bahasa per butir**: tiap butir dibaca sendiri, jadi istilah tata bahasa (kata kerja (verb), kata benda (noun), jamak (plural), tunggal (singular), terhitung (countable), bentuk dasar (base form), klausa (clause), ...) diberi padanan pada kemunculan pertama di teks butir itu, juga di teks pilihan jawaban bila memuatnya.
- **Tanpa kata mutlak** di `why` dan `whyWrong` (selalu, tidak pernah, hanya, semua): pakai "umumnya", "biasanya", atau batasi dengan "di sini".
- **`prompt` dan `context` tidak boleh mengandung arti atau petunjuk kunci**: `context` 'memuji' menyisakan satu sifat positif; prompt 'kenapa tamu tidak perlu membayar' sudah menjelaskan arti kunci. Beri latar yang netral.
- **TYPE**: `prompt` memuat kelas kata dan huruf awal bila ada sinonim ('Ketik kata kerja (verb) yang berarti ...: huruf awal r, 7 huruf'); peninjau buta menandai jawaban lain yang wajar.
- **ERROR hanya satu bagian salah dan satu perbaikan**; pola interaksi dua bagian diganti REWRITE atau MCQ.
- **REWRITE dan MCQ pengecoh yang juga sah** (mis. 'projects manager', 'markets report', 'all day' lawan 'every day', 'However' lawan 'As a result' tanpa petunjuk logika): ganti pengecoh dengan bentuk yang jelas salah (mis. bentuk jamak yang bertentangan dengan `is`) atau tambahkan petunjuk di kalimat.
- **Kata Kamus bermasalah**: bila entri Kamus hanya memuat arti lain (mis. `order`, `why`, `never`, `help`, `need`, `check`, `call`, `form`, `subject`, `patient`, `appointment`, `doctor`, `dose`, `account`), jangan menjadikannya kunci; laporkan entri itu di PR untuk manusia (AI tidak boleh mengubah `kamus.json`).
- **Sebaran satu Konsep besar**: bagi 60 Soal per berkas (tiket `-1`, `-2`, ...) dengan sebaran format profil Konsep (`peta.py --konsep ID`); sisa menuju ≥ 100 diisi LISTEN (`konten-dengar`).

## Katalog README

Sesudah menulis ke paket, jalankan `python3 tools/konten/katalog.py --tulis` dan ikutkan `README.md` di commit: README memuat jumlah Soal per Format Tugas dan per Konsep, jadi pemilik repo bisa melihat bentuk soal apa yang masih sedikit. Lihat bagian "Katalog README" di `konten-inti`.
