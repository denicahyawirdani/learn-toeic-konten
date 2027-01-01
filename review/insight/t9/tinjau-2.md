# Tinjau 2: Bab "Membaca kalimat panjang (reading long sentences)"

Berkas yang dibaca: bab.json saja. Penomoran: B1 sampai B5 adalah urutan Bahasan, lalu "h" adalah nomor halaman dalam Bahasan itu, mulai dari 1.

Ringkasan struktur:
- B1 punya 8 halaman, B2 punya 7, B3 punya 8, B4 punya 8, B5 punya 8. Semua dalam batas 3 sampai 8.
- Judul Bab dan semua Bahasan sudah berformat "Indonesia (English)".
- Tidak ada kalimat Inggris yang salah atau tidak natural.
- Tidak ada terjemahan yang meleset secara berarti.
- Tidak ada soal, kuis, atau V1/V2/V3 di berkas ini. Bagian itu tidak berlaku.
- Semua `marks.text` ditemukan persis di `en`. Yang bermasalah hanya peran/label (lihat di bawah).

## Temuan

### WAJIB

1. **B1 h7 (There is dan There are)**
   - Kutipan: marks `{"text":"There","role":"s"}`. `two openings` dan `a message` tidak ditandai sama sekali.
   - Masalah: body bilang "There hanya mengisi tempat subjek" dan "kamu mencari ke kanan". Tetapi warna subjek (`s`) justru dipasang pada There. Benda yang sebenarnya dibicarakan (`two openings`, `a message`) tidak berwarna. Pelajar jadi diajari kebalikan dari teksnya, dan di B1 h4 ia sudah belajar bahwa subjek penentu is/are itulah yang dicari.
   - Perbaikan: tandai `two openings` dan `a message` sebagai `s`. Biarkan `There` tanpa peran, atau beri peran lain bila ada, lalu sebut di note "There hanya pengisi tempat". Pada contoh 2, `from the bank` tetap `m`.

2. **B2 h1 dan h6 (janji yang tidak ditepati)**
   - Kutipan h1: "keterangan sesudah am, is, are, was, were, dan sesudah beberapa kata kerja tertentu, dibutuhkan ... Contohnya ada di halaman 'Yang jangan ikut dilepas'". Kutipan h6: poin ketiga hanya membahas am/is/are/was/were.
   - Masalah: "beberapa kata kerja tertentu" dijanjikan punya contoh di h6, tetapi tidak ada satu pun. Klaim pengecualiannya jadi tidak berbukti dan menggantung.
   - Perbaikan: hapus "dan sesudah beberapa kata kerja tertentu" dari h1. Atau tambahkan contoh di h6, misalnya "The company is located in Busan" atau "She put the files on the desk", beserta satu kalimat penjelasan di body.

3. **B4 h5 (Kalimat Part 5)**
   - Kutipan: "Kata seperti ini jenis katanya disebut adverb, dan perannya di kalimat adalah keterangan (adverbial)."
   - Masalah: istilah tata bahasa "adverb" muncul pertama kali hanya dalam bahasa Inggris, tanpa padanan Indonesia. Di halaman ini juga ada dua gagasan: jebakan partisip (submitted) dan adverb di tengah paket predikat. Yang kedua sudah dibahas di B2 h2.
   - Perbaikan: tulis "kata keterangan (adverb)". Lebih baik lagi, hapus kalimat jenis kata itu dan cukup tulis "carefully menyelip di tengah paket predikat, di antara was dan reviewed. Baca was reviewed tetap sebagai satu paket."

### SARAN

4. **B1 h3 (Kata yang mirip predikat)**
   - Kutipan: "to + bentuk dasar (infinitive)".
   - Masalah: "bentuk dasar" dipakai di sini, tetapi baru diberi padanan "(base form)" di B1 h6. Istilah dipakai sebelum dijelaskan.
   - Perbaikan: tulis "bentuk dasar (base form)" di h3, lalu cukup "bentuk dasar" di h6.

