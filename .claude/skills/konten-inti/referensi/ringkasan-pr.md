# Ringkasan PR standar

Judul, pilih menurut keadaan langkah 5:
- **Kedua** tinjauan Soal selesai (`tinjau.py bandingkan`: semua butir sejalan, **dan** `tinjau.py alasan`: semua butir beralasan akurat; untuk penjelasan: `tinjau.py penjelasan` menstempel semua entri; untuk `ubah_tag`: `tinjau.py tag` menyetujui semua tag): `Konten: <apa dan jumlahnya> (ditinjau AI)`
- Salah satu belum selesai: `Konten: <apa dan jumlahnya> (BELUM selesai ditinjau AI)`. Jangan memakai kata "ditinjau AI" di judul atau isi. Status "belum ditinjau manusia" tidak jadi label di judul atau isi yang tampil; ia hanya ada di komentar HTML tersembunyi di akhir badan PR (templat di bawah).

Isi (isi semua bagian, tulis "tidak ada" bila kosong):

```
## Yang ditambah
<jenis Konten, Konsep, jumlah, sebaran Format Tugas dan diff>

## Peta: yang diambil dan yang ditinggal
- Diambil: <rekomendasi peta.py yang dikerjakan>
- Ditinggal: <3 rekomendasi berikutnya yang tidak dikerjakan>

| Celah | Sebelum | Sesudah |
|---|---|---|
| <baris peta.py, mis. tobe / pertanyaan Is/Are di depan> | <ada/target> | <ada/target> |

## Dibuang saat peninjauan
<jumlah, dan satu baris alasan per pola, mis. "staff is/are ambigu">

## Peninjauan
- Peninjau AI buta: <jumlah butir sejalan / jumlah butir>, <jumlah putaran>
- Peninjau AI alasan: <jumlah butir beralasan akurat / jumlah butir>, <jumlah putaran dan pola yang diperbaiki>
- Peninjau AI tag: <jumlah tag disetujui / jumlah ubah_tag>, <yang ditolak dan Konsep pilihan peninjau>
- Peninjau AI penjelasan: <jumlah entri berstempel / jumlah entri>, <temuan berat dan ringan>, <temuan ringan yang dipertahankan dan alasannya>
- Bukti: `review/konten/<slug>/` (`hasil.json`, `alasan.json`, `hasil-tag.json`, `temuan.json`, stempel)
- Validator: <hasil content-tool validate>
- Peringatan `lengkap.py`: <salin barisnya, mis. "Konsep past: 87 Soal (< 150)">
- Peringatan `tambah.py` dan `peta.py` (posisi, format): <salin dan jelaskan>
- Audio: <audio-check, bila ada Set Dengar>
- Katalog README: <ya, `katalog.py --tulis` dijalankan; sebut angka yang berubah, mis. "ERROR 378 → 418">

## Stempel tinjauan
CI menjalankan `periksa.sh --audio` dan menolak Konten tanpa stempel dan hasil peninjau di `review/konten/**`. CI tidak bisa menilai apakah hasil itu benar dari peninjau, jadi baca contohnya sebelum menyetujui. Merge hanya terhalang bila CI diwajibkan di branch protection (diatur manusia).

| Jenis | Berstempel / ditulis |
|---|---|
| Soal, buta dan alasan (sebut per Format Tugas) | <dari baris "stempel tinjauan cocok, buta dan alasan" tambah.py --tulis> |
| Bacaan, Set Dengar, Adegan | <dari baris "stempel tinjauan cocok" bahan.py --tulis> |
| ubah_soal (alasan) | <dari baris "stempel tinjauan cocok" bahan.py --tulis> |
| ubah_tag | <dari baris "stempel tinjauan cocok" bahan.py --tulis> |
| Konsep baru, ubah_konsep, Entri Kata | <sama; sebut juga jumlah temuan yang ditangani> |

Hasil `tools/konten/periksa.sh`:
<salin keluarannya apa adanya>

## Keraguan akurasi
<pernyataan atau butir yang dikeluarkan karena tidak bisa dipastikan, temuan di Konten lama, entri Kamus yang perlu diperbaiki manusia>

## ID yang dinomori ulang
<pasangan ID lama -> baru dari `nomor_ulang.py`, atau peringatan nomor dari `tambah.py`>

## Soal lama yang penjelasannya diubah
<id, bidang yang diganti, dan sebabnya; salin juga peringatan "Soal lama" dari periksa_baru.py>

## Soal lama yang pindah Konsep
<id, Konsep asal -> Konsep tujuan, alasan; jumlah Soal kedua Konsep sebelum dan sesudah; peringatan diff di luar pita>

## Soal yang dipensiunkan
<id dan alasan>

## Sumber luar dan lisensi
<nama, lisensi, tautan, atau "tidak ada">

<!-- Catatan Claude (tidak tampil): konten di PR ini hanya melewati peninjau AI (peninjau buta dan peninjau alasan; untuk Konsep: peninjau penjelasan). Belum ada tinjauan manusia. -->

— Claude Code
```
