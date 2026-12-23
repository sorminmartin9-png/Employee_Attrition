"""Protokol validasi, metrik, evaluasi model, penalaan threshold, dan pemuatan keputusan eksperimen."""
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import (accuracy_score, average_precision_score, confusion_matrix, f1_score, make_scorer,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedKFold, cross_val_predict, cross_validate
from sklearn.pipeline import Pipeline

from src.data_preprocessing import RANDOM_STATE, make_preprocessor

# ---------------- Protokol validasi (identik di semua milestone) ----------------
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
rcv = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=RANDOM_STATE)   # seleksi, ablation, uji berpasangan
rcv2 = RepeatedStratifiedKFold(n_splits=5, n_repeats=2, random_state=RANDOM_STATE)  # perbandingan bertahap

F1_SCORER = make_scorer(f1_score, zero_division=0)
RECALL_SCORER = make_scorer(recall_score, zero_division=0)
PREC_SCORER = make_scorer(precision_score, zero_division=0)

SCORING_M1 = {"F1": F1_SCORER, "Recall": RECALL_SCORER, "Precision": PREC_SCORER, "ROC-AUC": "roc_auc"}
SCORING_M2 = {"Accuracy": "accuracy", "F1": F1_SCORER, "Recall": RECALL_SCORER, "Precision": PREC_SCORER,
              "ROC-AUC": "roc_auc"}
SCORING_M3 = {"Accuracy": "accuracy", "F1": F1_SCORER, "Recall": RECALL_SCORER, "Precision": PREC_SCORER,
              "ROC-AUC": "roc_auc", "PR-AUC": "average_precision"}

# Baseline Milestone 1 yang tercatat (Logistic Regression + fitur turunan, 5-fold CV)
M1_REPORTED = {"F1": 0.589, "Recall": 0.479, "Precision": 0.775, "ROC-AUC": 0.847}
BASELINE_ID = ("Logistic Regression", "F1")


def fmt(values):
    return f"{np.mean(values):.3f} ± {np.std(values):.3f}"


def evaluate_model_m1(name, estimator, X_data, y_data, feature_set, cv=cv, scoring=SCORING_M1):
    """Evaluasi model Milestone 1 (rata-rata ± std di 5-fold CV, termasuk gap train-CV)."""
    pipeline = Pipeline([("preprocessing", make_preprocessor(X_data)), ("model", estimator)])
    start = time.time()
    scores = cross_validate(pipeline, X_data, y_data, cv=cv, scoring=scoring, return_train_score=True, n_jobs=-1)
    row = {"Model": name, "Fitur": feature_set, "Waktu CV (detik)": round(time.time() - start, 2)}
    for metric in ["F1", "Recall", "Precision", "ROC-AUC"]:
        values = scores[f"test_{metric}"]
        row[metric] = f"{values.mean():.3f} ± {values.std():.3f}"
        row[f"{metric}_mean"] = values.mean()
    train_f1, cv_f1 = scores["train_F1"].mean(), scores["test_F1"].mean()
    row["F1 train"] = round(train_f1, 3)
    row["Gap F1 (train - CV)"] = round(train_f1 - cv_f1, 3)
    return row


def evaluate_model_fs(name, estimator, fset_key, X_sets, y_train, cv=cv, scoring=SCORING_M2, fold_scores=None):
    """Evaluasi model pada satu set fitur (M2). Skor per fold disimpan di fold_scores untuk uji berpasangan."""
    X_data = X_sets[fset_key]
    dense = (name == "HistGradientBoosting")
    pipeline = Pipeline([("preprocessing", make_preprocessor(X_data, dense_output=dense)),
                         ("model", clone(estimator))])
    start = time.time()
    scores = cross_validate(pipeline, X_data, y_train, cv=cv, scoring=scoring, return_train_score=True, n_jobs=-1)
    if fold_scores is not None:
        fold_scores[(name, fset_key)] = scores
    row = {"Model": name, "Fitur": fset_key, "Waktu CV (detik)": round(time.time() - start, 2)}
    for m in list(scoring):
        row[m] = fmt(scores[f"test_{m}"])
        row[f"{m}_mean"] = scores[f"test_{m}"].mean()
    row["F1 train"] = round(scores["train_F1"].mean(), 3)
    row["Gap F1 (train-CV)"] = round(scores["train_F1"].mean() - scores["test_F1"].mean(), 3)
    return row


def metrics_at(y_true, p, thr):
    """Metrik klasifikasi pada threshold tertentu, plus metrik bebas-threshold dan confusion matrix."""
    pred = (np.asarray(p) >= thr).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, pred, labels=[0, 1]).ravel()
    return {"Accuracy": accuracy_score(y_true, pred),
            "Precision": precision_score(y_true, pred, zero_division=0),
            "Recall": recall_score(y_true, pred, zero_division=0),
            "F1": f1_score(y_true, pred, zero_division=0),
            "ROC-AUC": roc_auc_score(y_true, p), "PR-AUC": average_precision_score(y_true, p),
            "TP": int(tp), "FP": int(fp), "FN": int(fn), "TN": int(tn)}


