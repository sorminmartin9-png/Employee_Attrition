# Ringkasan hasil dan keterbatasan

## Tujuan dan protokol

Proyek ini menguji klasifikasi employee attrition pada dataset IBM HR Analytics. Data dibagi secara stratified menjadi 80% training dan 20% test (`random_state=42`). Pemilihan fitur, model, dan threshold dilakukan sebelum evaluasi akhir; notebook 09 menggunakan data test satu kali. Rincian konfigurasi dan hasil lengkap ada di `results/evaluation/`.

Data test berisi 294 karyawan, 47 di antaranya memiliki label resign (`Yes`). Karena kelas positif minoritas, accuracy saja tidak cukup untuk menilai model.

## Hasil pada data test

| Model | Threshold | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dummy mayoritas | 0.50 | 0.8401 | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 0.1599 |
| Baseline M1 | 0.50 | 0.8707 | 0.6957 | 0.3404 | 0.4571 | 0.8200 | 0.5764 |
| Titik awal M2 | 0.50 | 0.8776 | 0.6897 | 0.4255 | 0.5263 | 0.8262 | 0.5858 |
| Model final M3 | 0.41 | 0.8571 | 0.5676 | 0.4468 | 0.5000 | 0.8262 | 0.5801 |

Model final mengidentifikasi 21 dari 47 kasus resign (recall 0.4468), dengan 16 false positive dan 26 false negative. Dibanding baseline M1, recall meningkat, tetapi precision menurun. Dibanding titik awal M2, recall model final sedikit lebih tinggi, tetapi F1, precision, accuracy, dan PR-AUC lebih rendah. Karena itu, model final tidak tepat disebut terbaik pada semua metrik; threshold 0.41 menghasilkan trade-off yang berbeda.

Dengan 2.000 bootstrap resamples, CI 95% model final adalah 0.3561–0.6265 untuk F1, 0.3000–0.5958 untuk recall, dan 0.7475–0.8906 untuk ROC-AUC. Rentang ini menunjukkan ketidakpastian yang perlu disampaikan bersama estimasi titik.

## Keterbatasan dan interpretasi

- Evaluasi dilakukan pada satu dataset benchmark dengan 47 kasus positif di test; hasilnya belum menunjukkan generalisasi ke perusahaan, periode, atau populasi lain.
- Pada threshold final, model masih melewatkan 26 dari 47 kasus resign dan menghasilkan 16 false positive. Dampak kesalahan ini perlu dinilai oleh pemangku kepentingan sebelum pemakaian apa pun.
- Threshold 0.41 adalah hasil prosedur pemilihan model dalam proyek, bukan batas yang tervalidasi terhadap biaya operasional organisasi tertentu.
- Model ini hanya untuk eksperimen akademik. Model tidak seharusnya digunakan sendiri untuk mengambil keputusan pekerjaan atau perlakuan terhadap karyawan.
- Perbandingan final dengan data test bersifat evaluasi akhir; jangan gunakan hasil test tersebut untuk mengubah model atau threshold lalu melaporkan angka yang sama sebagai evaluasi independen.

Sebelum pengumpulan, kelompok perlu melengkapi nama dan NIM anggota serta menyusun laporan PDF sesuai format mata kuliah. Informasi anggota tidak tersedia pada arsip proyek yang diterima, sehingga tidak diisi di sini.
