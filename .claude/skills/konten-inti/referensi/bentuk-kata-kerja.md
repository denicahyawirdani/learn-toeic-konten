# V1, V2, V3: bentuk kata kerja

Nomor V hanya sebutan ringkas untuk tiga bentuk kata kerja yang paling sering diajarkan. Jangan pernah menulis nomornya tanpa artinya.

| Nomor | Nama (Indonesia, Inggris) | Dipakai untuk | work | bring | drive |
|---|---|---|---|---|---|
| V1 | bentuk dasar (base form) | kalimat kini untuk I/you/we/they; setelah will, can, must, to, do/does/did | work | bring | drive |
| V2 | bentuk lampau (simple past) | kejadian yang sudah selesai di masa lalu | worked | brought | drove |
| V3 | bentuk ketiga (past participle) | bersama have/has/had (perfect) dan be (pasif); juga sebagai kata sifat | worked | brought | driven |

Catatan penting:
- **V2 adalah bentuk lampau, bukan "present tense".** Present tense memakai V1 (dan bentuk -s/-es untuk he/she/it).
- V3 bukan "bentuk lampau yang ketiga": ia bentuk yang dipakai bersama kata bantu. Pada kata kerja beraturan V2 dan V3 sama (worked); pada kata kerja tak beraturan sering beda (drove, driven).

## Jangan memakai V4 dan V5

Bentuk -ing dan bentuk -s/-es **tidak diberi nomor** di proyek ini. Buku pelajaran memberi nomor yang tidak seragam: sebagian menyebut V4 = bentuk -ing dan V5 = bentuk -s, sebagian lain membalik keduanya. Tata bahasa acuan (mis. Huddleston dan Pullum) memakai nama bentuk, bukan nomor V. Tulis "bentuk -ing (gerund-participle)" dan "bentuk -s/-es (untuk he, she, it)". `tambah.py` dan `bahan.py` menolak V4 dan V5.

## Alasan keputusan (jangan dibalik tanpa persetujuan pemilik proyek)

- Nomor berguna di tempat yang harus dihafal: V2 dan V3 kata kerja tak beraturan (drive, drove, driven). Bentuk -ing dan -s/-es bisa diturunkan dengan aturan, jadi nomor hanya menambah istilah.
- Nomor V4 dan V5 tidak seragam antar sumber (ada yang V4 = -ing, ada yang terbalik), dan V4 menggabungkan fungsi yang justru harus dibedakan (kegiatan sedang berlangsung, gerund, participle).
- Soal TOEIC tidak memakai nomor V.
- Bila kamu menyadur dari sumber luar yang memakai V4 atau V5, terjemahkan ke nama bentuk ("bentuk -ing", "bentuk -s/-es"); jangan menyalin nomornya.
- Keputusan ini sudah dipertimbangkan terhadap pilihan V1 sampai V5 dan catatan "sebagian buku menamai -ing sebagai V4"; pemilik proyek memilih tetap V1 sampai V3 tanpa catatan tambahan.

## Aturan penulisan

1. Pertama kali V1, V2, atau V3 muncul di sebuah teks, tulis dengan nama: `V3 (bentuk ketiga atau past participle, bentuk yang dipakai bersama have dan be)`. Setelah itu boleh `V3` saja.
2. Berikan contoh kalimat yang menunjukkan kenapa bentuk itu dipakai, bukan tabel untuk dihafal.
3. Nomor V pada `tujuan` wajib dijelaskan di `tujuan` itu sendiri; pada `why` dan `whyWrong` wajib dijelaskan di tiap teks. Alat menolak yang melanggar.
