"""Seleksi dan analisis fitur: uji berpasangan, aturan penerimaan fitur, pengelompokan kolom."""
import numpy as np
from scipy import stats

from src.feature_engineering import M1_DERIVED, GROUP_COLS, G5_COLS

GROUP_NAME = {"G2": "G2 Kepuasan", "G3": "G3 Beban kerja", "G4": "G4 Karier & kompensasi"}


def paired_compare(new, old):
    """Selisih berpasangan per fold: (rata-rata, std, jumlah fold membaik, jumlah fold, p-value Wilcoxon).
    Fold repeated CV saling tumpang tindih, sehingga p-value hanya petunjuk, bukan bukti."""
    diff = np.asarray(new) - np.asarray(old)
    try:
        p = stats.wilcoxon(diff).pvalue
    except ValueError:
        p = np.nan
    return diff.mean(), diff.std(), int((diff > 0).sum()), len(diff), p


def build_col_group(train_columns):
    """Peta kolom -> kelompok fitur (Asli, Turunan M1, G2-G4, G5)."""
    col_group = {c: "Asli" for c in train_columns}
    col_group.update({c: "Turunan M1" for c in M1_DERIVED})
    for g, cols in GROUP_COLS.items():
        col_group.update({c: GROUP_NAME[g] for c in cols})
    col_group.update({c: "G5 Stabilitas & usia" for c in G5_COLS})
    return col_group


def accept_feature_set(feat_df, min_up_folds=10):
    """Aturan penerimaan (ditetapkan sebelum melihat hasil): set yang lebih kaya diterima hanya jika
    PR-AUC rata-rata naik, ROC-AUC rata-rata tidak turun, dan PR-AUC membaik di >= min_up_folds fold.
    Mengembalikan 'S0' bila tidak ada yang memenuhi."""
    accepted = feat_df[(feat_df["Set"] != "S0") & (feat_df["_dpr"] > 0) & (feat_df["_droc"] >= 0)
                       & (feat_df["_up"] >= min_up_folds)]
    return "S0" if accepted.empty else accepted.sort_values("_dpr", ascending=False).iloc[0]["Set"]
