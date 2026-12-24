# V1, V2, V3: bentuk kata kerja

Nomor V hanya sebutan ringkas untuk tiga bentuk kata kerja yang paling sering diajarkan. Jangan pernah menulis nomornya tanpa artinya.

| Nomor | Nama (urutan, Indonesia, Inggris) | Dipakai untuk | work | bring | drive |
|---|---|---|---|---|---|
| V1 | bentuk pertama = bentuk dasar (base form) | kalimat kini untuk I/you/we/they; setelah will, can, must, to, do/does/did | work | bring | drive |
| V2 | bentuk kedua = bentuk lampau (simple past) | kejadian yang sudah selesai di masa lalu | worked | brought | drove |
| V3 | bentuk ketiga = past participle | bersama have/has/had (perfect) dan be (pasif); juga sebagai kata sifat | worked | brought | driven |

Catatan penting:
- **V2 adalah bentuk lampau, bukan "present tense".** Present tense memakai V1 (dan bentuk -s/-es untuk he/she/it).
- V3 bukan "bentuk lampau yang ketiga": ia bentuk yang dipakai bersama kata bantu. Pada kata kerja beraturan V2 dan V3 sama (worked); pada kata kerja tak beraturan sering beda (drove, driven).

## Jangan memakai V4 dan V5

Bentuk -ing dan bentuk -s/-es **tidak diberi nomor** di proyek ini. Buku pelajaran memberi nomor yang tidak seragam: sebagian menyebut V4 = bentuk -ing dan V5 = bentuk -s, sebagian lain membalik keduanya. Tata bahasa acuan (mis. Huddleston dan Pullum) memakai nama bentuk, bukan nomor V. Tulis "bentuk -ing (gerund-participle)" dan "bentuk -s/-es (untuk he, she, it)". `tambah.py` dan `bahan.py` menolak V4 dan V5 di semua bidang teks, huruf besar maupun kecil.

## Alasan keputusan (jangan dibalik tanpa persetujuan pemilik proyek)

- Nomor berguna di tempat yang harus dihafal: V2 dan V3 kata kerja tak beraturan (drive, drove, driven). Bentuk -ing dan -s/-es bisa diturunkan dengan aturan, jadi nomor hanya menambah istilah.
- Nomor V4 dan V5 tidak seragam antar sumber (ada yang V4 = -ing, ada yang terbalik), dan V4 menggabungkan fungsi yang justru harus dibedakan (kegiatan sedang berlangsung, gerund, participle).
- Soal TOEIC tidak memakai nomor V.
- Bila kamu menyadur dari sumber luar yang memakai V4 atau V5, terjemahkan ke nama bentuk ("bentuk -ing", "bentuk -s/-es"); jangan menyalin nomornya.
- Keputusan ini sudah dipertimbangkan terhadap pilihan V1 sampai V5 dan catatan "sebagian buku menamai -ing sebagai V4"; pemilik proyek memilih tetap V1 sampai V3 tanpa catatan tambahan.

## Aturan penulisan

1. Pertama kali V1, V2, atau V3 muncul di sebuah teks, tulis dengan urutan dan nama: `V1 (bentuk pertama atau bentuk dasar, base form)`, `V2 (bentuk kedua atau bentuk lampau, simple past)`, `V3 (bentuk ketiga atau past participle, bentuk yang dipakai bersama have dan be)`. Setelah itu boleh `V3` saja.
1a. Di `tujuan` Konsep, sebelum nomor pertama, tulis satu kalimat: "V adalah singkatan verb (kata kerja), dan angkanya urutan bentuk: V1 bentuk pertama, V2 kedua, V3 ketiga." Alat `bahan.py` menolak `tujuan` tanpa kalimat itu.
2. Berikan contoh kalimat yang menunjukkan kenapa bentuk itu dipakai, bukan tabel untuk dihafal.
3. Konsep: nomor V di `tujuan` dijelaskan di `tujuan`; `ringkas` dan `contoh` tampil di layar yang sama, jadi cukup mengikuti `tujuan`. Begitu juga `istilah` dan Entri Grammar (`gram`, `gram_ex`). `cek` dan `hint` (layar latihan) harus berdiri sendiri. Soal: tiap teks (`prompt`, `context`, tiap pilihan, `why`, tiap `whyWrong`) wajib menjelaskan sendiri; di `prompt` dan pilihan lebih baik sebut nama bentuknya saja ("bentuk dasar"). Entri Kata: tiap entri berdiri sendiri. Alat menolak yang melanggar.
4. Bentuk yang diterima alat: `V2 (bentuk kedua ...)`, `V2, bentuk kedua ...`, atau `V2: bentuk kedua ...` (tanda kurung, koma, atau titik dua tepat sesudah nomor, lalu kata urutan dalam 60 karakter). Contoh boleh disisipkan: `V2 (mis. went; bentuk kedua)`. Yang dinilai adalah kata urutan **pertama** sesudah nomor, dan kata itu harus menerangkan bentuk (`bentuk kedua`, bukan `kedua` atau `kata kedua di kalimat ini`). Jadi `V2 (bentuk ketiga ...)` dan `V1, V2, V3 (bentuk ketiga ...)` tidak menjelaskan V1 atau V2. `v2`, `V 2`, `V-2`, `V_2`, `V.2`, `V(2)`, `V₂`, `V２`, `V-II`, `Verb 2`, dan `Verb form 2` diperlakukan sama dengan `V2`; angka di atas 3 (juga `V.4`, `verb IV`) selalu ditolak.

## Tambahan dari uji peninjau buta (Konsep past/future)
- Setelah kalimat "V adalah singkatan verb", beri satu baris per kata kerja yang menjajarkan ketiganya, mis. `go - went - gone` (V1 - V2 - V3), jangan menyebar V1, V2, V3 di kalimat terpisah saja.
- Tulis satu kalimat bahwa bentuk -s dan -ing tidak diberi nomor di sini (disebut dengan namanya), supaya pelajar yang pernah melihat "V4/V5" di buku lain tidak bingung.
- Jangan menjelaskan V dengan menyangkal ("V2 bukan present tense") saja; sebut dulu apa V2 itu, sangkalan hanya tambahan dan hanya di tempat ia relevan (Konsep past, bukan future).
- `will + V3` salah hanya bila will langsung diikuti V3 (will sent); `will be sent` (pasif) benar, bahas di Konsep lain.
