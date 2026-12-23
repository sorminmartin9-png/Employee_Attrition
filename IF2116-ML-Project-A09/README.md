# IF2116 – Pembelajaran Mesin: Prediksi Employee Attrition

**Project ID:** W09 · **Kelompok:** A09 · **Dataset:** IBM HR Analytics Employee Attrition & Performance  
**Anggota:** _(isi nama dan NIM tiga anggota kelompok sebelum pengumpulan)_

## Ringkasan
Proyek ini memprediksi karyawan yang berisiko resign (klasifikasi biner, kelas resign ±16%) dari data HR.
Alurnya: pemahaman data → EDA → preprocessing → baseline → perbandingan model → eksperimen lanjutan →
tuning dan penalaan threshold → perbandingan bertahap → evaluasi akhir **sekali** di data test.

Prinsip yang dijaga di seluruh proyek:
- **Satu protokol:** dataset tidak diubah, split stratified 80:20, `random_state=42`, Stratified 5-Fold (dan Repeated CV untuk uji kestabilan).
- **Data test tidak dipakai** sampai notebook 09. Konfigurasi model final dicatat dan di-hash sebelum evaluasi (`results/evaluation/pra_evaluasi.json`).
- **Tanpa kebocoran data:** semua preprocessing, fitur berbasis statistik (G6), dan resampling berada di dalam `Pipeline`.
- **Hasil negatif dilaporkan apa adanya**, dan semua angka berasal dari eksekusi notebook.

## Hasil evaluasi akhir
Notebook 09 mengevaluasi satu kali pada 294 baris data test, termasuk 47 kasus resign. Perbandingan berikut diambil dari `results/evaluation/hasil_test_final.csv`.

| Model | Threshold | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline M1 | 0.50 | 0.8707 | 0.6957 | 0.3404 | 0.4571 | 0.8200 | 0.5764 |
| Titik awal M2 | 0.50 | 0.8776 | 0.6897 | 0.4255 | 0.5263 | 0.8262 | 0.5858 |
| Model final M3 | 0.41 | 0.8571 | 0.5676 | 0.4468 | 0.5000 | 0.8262 | 0.5801 |

Model final tidak unggul pada semua metrik: F1 dan akurasinya lebih rendah daripada titik awal M2, sementara recall-nya sedikit lebih tinggi. Pada threshold 0.41, model final menghasilkan 21 true positive, 16 false positive, 26 false negative, dan 231 true negative. CI bootstrap 95% untuk F1 adalah 0.3561–0.6265, sehingga hasil perlu ditafsirkan dengan ketidakpastian yang cukup besar.

Hasil ini berasal dari satu dataset benchmark dan belum membuktikan bahwa model dapat menggeneralisasi ke perusahaan atau populasi lain. Model ini adalah eksperimen akademik, bukan alat keputusan karyawan yang siap digunakan di dunia nyata. Ringkasan interpretasi dan keterbatasan lebih lanjut ada di [`reports/final_report/ringkasan_hasil.md`](reports/final_report/ringkasan_hasil.md).

## Struktur repositori
```
README.md, requirements.txt, .gitignore
docs/             deskripsi proyek, rumusan masalah, dataset, referensi
data/             raw/ (CSV asli), processed/ (hasil split), external/ (tidak dipakai)
notebooks/        01–09, dijalankan berurutan
src/              kode bersama: preprocessing, fitur, seleksi fitur, model, evaluasi, visualisasi
experiments/      keputusan tiap tahap (JSON) yang menghubungkan satu notebook ke notebook berikutnya
results/          figures/, tables/, evaluation/, error_analysis/
models/           final_model/ (model terlatih) dan model_config.json
reports/          laporan per milestone dan final_report/
reproducibility/  environment.txt, random_state.md, experiment_config.json, run_instructions.md
```

