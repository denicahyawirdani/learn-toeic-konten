# Peninjau AI

Empat tinjauan, masing-masing sub-agent baru: **buta** (Soal tanpa kunci), **alasan** (Soal lengkap dengan kunci, sesudah buta selesai), **penjelasan** (Konsep dan Entri Kata), dan **tag** (Konsep sebuah Soal). `ubah_soal` hanya butuh tinjauan alasan; `ubah_tag` hanya butuh tinjauan tag.

## Peninjau buta

Penulis cenderung membenarkan tulisannya sendiri. Karena itu peninjau adalah sub-agent baru (Agent tool, `general-purpose`) yang hanya menerima butir tanpa kunci.

1. `python3 tools/konten/tinjau.py siapkan draf.json masuk.json` (tambah `--bahan bahan.json` bila bahannya belum di paket, `--gambar <folder-png>` untuk Part 1). Tiap butir punya `h`: tanda isi butir dan bahannya (Bacaan, Set Dengar, Adegan).
2. Kirim sub-agent dengan prompt ini, dan lampirkan isi `masuk.json`:

   > Kamu peninjau soal bahasa Inggris untuk Pelajar Indonesia (gaya TOEIC). Untuk tiap butir di bawah, tanpa melihat kunci: (a) pilih jawaban yang benar; (b) tentukan apakah ada pilihan LAIN yang juga bisa diterima penutur asli atau guru tata bahasa (termasuk variasi Inggris Amerika/Inggris dan penggunaan informal yang umum). Bersikaplah keras: cari alasan satu pilihan lain bisa benar. Untuk format ERROR, pilih bagian yang salah dan nyatakan jika ada bagian lain yang juga salah. Untuk LISTEN, andalkan teks `say`. Bila butir punya `context` (adegan yang dibaca Pelajar bersama soal), nilai juga: apakah `context` membocorkan jawaban, atau apakah jawaban hanya bisa dipastikan karena `context` memaksanya padahal kalimatnya sendiri menerima pilihan lain? Bila ya, isi `ada_jawaban_lain` true dan jelaskan di `catatan`. Salin `h` tiap butir persis apa adanya; `ada_jawaban_lain` harus true atau false (bukan teks). Keluarkan JSON saja: `[{"n":1,"h":"<salin dari butir>","jawaban":["..."],"ada_jawaban_lain":false,"catatan":"..."}]`. Jangan memperbaiki butir; hanya menilai.

3. Simpan keluarannya ke `hasil.json`, lalu `python3 tools/konten/tinjau.py bandingkan draf.json hasil.json` (dengan `--bahan bahan.json` yang sama seperti di nomor 1). Alat menolak hasil yang `h`-nya tidak cocok dengan butir saat ini ("tinjau ulang"), `ada_jawaban_lain` yang bukan true/false, dan butir berulang. Alat menulis stempel `draf.json.tinjau.json`: hash isi tiap butir yang sejalan beserta isi bahan yang dirujuknya. Dengan `--bahan`, Bacaan, Set Dengar, dan Adegan yang semua Soalnya di draf sejalan dicatat di `bahan.json.tinjau.json`; `bahan.py --tulis` menolak bahan yang tidak tercatat di sana. `tambah.py --tulis` menolak butir yang hash-nya tidak ada di stempel, jadi tinjauan ini tidak bisa dilewati. Pemeriksaan tanpa `--tulis` tetap jalan tanpa stempel.
4. Butir yang ditandai (jawaban beda dari kunci atau ada jawaban lain) dibuang atau ditulis ulang sampai tidak ambigu. Jangan membela butirnya; bila peninjau ragu, buang.
5. Setelah perbaikan, ulangi dari nomor 1 dengan peninjau baru untuk butir yang berubah. Perubahan sekecil apa pun pada butir, atau pada Bacaan, transkrip, atau kisi Adegan yang dirujuknya, membatalkan stempelnya. Kecuali: bila hanya `answer`, `why`, atau `whyWrong` yang berubah (tidak dilihat peninjau buta, jadi `h` tetap), cukup jalankan `bandingkan` lagi dengan hasil yang sama (bila sudah ada beberapa putaran: semuanya, berurutan `hasil.json`, `hasil-2.json`, ...; putaran lama boleh melapor "tinjau ulang" untuk butir yang diubah kemudian, yang harus bersih adalah putaran terakhir; `n` boleh bergeser karena ada butir yang dibuang, alat mencocokkan lewat `h`), tetapi tinjauan **alasan** butir itu wajib diulang. `hasil.json` tinjauan ulang cukup berisi butir yang berubah (dengan `n` dari `draf.json` terbaru); butir lain memakai stempel lama. Simpan sebagai berkas baru (`hasil-2.json`, `hasil-3.json`, ...), jangan menimpa putaran lama: CI mencari `h` tiap Soal di semua `hasil*.json` folder itu. `hasil.json` lama ditolak untuk butir yang sudah diubah. Jangan menulis `hasil.json` atau stempel sendiri: alat tidak bisa membedakannya dari tinjauan sungguhan.

