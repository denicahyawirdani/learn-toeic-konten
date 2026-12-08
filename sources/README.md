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
