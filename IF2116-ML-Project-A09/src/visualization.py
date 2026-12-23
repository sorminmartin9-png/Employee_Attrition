"""Fungsi grafik untuk laporan (semua grafik disimpan ke results/figures/ bila save_path diberikan)."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.metrics import (ConfusionMatrixDisplay, average_precision_score, brier_score_loss, confusion_matrix,
                             log_loss, precision_recall_curve, roc_auc_score, roc_curve)

from src.evaluation import metrics_at

COLORS = {"base": "#7f7f7f", "m2": "#1f77b4", "final": "#d62728"}
NAMES = {"base": "Baseline M1", "m2": "Titik awal M2", "final": "Model final M3"}


def _save(save_path):
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")


def plot_threshold_curves(thr_tables, thr_options):
    """Precision, Recall, dan F1 terhadap threshold (OOF training) untuk tiap model."""
    fig, axes = plt.subplots(1, len(thr_tables), figsize=(5 * len(thr_tables), 4), sharey=True)
    for ax, (n, tbl) in zip(np.atleast_1d(axes), thr_tables.items()):
        for col in ["Precision", "Recall", "F1"]:
            ax.plot(tbl["Threshold"], tbl[col], label=col, linewidth=2 if col == "F1" else 1)
        ax.axvline(thr_options[n]["f1"], linestyle="--", color="gray")
        ax.set_title(f"{n}\nthreshold F1 = {thr_options[n]['f1']:.2f}"); ax.set_xlabel("Threshold")
    np.atleast_1d(axes)[0].set_ylabel("Skor (OOF, training)"); np.atleast_1d(axes)[0].legend()
    plt.tight_layout(); plt.show()


def plot_stage_comparison(stage, metrics=("F1", "Recall", "PR-AUC"), save_path=None):
    """Perbandingan bertahap (rata-rata ± std) antar kondisi."""
    fig, axes = plt.subplots(1, len(metrics), figsize=(15, 4.5))
    for ax, m in zip(axes, metrics):
        vals = [stage[k][f"test_{m}"].mean() for k in stage]; errs = [stage[k][f"test_{m}"].std() for k in stage]
        ax.bar(range(len(stage)), vals, yerr=errs, capsize=4)
        ax.set_xticks(range(len(stage))); ax.set_xticklabels([k.split(".")[0] for k in stage])
        ax.set_title(f"{m} (rata-rata ± std, CV 5×2)"); ax.set_xlabel("Kondisi 1 = baseline M1, 4 = M3 final")
    plt.tight_layout(); _save(save_path); plt.show()


def plot_diagnostics(yt, proba, thr, save_path=None):
    """Gambar 1: kurva ROC, kurva PR, dan confusion matrix (baseline vs model final) di data test."""
    fig, axes = plt.subplots(1, 4, figsize=(20, 4.8), gridspec_kw={"width_ratios": [1.25, 1.25, 0.85, 0.85]})
    for k in ["base", "m2", "final"]:
        fpr, tpr, _ = roc_curve(yt, proba[k])
        axes[0].plot(fpr, tpr, color=COLORS[k], label=f"{NAMES[k]} (AUC={roc_auc_score(yt, proba[k]):.3f})")
    axes[0].plot([0, 1], [0, 1], "--", color="lightgray")
    axes[0].set_xlabel("False Positive Rate"); axes[0].set_ylabel("True Positive Rate")
    axes[0].set_title("Gambar 1a. Kurva ROC (data test)"); axes[0].legend(fontsize=8)

    for k in ["base", "m2", "final"]:
        pr, rc, _ = precision_recall_curve(yt, proba[k])
        axes[1].plot(rc, pr, color=COLORS[k], label=f"{NAMES[k]} (AP={average_precision_score(yt, proba[k]):.3f})")
    axes[1].axhline(np.mean(yt), linestyle="--", color="lightgray", label=f"Prevalensi ({np.mean(yt):.3f})")
    fin = metrics_at(yt, proba["final"], thr)
    axes[1].scatter([fin["Recall"]], [fin["Precision"]], color="black", zorder=5,
                    label=f"Titik operasi final (thr {thr:.2f})")
    axes[1].set_xlabel("Recall"); axes[1].set_ylabel("Precision")
    axes[1].set_title("Gambar 1b. Kurva Precision-Recall (data test)"); axes[1].legend(fontsize=8)

    for a, (label, key, t) in zip(axes[2:], [("Gambar 1c. Baseline M1\n(thr 0,5)", "base", 0.5),
                                             (f"Gambar 1d. Model final\n(thr {thr:.2f})", "final", thr)]):
        ConfusionMatrixDisplay(confusion_matrix(yt, (proba[key] >= t).astype(int), labels=[0, 1]),
                               display_labels=["No", "Yes"]).plot(ax=a, colorbar=False, cmap="Blues")
        a.set_title(label, fontsize=10)
    axes[3].set_ylabel("")
    fig.suptitle("Gambar 1. Kurva diagnostik dan confusion matrix pada data test", y=1.03)
    plt.tight_layout(); _save(save_path); plt.show()


def plot_calibration(yt, proba, save_path=None):
    """Gambar 2: reliability diagram (5 bin kuantil) + Brier score dan log loss."""
    rows = []
    fig, ax = plt.subplots(figsize=(5.5, 5))
    ax.plot([0, 1], [0, 1], "--", color="lightgray", label="Terkalibrasi sempurna")
    for k in ["base", "final"]:
        frac, mean_pred = calibration_curve(yt, proba[k], n_bins=5, strategy="quantile")
        ax.plot(mean_pred, frac, "o-", color=COLORS[k], label=NAMES[k])
        rows.append({"Model": NAMES[k], "Brier score": brier_score_loss(yt, proba[k]),
                     "Log loss": log_loss(yt, np.clip(proba[k], 1e-6, 1 - 1e-6)),
                     "Rata-rata probabilitas": np.mean(proba[k]), "Prevalensi aktual": np.mean(yt)})
    ax.set_xlabel("Probabilitas prediksi"); ax.set_ylabel("Fraksi positif aktual")
    ax.set_title("Gambar 2. Reliability diagram (5 bin kuantil)"); ax.legend(fontsize=8)
    _save(save_path); plt.show()
    return pd.DataFrame(rows)


def plot_interpretation(imp, xlabel, perm_df, save_path=None):
    """Gambar 3: bobot model (koefisien/importance) dan permutation importance di data test."""
    fig, axes = plt.subplots(1, 2 if imp is not None else 1, figsize=(15, 6))
    axes = np.atleast_1d(axes)
    if imp is not None:
        top = imp.reindex(imp.abs().sort_values(ascending=False).head(15).index).sort_values()
        axes[0].barh(top.index, top.values); axes[0].set_xlabel(xlabel)
        axes[0].set_title("Gambar 3a. 15 fitur dengan bobot terbesar")
    t = perm_df.head(15).iloc[::-1]
    axes[-1].barh(t["Fitur"], t["Turun PR-AUC"], xerr=t["Std"])
    axes[-1].set_xlabel("Rata-rata penurunan PR-AUC saat fitur diacak")
    axes[-1].set_title("Gambar 3b. Permutation importance (data test)")
    plt.tight_layout(); _save(save_path); plt.show()
