# Laporan Milestone M2 — Seleksi Kandidat Model

**Project ID:** W09 · **Kelompok:** A09 · **Mata kuliah:** IF2116 Pembelajaran Mesin  
**Sumber utama:** Notebook 05, `results/tables/m2_*.csv`, dan `experiments/candidate_models/keputusan_m2.json`.

## Tujuan dan protokol

M2 membandingkan sembilan kandidat pada set fitur F0, F1, dan F5, menguji tambahan kelompok fitur G2–G4, serta menetapkan titik awal M3. Evaluasi memakai Stratified 5-Fold CV dan eksperimen repeated CV dengan `random_state=42`. Berkas keputusan mengonfirmasi `data_test_dipakai: false`; seluruh seleksi dilakukan pada training.

F0 berisi fitur asli; F1 menambahkan fitur turunan M1; F5 menambahkan seluruh kelompok M2: G2 (kepuasan), G3 (beban kerja), dan G4 (karier/kompensasi).

## Hasil kandidat

**Tabel 1. Kandidat model terpilih pada fitur F5 (5-Fold CV).**

| Model | F1 (mean ± SD) | Recall | Precision | ROC-AUC |
|---|---:|---:|---:|---:|
| Logistic Regression | 0.619 ± 0.086 | 0.526 ± 0.093 | 0.773 ± 0.118 | 0.853 ± 0.028 |
| LR + class_weight | 0.511 ± 0.025 | 0.732 ± 0.081 | 0.394 ± 0.017 | 0.841 ± 0.029 |
| RF (regularisasi) | 0.450 ± 0.083 | 0.389 ± 0.102 | 0.557 ± 0.063 | 0.815 ± 0.034 |
| Gradient Boosting | 0.454 ± 0.066 | 0.332 ± 0.079 | 0.761 ± 0.057 | 0.814 ± 0.026 |

**Keterangan:** Nilai merupakan mean ± standard deviation fold pada training, bukan performa test. Class weighting meningkatkan recall tetapi menurunkan precision dan F1 untuk Logistic Regression; pilihan model harus mempertimbangkan trade-off.

**Tabel 2. Ablasi kelompok fitur untuk Logistic Regression.**

| Set | Komposisi | F1 | Recall | ROC-AUC | Fold F1 membaik vs F1 |
|---|---|---:|---:|---:|---:|
| F0 | Fitur asli | 0.543 | 0.433 | 0.837 | 1/15 |
| F1 | Asli + turunan M1 | 0.586 | 0.477 | 0.844 | Baseline |
| F2 | F1 + G2 kepuasan | 0.586 | 0.486 | 0.847 | 7/15 |
| F3 | F1 + G3 beban kerja | 0.592 | 0.479 | 0.842 | 9/15 |
| F4 | F1 + G4 karier/kompensasi | 0.591 | 0.484 | 0.848 | 7/15 |
| F5 | F1 + G2 + G3 + G4 | 0.594 | 0.495 | 0.849 | 8/15 |

**Keterangan:** Hasil ablation diambil dari `m2_ablation_kelompok_fitur_LR.csv`. F5 memberi kenaikan rerata kecil atas F1, tetapi F1 membaik hanya pada 8 dari 15 fold; ini bukan bukti bahwa semua kelompok fitur memberi peningkatan konsisten.

## Keputusan M2

Kelompok menetapkan **Logistic Regression + F5** sebagai titik awal M3. Keputusan ini melanjutkan baseline F1 dengan seluruh kelompok fitur M2, bukan klaim bahwa set F5 pasti mengungguli setiap alternatif. Repeated CV dan catatan keputusan tersimpan untuk reproduksibilitas.

## Interpretasi dan batasan

- Performa CV bukan estimasi independen final; data test tetap ditahan untuk notebook 09.
- Rata-rata F1 F5 `0.594` pada tabel ablation dan `0.619 ± 0.086` pada tabel perbandingan kandidat bersumber dari eksperimen/tabel berbeda; keduanya tidak boleh dicampur karena protokol ringkasannya berbeda.
- Class weighting memperlihatkan trade-off recall/precision yang besar.
- Kesimpulan M2 terbatas pada satu dataset benchmark dan protokol CV kelompok.

**Artefak pendukung:** `m2_perbandingan_model_fitur.csv`, `m2_ablation_kelompok_fitur_LR.csv`, `m2_konsistensi_kandidat_repeated_cv.csv`, `m2_ringkasan_keputusan.csv`, dan `keputusan_m2.json`.
