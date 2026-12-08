# Sumber data (jangan di-commit bila besar)

Unduh sendiri berkas aslinya ke folder ini (sudah diabaikan oleh `.gitignore`), lalu jalankan `content-tool dict-build`.
Periksa lisensi tiap sumber di situs aslinya sebelum merilis; yang tertulis di sini adalah ringkasan, bukan nasihat hukum.

| Sumber | Dipakai untuk | Lisensi (periksa ulang) | Format yang dibaca |
|---|---|---|---|
| NGSL dan TOEIC Service List (TSL) | daftar kata | CC BY-SA 4.0 | `kata<TAB>NGSL` atau `kata<TAB>TSL` per baris (susun dari CSV daftarnya) |
| Open English WordNet | jenis kata, definisi | CC BY 4.0 | XML WN-LMF |
| Wordnet Bahasa | arti Indonesia | MIT | `.tab` (`wn-msa-all.tab`) |
| Tatoeba | kalimat contoh | CC BY 2.0 FR | `sentences.csv` (id, bahasa, teks) dan `links.csv` |
| CMU Pronouncing Dictionary | IPA | BSD | `cmudict.dict` |

`tertukar.tsv` (kata yang sering tertukar, Kelompok Pembeda) ditulis tangan: `id-kelompok<TAB>kata,kata<TAB>catatan dua bahasa`.
Contoh: `affect-effect<TAB>affect,effect<TAB>affect = kata kerja (verb), effect = kata benda (noun)`.


## Yang dipakai untuk `packs/kamus.json` (rilis pertama)

| Berkas | Asal |
|---|---|
| `daftar-kata.tsv` | NGSL (2716 kata isi): peringkat dari paket PyPI `ngsl` 1.41 (pihak ketiga), kata fungsi umum dibuang. **Daftar TSL (TOEIC Service List) belum dipakai**: situs resminya tidak terjangkau saat pembuatan. |
| WordNet | Open English WordNet 2024 (CC BY 4.0), id synset dihubungkan ke Wordnet Bahasa lewat ILI (`ili-map-pwn30.tab`, CILI) |
| Arti Indonesia | Wordnet Bahasa (MIT), diambil dari bundel OMW 1.4 milik nltk_data |
| Kalimat contoh | Tatoeba, ekspor per bahasa (CC BY 2.0 FR) |
| IPA | CMU Pronouncing Dictionary |

Langkah lengkapnya: `tools/siapkan-sumber.sh`. Aturan tinjauan yang dipakai di `review/keputusan.json`: entri disetujui bila IPA ada, arti Indonesia terbukti muncul pada kalimat contoh
Tatoeba, dan maknanya adalah makna pertama WordNet; 11 kata tak pantas untuk materi TOEIC ditolak; 34 entri kurasi di paket `core` tidak ditimpa. Entri lain (sekitar 1500) tetap belum ditinjau dan tidak ikut rilis.
