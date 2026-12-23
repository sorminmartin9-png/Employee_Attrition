# Laporan M6 — Bahan Presentasi dan Defense

**Project ID:** W09 · **Kelompok:** A09 · **Jenis bukti:** kerangka presentasi berdasarkan hasil eksperimen M1–M4; bukan eksperimen baru.

## Narasi presentasi yang disarankan

1. **Masalah dan batasan:** klasifikasi Attrition pada dataset HR publik; kelas Yes sekitar 16%; hasil bukan rekomendasi keputusan karyawan.
2. **Protokol:** split stratified 80:20, seed 42, CV pada training, test ditahan hingga notebook 09.
3. **Pemilihan model:** Logistic Regression + fitur F5 menjadi titik awal M3; uji G5/G6 tidak mengubah set final.
4. **Threshold:** threshold 0.41 dipilih dengan prosedur training/CV untuk trade-off F1; asumsi biaya dalam konfigurasi bersifat ilustratif.
5. **Evaluasi akhir:** model final recall 0.4468, F1 0.5000; titik awal M2 F1 0.5263, recall 0.4255.
6. **Kesimpulan jujur:** model final tidak terbaik pada semua metrik dan masih melewatkan 26 dari 47 kasus positif.
7. **Langkah lanjutan:** validasi eksternal, evaluasi fairness/privacy, dan diskusi biaya kesalahan dengan pemangku kepentingan.

**Tabel 1. Bukti kunci untuk slide hasil.**

| Model/test | F1 | Precision | Recall | PR-AUC | TP / FP / FN / TN |
|---|---:|---:|---:|---:|---|
| Baseline M1 | 0.4571 | 0.6957 | 0.3404 | 0.5764 | 16 / 7 / 31 / 240 |
| Titik awal M2 | 0.5263 | 0.6897 | 0.4255 | 0.5858 | 20 / 9 / 27 / 238 |
| Model final M3 | 0.5000 | 0.5676 | 0.4468 | 0.5801 | 21 / 16 / 26 / 231 |

**Keterangan:** Data test, threshold M1/M2=0.50 dan threshold final=0.41. Sumber: `results/evaluation/hasil_test_final.csv`. Setiap slide yang menggunakan metrik perlu menyebut bahwa test berisi 294 observasi dan 47 positif.

## Pertanyaan defense yang perlu disiapkan

- Mengapa accuracy saja tidak cukup? Baseline mayoritas mencapai 0.8401 accuracy tetapi recall dan F1 positif nol.
- Mengapa memilih Logistic Regression? Hasil CV tuning-nya kompetitif dan menjadi pilihan prosedur M3; hasil test tidak membuktikan bahwa model ini unggul pada semua metrik.
- Mengapa memakai threshold 0.41? Threshold ditentukan dari training/CV dengan kebijakan F1, bukan dicari di test.
- Apa konsekuensi threshold final? Ia menangkap 21/47 positif, dengan 16 false positive dan 26 false negative.
- Seberapa pasti hasilnya? CI bootstrap F1 final 0.3561–0.6265; test kecil sehingga ketidakpastian masih berarti.
- Apakah fitur penting menyebabkan resign? Tidak. Koefisien dan permutation importance bukan bukti kausal.
- Bisakah model dipakai perusahaan? Belum berdasarkan eksperimen ini; perlu validasi lokal, fairness/privacy review, dan pengawasan manusia.

**Gambar 1. Kurva test dan confusion matrix.** Gunakan `results/figures/gambar1_roc_pr_cm.png`; jelaskan prevalensi, threshold final, dan false negative.

README proyek hanya menyebut M6 sebagai presentasi/defense. Dokumen ini menyusun bahan berbasis bukti yang ada, bukan menyatakan presentasi sudah dibuat atau defense telah dilaksanakan. Sesuaikan dengan format resmi dosen.
