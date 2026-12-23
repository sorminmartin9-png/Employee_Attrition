# Laporan Milestone M3 — Eksperimen Lanjutan dan Pemilihan Model

**Project ID:** W09 · **Kelompok:** A09 · **Mata kuliah:** IF2116 Pembelajaran Mesin  
**Sumber utama:** Notebook 06–08, tabel M3, visualisasi perbandingan bertahap, dan berkas keputusan eksperimen.

## Tujuan dan protokol

M3 melanjutkan Logistic Regression + F5 dari M2, menguji kelompok fitur G5/G6, strategi ketidakseimbangan kelas, tuning hiperparameter, pemilihan threshold, dan perbandingan model bertahap. CV berjalan hanya pada data training (`random_state=42`); keputusan fitur menyatakan data test tidak dipakai. Test disimpan untuk evaluasi final M4.

## Eksperimen fitur dan imbalance

Aturan penerimaan fitur tercatat sebelum evaluasi: PR-AUC harus meningkat, ROC-AUC tidak menurun, dan PR-AUC membaik pada sekurangnya 10 dari 15 fold repeated CV. Keputusan fitur M3 memilih S0 sebagai titik awal M2 dan menetapkan `g5=false`, `peer=false`. Dengan demikian, G5 dan G6 **tidak dimasukkan** dalam konfigurasi final.

**Tabel 1. Strategi penanganan imbalance pada Logistic Regression (CV).**

| Strategi | F1 | Recall | Precision | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|
| Tanpa penanganan | 0.619 ± 0.086 | 0.526 ± 0.093 | 0.773 ± 0.118 | 0.853 ± 0.028 | 0.690 ± 0.041 |
| class_weight | 0.511 ± 0.025 | 0.732 ± 0.081 | 0.394 ± 0.017 | 0.841 ± 0.029 | 0.648 ± 0.058 |
| RandomOverSampler | 0.513 ± 0.032 | 0.737 ± 0.080 | 0.396 ± 0.026 | 0.837 ± 0.031 | 0.635 ± 0.068 |

**Keterangan:** Nilai berasal dari `m3_strategi_imbalance.csv`. Penanganan imbalance menaikkan recall pada Logistic Regression, tetapi menurunkan precision, F1, ROC-AUC, dan PR-AUC dibanding tanpa penanganan. Tidak ada strategi yang unggul di semua metrik.

## Tuning dan threshold

Notebook 07 menala Logistic Regression, Random Forest, dan Gradient Boosting. Pada hasil CV tuning, Logistic Regression memiliki PR-AUC tertinggi: `0.690 ± 0.042`, dengan ROC-AUC `0.854 ± 0.027`. Keputusan final memilih Logistic Regression, set fitur S0/F5, L2, `C=2.6373`, tanpa class weight, dan threshold 0.41 yang dipilih berdasarkan kebijakan F1 pada data training/CV.

Biaya FN=5, FP=1 dan target recall 0.70 dicatat sebagai **asumsi ilustratif**, bukan biaya bisnis yang terukur. Final threshold dipilih dengan kebijakan F1, bukan diklaim memenuhi target recall.

## Perbandingan bertahap

**Tabel 2. Performa rata-rata repeated CV 5×2.**

| Kondisi | F1 | Recall | Precision | PR-AUC |
|---|---:|---:|---:|---:|
| Baseline M1 | 0.588 ± 0.057 | 0.479 ± 0.066 | 0.781 ± 0.095 | 0.685 ± 0.045 |
| Titik awal M2 | 0.607 ± 0.069 | 0.511 ± 0.075 | 0.763 ± 0.103 | 0.684 ± 0.044 |
| M3, threshold 0.50 | 0.610 ± 0.062 | 0.521 ± 0.066 | 0.753 ± 0.105 | 0.685 ± 0.045 |
| M3 final, threshold ditala | 0.625 ± 0.082 | 0.592 ± 0.099 | 0.677 ± 0.090 | 0.685 ± 0.045 |

**Keterangan:** Diambil dari `m3_perbandingan_bertahap.csv`. Threshold final meningkatkan rerata F1 dan recall CV, tetapi menurunkan precision; PR-AUC praktis tidak berubah. Nilai CV ini berbeda dari performa test M4 dan tidak menjamin hasil test lebih baik.

**Gambar 1. Perbandingan metrik M1–M3 pada repeated CV.** Sumber: `results/figures/m3_perbandingan_bertahap.png`. Error bar menunjukkan simpangan baku fold, bukan interval kepercayaan untuk generalisasi eksternal.

## Kesimpulan dan batasan

M3 memilih Logistic Regression karena hasil CV tuning yang kompetitif dan konfigurasi yang dapat direproduksi. Penambahan G5/G6 tidak dipakai karena aturan penerimaan fitur tidak memberikan dasar untuk memasukkannya. Penalaan threshold meningkatkan recall di CV dengan trade-off precision; manfaat akhirnya harus diperiksa pada evaluasi test M4 tanpa menala ulang memakai test.

**Artefak pendukung:** `m3_ablation_kelompok_fitur.csv`, `m3_strategi_imbalance.csv`, `m3_hasil_tuning.csv`, `m3_threshold_per_model.csv`, `m3_perbandingan_bertahap.csv`, `keputusan_fitur_m3.json`, `keputusan_tuning_m3.json`, dan `keputusan_m3.json`.
