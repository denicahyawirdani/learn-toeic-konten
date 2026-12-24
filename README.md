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
