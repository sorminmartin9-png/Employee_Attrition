# Ringkasan Proyek (Project ID W09, Kelompok A09)

**Judul:** Analisis dan Prediksi Employee Attrition Menggunakan Algoritma Machine Learning

**Tujuan:** membangun model klasifikasi yang membantu tim HR memprioritaskan karyawan berisiko resign, dengan
evaluasi yang jujur (tanpa kebocoran data, ketidakpastian dilaporkan).

**Alur eksperimen**
1. M1: memahami data dan menetapkan baseline (Logistic Regression + fitur turunan).
2. M2: membandingkan sembilan model pada tiga set fitur dan menguji kelompok fitur baru.
3. M3: menguji fitur putaran kedua, menangani imbalance, tuning, dan menala threshold.
4. M4: evaluasi akhir sekali pada data test.

**Temuan utama (estimasi cross-validation, detail di notebook 05–08)**
- Model sederhana (Logistic Regression) unggul di semua set fitur; model berbasis pohon overfit.
- Fitur turunan M1 terbukti membantu; kelompok fitur M2 dan G5/G6 tidak terbukti membantu.
- Tuning tidak menaikkan kualitas peringkat model; perbaikan yang jelas hanya pada Recall melalui penalaan threshold,
  dengan Precision yang turun.

Angka evaluasi akhir di data test ada di `results/evaluation/` setelah notebook 09 dijalankan.
