# Konten Learn TOEIC

Paket Konten untuk aplikasi Learn TOEIC: Konsep, Soal, Bacaan, set dengar, Kamus, dan Entri Grammar.
Lisensi konten: **CC BY-SA 4.0** (lihat `LICENSE`). Sumber data pihak ketiga dan lisensinya tercatat di kredit tiap paket dan tampil di layar Tentang aplikasi.

## Struktur

- `packs/` paket JSON: `core.json` (Konsep, Soal, Bacaan, set dengar), `insight.json` (buku Insight baca-saja: Bab, Bahasan, halaman), dan `kamus.json` (1211 entri Kamus dari sumber terbuka, lihat `sources/README.md`).
- `sources/` berkas sumber besar yang diunduh sendiri (tidak di-commit).
- `review/` kandidat entri Kamus (`kandidat.json`) dan keputusan tinjauan (`keputusan.json`), boleh ditinjau lewat pull request.
- `tools/content-tool/` validator dan pembangun paket, dibangun dari modul engine repo app (lihat `ASAL.txt`), jadi sama persis dengan di aplikasi. `tools/build-content-tool.sh` memperbaruinya.
- `.github/workflows/` CI validasi dan rilis.

## Berkontribusi

1. Ubah atau tambah paket di `packs/`, lalu jalankan validator (lihat di bawah). Pull request yang tidak lolos validator ditolak CI.
2. Setiap Soal pilihan ganda wajib punya alasan untuk tiap pilihan salah (`whyWrong`); setiap Soal punya satu jawaban benar dan id unik.
3. Setiap istilah grammar dua bahasa, mis. "kata benda (noun)". Nama tingkat selalu "Level". IPA memakai karakter yang ada di font sistem.
4. Soal yang buruk tidak dihapus dan id-nya tidak dipakai ulang. Pensiunkan lewat alat: `{"pensiun": [{"id": "<id Soal>", "alasan": "..."}]}` di `bahan.json`, lalu `python3 tools/konten/bahan.py bahan.json --tulis`. Alat mengisi `"status": "retired"` (yang dibaca aplikasi) dan `"retired": true`; `"retired": true` saja tidak menyembunyikan Soal.

## Perintah

```
tools/content-tool/bin/content-tool validate packs/*.json
```

Pipeline Kamus dan cara meninjau entri: lihat `docs/repo-konten.md` di repo app (bagian "Pipeline Kamus dan tinjauan").

## Rilis

Beri tag `vN` (mis. `v1`): workflow `rilis` memvalidasi, membangun `core-N.json`, `manifest.json` (berisi SHA-256), dan `checksums.txt`,
lalu menerbitkannya di GitHub Releases. Alamat manifest rilis terbaru yang dimasukkan ke Pengaturan aplikasi:
`https://github.com/denicahyawirdani/learn-toeic-konten/releases/latest/download/manifest.json`
(isi `url` di manifest sudah menunjuk ke berkas pada rilis yang sama).

## Katalog Konten

<!-- katalog:mulai -->
_Dibuat otomatis oleh `python3 tools/konten/katalog.py --tulis`; jangan diedit tangan._

### Jenis soal menurut Part TOEIC

| Jenis | Soal | Sumber |
|---|---|---|
| Soal teks mandiri (latihan Konsep: grammar, kosakata, kenapa, cari kesalahan, susun, ketik) | 6670 | tanpa sumber, tiap Soal berdiri sendiri |
| Soal gambar (Part 1) | 24 | 18 Adegan (gambar kisi warna), 18 Set Dengar |
| Soal dengar tanya-jawab (Part 2) | 694 | audio per Soal (TTS) |
| Soal dengar percakapan (Part 3) | 129 | 43 Set Dengar |
| Soal dengar monolog (Part 4) | 87 | 29 Set Dengar |
| Soal bacaan isian teks rumpang (Part 6) | 48 | 12 Bacaan |
| Soal bacaan (Part 7) | 162 | 54 Bacaan |

Jenis Bacaan: email 12, announcement 6, memo 5, notice 5, letter 5, review 3, schedule 3, invoice 2, brochure 2, chat 2, policy 2, advertisement 2, news 2, ad 2, job 2, form 2, job ad 1, article 1, invitation 1, report 1, press 1, event 1, timetable 1, faq 1, bill 1.

### Bentuk soal (Format Tugas) yang sudah ada

| Format | Bentuk | Soal |
|---|---|---|
| `MCQ` | pilihan ganda (Clue→Function→Reason) | 4124 |
| `WHY` | "kenapa?" (pilih alasan) | 987 |
| `ERROR` | cari kesalahan | 693 |
| `TYPE` | ketik jawaban | 346 |
| `REWRITE` | susun atau parafrase kalimat | 730 |
| `LISTEN` | dengar (pembeda atau dikte) | 934 |
| | **Total** | **7814** |