THR_GRID = np.round(np.arange(0.05, 0.951, 0.01), 2)


def make_threshold_tools(cost_fn=5.0, cost_fp=1.0, recall_target=0.70, policy="f1", grid=THR_GRID):
    """Membuat fungsi penalaan threshold dengan parameter biaya dan kebijakan yang sama di seluruh notebook.
    COST_FN dan COST_FP adalah asumsi ilustratif, bukan data dari dataset."""

    def threshold_table(y_true, proba):
        y_true = np.asarray(y_true)
        rows = []
        for t in grid:
            pred = (proba >= t).astype(int)
            tn, fp, fn, tp = confusion_matrix(y_true, pred, labels=[0, 1]).ravel()
            rows.append({"Threshold": t, "TP": int(tp), "FP": int(fp), "FN": int(fn),
                         "Precision": precision_score(y_true, pred, zero_division=0),
                         "Recall": recall_score(y_true, pred, zero_division=0),
                         "F1": f1_score(y_true, pred, zero_division=0),
                         "Biaya": cost_fn * fn + cost_fp * fp})
        return pd.DataFrame(rows)

    def choose_thresholds(tbl):
        f1_smooth = tbl["F1"].rolling(5, center=True, min_periods=1).mean()
        t_f1 = float(tbl.loc[f1_smooth.idxmax(), "Threshold"])
        ok = tbl[tbl["Recall"] >= recall_target]
        t_rec = (float(ok.sort_values(["Precision", "Threshold"], ascending=False).iloc[0]["Threshold"])
                 if len(ok) else np.nan)
        t_cost = float(tbl.loc[tbl["Biaya"].idxmin(), "Threshold"])
        return {"f1": t_f1, "recall": t_rec, "cost": t_cost}

    def pick_threshold(y_true, proba):
        opts = choose_thresholds(threshold_table(y_true, proba))
        t = opts[policy]
        return opts["f1"] if np.isnan(t) else t

    def cv_with_threshold(pipe, Xd, yd, splitter):
        """CV dengan threshold dipilih DI DALAM tiap fold (dari OOF fold training saja)."""
        rows = []
        for tr, va in splitter.split(Xd, yd):
            Xa, ya, Xb, yb = Xd.iloc[tr], yd.iloc[tr], Xd.iloc[va], yd.iloc[va]
            inner = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
            oof = cross_val_predict(clone(pipe), Xa, ya, cv=inner, method="predict_proba", n_jobs=-1)[:, 1]
            thr = pick_threshold(ya, oof)
            p = clone(pipe).fit(Xa, ya).predict_proba(Xb)[:, 1]
            pred = (p >= thr).astype(int)
            rows.append({"test_threshold": thr, "test_Accuracy": accuracy_score(yb, pred),
                         "test_F1": f1_score(yb, pred, zero_division=0),
                         "test_Recall": recall_score(yb, pred, zero_division=0),
                         "test_Precision": precision_score(yb, pred, zero_division=0),
                         "test_ROC-AUC": roc_auc_score(yb, p), "test_PR-AUC": average_precision_score(yb, p)})
        return {k: np.array([r[k] for r in rows]) for k in rows[0]}

    return threshold_table, choose_thresholds, pick_threshold, cv_with_threshold


def load_json_strict(path, required, who, random_state=RANDOM_STATE):
    """Membaca keputusan eksperimen dan memvalidasi bahwa itu keluaran notebook asli (bukan file buatan tangan)."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"{path} tidak ditemukan. Jalankan {who} sampai selesai. "
                                "Notebook ini tidak membuat atau menebak keputusan sendiri.")
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    missing = [k for k in required if k not in d]
    if missing:
        raise ValueError(f"{path} tidak memuat kunci {missing}; bukan keluaran {who} yang asli. "
                         f"Kunci yang ada: {list(d)}.")
    proto = d["protokol"]
    if proto.get("random_state") != random_state or proto.get("data_test_dipakai") is not False:
        raise ValueError(f"Protokol di {path} tidak sesuai (diharapkan random_state={random_state} dan "
                         f"data_test_dipakai=False): {proto}")
    return d


def check_m2_baseline(m2_dec):
    """Baseline pada keputusan M2 harus sama dengan baseline M1. Pesan error menampilkan nilai yang dibandingkan."""
    base = m2_dec["baseline_m1"]
    found = (base.get("model"), base.get("fitur"))
    if found != BASELINE_ID:
        raise ValueError(
            f"Baseline pada keputusan M2 {found} berbeda dari baseline M1 {BASELINE_ID}. "
            f"Isi 'baseline_m1' di file: {base}. Penyebab umum: file dihasilkan oleh versi notebook 05 yang "
            "berbeda atau diedit manual. Jalankan ulang notebook 05 sampai selesai agar file dibuat ulang.")
