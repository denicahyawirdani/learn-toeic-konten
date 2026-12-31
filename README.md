# Konten Learn TOEIC

Paket Konten untuk aplikasi Learn TOEIC: Konsep, Soal, Bacaan, set dengar, Kamus, dan Entri Grammar.
Lisensi konten: **CC BY-SA 4.0** (lihat `LICENSE`). Sumber data pihak ketiga dan lisensinya tercatat di kredit tiap paket dan tampil di layar Tentang aplikasi.

## Struktur

- `packs/` paket JSON: `core.json` (Konsep, Soal, Bacaan, set dengar) dan `kamus.json` (1211 entri Kamus dari sumber terbuka, lihat `sources/README.md`).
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

<!-- REKAP:mulai (dibuat tools/konten/rekap.py, jangan diedit tangan) -->

## Rekap Konten

- **46 Konsep**, **5187 Soal** (3114 Soal bank + 2073 baris Templat; 2 Soal pensiun tidak dihitung).
- **66 Bacaan**, **90 set dengar**, **18 Adegan**, **34 Entri Kata**, 46 Entri Grammar.
- Insight: 0 Bab. Kamus: 9902 entri (`kamus.json`).

Kata kunci Ringkasan adalah bukti Pelajar menyebut inti Konsep: istilah Konsep dua bahasa, bukan kata sehari-hari (kriteria di skill `konten-penjelasan`).

| Konsep | Soal | Kata kunci Ringkasan |
|---|---:|---|
| `plural` | 93 | jamak / plural, kata benda / noun, bentuk khusus |
| `articles` | 100 | artikel / article, belum spesifik, yang spesifik, di depan jamak |
| `tobe` | 102 | to be, menyatakan keadaan, subjek tunggal, subjek jamak |
| `simplepresent` | 103 | simple present / waktu sekarang, kebiasaan, fakta, subjek tunggal |
| `past` | 87 | simple past / waktu lampau, sudah selesai, berubah bentuk |
| `future` | 104 | will / future / masa depan, kata kerja bentuk dasar, rencana janji |
| `wordforms` | 105 | jenis kata / parts of speech, titik kosong, fungsi yang dibutuhkan, bentuk kata |
| `prepositions` | 105 | kata depan / preposition, posisi fisik, angka dan tingkat, lebih formal |
| `passive` | 105 | kalimat pasif / passive voice, be v3, bendanya yang penting, bukan pelakunya |
| `comparison` | 96 | perbandingan / comparison, comparative than, the superlative, as bentuk dasar as |
| `conjunctions` | 108 | kata sambung / conjunction, koordinatif / coordinating, subordinatif / subordinating, adverbia penghubung / conjunctive adverb |
| `pronouns` | 102 | kata ganti, possessive adjective, possessive pronoun, refleksif |
| `modals` | 102 | kata kerja bantu modal / modal verb, bentuk dasar, tanpa do does, permintaan sopan |
| `gerundinf` | 67 | gerund / kata kerja ing, to infinitive, enjoy, want |
| `verbpatterns` | 89 | pola kata kerja / verb pattern, objek to infinitive, depend on, tanpa preposisi |
| `conditionals` | 101 | kalimat bersyarat / conditional sentence, unless, would have, past perfect |
| `relclauses` | 88 | klausa relatif / relative clause, whose, whom, non defining |
| `agreement` | 100 | kesesuaian subjek kata kerja / subject verb agreement, inti subjek, subjek terdekat, a number of |
| `paraphrase` | 425 | parafrase / paraphrase, affect / effect, borrow / lend, raise / rise |
| `perfecttense` | 103 | present perfect / present continuous, simple past, bentuk ketiga, waktu lampau pasti |
| `phrasalverbs` | 100 | kata kerja frasa / phrasal verb, partikel / particle, separable, inseparable |
| `collocations` | 100 | kolokasi / collocation, pasangan kata, make a decision, heavy traffic |
| `vocab_travel` | 57 | luggage, fare, fee, arrive |
| `participles` | 59 | partisipel sekarang, partisipel lampau, frasa partisipel, dangling participle |
| `reported` | 74 | kalimat tidak langsung / reported speech, mundur tense, past perfect, keterangan waktu |
| `vocab_workplace` | 73 | raise, borrow, employer, agenda |
| `vocab_business` | 104 | invoice, receipt, revenue, profit |
| `wordfamily` | 515 | keluarga kata / word families, imbuhan, arti turunan, petunjuk kelas kata |
| `wordclass` | 101 | tugas kata, menamai / tempat / gagasan, tindakan / keadaan, menjelaskan kata benda, bagaimana atau kapan |
| `wordorder` | 101 | urutan kata / word order, tempat dan waktu, di depan kata benda, kata kerja bantu / auxiliary verb |
| `whquestions` | 101 | kata tanya / question word, kata kerja bantu, pertanyaan tidak langsung, tidak ada do does |
| `countability` | 101 | countable / uncountable / kata benda terhitung / kata benda tak terhitung, satuan / unit, furniture, bentuk tunggal |
| `vocab_office` | 101 | attach, enclose, forward, recipient, stationery |
| `vocab_shopping` | 101 | refund, exchange, stock, discount, complaint |
| `part2response` | 100 | maksud pembicara, kata tanya, menerima atau menolak, tanggapan tidak langsung / let me check |
| `questiontypes` | 101 | gagasan utama / main idea / rincian / detail / simpulan / inference, seluruh isi teks, baris tertentu, didukung petunjuk |
| `part1photo` | 104 | past participle, being displayed, wearing / putting on, sedang berlangsung |
| `quantifiers` | 101 | kata jumlah / quantifier, a few / a little, fewer / less, each / every |
| `linkingwords` | 101 | kata sambung / kata depan / conjunction / preposition, klausa / clause, frasa benda / noun phrase, paling lambat |
| `compoundnouns` | 101 | kata benda majemuk / compound noun, kata benda utama / head noun, paling kanan, penanda jamak |
| `contextwords` | 101 | konteks / context, closest in meaning, kata penghubung, kata rujukan |
| `pasttenses` | 101 | past continuous / past perfect, lebih dulu, sedang berlangsung, had v3 |
| `vocab_technology` | 101 | out of order, repair, replace, install, access |
| `vocab_dining` | 101 | menu, bill, reservation, caterer, refreshments |
| `vocab_marketing` | 101 | launch, promote, campaign, survey, brand |
| `vocab_health` | 101 | prescription, pharmacist, symptom, reschedule, insurance |

<!-- REKAP:selesai -->