Peninjau yang sama tidak dipakai untuk memeriksa tulisan penulisnya sendiri. Jangan pernah membocorkan `answer`, `why`, atau `whyWrong` ke peninjau buta.

## Tanda bahaya hasil tinjauan
- Peninjau yang menulis `hasil.json`/`alasan.json` lewat skrip yang menandai semua butir sama ("semua akurat") tidak sah: ulangi dengan peninjau baru dan larang skrip penanda massal. Pada pemakaian nyata, peninjau ulang menemukan butir yang luput dari peninjau pertama.
- Peninjau penjelasan tidak pernah berhenti menemukan temuan ringan kelengkapan. Hentikan putaran bila tidak ada temuan `berat` dan semua temuan `akurasi` sudah diperbaiki; temuan ringan kelengkapan boleh dipertahankan dengan alasan tertulis di `tindakan`.
- Bila ERROR interaksi dua bagian atau `context` bocor ditandai, jangan mengakali dengan tambahan kecil di kalimat; ganti format (REWRITE/MCQ) atau netralkan `context`.

## Peninjau alasan (langkah 5b)

`why` dan `whyWrong` adalah teks yang dibaca Pelajar saat ia salah, dan peninjau buta tidak melihatnya. Jalankan ini sesudah semua butir sejalan.

1. `python3 tools/konten/tinjau.py siapkan-alasan draf.json masuk-alasan.json` (tambah `--bahan bahan.json` bila bahannya belum di paket). `h` di sini mencakup kunci dan alasan, jadi beda dari `h` peninjau buta.
2. Kirim sub-agent baru (bukan penulis, bukan peninjau buta) dengan prompt ini dan isi `masuk-alasan.json`:

   > Kamu guru bahasa Inggris untuk Pelajar Indonesia level pemula-menengah (gaya TOEIC). Tiap butir di bawah lengkap dengan kunci (`answer`), alasan kunci (`why`), dan alasan tiap pilihan salah (`whyWrong`). Nilai ALASANNYA, bukan soalnya. Sebuah butir `akurat` hanya bila semuanya benar: (a) tiap pernyataan tata bahasa, arti kata, dan terjemahan akurat, dan tidak terlalu mutlak bila aturannya punya pengecualian umum; (b) `why` benar-benar menjelaskan kenapa kunci cocok di kalimat INI; (c) tiap `whyWrong` membahas pilihan yang ditempelinya, menyebut sebab konkret, dan tidak hanya berkata "salah"; (d) `why` dan semua `whyWrong` tidak saling bertentangan, dan tidak menyiratkan bahwa pilihan salah sebenarnya benar; (e) `whyWrong` sebuah pilihan bisa dibaca sendiri, tidak merujuk pilihan lain dengan nomor atau urutan (urutannya diacak); (f) `prompt` dan `context` tidak membocorkan kunci; (g) pemula bisa memahaminya: istilah tata bahasa dua bahasa, tidak ada istilah tanpa penjelasan. Bersikaplah keras: cari satu kalimat yang keliru di tiap butir. Salin `h` persis apa adanya. Keluarkan JSON saja: `[{"n":1,"h":"<salin dari butir>","akurat":true,"catatan":""}]`; bila `akurat` false, `catatan` mengutip kalimat yang bermasalah dan menjelaskan kenapa. Jangan memperbaiki; hanya menilai.