Selain Soal: 66 Bacaan, 90 Set Dengar, 18 Adegan, 46 Konsep.

### Soal per Konsep

| Bab | Konsep (`id`) | Soal | MCQ | WHY | ERROR | TYPE | REWRITE | LISTEN |
|---|---|---|---|---|---|---|---|---|
| Dasar kata benda | Bentuk jamak (plural) (`plural`) | 150 | 53 | 18 | 16 | 29 | 13 | 21 |
| Dasar kata benda | Artikel (article): a / an / the (`articles`) | 150 | 85 | 15 | 28 | 0 | 10 | 12 |
| Dasar kalimat | Kata kerja to be (am / is / are) (`tobe`) | 173 | 93 | 23 | 16 | 0 | 23 | 18 |
| Dasar kalimat | Waktu sekarang (simple present) (`simplepresent`) | 253 | 125 | 35 | 23 | 3 | 30 | 37 |
| Waktu kejadian | Waktu lampau (simple past) (`past`) | 206 | 67 | 29 | 17 | 28 | 22 | 43 |
| Waktu kejadian | Masa depan (future) dengan will (`future`) | 150 | 90 | 17 | 16 | 3 | 12 | 12 |
| Grammar TOEIC (Part 5) | Jenis kata (parts of speech) (`wordforms`) | 150 | 94 | 16 | 15 | 0 | 13 | 12 |
| Grammar TOEIC (Part 5) | Kata depan (preposition): under, below, beneath (`prepositions`) | 150 | 92 | 16 | 18 | 0 | 12 | 12 |
| Grammar TOEIC (Part 5) | Kalimat pasif (passive voice) (`passive`) | 150 | 91 | 18 | 14 | 3 | 12 | 12 |
| Grammar TOEIC (Part 5) | Perbandingan dan kata keterangan (comparison and adverbs) (`comparison`) | 150 | 66 | 19 | 19 | 16 | 18 | 12 |
| Grammar TOEIC (Part 5) | Kata sambung (conjunction) (`conjunctions`) | 150 | 76 | 18 | 18 | 11 | 15 | 12 |
| Dasar kalimat | Kata ganti (pronoun) (`pronouns`) | 150 | 80 | 19 | 16 | 8 | 15 | 12 |
| Grammar TOEIC (Part 5) | Kata kerja bantu modal (modal verb) (`modals`) | 198 | 89 | 24 | 19 | 12 | 24 | 30 |
| Grammar TOEIC (Part 5) | Gerund dan infinitive (kata kerja -ing dan to + kata kerja) (`gerundinf`) | 150 | 69 | 24 | 18 | 10 | 17 | 12 |
| Grammar TOEIC (Part 5) | Pola kata kerja (verb pattern) (`verbpatterns`) | 150 | 79 | 17 | 16 | 10 | 16 | 12 |
| Grammar TOEIC (Part 5) | Kalimat bersyarat (conditional sentence) (`conditionals`) | 184 | 76 | 26 | 21 | 13 | 22 | 26 |
| Grammar TOEIC (Part 5) | Klausa relatif (relative clause) (`relclauses`) | 150 | 70 | 20 | 18 | 11 | 19 | 12 |
| Dasar kalimat | Kesesuaian subjek-kata kerja (subject-verb agreement) (`agreement`) | 150 | 81 | 18 | 16 | 7 | 16 | 12 |
| Kosakata TOEIC | Kosakata dan parafrase (vocabulary and paraphrase) (`paraphrase`) | 425 | 205 | 7 | 0 | 6 | 9 | 198 |
| Tense | Present perfect dan present continuous (present perfect and present continuous) (`perfecttense`) | 150 | 75 | 20 | 18 | 11 | 14 | 12 |
| Kata kerja | Kata kerja frasa (phrasal verb) (`phrasalverbs`) | 150 | 73 | 17 | 17 | 12 | 19 | 12 |
| Kosakata | Kolokasi (collocation) (`collocations`) | 150 | 81 | 16 | 19 | 7 | 15 | 12 |
| Kosakata | Kosakata perjalanan dan hotel (travel and hotel vocabulary) (`vocab_travel`) | 144 | 68 | 17 | 11 | 10 | 12 | 26 |
| Kata kerja | Partisipel (participle) (`participles`) | 154 | 69 | 22 | 20 | 11 | 18 | 14 |
| Kalimat | Kalimat tidak langsung (reported speech) (`reported`) | 154 | 73 | 22 | 19 | 8 | 18 | 14 |
| Kosakata | Kosakata tempat kerja (workplace vocabulary) (`vocab_workplace`) | 150 | 81 | 18 | 14 | 11 | 14 | 12 |
| Kosakata | Kosakata bisnis dan keuangan (business and finance vocabulary) (`vocab_business`) | 150 | 86 | 16 | 12 | 13 | 11 | 12 |
| Kosakata TOEIC (Part 5) | Keluarga kata (word families) (`wordfamily`) | 515 | 515 | 0 | 0 | 0 | 0 | 0 |
| Dasar kalimat | Mengenal kelas kata: kata benda, kerja, sifat, keterangan (noun, verb, adjective, adverb) (`wordclass`) | 150 | 65 | 29 | 18 | 6 | 18 | 14 |
| Dasar kalimat | Urutan kata dalam kalimat (word order) (`wordorder`) | 150 | 60 | 22 | 16 | 0 | 40 | 12 |
| Dasar kalimat | Pertanyaan dengan kata tanya (wh- questions) (`whquestions`) | 150 | 67 | 24 | 18 | 11 | 18 | 12 |
| Dasar kata benda | Kata benda terhitung dan tak terhitung (countable and uncountable nouns) (`countability`) | 150 | 67 | 25 | 22 | 6 | 18 | 12 |
| Kosakata | Kosakata surat-menyurat dan perlengkapan kantor (office and correspondence vocabulary) (`vocab_office`) | 150 | 74 | 24 | 14 | 10 | 16 | 12 |
| Kosakata | Kosakata belanja dan layanan pelanggan (shopping and customer service vocabulary) (`vocab_shopping`) | 150 | 77 | 21 | 15 | 8 | 17 | 12 |
| Strategi TOEIC (Part 1-7) | Memilih tanggapan yang tepat (question and response, Part 2) (`part2response`) | 151 | 40 | 20 | 0 | 0 | 0 | 91 |
| Strategi TOEIC (Part 1-7) | Jenis pertanyaan TOEIC: gagasan utama, rincian, simpulan (main idea, detail, inference) (`questiontypes`) | 150 | 97 | 41 | 0 | 0 | 0 | 12 |
| Strategi TOEIC (Part 1-7) | Kosakata foto dan posisi benda (photograph vocabulary) (`part1photo`) | 150 | 82 | 22 | 13 | 3 | 18 | 12 |
| Dasar kata benda | Kata jumlah (quantifiers): much, many, few, little (`quantifiers`) | 150 | 74 | 25 | 16 | 6 | 17 | 12 |
| Grammar TOEIC (Part 5) | Kata sambung atau kata depan (conjunction or preposition): although/despite, because/because of, while/during (`linkingwords`) | 150 | 73 | 24 | 19 | 0 | 20 | 14 |
| Dasar kata benda | Kata benda majemuk (compound nouns) (`compoundnouns`) | 150 | 65 | 26 | 22 | 0 | 25 | 12 |
| Strategi TOEIC (Part 1-7) | Kosakata dalam konteks (vocabulary in context, Part 6 and 7) (`contextwords`) | 150 | 97 | 41 | 0 | 0 | 0 | 12 |
| Waktu kejadian | Dua kejadian di masa lalu (past continuous and past perfect) (`pasttenses`) | 150 | 72 | 25 | 18 | 4 | 19 | 12 |
| Kosakata | Kosakata teknologi dan gangguan alat (technology and troubleshooting vocabulary) (`vocab_technology`) | 150 | 82 | 23 | 10 | 9 | 14 | 12 |
| Kosakata | Kosakata restoran dan makan (dining and restaurant vocabulary) (`vocab_dining`) | 150 | 76 | 24 | 13 | 8 | 17 | 12 |
| Kosakata | Kosakata pemasaran dan promosi (marketing vocabulary) (`vocab_marketing`) | 154 | 73 | 25 | 13 | 11 | 18 | 14 |
| Kosakata | Kosakata kesehatan dan janji temu (health and appointment vocabulary) (`vocab_health`) | 153 | 81 | 19 | 12 | 11 | 16 | 14 |

