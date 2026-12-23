# Laporan Milestone M1 — Data Understanding hingga Baseline

**Project ID:** W09 · **Kelompok:** A09 · **Mata kuliah:** IF2116 Pembelajaran Mesin  
**Sumber:** Notebook 01–04, `data/processed/split_info.json`, dan `results/tables/m1_*.csv`.

## Tujuan dan ruang lingkup

M1 membangun dasar eksperimen: memahami dataset, melakukan EDA pada training, membentuk split deterministik, membuat fitur turunan awal, dan mengevaluasi baseline. Notebook M1 menggunakan IBM HR Analytics Employee Attrition & Performance untuk klasifikasi target Attrition (`Yes` sebagai kelas positif).

## Data understanding dan EDA

Dataset memiliki 1.470 observasi dan 35 kolom. Notebook 01 mencatat tidak ada nilai hilang maupun baris duplikat; `EmployeeCount`, `Over18`, dan `StandardHours` konstan, sementara `EmployeeNumber` berfungsi sebagai ID unik. Target memiliki 237 label Yes (16,1%) dan 1.233 label No.

Notebook 02 membatasi EDA pada training. Proporsi resign training adalah 16,16%. Secara deskriptif, angka resign pada kelompok lembur Yes adalah 28,53% dibanding 11,12% pada kelompok tanpa lembur. Angka ini menunjukkan asosiasi pada data, bukan hubungan kausal.

**Tabel 1. Contoh tingkat attrition pada kelompok kategorikal training.**

| Fitur / kelompok | Jumlah training | Attrition Yes (%) |
|---|---:|---:|
| OverTime = Yes | 340 | 28,53 |
| OverTime = No | 836 | 11,12 |
| MaritalStatus = Single | 373 | 25,47 |
| BusinessTravel = Travel_Frequently | 225 | 25,33 |
| JobRole = Sales Representative | 60 | 41,67 |

**Keterangan:** EDA deskriptif dari output Notebook 02. Ukuran kelompok berbeda; khusus Sales Representative, hanya ada 60 karyawan di training. Persentase tidak membuktikan bahwa kategori menyebabkan resign dan tidak boleh dipakai sebagai dasar keputusan individual.

Korelasi kuat tercatat untuk JobLevel–MonthlyIncome (r≈0,947), JobLevel–TotalWorkingYears (r≈0,785), dan YearsAtCompany–YearsWithCurrManager (r≈0,776). Karena itu, interpretasi koefisien model perlu berhati-hati.

## Preprocessing dan fitur M1

Split stratified 80:20 dengan `random_state=42` menghasilkan 1.176 baris training (190 positif) dan 294 baris test (47 positif). Kolom Attrition dipisahkan sebagai target; tiga kolom konstan dan EmployeeNumber dikeluarkan dari fitur.

Notebook 03 membentuk lima fitur: IncomePerExpYear, TenureRatio, PromotionGapRatio, AvgYearsPerCompany, dan LogMonthlyIncome. Notebook memverifikasi bahwa file train/test yang disimpan identik dengan split deterministik.

## Baseline dan evaluasi threshold

Notebook 04 membandingkan tujuh model dengan Stratified 5-Fold CV pada training. Logistic Regression + fitur turunan dipilih sebagai baseline M1 dengan metrik tercatat F1 0,5889, recall 0,4789, precision 0,7748, dan ROC-AUC 0,8466 pada threshold standar.

**Tabel 2. Hasil baseline CV terpilih.**

| Model / fitur | F1 | Recall | Precision | ROC-AUC |
|---|---:|---:|---:|---:|
| Logistic Regression, fitur asli | 0.561 ± 0.098 | 0.442 ± 0.096 | 0.776 ± 0.074 | 0.839 ± 0.029 |
| Logistic Regression, fitur asli + turunan | 0.589 ± 0.058 | 0.479 ± 0.065 | 0.775 ± 0.070 | 0.847 ± 0.030 |
| LR + class_weight, fitur asli + turunan | 0.501 ± 0.039 | 0.732 ± 0.077 | 0.384 ± 0.040 | 0.836 ± 0.031 |

**Keterangan:** Rata-rata ± simpangan baku 5 fold, dari `m1_dampak_fitur_turunan.csv`. Fitur turunan meningkatkan F1 Logistic Regression pada CV yang tercatat; class_weight meningkatkan recall tetapi menurunkan precision.

Notebook juga melakukan eksplorasi threshold dari OOF training. Threshold dengan F1 tertinggi dalam eksplorasi tersebut sekitar 0,387 (F1=0,643). Angka ini adalah hasil eksplorasi OOF untuk analisis threshold; bukan metrik baseline M1 yang dilaporkan di atas dan bukan hasil test.

## Kesimpulan dan batasan

M1 menghasilkan baseline Logistic Regression yang dapat dipakai sebagai pembanding untuk M2. Kelas tidak seimbang membuat accuracy tunggal tidak memadai. EDA memperlihatkan asosiasi pada data benchmark, bukan sebab-akibat. Dataset publik tidak memiliki dimensi waktu dan belum mewakili populasi perusahaan tertentu; evaluasi generalisasi memerlukan data independen tambahan.