## Pemetaan notebook ke milestone
| Notebook | Milestone | Isi |
|---|---|---|
| 01_data_understanding | M1 | Perumusan masalah, deskripsi dan kualitas data |
| 02_eda | M1 | EDA pada data training |
| 03_preprocessing | M1 | Pembersihan, split 80:20, fitur turunan M1, data olahan |
| 04_baseline_model | M1 | 7 model awal, baseline Logistic Regression, eksplorasi threshold |
| 05_candidate_models | M2 | 9 model × 3 set fitur, ablation kelompok fitur G2–G4, keputusan titik awal M3 |
| 06_advanced_experiments | M3 | Uji fitur G5/G6 dengan aturan penerimaan, strategi imbalance |
| 07_hyperparameter_tuning | M3 | Tuning 3 keluarga model, penalaan threshold, pemilihan model |
| 08_model_comparison | M3 | Analisis fitur, perbandingan bertahap terhadap baseline, analisis kesalahan |
| 09_final_model_evaluation | M4 | Evaluasi akhir di data test, CI bootstrap, kalibrasi, interpretasi |

M5 (analisis akhir dan dokumentasi) dan M6 (presentasi dan defense) bukan notebook terpisah; ringkasan berbasis hasil eksperimen yang tersimpan ada di folder laporan masing-masing. M7 tidak dijelaskan dalam berkas proyek yang tersedia; folder M7 berisi catatan status, bukan laporan eksperimen resmi.

## Laporan milestone
| Milestone | Dasar laporan | Berkas |
|---|---|---|
| M1 | Notebook 01–04: data, EDA, preprocessing, baseline | [`PDF`](reports/M1/laporan_M1.pdf) · [`Markdown`](reports/M1/laporan_M1.md) |
| M2 | Notebook 05: kandidat model dan set fitur | [`PDF`](reports/M2/laporan_M2.pdf) · [`Markdown`](reports/M2/laporan_M2.md) |
| M3 | Notebook 06–08: eksperimen lanjutan, tuning, perbandingan | [`PDF`](reports/M3/laporan_M3.pdf) · [`Markdown`](reports/M3/laporan_M3.md) |
| M4 | Notebook 09: evaluasi final | [`PDF`](reports/M4/laporan_M4.pdf) · [`Markdown`](reports/M4/laporan_M4.md) |
| M5 | Sintesis hasil dan reproduksibilitas; bukan eksperimen baru | [`PDF`](reports/M5/laporan_M5.pdf) · [`Markdown`](reports/M5/laporan_M5.md) |
| M6 | Kerangka presentasi dan persiapan defense; bukan eksperimen baru | [`PDF`](reports/M6/laporan_M6.pdf) · [`Markdown`](reports/M6/laporan_M6.md) |
| M7 | Catatan bahwa brief dan bukti M7 belum tersedia | [`PDF`](reports/M7/laporan_M7.pdf) · [`Markdown`](reports/M7/laporan_M7.md) |

Laporan milestone M1–M6 disusun dari output yang sudah tersimpan, tidak mengklaim eksperimen tambahan. Generator PDF ada di `reports/generate_milestone_reports.py`; jalankan dengan `python reports/generate_milestone_reports.py` dari root proyek. Periksa laporan terhadap template resmi dosen dan lengkapi identitas kelompok sebelum pengumpulan.
Draft laporan akhir 15 halaman, disusun dari artefak eksperimen kelompok, tersedia di [`reports/final_report/laporan_final.pdf`](reports/final_report/laporan_final.pdf). Lengkapi nama dan NIM anggota pada sampul sebelum pengumpulan.

## Cara menjalankan
Lihat `reproducibility/run_instructions.md`. Singkatnya: letakkan `WA_Fn-UseC_-HR-Employee-Attrition.csv` di `data/raw/`, pasang `requirements.txt`, lalu jalankan notebook 01 sampai 09 berurutan.

## Penggunaan AI
Pengembangan kode, struktur repositori, dan dokumentasi dibantu oleh asisten AI (Claude, Anthropic) dengan izin dosen pengampu. Pemilihan model, interpretasi, dan seluruh angka hasil berasal dari eksekusi dan keputusan kelompok.
