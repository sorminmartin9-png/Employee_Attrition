# Random state
Seluruh proyek memakai `RANDOM_STATE = 42` (`src/data_preprocessing.py`):
- pembagian data (`train_test_split`, stratified 80:20),
- Stratified 5-Fold (`shuffle=True`) dan Repeated Stratified K-Fold (5×3 dan 5×2),
- semua model (Logistic Regression, Random Forest, Gradient Boosting, dll.) dan `RandomizedSearchCV`,
- bootstrap di notebook 09 (`numpy.random.default_rng(42)`).

Dengan versi library yang sama, menjalankan ulang notebook menghasilkan angka yang sama. Notebook 09 memeriksa ini:
pada eksekusi ulang dengan konfigurasi yang sama, ia mencetak apakah metrik model final identik dengan evaluasi pertama.
