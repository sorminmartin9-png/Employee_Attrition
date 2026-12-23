# Laporan Milestone M4 — Evaluasi Model Final

**Project ID:** W09 · **Kelompok:** A09 · **Mata kuliah:** IF2116 Pembelajaran Mesin  
**Sumber utama:** Notebook 09, `results/evaluation/`, `results/figures/`, dan `models/model_config.json`.

## Protokol evaluasi

Model final Logistic Regression dengan set fitur S0/F5, L2, `C=2.6373`, tanpa class weight, dan threshold 0.41 dicatat sebelum evaluasi. `evaluasi_test.json` menunjukkan satu kali evaluasi pada test: 294 baris dengan 47 kasus positif. Hasil test tidak dipakai untuk tuning konfigurasi ulang.

## Hasil utama

**Tabel 1. Perbandingan model pada data test.**

| Model | Threshold | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dummy mayoritas | 0.50 | 0.8401 | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 0.1599 |
| Baseline M1 | 0.50 | 0.8707 | 0.6957 | 0.3404 | 0.4571 | 0.8200 | 0.5764 |
| Titik awal M2 | 0.50 | 0.8776 | 0.6897 | 0.4255 | 0.5263 | 0.8262 | 0.5858 |
| Model final M3 | 0.41 | 0.8571 | 0.5676 | 0.4468 | 0.5000 | 0.8262 | 0.5801 |

**Keterangan:** Hasil salinan langsung dari `hasil_test_final.csv`. Model final memiliki recall lebih tinggi daripada M2, tetapi F1, precision, accuracy, dan PR-AUC lebih rendah. Karena itu, model final bukan yang terbaik pada semua metrik.

**Gambar 1. Kurva ROC/PR dan confusion matrix pada data test.** Sumber: `results/figures/gambar1_roc_pr_cm.png`.

Pada threshold 0.41, confusion matrix model final menunjukkan 21 true positive, 16 false positive, 26 false negative, dan 231 true negative. Recall 0.4468 berarti model menangkap 21 dari 47 kasus positif; lebih dari separuh kasus positif tetap terlewat.

## Kalibrasi dan interpretasi

**Gambar 2. Reliability diagram baseline dan model final.** Sumber: `results/figures/gambar2_kalibrasi.png`. Grafik menggunakan probabilitas test yang dihasilkan pada evaluasi akhir; jumlah sampel per bin membatasi interpretasinya.

**Gambar 3. Koefisien model dan permutation importance.** Sumber: `results/figures/gambar3_interpretasi.png`. Koefisien dipengaruhi skala dan korelasi fitur; permutation importance mengukur perubahan metrik setelah fitur diacak. Keduanya bersifat deskriptif, bukan bukti sebab-akibat.

## Ketidakpastian

**Tabel 2. Interval bootstrap 95% untuk model final.**

| Metrik | Nilai | Batas bawah | Batas atas |
|---|---:|---:|---:|
| F1 | 0.5000 | 0.3561 | 0.6265 |
| Recall | 0.4468 | 0.3000 | 0.5958 |
| Precision | 0.5676 | 0.4000 | 0.7317 |
| ROC-AUC | 0.8262 | 0.7475 | 0.8906 |
| PR-AUC | 0.5801 | 0.4345 | 0.7116 |

**Keterangan:** Interval dihitung pada 2.000 bootstrap resamples sebagaimana tercatat dalam `evaluasi_test.json`. Lebar interval menunjukkan ketidakpastian dari ukuran test yang terbatas; interval bukan jaminan kinerja pada populasi lain.

## Kesimpulan dan batasan

Hasil test menunjukkan diskriminasi di atas dummy, tetapi model masih melewatkan 26 dari 47 kasus positif. Pemilihan threshold menukar precision dengan recall dan tidak didasarkan pada biaya operasional HR yang terukur. Dataset benchmark tunggal tidak membuktikan generalisasi, fairness, atau dampak intervensi. Model ini adalah eksperimen akademik; tidak layak dipakai sendiri untuk keputusan kerja.