5. **B1 h5 (Kalau predikatnya lebih dari satu)**
   - Kutipan: "Predikat lain biasanya berada di belakang kata seperti who, which, that, because, when, atau if." Marks: `When` berperan `conj`.
   - Masalah: peran `conj` (kata penghubung) dipakai di contoh, tetapi body tidak menyebut istilah itu. Istilah "kata penghubung (connector)" baru muncul di B3 h1.
   - Perbaikan: tambahkan satu frasa di body, misalnya "kata seperti ini disebut kata penghubung (connector)".
   - Masalah kedua: "anggap dulu ia bagian tambahan" kurang tepat untuk klausa that ("The memo states that ..."). Isi klausa itu justru pesan pokok, seperti yang dikatakan B3 h5.
   - Perbaikan kedua: ganti jadi "anggap dulu ia bukan predikat utama".

6. **B1 h4 (Dari predikat, temukan subjeknya)**
   - Kutipan: "inti yang jamak (plural) memakai are atau have, inti yang tunggal (singular) memakai is atau has."
   - Masalah: terlalu mutlak. Ada pengecualian seperti "A number of employees are ..." atau "The number of employees is ...".
   - Perbaikan: tambahkan "umumnya". Pengecualian lengkap cukup di Bahasan lain.

7. **B1 h2 (Seperti apa bentuk predikat?)**
   - Masalah: halaman ini padat. Ada empat contoh, dan tiga gagasan: predikat satu kata, paket dengan kata bantu, serta dua istilah baru (objek dan pelengkap). Itu membebani pelajar dari nol.
   - Perbaikan: pindahkan objek dan pelengkap ke contoh yang sudah memakainya, atau pecah menjadi dua halaman. Selama jumlah halaman ≤ 8, B1 harus dikurangi dulu di halaman lain.
   - Catatan kecil: note "Akhiran -s menunjukkan waktu kini" lebih tepat "-s di kata kerja menandai kini, untuk subjek tunggal orang ketiga".

8. **B2 h6 (Yang jangan ikut dilepas), contoh 1**
   - Kutipan: "The discount does not apply to online orders." Marks: `to online orders` berperan `a`. Note: "to online orders juga penting".
   - Masalah: halaman ini mengajarkan tiga hal yang tidak boleh dilepas (not, objek/pelengkap, tempat setelah be). Contoh ini menambah gagasan keempat yang tidak diumumkan, yaitu keterangan yang wajib karena kata kerjanya. Peran `a` (yang di halaman lain berarti "boleh dilepas") bertabrakan dengan note "penting".
   - Perbaikan: ganti dengan contoh yang murni soal not, misalnya "The store does not accept credit cards."

9. **B2 h4 (Pewatas yang berasal dari kata kerja)**
   - Kutipan: "Pewatas seperti ini biasanya berakhir tepat sebelum predikat utama."
   - Masalah: benar untuk pewatas pada subjek. Tetapi di B2 h7 pewatas yang sama ("made from recycled wood") ada di akhir kalimat, setelah objek.
   - Perbaikan: ubah jadi "Kalau ia menempel pada subjek, ia berakhir tepat sebelum predikat utama."

10. **B3 h6 (Penghubung yang tidak ditulis)**
    - Masalah: pelajar bisa menyimpulkan bahwa that/who selalu boleh dihilangkan.
    - Perbaikan: tambahkan satu kalimat. Itu hanya berlaku bila kata hubungnya menjadi objek di klausanya, dengan tanda subjek baru langsung sesudah kata benda. Contoh yang tidak boleh: "The consultant who trained our staff", karena who adalah subjeknya.

11. **B4 h6 (Surat Part 6), note langkah 3**
    - Kutipan: "Langkah 3: sepuluh hari untuk apa, dan dengan syarat apa."
    - Masalah: "without a late fee" (tanpa denda) bukan syarat, melainkan keuntungan atau ketentuan.
    - Perbaikan: ganti jadi "dan dengan ketentuan apa" atau "dan tanpa apa".

