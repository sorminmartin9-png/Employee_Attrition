# Instruksi menjalankan eksperimen

## 1. Persiapan
1. Letakkan `WA_Fn-UseC_-HR-Employee-Attrition.csv` di `data/raw/`.
2. Pasang dependency: `pip install -r requirements.txt` (Python 3.10+).

## 2. Urutan menjalankan (wajib berurutan)
| No | Notebook | Menghasilkan |
|---|---|---|
| 1–2 | `01_data_understanding`, `02_eda` | eksplorasi |
| 3 | `03_preprocessing` | `data/processed/` |
| 4 | `04_baseline_model` | `experiments/baseline/baseline_m1.json`, `results/tables/m1_*.csv` |
| 5 | `05_candidate_models` | `experiments/candidate_models/keputusan_m2.json`, `results/tables/m2_*.csv` |
| 6 | `06_advanced_experiments` | `experiments/feature_experiments/keputusan_fitur_m3.json` |
| 7 | `07_hyperparameter_tuning` | `experiments/hyperparameter_tuning/keputusan_tuning_m3.json` |
| 8 | `08_model_comparison` | `experiments/model_comparison/keputusan_m3.json` |
| 9 | `09_final_model_evaluation` | `results/evaluation/`, `results/figures/`, `models/`, `requirements.txt` |

Tiap notebook membaca keputusan tahap sebelumnya dari folder `experiments/`. Notebook berhenti dengan pesan
jelas bila file keputusan tidak ada atau bukan keluaran notebook asli; ia tidak menebak keputusan sendiri.

## 3. Menjalankan di Google Colab
1. `git clone` repositori ini ke Colab (atau salin ke Google Drive), lalu buka notebook dari dalam folder repositori.
2. Bila memakai Drive, isi `REPO_DIR` di sel pertama notebook dengan jalur repositori di Drive.
3. Jalankan dengan *Runtime → Restart session and run all*.

## 4. Waktu eksekusi
Notebook 07 (tuning) paling lama (puluhan menit di Colab). Notebook 04, 05, dan 08 memakai Repeated CV sehingga
juga memakan beberapa menit.

## 5. Aturan data test
Data test baru dipakai di notebook 09. Konfigurasi model final dicatat dan di-hash sebelum evaluasi
(`results/evaluation/pra_evaluasi.json`); mengubah konfigurasi setelah dicatat ditolak. Menjalankan ulang dengan
konfigurasi yang sama diperbolehkan dan hanya mereproduksi hasil.
