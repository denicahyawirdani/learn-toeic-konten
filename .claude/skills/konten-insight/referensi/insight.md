# Insight: kontrak data dan kurikulum

App membaca `packs/insight.json` (kunci `insight`) apa adanya. Bab dan Bahasan baru muncul otomatis di tab Belajar, pilihan Insight, tanpa mengubah app. Dibuktikan oleh tes `InsightTest.bahasanBaruDiPaketMunculTanpaKodaBaru` di repo app.

## Bentuk

```json
{"insight": [
  {"id": "kelas-kata", "title": "Kelas kata (parts of speech)", "topics": [
    {"id": "preposition", "title": "Kata depan (preposition)",
     "practice": "prepositions", "parts": [5],
     "pages": [
       {"heading": "Apa itu preposisi?",
        "body": ["Preposisi (**preposition**) adalah kata kecil yang menghubungkan kata benda dengan kata lain."],
        "examples": [
          {"en": "The report is on the desk.", "id": "Laporan itu ada di atas meja.", "note": "on: menempel di permukaan",
           "marks": [{"text": "on", "role": "a"}]}]}]}]}]}
```

- `**tebal**` dalam `body` menandai istilah yang sedang diperkenalkan.
- `practice` (opsional): id Konsep latihan. Di akhir Bahasan muncul tombol Latihan; di Pelajaran Konsep itu muncul "Baca Insight" ke Bahasan ini. Tautan silang dihitung dari data, tidak ada kolom di Konsep.
- `parts` (opsional, 1 sampai 7): Part TOEIC yang terbantu; dipakai kartu "Siap simulasi?" di tab Simulasi.
- `marks`: `text` harus ada persis di `en`; `role` salah satu: `s` subjek (subject), `v` predikat (verb), `o` objek (object), `c` pelengkap (complement), `a` keterangan (adverbial), `m` pewatas (modifier), `conj` penghubung (connector). Warna dan legenda ditampilkan app.
- Bab dengan `id` sama dari paket lain digabung; Bahasan dengan `id` sama ditimpa yang belakangan.

## Kurikulum (cakupan awal)

1. **Kelas kata (parts of speech)**: noun, verb, adjective, adverb, pronoun, preposition, conjunction, article (satu Bahasan tiap kelas; Bahasan kelas kata yang punya Konsep latihan mengisi `practice`).
2. **Frasa dan klausa (phrases and clauses)**.
3. **Struktur kalimat (sentence structure)**: subjek, predikat, objek, pelengkap, keterangan, pewatas; pakai `marks` di contoh.
4. **Tense (verb tenses)**: satu Bahasan per tense, termasuk present simple, present continuous, present perfect, past simple, past continuous, past perfect, future; tiap tense menjawab "kapan dipakai" dengan garis waktu kata-kata dan pasangan kalimat pembanding.
5. **Membaca kalimat panjang (reading long sentences)**: cari predikat dulu, lepas keterangan, pecah klausa.

## Larangan

- Label V1/V2/V3 (ditolak validator). Tulis "bentuk dasar (base form)", "bentuk lampau (past form)", "partisip lampau (past participle)".
- Judul Bahasan satu bahasa.
- Mengubah `id` yang sudah dirilis.
