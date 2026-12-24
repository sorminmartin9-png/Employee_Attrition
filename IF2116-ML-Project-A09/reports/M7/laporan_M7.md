# Laporan Milestone 7: Hyperparameter Tuning

Prediksi Employee Attrition | IF2116 Pembelajaran Mesin | Kelompok A09 | Project ID W09
Disusun oleh: Martin Sormin (231113035)

## 1. Tujuan
Mencari hiperparameter yang lebih baik untuk tiga keluarga model dan menentukan threshold klasifikasi, hanya dengan data training.

## 2. Data dan metode
Data training berisi 1.176 baris, dengan 190 kasus resign (16,2%). Set fitur: S0, hasil eksperimen fitur pada notebook 06. Tuning memakai RandomizedSearchCV dengan Stratified 5-Fold CV dan random_state=42. Data test tidak dipakai. Refit berdasarkan PR-AUC.

## 3. Hiperparameter terbaik
| Model | Hiperparameter |
|---|---|
| Logistic Regression | C=2.6373, class_weight=None, penalty=l2 |
| Random Forest | class_weight=None, max_depth=9, max_features=log2, min_samples_leaf=5, n_estimators=298 |
| Gradient Boosting | learning_rate=0.0336, max_depth=2, max_features=sqrt, min_samples_leaf=15, n_estimators=400, subsample=0.6298 |

## 4. Hasil cross-validation (rerata ± simpangan baku)
| Model | PR-AUC | ROC-AUC | F1 @0,5 | Recall @0,5 |
|---|---|---|---|---|
| Logistic Regression | 0.690 ± 0.042 | 0.854 ± 0.027 | 0.614 ± 0.077 | 0.521 ± 0.092 |
| Random Forest | 0.593 ± 0.057 | 0.814 ± 0.034 | 0.324 ± 0.112 | 0.211 ± 0.093 |
| Gradient Boosting | 0.671 ± 0.045 | 0.842 ± 0.028 | 0.500 ± 0.087 | 0.368 ± 0.090 |

Selisih PR-AUC Logistic Regression dan Gradient Boosting lebih kecil daripada simpangan bakunya, sehingga keunggulannya tidak besar.

## 5. Penentuan threshold
Threshold dipilih dari probabilitas out-of-fold (OOF) data training dengan kebijakan F1 maksimum yang dihaluskan.

| Model | Threshold | F1 | Recall | Precision | PR-AUC (OOF) |
|---|---|---|---|---|---|
| Logistic Regression | 0.41 | 0.633 | 0.590 | 0.683 | 0.675 |
| Random Forest | 0.26 | 0.515 | 0.526 | 0.505 | 0.570 |
| Gradient Boosting | 0.31 | 0.601 | 0.563 | 0.645 | 0.656 |

## 6. Pemilihan model
Pilih F1 tertinggi; jika selisih antarmodel tidak lebih dari 0,01, pilih yang lebih sederhana. Terpilih **Logistic Regression dengan threshold 0,41** (F1 OOF 0,633).

## 7. Keterbatasan
Nested CV tidak dijalankan, sehingga skor tuning kemungkinan optimistis. Threshold dipilih pada data training yang juga dipakai untuk tuning, jadi angka OOF bukan estimasi performa final. Pada data test, model final memperoleh F1 0,500.

## 8. Kesimpulan
Logistic Regression memberikan hasil training terbaik di antara tiga model yang dituning dan lebih sederhana. Hasil ini perlu divalidasi pada data lain.

## Sumber
`notebooks/07_hyperparameter_tuning.ipynb`, `results/tables/m3_hasil_tuning.csv`, `results/tables/m3_ringkasan_model_tuned.csv`, `experiments/hyperparameter_tuning/keputusan_tuning_m3.json`
