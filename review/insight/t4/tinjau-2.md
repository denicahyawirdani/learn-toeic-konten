# Tinjauan 2: Bab "Struktur kalimat (sentence structure)"

Cakupan: 1 Bab, 5 Bahasan (sentence-basics 8 hlm, subject 8, predicate 8, object 7, complement 7). Halaman dinomori dari 1 di tiap Bahasan. Hanya bab.json yang dibaca.

Pemeriksaan umum:
- Jumlah halaman tiap Bahasan 3–8: semuanya lolos.
- Judul Bab dan Bahasan berformat "Indonesia (English)": lolos.
- Tidak ada V1/V2/V3, soal, atau kuis di teks. Istilah yang dipakai "bentuk dasar", "bentuk lampau", dan "partisip lampau".
- Semua `marks.text` ditemukan di `en`. Peran s/v/o/c/a/m/conj sesuai isi catatan, kecuali yang tercatat di bawah.
- Kalimat Inggris wajar. Terjemahan tidak ada yang meleset.

## Temuan

### WAJIB

1. **Complement, hlm. 2 ("Kata kerja yang diikuti pelengkap")**
   - Kutipan: "coba ganti kata kerjanya dengan to be ... Kalau kalimatnya masih masuk akal, kemungkinan besar kamu sedang melihat pelengkap." Uji ini diulang di hlm. 5: "Kalau bisa diganti to be, umumnya pakai kata sifat."
   - Masalah: uji ini bertabrakan dengan contoh buku sendiri. Object, hlm. 7: "The flight arrived late." memakai `late` sebagai keterangan (a). Kalau arrived diganti was, hasilnya "The flight was late", yang masuk akal. Murid yang memakai uji ini akan salah menandai `late` sebagai pelengkap. Hal yang sama berlaku untuk "The guests left late" atau "She walked home". "Kemungkinan besar" tidak cukup, karena uji ini adalah satu-satunya alat yang diberikan.
   - Perbaikan: tambah syarat bahwa artinya tidak boleh berubah dan kata kerjanya bukan tindakan nyata. Contoh: "arrived late" memang tindakan tiba, sedangkan "seems risky" tidak ada tindakannya. Atau tambah satu contoh tandingan. Sesuaikan juga kalimat uji di hlm. 5.

2. **Predicate, hlm. 6 ("Jebakan: to be yang tidak perlu")**
   - Kutipan: "partisip lampau (past participle) pada kalimat pasif (passive), seperti is checked".
   - Masalah: "partisip lampau" belum pernah dijelaskan. Buku ini memang menghindari V1/V2/V3 dan hanya menyebut "bentuk lampau (past form)" di hlm. 3. Pelajar dari nol tidak tahu bentuk apa yang dimaksud, apalagi bedanya dengan bentuk lampau. Contoh "has been paid" di hlm. 2 baru menjadi pegangan kalau bentuk itu dikenali.
   - Perbaikan: beri satu klausa penjelas, misalnya "bentuk kata kerja yang dipakai sesudah to be pada kalimat pasif: checked, paid, sent". Atau cukup tulis "bentuk seperti checked, paid, sent" tanpa istilah.

### SARAN

3. **Subject, hlm. 1 ("Apa itu subjek?")**
   - Kutipan: "tanyakan 'siapa atau apa yang melakukan ini?'"
   - Masalah: cara ini baru dikoreksi di hlm. 2 (subjek tidak harus pelaku). Untuk "The report is late" atau kalimat pasif, pertanyaan itu menyesatkan.
   - Perbaikan: ubah menjadi "siapa atau apa yang dibicarakan / diberi kabar oleh kata kerja ini?" Pertanyaan "melakukan" boleh jadi cara pertama dengan catatan "sering".

4. **Subject, hlm. 7 dan Object, hlm. 6 (peran `conj`)**
   - Kutipan: `"and"` bermarks role `conj`.
   - Masalah: "kata sambung (conjunction)" tidak pernah diperkenalkan. Peta enam bagian di Sentence-basics hlm. 8 tidak memuat `conj`, jadi murid melihat satu warna baru tanpa penjelasan.
   - Perbaikan: tambahkan catatan di example, misalnya "and = kata sambung (conjunction), penyambung dua bagian". Atau tandai `and` sebagai teks biasa.

5. **Sentence-basics, hlm. 5 ("Bagian tambahan: keterangan dan pewatas")**
   - Masalah: satu halaman memuat dua gagasan baru (A dan M), ditambah paragraf soal membaca subjek utuh atau memisahnya. Ini halaman terpadat di Bahasan itu.
   - Perbaikan: pisah menjadi dua halaman (Bahasan menjadi 9 halaman, melampaui batas 8, jadi gabungkan hlm. 7 dan 8 atau hapus satu contoh). Atau cukup pangkas paragraf terakhir, karena pewatas dibahas lagi di Subject hlm. 5.

