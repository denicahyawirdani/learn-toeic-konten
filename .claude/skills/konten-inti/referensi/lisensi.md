# Sumber luar dan lisensi

AI boleh mencari sumber di luar. Aturannya:

1. **Daftar izin**: CC0, domain publik (public domain), CC BY (1.0 sampai 4.0), dan CC BY-SA (2.0 sampai 4.0; versi 1.0 tidak bisa dinaikkan ke 4.0). Tulis versinya, mis. `CC BY 4.0`. Hanya ini yang boleh dipakai langsung. Catat nama sumber, lisensi, dan tautan di `credits` paket lewat kunci `credits` di `bahan.json` (`name`, `license`, `url`; alat menolak nama kembar dan semua lisensi di luar daftar izin). Lisensi lain, termasuk NC, ND, GPL, ODbL, dan lisensi terbuka khusus (mis. WordNet), diperlakukan sebagai tidak berlisensi; bila sumbernya memang dibutuhkan, laporkan supaya manusia yang memutuskan.
2. **Lisensi tidak jelas, tidak cocok, atau hak cipta penuh** (termasuk soal TOEIC resmi ETS dan buku latihan komersial): jangan salin kalimatnya, bahkan diparafrasekan tipis. Yang boleh diambil hanya aturan tata bahasa dan pola (itu bukan karya berhak cipta). Tulis kalimat sendiri dari nol.
3. **Pagar kemiripan wajib** untuk butir yang terinspirasi sumber luar: simpan teks sumber di berkas sementara, jalankan `python3 tools/konten/kemiripan.py draf.json sumber.txt` (dan `bahan.json` bila ada Bacaan, Set Dengar, atau penjelasan Konsep). Kalimat dengan kemiripan ≥ 0,75 dibuang dan ditulis ulang dari nol. Tujuannya mencegah salinan, bukan mengejar kemiripan.
4. Jangan tulis lisensi yang tidak bisa kamu verifikasi. Bila tidak bisa dibuktikan, anggap tidak berlisensi.
5. Data berukuran besar (kamus, korpus) dibahas di `sources/README.md`, jangan di-commit ke repo.

6. Sumber luar sering memakai istilah atau nomor yang tidak baku di proyek ini (mis. V4 dan V5 untuk bentuk -ing dan -s/-es). Ubah ke istilah proyek (lihat [bentuk-kata-kerja.md](bentuk-kata-kerja.md)), jangan disalin apa adanya.