12. **B4 h2 dan h4 (langkah 1)**
    - Masalah: langkah 1 di h1 berbunyi "tandai kata penghubungnya", tetapi marks langkah 1 hanya menandai `and` (h2) dan tidak menandai that/who. Di h4 tidak ada yang ditandai selain predikat. Notenya menjelaskan lewat teks, jadi tidak salah. Tetapi pola tandanya tidak konsisten antarhalaman.
    - Perbaikan: samakan. Beri note "who dan that di sini membuka pewatas, jadi tidak ditandai sebagai pemisah klausa", atau tandai semuanya.

13. **B4 h5, kalimat pembuka body**
    - Kutipan: "Part 5 memakai kalimat tunggal yang padat."
    - Masalah: contohnya punya dua klausa dan tanpa kolom isian, jadi bukan gaya Part 5 yang sebenarnya.
    - Perbaikan: "Di Part 5, kalimat panjang seperti ini juga sering muncul".

14. **B5 h1 (Dari terjemahan kata per kata ke makna), klaim terlalu mutlak**
    - Kutipan: "Maknanya sederhana: lamaranmu tidak diterima."
    - Masalah: biasanya begitu, tetapi isi suratnya tidak menyebut "lamaran".
    - Perbaikan: "Biasanya artinya: lamaranmu tidak diterima".

15. **B5 h1 contoh 2, marks**
    - Kutipan: `is` = `v`, `about to expire` = `c`.
    - Masalah: be about to adalah satu paket predikat (akan segera). Memecahnya jadi `v` + `c` bertentangan dengan pelajaran B1 h2 ("baca paket sekaligus") dan B1 h3 ("to + bentuk dasar bukan predikat").
    - Perbaikan: tandai seluruh `is about to expire` sebagai `v`.

16. **B5 h3 (Kata kecil yang membelokkan makna)**
    - Masalah: ada empat gagasan (but/however, unless, only, not ... until) dan lima contoh dalam satu halaman. Itu terlalu padat untuk pelajar pemula.
    - Perbaikan: pecah menjadi dua halaman, misalnya (but, however) dan (unless, only, not...until). Karena B5 sudah 8 halaman, gabungkan h8 (Ringkasan) dengan h6 atau h7, atau hapus satu contoh agar tetap ≤ 8.

17. **B5 h4 (Kalimat sopan yang sebenarnya permintaan)**
    - Kutipan: "Employees are required to ... berarti 'karyawan wajib ...'."
    - Masalah: "are required to" bukan kalimat sopan yang menyamarkan permintaan. Itu pernyataan kewajiban yang eksplisit, jadi kurang cocok dengan judul halaman.
    - Perbaikan: ubah judul menjadi "Permintaan dan kewajiban dalam kalimat resmi". Atau ganti dengan satu contoh lain seperti "Would you mind ...?" atau "We ask that you ...".

18. **B5 h7 contoh 2**
    - Kutipan: "will be interrupted = akan terhenti".
    - Masalah: "interrupted" lebih tepat "terganggu" atau "terhenti sementara".
    - Perbaikan: "akan terhenti sementara".

19. **B3 h3 (klausa anak vs klausa induk)**
    - Masalah: relatif kecil. B3 h4 membahas klausa relatif sebagai pewatas, tetapi klausa relatif juga klausa anak. Halaman ringkasan B3 h8 hanya menyebut "klausa anak" untuk because/although/if/when.
    - Perbaikan: sebut di h4 satu kalimat bahwa klausa relatif juga bergantung pada kata bendanya.

## Pemeriksaan per kriteria

(1) Istilah dipakai sebelum dijelaskan: temuan 3, 4, 5.
(2) Kalimat Inggris: tidak ada masalah.
(3) Terjemahan: tidak ada yang meleset berarti. Catatan kecil di temuan 11 dan 18.
(4) Klaim mutlak: temuan 6, 9, 10, 14.
(5) Marks: semua teks ada di `en`. Peran bermasalah: temuan 1, 8, 15.
(6) Padat atau lebih dari satu gagasan: temuan 3, 7, 16. Tidak ada V1/V2/V3 maupun soal di berkas ini.
(7) Jumlah halaman dan format judul: sesuai.

VERDIK: PERLU PERBAIKAN
