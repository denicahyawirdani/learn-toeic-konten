# Peta, keseimbangan, dan posisi Konten

Alat: `python3 tools/konten/peta.py` (hanya membaca). Aturan di sini dipakai di langkah 0 alur `konten-inti`.

## Langkah 0: pilih apa yang dibuat

1. Jalankan `peta.py` (ringkasan + 10 rekomendasi). Pilih satu dari tiga keadaan:
   - **Tugas tidak menyebut apa pun** ("tambah soal"): ambil rekomendasi teratas yang cocok jenis skill-mu. Jangan bertanya; alur tidak berhenti di tengah. Tulis di PR: rekomendasi yang diambil dan 3 berikutnya yang tidak dikerjakan.
   - **Tugas menyebut topik** ("kenapa does dibanding doesn't, do, did"): `peta.py --cari does` dan `peta.py --kontras`, lalu kerjakan celah yang cocok, urut dari yang paling kurang.
   - **Tugas menyebut Konsep dan jumlah**: `peta.py --konsep ID`, sebar jumlah itu ke celah di Konsep tersebut (subtopik, format, kesulitan), bukan satu pola saja.
2. Untuk kosakata: `peta.py --kamus [--kelas noun|verb|adj|adv] [--n 40]` (kelas diambil dari Kelas Kata `cls` di Kamus). Ambil kata yang belum terjangkau dari urutan atas; satu tiket Konsep kosakata = satu tema (mis. perjalanan, kantor), jangan mencampur kata acak. Kata yang hanya muncul sebagai pilihan salah (pengecoh) tidak dihitung terjangkau. Makna yang dipakai di Soal harus sama dengan makna di entri Kamus; bila entri Kamus beda dari pemakaian TOEIC (mis. `cabin` = pondok, bukan kabin pesawat), tulis konteks yang memaksa makna Kamus, atau laporkan di PR agar manusia memperbaiki entrinya. Kamus tidak punya data frekuensi atau tingkat TOEIC: jangan mengklaim kata itu "paling sering"; sebut hanya "belum terjangkau".
3. Peta menghitung Soal dari `bank` dan baris Templat. Subtopik dan kontras dihitung dari teks prompt (titik kosong `____` sudah diisi kunci, placeholder Templat sudah diisi nilai baris), `say`, pilihan, dan kunci; penjelasan tidak dihitung. `taksonomi.json` boleh ditambah (subtopik baru, pasangan baru) bila celah nyata belum terwakili; itu perubahan alat, jelaskan di PR.

- Urutan rekomendasi: Konsep di bawah 150 Soal selalu di atas semua yang lain, lalu subtopik, kontras, format, dan kesulitan. Di dalam satu kelas: dasar dulu (kedalaman kecil), lalu yang paling kurang.
- Konsep yang seluruh Soalnya dari Templat (mis. `vocab_travel`, bank 0): ambil acuan dari baris Templat (`templates`), tapi tulis prompt ERROR dan REWRITE dengan format yang diminta `tambah.py`, bukan format lama Templat.
- Templat dan Soal lama bisa melanggar aturan prasyarat (mis. memakai pasif atau will di Konsep yang tidak mengajarkannya). Jangan ditiru; laporkan di PR sebagai temuan untuk manusia, jangan diubah dari alur ini.

## Keseimbangan (apa yang dianggap seimbang)

- Tiap Konsep ≥ 150 Soal sebelum rilis; Konsep di bawah itu selalu di atas rekomendasi lain.
- Format: tiap Konsep punya persentase minimum per Format Tugas (profil `grammar` atau `kosakata` di `taksonomi.json`): WHY ("kenapa"), ERROR, REWRITE, dan LISTEN harus ada sesuai minimumnya. Ada juga persentase maksimum: `peta.py` dan `--konsep` memberi PERINGATAN bila sebuah format melebihinya (mis. MCQ mendominasi); jangan menambah format itu di Konsep tersebut, tambah format lain.
- Kesulitan: sasaran 30% mudah, 45% sedang, 25% sulit di dalam pita Konsep. Jangan menumpuk satu angka `diff`.
- Subtopik: tiap Konsep yang punya entri di `taksonomi.json` punya target jumlah per subtopik.
- Kontras kata: pasangan yang sering tertukar (do/does/did dan bentuk negatifnya, am/is/are, was/were, have/has/had, modal) punya target per pasangan, termasuk Soal WHY ("kenapa memakai A bukan B"), dan Soal dengar bila bisa.