3. Simpan keluarannya ke `alasan.json` apa adanya, lalu `python3 tools/konten/tinjau.py alasan draf.json alasan.json` (dengan `--bahan` yang sama). Butir yang akurat distempel di `draf.json.alasan.json`.
4. Butir yang ditandai: perbaiki alasannya (atau buang butirnya), jalankan `tambah.py`, `bandingkan` lagi (semua putaran `hasil*.json` berurutan, lihat nomor 5 peninjau buta), lalu ulangi dari nomor 1 dengan peninjau baru. `alasan.json` tinjauan ulang cukup berisi butir yang berubah; simpan sebagai `alasan-2.json` dan seterusnya, jangan menimpa.

**Untuk `ubah_soal`** (penjelasan Soal lama): pakai prompt yang sama, dengan `bahan.json` di tempat `draf.json`: `tinjau.py siapkan-alasan bahan.json masuk-alasan.json`, lalu `tinjau.py alasan bahan.json alasan.json`. Alat menyusun tiap butir lengkap dari paket sesudah perubahan diterapkan (`n` = urutan di `ubah_soal`), dan menolak perubahan yang melanggar aturan sebelum dikirim. `h` mencakup kunci, `why`, `whyWrong`, `context`, dan bahan yang dirujuk; mengubah salah satunya membatalkan stempel `bahan.json.alasan.json`, yang diminta `bahan.py --tulis`. Butir yang ditandai: perbaiki `bahan.json`, lalu ulangi (tanpa `tambah.py` dan `bandingkan`). Bila `context` berubah, tegaskan poin (f) ke peninjau.