6. **Predicate, hlm. 3 dan 4 ("kebiasaan sekarang")**
   - Kutipan: "works untuk kebiasaan sekarang"; "Untuk kebiasaan sekarang, subjek tunggal ... memakai -s/-es".
   - Masalah: contoh "The store has a new owner" adalah keadaan, bukan kebiasaan. Aturan -s/-es juga tidak berlaku sesudah kata kerja bantu (the clerk can work, will send), padahal hlm. 2 baru saja mengenalkannya. Itu klaim yang agak mutlak.
   - Perbaikan: tulis "keadaan atau kebiasaan sekarang". Tambah satu kalimat bahwa sesudah will/can/must kata kerja utama tetap bentuk dasar. Beri satu kalimat tentang have → has sebelum contoh ke-3.

7. **Object, hlm. 3 ("Apa saja yang bisa menjadi objek?")**
   - Kutipan: "Sesudah kata kerja, pakai bentuk objek."
   - Masalah: kalimatnya agak mutlak. Sesudah to be, bentuk kata ganti bisa lain, dan sesudah kata depan memang bentuk objek. Pakai "sesudah kata kerja tindakan". Juga: "Intinya a copy" memakai a sebagai bagian inti, padahal di Subject hlm. 5 inti subjek (head noun) adalah boxes, employees, dan "the catalog" di catatan contoh. Pemakaiannya tidak konsisten antara kata benda saja dan kata benda beserta penentu.
   - Perbaikan: samakan, misalnya "intinya copy (a copy)".

8. **Object, hlm. 4 (objek tak langsung / langsung) dan peran A untuk kata depan**
   - Masalah: istilah "objek tak langsung (indirect object)" dan "objek langsung" diperkenalkan, tetapi `marks` memakai satu peran `o` untuk keduanya. "to the customer", "to the speaker", dan "at the contract" ditandai A, padahal definisi A di Sentence-basics hlm. 5 adalah kapan/di mana/bagaimana/kenapa. Penerima atau pasangan kata kerja yang wajib bukan salah satunya. Catatan contoh sudah menjelaskan dua kasus, tetapi aturan umumnya tidak.
   - Perbaikan: tambah satu kalimat di Sentence-basics hlm. 5 atau hlm. 8, misalnya "bagian berkata depan yang kita tandai sebagai keterangan juga mencakup pasangan kata kerja seperti listen to". Beri tahu juga bahwa kedua `o` pada kalimat dua objek adalah penerima lalu barang.

9. **Complement, hlm. 5 ("kata sifat (adjective), bukan kata keterangan (adverb)")**
   - Masalah: istilah "keterangan (adverbial)" (fungsi) dan "kata keterangan (adverb)" (jenis kata) sangat mirip. Halaman ini tidak membedakannya, dan sebelumnya keduanya muncul tanpa pembeda.
   - Perbaikan: tambah satu kalimat, misalnya "adverb adalah jenis kata (carefully); adverbial adalah peran bagian kalimat (on Monday juga adverbial)".

10. **Complement, urutan halaman**
    - Masalah: hlm. 6 ("Pelengkap atau keterangan?") menyelesaikan kerancuan sesudah to be, yang muncul di hlm. 1–3. Namun ia datang sesudah pelengkap objek (hlm. 4) dan jebakan -ly (hlm. 5), sehingga alur terputus.
    - Perbaikan: pindahkan ke sesudah hlm. 3.

11. **Subject, hlm. 6 ("it dan there")**
    - Masalah: "It is almost five o'clock" menandai `almost five o'clock` sebagai pelengkap (c), sedangkan "The interview is at ten o'clock" (Complement hlm. 6) menandai `at ten o'clock` sebagai keterangan (a). Keduanya konsisten kalau dilihat dari ada atau tidaknya kata depan, tetapi murid bisa bingung.
    - Perbaikan: tambah satu catatan di contoh, misalnya "tanpa kata depan, jadi pelengkap".

12. **Object, hlm. 5 (kata depan yang tidak perlu)**
    - Kutipan: "Jangan sisipkan about, to, atau into sesudahnya."
    - Masalah: kalimatnya terbaca mutlak. Ada attend to dan enter into dengan arti lain. Frasa "dalam arti ini" di kalimat sebelumnya sudah melindungi, tetapi kalimat itu berdiri sendiri. Selain itu "menghubungi ke kantor" bukan kebiasaan lazim bahasa Indonesia.
    - Perbaikan: tambah "dalam arti ini" pada kalimat itu. Ganti "menghubungi ke kantor" dengan contoh yang lebih lazim, misalnya "menghubungi ke nomor itu", atau buang.

## Hal yang sudah baik
- Catatan istilah "predicate" vs "predikat" di Predicate hlm. 1 dan catatan keterangan vs pelengkap di Complement hlm. 6 jujur terhadap perbedaan antarbuku.
- Penggunaan "umumnya/biasanya" sudah merata. Pengecualian kalimat perintah dibahas di dua tempat.
- Ringkasan tiap Bahasan sejalan dengan isi dan tidak menambah istilah baru.

VERDIK: PERLU PERBAIKAN