## Posisi (level)

- **Kedalaman** Konsep = rantai prasyarat terpanjang. **Pita kesulitan** = `850 + 25 × kedalaman` sampai `+300` (maks 1550). `tambah.py` memperingatkan bila `diff` jauh di luar pita; pindahkan, atau jelaskan di PR mengapa Soal itu memang lebih sulit.
- Konsep tidak boleh lebih mudah (median) daripada prasyaratnya; `peta.py` memperingatkan. Peringatan ini petunjuk: periksa, bukan otomatis salah.
- **Isi Soal hanya boleh menuntut tata bahasa dari Konsepnya sendiri dan prasyarat transitifnya.** Soal `simplepresent` tidak boleh butuh V3 atau pasif; kata sulit dan struktur lain yang belum dipelajari menaikkan `diff` atau dihindari. Sebelum menulis, baca daftar "Prasyarat transitif" di keluaran `peta.py --konsep ID`.
- Prasyarat dengan < 60 Soal ditandai di rekomendasi: isi prasyarat dulu sebelum Konsep yang bergantung padanya.
- Di dalam satu Konsep, urutan dasar-ke-sulit untuk pasangan kontras: pasangan satu polaritas dan satu kala (do vs does) di sepertiga bawah pita Konsep itu; kontras kala (does vs did) atau polaritas (does vs doesn't) di sepertiga tengah; dengan pengecoh penanda waktu atau subjek majemuk di sepertiga atas. Pitanya dari `peta.py --konsep ID`; contoh `simplepresent` (pita 900–1200): 900–999, 1000–1099, 1100–1200.

## Soal "kenapa" untuk pasangan kontras

- WHY memuat alasan tunggal yang bisa diuji: "Kenapa does, bukan do?" → subjek he/she/it. "Kenapa didn't, bukan doesn't?" → penanda lampau (yesterday). "Kenapa verb tetap bentuk dasar setelah doesn't?" → bantu sudah membawa -s dan tanda waktu.
- Tiap pasangan di `--kontras`: bidik minimal sepertiga WHY, sisanya MCQ, REWRITE (kesalahan khas seperti *She doesn't likes* dan *Did he went* jadi pilihan salah di `Mana kalimat yang benar?`), dan LISTEN (Part 2 "Does/Did/Do ... ?"). Jangan memakai ERROR untuk pasangan kata bantu + kata kerja: selalu ada dua perbaikan yang sah (lihat [jebakan-ambigu.md](jebakan-ambigu.md)).
- Pasangan lintas Konsep (do/does di `simplepresent`, did/didn't di `past`): letakkan Soal di Konsep tempat aturan itu diajarkan, bukan di Konsep tempat Soal itu mudah ditulis.

## Setelah menambah

Uji coba `--tulis` selalu di salinan repo (alat menulis ke `packs/core.json` di repo tempat alatnya berada). Jalankan `peta.py` lagi dan lampirkan di PR baris sebelum/sesudah untuk celah yang dikerjakan.

## Profil Format dan Bab (kurikulum baru)

- Profil di `taksonomi.json`: `grammar`, `kosakata`, `urutan` (Konsep urutan kata: REWRITE 20–40%), `tanggapan` (Part 2: LISTEN 40–70%). `peta.py --konsep ID` memberi PERINGATAN bila format di luar rentang; Konsep baru perlu entri di `profil_konsep` (dan subtopik di `subtopik`) sebelum ditulis Soalnya.
- Kurikulum baru: 18 Konsep tambahan (urutan kata, jenis kata, kata tanya, terhitung, kosakata kantor/belanja/teknologi/restoran/pemasaran/kesehatan, Part 1, jenis pertanyaan, tanggapan Part 2, kata konteks, kuantor, kata benda majemuk, penghubung, lampau). Bab 'Strategi TOEIC (Part 1-7)' untuk yang berorientasi strategi Part.
- Ukuran tiket menuju ≥ 150: 92 Soal teks (60 + 22 + 10 dst.) lalu ≈ 9 LISTEN; `peta.py` menandai target tiap subtopik di `subtopik`.
