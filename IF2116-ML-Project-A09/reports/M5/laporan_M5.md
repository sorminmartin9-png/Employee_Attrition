# Laporan M5 — Sintesis Akhir dan Reproduksibilitas

**Project ID:** W09 · **Kelompok:** A09 · **Jenis bukti:** sintesis artefak M1–M4; bukan eksperimen baru.

## Ringkasan perjalanan eksperimen

Repositori menyediakan notebook 01–09 yang dijalankan berurutan, pipeline bersama di `src/`, keputusan tahap dalam JSON, tabel hasil, model tersimpan, serta evaluasi final. M1 membentuk baseline; M2 memilih Logistic Regression dengan fitur F5; M3 menguji fitur/imbalance, tuning, dan threshold; M4 mengevaluasi konfigurasi final satu kali pada test.

**Tabel 1. Ringkasan hasil yang perlu dipertahankan dalam dokumentasi.**

| Bukti | Hasil | Interpretasi |
|---|---|---|
| Split | Train 1.176 (190 positif); test 294 (47 positif) | Stratified 80:20, seed 42 |
| Baseline M1, test | F1 0.4571; recall 0.3404 | Pembanding awal |
| Titik awal M2, test | F1 0.5263; recall 0.4255 | F1 dan PR-AUC test lebih tinggi daripada final |
| Model final M3, test | F1 0.5000; recall 0.4468 | Recall sedikit lebih tinggi daripada M2; trade-off precision |
| CI F1 final | 0.3561–0.6265 | Ketidakpastian cukup lebar |

**Keterangan:** Sumber: `split_info.json`, `hasil_test_final.csv`, dan `ci_bootstrap_model_final.csv`. Tabel merangkum output yang sudah ada, bukan hasil eksperimen baru.

## Reproduksibilitas dan jejak audit

- Data asli disimpan di `data/raw/`; split deterministik tersedia di `data/processed/`.
- `random_state=42`, protokol CV, dan keputusan model dicatat di file reproducibility serta `experiments/`.
- Konfigurasi model final dan hash dicatat sebelum evaluasi final.
- Notebook 09 merekam satu kali evaluasi test; perubahan model setelah melihat test akan membutuhkan test independen baru untuk evaluasi tanpa bias.
- Model serialisasi ada di `models/final_model/model_final.joblib`; lingkungan final dicatat di artefak evaluasi.

## Keterbatasan yang harus dibawa ke laporan akhir

Hanya ada satu dataset benchmark dan satu test split, dengan 47 positif. Model final masih menghasilkan 26 false negative dan 16 false positive. Belum ada validasi eksternal lintas perusahaan/waktu atau studi fairness yang cukup untuk menyatakan kelayakan operasional. Kesimpulan perlu membedakan skor CV dari skor test dan tidak menyatakan model final terbaik di semua metrik.

## Checklist dokumentasi kelompok

1. Isi nama dan NIM anggota pada README/laporan PDF.
2. Pastikan seluruh hasil dan interpretasi diperiksa kelompok terhadap notebook serta file CSV/JSON.
3. Cocokkan format dan urutan bagian dengan template resmi mata kuliah.
4. Jelaskan kontribusi kelompok dan penggunaan AI sesuai kebijakan dosen.
5. Jangan mengubah model setelah evaluasi test lalu tetap menyajikan angka test lama sebagai evaluasi independen.

README proyek memetakan M5 sebagai analisis akhir dan dokumentasi. Dokumen ini adalah sintesis dari output tersimpan, bukan klaim bahwa laporan kuliah resmi telah disetujui atau dikumpulkan.