Kalibrasi peninjau alasan (9 butir: 5 benar, 4 dengan alasan sengaja dirusak: klaim salah, alasan 'Salah.' tanpa sebab, rujukan urutan plus implikasi pilihan salah benar, alasan yang menyiratkan bentuk salah boleh): 4 dari 4 yang rusak ditandai, 5 dari 5 yang benar diterima. Pemakaian pertama pada 116 Soal yang sudah lolos tinjauan buta: 16 butir (14%) ditandai (klaim aturan keliru seperti 'I subjek jamak' dan 'yesterday menuntut didn't', alasan terlalu mutlak, istilah tanpa padanan, `prompt`/`context` yang membocorkan kunci). Jadi tinjauan buta saja tidak cukup; keduanya wajib.

`tambah.py` hanya menolak alasan yang jelas kosong (pengulangan kata, atau hanya "salah" dan "tidak cocok"); benar atau tidaknya tetap tugas peninjau ini. Prompt ini sudah dikalibrasi (lihat di atas).

## Kalibrasi peninjau buta

Bila prompt peninjau diubah, uji dulu dengan campuran butir yang dikenal bermasalah (mis. dari [jebakan-ambigu.md](jebakan-ambigu.md)) dan butir yang jelas benar. Peninjau yang layak menandai jebakan dan tidak menandai butir benar. Kalibrasi pertama (8 butir): 3 jebakan ambigu terdeteksi semua, satu ambiguitas yang tidak direncanakan juga terdeteksi, 2 butir benar tidak ditandai.

Kalibrasi kedua (prompt dengan `h` dan `context`, 8 butir: 5 bersih, 3 ERROR interaksi dua bagian yang sengaja ambigu): 5 butir bersih tidak ditandai (tidak ada alarm palsu dari `context`); 2 dari 3 ambigu ditandai, 1 (`didn't delivered`) lolos. Jadi peninjau tidak boleh dijadikan satu-satunya penjaga untuk ERROR interaksi dua bagian; penulis wajib menghindarinya (lihat jebakan-ambigu.md), peninjau hanya jaring kedua.

## Varian per jenis Konten

Prompt dasar di atas dipakai untuk Soal teks. Untuk jenis lain, tambahkan ini ke prompt (dan tetap tanpa kunci):

- **Bacaan**: butir `masuk.json` memuat `bacaan` (teks). Tambahkan: "Jawab hanya dari teks. Untuk Part 6, nyatakan jika teks dengan jawabanmu tidak koheren, atau jika dua pilihan sama-sama membuat teks wajar. Untuk Part 7, nyatakan jika jawaban tidak bisa dibuktikan dari teks."
- **Dengar (Part 3/4)**: butir memuat `transkrip`. Tambahkan: "Jawab hanya dari transkrip." Untuk Part 2 (hanya `say`): "Pilih tanggapan terbaik; tandai bila dua tanggapan sama-sama bisa menjawab (termasuk menghindar yang sopan)."
- **Adegan (Part 1)**: butir memuat `gambar` (jalur PNG). Tambahkan: "Buka gambar dengan alat baca gambar. Pertama deskripsikan apa yang kamu lihat dalam satu kalimat (di kolom `catatan`, awali dengan `LIHAT:`), lalu pilih pernyataan terbaik. Deskripsinya minimal 20 karakter dan menyebut siapa atau apa yang terlihat. Tandai bila dua pernyataan sama-sama cocok dengan gambar atau objek utama tidak bisa dikenali." Tambahkan juga: "Bila gambar tidak bisa dibuka, tulis `LIHAT: tidak bisa membuka gambar` dan jangan menebak." `bandingkan` menganggap butir tanpa deskripsi `LIHAT:` yang bermakna, atau dengan catatan seperti itu (juga yang mengaku menebak), belum ditinjau. `siapkan` menolak PNG yang tidak ada atau yang bukan render kisi Adegan yang sekarang.

## Peninjau penjelasan (Konsep baru, `ubah_konsep`, Entri Kata)

`bahan.py --tulis` menolak entri tanpa stempel ini. Tidak ada kunci; yang dinilai adalah teksnya.

1. `python3 tools/konten/tinjau.py siapkan-penjelasan bahan.json masuk-penjelasan.json`. Tiap entri punya `h`: tanda isi entri itu.
2. Kirim sub-agent baru dengan prompt ini dan isi `masuk-penjelasan.json`:

   > Kamu guru bahasa Inggris untuk Pelajar Indonesia level pemula-menengah. Baca tiap entri. Daftarkan (a) setiap pernyataan yang tidak akurat atau terlalu mutlak (sebutkan pengecualian yang kamu tahu), (b) istilah yang dipakai tanpa dijelaskan, (c) bagian yang akan membingungkan pemula dan kenapa, (d) contoh yang tidak mendukung klaimnya. Untuk Entri Kata, periksa juga bahwa `cls` (Kelas Kata) cocok dengan arti, `use`, dan contohnya. Beri `tingkat`: `berat` = menyesatkan atau salah, `ringan` = benar tetapi kurang lengkap atau kurang jelas. Salin `h` entri persis apa adanya di tiap temuan. Keluarkan JSON saja: `[{"h":"<salin dari entri>","tingkat":"berat|ringan","jenis":"akurasi|istilah|bingung|contoh","kutipan":"...","masalah":"..."}]`. Untuk entri tanpa temuan sama sekali, tulis `{"h":"<salin dari entri>","bersih":true}`. Tiap entri harus muncul minimal sekali.

3. Simpan keluarannya ke `temuan.json` apa adanya. Di tiap temuan tambahkan `"ditangani": true` dan `"tindakan": "<apa yang diubah, atau alasan dipertahankan>"`. Jangan menghapus temuan dan jangan mengubah `tingkat` atau `h`.
4. Temuan `berat`: teks entrinya harus diubah. Itu mengubah `h`, jadi entri itu ditinjau ulang dari nomor 1 dengan peninjau baru; tambahkan hasilnya ke `temuan.json` yang sama. Alat mengingat `h` yang pernah mendapat temuan `berat`, jadi teks yang sama tidak bisa lolos walaupun temuannya dihapus. Temuan `ringan` boleh dipertahankan dengan alasan; bila teksnya kamu ubah, entri itu juga ditinjau ulang. Temuan akurasi yang tidak bisa dipastikan dikeluarkan dari teks dan dilaporkan di PR.
5. `python3 tools/konten/tinjau.py penjelasan bahan.json temuan.json`. Hanya entri yang `h`-nya cocok dengan tinjauan dan bebas temuan `berat` yang distempel di `bahan.json.tinjau.json`. Entri yang tidak berubah memakai stempel lama. `[]` tidak diterima untuk entri yang belum pernah ditinjau.

## Peninjau tag (`ubah_tag`)

Peninjau memilih Konsep sendiri dari daftar, tanpa tahu Konsep asal, Konsep tujuan, kunci, atau penjelasannya. Jangan memberi tahu bahwa Soal itu akan dipindah, dan jangan menyebut ID-nya (ID memuat nama Konsep asal).

1. `python3 tools/konten/tinjau.py siapkan-tag bahan.json masuk-tag.json`. Isinya `konsep` (id, nama, bab, inti semua Konsep) dan `butir` (soal tanpa kunci, dengan `bacaan` atau `transkrip` bila ada). `h` mencakup ID, Konsep tujuan, dan isi butir.
2. Kirim sub-agent baru (bukan penulis) dengan prompt ini dan isi `masuk-tag.json`:

   > Kamu ahli kurikulum tata bahasa dan kosakata TOEIC untuk Pelajar Indonesia. `konsep` adalah daftar Konsep yang tersedia; `butir` adalah Soal tanpa kunci. Untuk tiap butir: (a) jawab dulu soalnya untuk dirimu sendiri; (b) tentukan pengetahuan apa yang membedakan jawaban benar dari pilihan lain, bukan kata atau topik yang kebetulan muncul di kalimat; (c) pilih SATU Konsep dari daftar yang paling tepat mengajarkan pengetahuan itu. Bila dua Konsep mungkin, pilih yang lebih khusus. Isi `yakin` true bila Konsep itu jelas paling tepat, false bila Konsep lain sama kuatnya; sebut Konsep lain itu di `alasan`. Nilai tiap butir sendiri-sendiri; jangan memakai skrip yang mengisi semua butir sama. Salin `h` persis apa adanya dan tulis `konsep` persis seperti `id` di daftar. Keluarkan JSON saja: `[{"n":1,"h":"<salin dari butir>","konsep":"<id Konsep>","yakin":true,"alasan":"<pengetahuan yang diuji, satu kalimat>"}]`.

3. Simpan keluarannya ke `hasil-tag.json` apa adanya, lalu `python3 tools/konten/tinjau.py tag bahan.json hasil-tag.json`. Butir distempel di `bahan.json.tag.json` hanya bila Konsep pilihan peninjau sama dengan Konsep tujuan dan `yakin` true. `yakin` yang bukan true/false, `alasan` kosong, atau id Konsep yang tidak dikenal berarti belum ditinjau, bukan ditolak.
4. Butir yang ditolak diingat di stempel: pasangan Soal dan Konsep tujuan yang sama tidak lolos lagi lewat peninjau lain. Bila pilihan peninjau masuk akal, ganti Konsep tujuannya (`h` berubah) dan tinjau ulang dengan peninjau baru; jangan memberi tahu pilihan peninjau sebelumnya. Selain itu hapus entrinya dan laporkan di PR. Putaran berikutnya disimpan sebagai `hasil-tag-2.json` dan cukup berisi butir yang berubah.

Kalibrasi: prompt ini BELUM dikalibrasi. Sebelum pemakaian pertama, uji dengan `ubah_tag` buatan di salinan repo: campur Soal yang jelas salah Konsep dan Soal yang tag-nya sudah benar tetapi diberi tujuan yang salah. Peninjau yang layak menyetujui kelompok pertama dan menolak semua kelompok kedua. Catat jumlah dan hasilnya di sini. Pasangan yang paling mudah tertukar perlu ikut diuji: `tobe` dan `agreement`, `simplepresent` dan `agreement`.

## Bukti yang diperiksa CI

`periksa_baru.py` (lewat `periksa.sh` dan CI) membandingkan paket dengan branch tujuan. Tiap Konten baru atau berubah harus punya jejak berpasangan di satu folder `review/konten/<slug>/`:

| Konten | Stempel | Hasil dengan `h` yang sama |
|---|---|---|
| Soal baru | `*.tinjau.json` dan `*.alasan.json` | `hasil*.json` (jawaban sama dengan kunci, tanpa jawaban lain) dan `alasan*.json` (`akurat` true) |
| `ubah_soal` | `bahan.json.alasan.json` | `alasan*.json` |
| `ubah_tag` | `bahan.json.tag.json` | `hasil-tag*.json` (`konsep` sama dengan Konsep Soal sekarang, `yakin` true) |
| Konsep, Entri Kata | `bahan.json.tinjau.json` (Konsep juga butuh `bahan.json`-nya) | `temuan.json` (bersih atau ditangani, tanpa temuan berat) |
| Bacaan, Set Dengar, Adegan | `bahan.json.tinjau.json` | `hasil*.json` Soal yang merujuknya |

Pensiun dan `credits` tidak butuh stempel. Semua hasil untuk `h` yang sama harus lolos: bila satu peninjau menandai sebuah butir, meminta peninjau lain tanpa mengubah teksnya tidak menghapus tanda itu. Pesan "tanpa bukti tinjauan" berarti tinjauannya belum ada, isinya berubah sesudah ditinjau, atau berkas hasilnya tidak ikut di-commit.

CI hanya menandai merah. Supaya konten tanpa bukti tidak bisa digabung, manusia harus mewajibkan pemeriksaan `validate` di branch protection `main` dan melarang push langsung ke `main` (push ke `main` dibandingkan dengan dirinya sendiri, jadi selalu lolos).

Alat tidak bisa memastikan bahwa `hasil.json`, `alasan.json`, `hasil-tag.json`, atau `temuan.json` memang berasal dari peninjau atau bahwa tindakannya benar; itu tanggung jawab sesi yang menjalankannya. Stempel dan hasil bisa dipalsukan oleh yang berniat, tetapi tidak lagi tanpa jejak. Karena itu berkas-berkas itu ikut di-commit di `review/konten/<slug>/` supaya manusia bisa memeriksanya.

## Menjalankan banyak tiket (sesi tingkat atas)

Pelajaran dari 18 Konsep × beberapa tiket (≈ 3.000 Soal):
- **Penulis berhenti di langkah 4.** Sesi atas menjalankan `siapkan` dan `siapkan-alasan` (satu skrip kecil per folder membantu), lalu memanggil peninjau. Satu peninjau boleh memeriksa beberapa berkas masuk (≈ 40 sampai 60 butir per agent), asal tiap hasil ditulis ke `hasil.json` atau `alasan.json` di folder berkas masuknya. Peninjau buta dan peninjau alasan tetap agent berbeda, dan keduanya berbeda dari penulis.
- **Prompt peninjau selalu memuat**: "baca HANYA berkas ini", "jangan pakai skrip penanda massal (nilai tiap butir sendiri)", `h` disalin persis, dan jalur keluaran. Peninjau yang hasilnya dibuat skrip penanda massal ditolak (lihat "Tanda bahaya").
- **Mencocokkan**: `tinjau.py bandingkan draf.json hasil.json` (semua putaran berurutan: `hasil.json`, `hasil-2.json`, ...) dan `tinjau.py alasan draf.json alasan.json` (semua putaran). Untuk folder dengan beberapa draf, nama hasil mengikuti draf (`hasil-p2.json`, `alasan-set-2.json`) dan `--bahan` hanya untuk draf yang merujuk bahan.
- **Butir ditandai**: kirim ke penulisnya (SendMessage) dengan jalur `alasan.json` atau `hasil.json` dan butir yang gagal; penulis memperbaiki `draf.json` (bukan prompt, pilihan, atau kunci bila tidak perlu) dan menjalankan `tambah.py` lagi. Sesi atas lalu menjalankan `siapkan` atau `siapkan-alasan` lagi (`masuk-2.json`, `masuk-alasan-2.json`) dan memanggil peninjau **baru** hanya untuk butir yang berubah (hasil: `hasil-2.json`, `alasan-2.json`). Mengubah `why` atau `whyWrong` membatalkan stempel alasan; mengubah `prompt`, pilihan, `context`, atau bahan membatalkan stempel buta. Ulangi sampai putaran terakhir bersih untuk tiap `h`. Jangan menulis stempel atau hasil sendiri.
- **Hasil yang tidak sah dibuang**: putaran yang formatnya ditolak (mis. Part 1 tanpa `LIHAT:`) tidak pernah sah; hapus berkasnya sebelum commit supaya `periksa_baru.py` tidak membaca dua hasil untuk `h` yang sama. Putaran sah yang hanya sudah usang (butir sudah diubah) tetap disimpan.
- **Batas pengulangan**: butir yang tetap gagal sesudah dua perbaikan dibuang atau diganti formatnya, bukan dibela.

## Aturan alasan yang ketat (hasil pemakaian nyata)

Peninjau alasan menandai pola berikut; penulis menghindarinya sejak awal:
1. **Istilah dua bahasa pada kemunculan pertama di teks yang dibaca Pelajar**: kata kerja (verb), kata benda (noun), kata sifat (adjective), jamak (plural), tunggal (singular), terhitung (countable), tak terhitung (uncountable), bentuk dasar (base form), klausa (clause), dst. Berlaku per butir (tiap butir dibaca sendiri) dan juga untuk teks pilihan jawaban bila memuat istilah.
2. **`whyWrong` tidak boleh menyatakan atau memparafrasekan isi kunci.** Alasan penyingkir cukup menyebut hal yang membantah pilihan salah itu (kutipan transkrip yang relevan) atau "hal itu tidak disebut"; kalimat penutup seperti "yang benar adalah ..." atau "yang sakit adalah dokternya" membuka kunci ke butir lain dalam Set yang sama. Soal dengar Part 3/4 paling sering kena ini.
3. **Terlalu mutlak**: "selalu", "tidak pernah", "hanya", "semua" (mis. "faktur tidak pernah memuat jangka waktu", "any memerlukan kata negatif"). Pakai "umumnya" atau "biasanya", atau sebut batasnya ("di sini").
4. **Kalimat yang tidak berdiri sendiri**: `whyWrong` yang bergantung pada pilihan lain ("sama seperti pilihan pertama") atau `why` yang tanpa subjek.
5. **Arti atau klaim yang keliru**: arti frasa yang sebenarnya inferensi konteks ("The other chairs berarti kursi yang masih kurang" → "di surel ini, ..."), atau penjelasan peran kata yang salah ("Any berarti apakah ada").
6. **Kutipan yang tidak cocok dengan teks**: kutipan Inggris di alasan harus sama persis dengan transkrip, teks, atau `say` (cocokkan dengan skrip sebelum meninjau).
7. **`prompt` atau `context` yang membocorkan kunci** (mis. `context` "memuji anggota timnya" menyisakan satu sifat positif; prompt "kenapa tamu tidak perlu membayar" menjelaskan arti kunci). Netralkan konteksnya.
8. **Pernyataan Part 1 tentang gambar** harus cocok dengan PNG yang tampak (posisi, warna); peninjau alasan membuka PNG.

## Peninjau Insight

Insight tidak punya stempel hash; buktinya berkas `review/insight/tN/tinjau*.md` yang dikomit. Peninjau berperan sebagai Pelajar dari nol yang sekaligus penyunting, hanya membaca satu berkas `bab.json` fragmen, tidak mengedit, dan menulis temuan WAJIB atau SARAN per halaman dengan `VERDIK:` di akhir. Pemeriksaannya: istilah dipakai sebelum dijelaskan (termasuk label `marks`), kalimat Inggris salah, terjemahan meleset, klaim terlalu mutlak, `marks` (teks ada di `en`, peran benar menurut konvensi buku), deretan bentuk kata kerja, halaman lebih dari satu gagasan, 3 sampai 8 halaman, judul `Indonesia (English)`. Alur lengkap, termasuk putaran peninjauan dan konvensi buku: [konten-insight](../../konten-insight/SKILL.md).

## Batas pemakaian (rate limit) dan agen terputus

Agen (penulis atau peninjau) bisa terhenti di tengah dengan galat 429 ("5-hour limit" atau "weekly limit"). Hasil kerja yang sudah ditulis ke berkas tersimpan. Cara melanjutkan: tunggu tanggal pulih yang disebut galat, lalu `SendMessage` ke agen yang sama (jangan membuat duplikat) dengan perintah memeriksa dulu apa yang sudah ia kerjakan. Peninjau buta yang terputus tanpa menulis hasil lengkap diganti peninjau baru; hasil `hasil.json` yang formatnya tidak valid dihapus sebelum commit. Rancang pekerjaan paralel supaya tiap agen mandiri (berkas keluarannya sendiri) dan tidak berbagi folder scratchpad.
