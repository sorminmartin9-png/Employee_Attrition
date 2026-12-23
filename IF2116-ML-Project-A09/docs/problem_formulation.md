# Rumusan Masalah

**Masalah.** Kehilangan karyawan menimbulkan biaya rekrutmen dan hilangnya pengetahuan. HR membutuhkan cara
memprioritaskan karyawan yang berisiko resign agar program retensi dapat diarahkan lebih tepat.

**Tugas pembelajaran mesin.** Klasifikasi biner: `Attrition` (Yes = 1, No = 0). Kelas resign minoritas (±16%).

**Pertanyaan proyek**
1. Seberapa baik model sederhana (baseline) memprediksi resign, dan apakah model atau fitur yang lebih kompleks
   benar-benar memberi manfaat?
2. Fitur apa yang berperan, dan apakah penambahan fitur turunan membantu secara konsisten?
3. Bagaimana mengatur threshold agar lebih banyak karyawan berisiko tertangkap, dan apa harganya?
4. Seberapa andal hasil pada data yang belum pernah dilihat?

**Metrik.** F1, Recall, Precision, ROC-AUC, PR-AUC (dan Accuracy sebagai pelengkap). Accuracy saja menyesatkan
karena kelas timpang. **Penggunaan hasil:** skor risiko untuk prioritas program retensi, bukan untuk keputusan
merugikan karyawan seperti promosi, PHK, atau gaji.
