# Ringkasan PR standar

Judul, pilih menurut keadaan langkah 5:
- Tinjauan buta selesai (`tinjau.py bandingkan`: semua butir sejalan; untuk penjelasan: tidak ada temuan `berat`): `Konten: <apa dan jumlahnya> (ditinjau AI, belum ditinjau manusia)`
- Belum selesai: `Konten: <apa dan jumlahnya> (BELUM ditinjau AI, belum ditinjau manusia)`. Jangan memakai kata "ditinjau AI" di judul atau isi.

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
- Peninjau AI buta: <jumlah butir sejalan / jumlah butir>
- Validator: <hasil content-tool validate>
- Peringatan `lengkap.py`: <salin barisnya, mis. "Konsep past: 87 Soal (< 100)">
- Peringatan `tambah.py` dan `peta.py` (posisi, format): <salin dan jelaskan>
- Audio: <audio-check, bila ada Set Dengar>

## Stempel tinjauan
CI tidak memeriksa stempel, jadi periksa di sini.

| Jenis | Berstempel / ditulis |
|---|---|
| Soal (sebut per Format Tugas) | <dari baris "stempel tinjauan cocok" tambah.py --tulis> |
| Bacaan, Set Dengar, Adegan | <dari baris "stempel tinjauan cocok" bahan.py --tulis> |
| Konsep baru, ubah_konsep, Entri Kata | <sama; sebut juga jumlah temuan yang ditangani> |

Hasil `tools/konten/periksa.sh`:
<salin keluarannya apa adanya>

## Keraguan akurasi
<pernyataan atau butir yang dikeluarkan karena tidak bisa dipastikan, temuan di Konten lama, entri Kamus yang perlu diperbaiki manusia>

## Soal yang dipensiunkan
<id dan alasan>

## Sumber luar dan lisensi
<nama, lisensi, tautan, atau "tidak ada">

## Belum ditinjau manusia
<"Isi ini dibuat dan ditinjau AI." bila tinjauan buta selesai; bila belum, "Isi ini dibuat AI dan belum ditinjau buta."> Belum ada tinjauan manusia (issue #50 tetap terbuka).

— Claude Code
```
