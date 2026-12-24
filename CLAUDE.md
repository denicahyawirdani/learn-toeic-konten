# Repo Konten Learn TOEIC

Semua penambahan atau perubahan Konten oleh AI wajib lewat skill di `.claude/skills/`. Mulai dari `konten-inti`, lalu skill jenis Konten yang cocok (`konten-soal`, `konten-penjelasan`, `konten-bacaan`, `konten-dengar`, `konten-adegan`). Jangan mengubah `packs/` di luar alur itu, jangan mengubah `tools/content-tool`, dan jangan merge atau merilis: itu hanya manusia.

Sebelum membuat Konten, jalankan `tools/konten/peta.py` (celah, keseimbangan, posisi); aturannya ada di `konten-inti`.

Jenis yang tidak punya skill (Templat, `kamus.json`, `vocab.json` dan Kelompok Pembeda, `periksa`): berhenti dan laporkan.

Istilah mengikuti `GLOSSARY.md` di repo `learn-toeic`.
