# Deskripsi Dataset

- **Sumber:** IBM HR Analytics Employee Attrition & Performance (dataset publik, banyak digunakan untuk pembelajaran).
- **Ukuran:** 1.470 baris, 35 kolom. Target `Attrition` (±16% Yes).
- **Fitur:** numerik dan ordinal (usia, pendapatan, masa kerja, skor kepuasan) serta kategorikal (departemen,
  peran, lembur, status perkawinan, frekuensi dinas).
- **Kolom dikeluarkan:** kolom konstan (`EmployeeCount`, `Over18`, `StandardHours`) dan ID (`EmployeeNumber`).
- **Pembagian:** stratified 80:20, `random_state=42`. Training 1.176 baris (190 resign); test 294 baris (±47 resign).
- **Keterbatasan:** dataset publik belum tentu mewakili perusahaan nyata, tidak memuat dimensi waktu, dan memuat
  atribut sensitif (`Gender`, `Age`, `MaritalStatus`); kinerja antar-kelompok diperiksa di notebook 09.
- **Fitur gaji dan level jabatan** (`MonthlyIncome`, `JobLevel`, `TotalWorkingYears`, dan sejenisnya) sangat berkorelasi,
  sehingga koefisien model tidak dapat ditafsirkan satu per satu.
