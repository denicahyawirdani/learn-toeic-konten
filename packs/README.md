# Paket Konten

`core.json` adalah paket pertama: salinan `engine/src/main/resources/content-pack.json` dari repo app (dilakukan oleh `buat-repo.sh`).
Setiap perubahan di sini harus lolos `content-tool validate`. Aturan skema, `retired`, dan id Soal: lihat dokumen skema di repo app (`docs/repo-konten.md`).

`insight.json` memuat Insight (buku ajar baca-saja); lihat skill `konten-insight`.