### Insight (buku bacaan, tanpa soal)

| Bab | Bahasan (`id`) | Halaman | Latihan (`practice`) |
|---|---|---|---|
| Kelas kata (parts of speech) | Kata benda (noun) (`noun`) | 7 | - |
| Kelas kata (parts of speech) | Kata kerja (verb) (`verb`) | 7 | - |
| Kelas kata (parts of speech) | Kata sifat (adjective) (`adjective`) | 8 | - |
| Kelas kata (parts of speech) | Kata keterangan (adverb) (`adverb`) | 8 | - |
| Kelas kata (parts of speech) | Kata ganti (pronoun) (`pronoun`) | 8 | - |
| Kelas kata (parts of speech) | Kata depan (preposition) (`preposition`) | 8 | - |
| Kelas kata (parts of speech) | Kata hubung (conjunction) (`conjunction`) | 8 | - |
| Kelas kata (parts of speech) | Kata sandang (article) (`article`) | 7 | - |
| Frasa dan klausa (phrases and clauses) | Frasa dan klausa (phrases and clauses) (`phrase-vs-clause`) | 8 | - |
| Frasa dan klausa (phrases and clauses) | Jenis frasa (types of phrases) (`phrase-types`) | 8 | - |
| Frasa dan klausa (phrases and clauses) | Klausa induk dan klausa anak (independent and dependent clauses) (`clause-types`) | 8 | - |
| Frasa dan klausa (phrases and clauses) | Klausa relatif (relative clauses) (`relative-clauses`) | 8 | - |
| Struktur kalimat (sentence structure) | Kalimat dan bagian-bagiannya (the sentence and its parts) (`sentence-basics`) | 8 | - |
| Struktur kalimat (sentence structure) | Subjek (subject) (`subject`) | 8 | - |
| Struktur kalimat (sentence structure) | Predikat (verb) (`predicate`) | 8 | - |
| Struktur kalimat (sentence structure) | Objek (object) (`object`) | 7 | - |
| Struktur kalimat (sentence structure) | Pelengkap (complement) (`complement`) | 7 | - |
| Struktur kalimat (sentence structure) | Keterangan (adverbial) (`adverbial`) | 8 | - |
| Struktur kalimat (sentence structure) | Pewatas (modifier) (`modifier`) | 8 | - |
| Struktur kalimat (sentence structure) | Pola kalimat dasar (basic sentence patterns) (`sentence-patterns`) | 8 | - |
| Struktur kalimat (sentence structure) | Kalimat tanya dan kalimat negatif (questions and negatives) (`questions-and-negatives`) | 8 | - |
| Kala kata kerja (tense) | Apa itu tense (what is a tense) (`tense-overview`) | 8 | - |
| Kala kata kerja (tense) | Kini sederhana (present simple) (`present-simple`) | 8 | - |
| Kala kata kerja (tense) | Kini sedang berlangsung (present continuous) (`present-continuous`) | 8 | - |
| Kala kata kerja (tense) | Kini sudah selesai/berdampak (present perfect) (`present-perfect`) | 8 | - |
| Kala kata kerja (tense) | Berlangsung sejak dulu sampai kini (present perfect continuous) (`present-perfect-continuous`) | 8 | - |
| Kala kata kerja (tense) | Lampau sederhana (past simple) (`past-simple`) | 8 | - |
| Kala kata kerja (tense) | Lampau sedang berlangsung (past continuous) (`past-continuous`) | 8 | - |
| Kala kata kerja (tense) | Lampau sebelum lampau (past perfect) (`past-perfect`) | 8 | - |
| Kala kata kerja (tense) | Akan (future with will) (`future-simple`) | 8 | - |
| Kala kata kerja (tense) | Rencana dan jadwal (be going to and present for the future) (`future-plans`) | 8 | - |
| Kala kata kerja (tense) | Akan sedang berlangsung (future continuous) (`future-continuous`) | 8 | - |
| Kala kata kerja (tense) | Akan sudah selesai (future perfect) (`future-perfect`) | 7 | - |
| Kala kata kerja (tense) | Memilih tense yang tepat (choosing the right tense) (`choosing-tense`) | 8 | - |
| Membaca kalimat panjang (reading long sentences) | Cari predikat dulu (find the verb first) (`find-the-predicate`) | 8 | - |
| Membaca kalimat panjang (reading long sentences) | Lepas keterangan dan pewatas (peel off adverbials and modifiers) (`peel-off-modifiers`) | 7 | - |
| Membaca kalimat panjang (reading long sentences) | Pecah klausa (split into clauses) (`split-clauses`) | 8 | - |
| Membaca kalimat panjang (reading long sentences) | Membedah kalimat TOEIC yang panjang (breaking down long TOEIC sentences) (`long-sentences-toeic`) | 8 | - |
| Membaca kalimat panjang (reading long sentences) | Membaca untuk makna (reading for meaning) (`reading-for-meaning`) | 8 | - |
| | **Total: 5 Bab, 39 Bahasan** | **305** | |

### Cara menambah

- Lihat total kapan saja: perintah `/total-konten` (skill `total-konten`) atau `python3 tools/konten/katalog.py --ringkas`.
- Soal: `python3 tools/konten/peta.py` menunjukkan celah (Konsep <150 Soal, Format yang kurang). Format dan kolom di atas yang bernilai kecil paling butuh tambahan.
- Insight: tambah Bahasan baru ke Bab yang ada (id Bab/Bahasan yang sudah dirilis tidak boleh berubah) lewat skill `konten-insight`.
- Semua penambahan Konten oleh AI lewat skill di `.claude/skills/` (mulai `konten-inti`); setelah itu jalankan `katalog.py --tulis` dan ikutkan `README.md` di commit.
<!-- katalog:selesai -->
