"""Pemuatan data, pembagian train/test, dan preprocessing (identik dengan Milestone 1-4)."""
import os
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RANDOM_STATE = 42
TEST_SIZE = 0.20
DATA_FILE = "WA_Fn-UseC_-HR-Employee-Attrition.csv"

ROOT = Path(__file__).resolve().parents[1]
PATHS = {
    "root": ROOT,
    "raw": ROOT / "data" / "raw",
    "processed": ROOT / "data" / "processed",
    "exp_baseline": ROOT / "experiments" / "baseline",
    "exp_candidate": ROOT / "experiments" / "candidate_models",
    "exp_feature": ROOT / "experiments" / "feature_experiments",
    "exp_tuning": ROOT / "experiments" / "hyperparameter_tuning",
    "exp_compare": ROOT / "experiments" / "model_comparison",
    "tables": ROOT / "results" / "tables",
    "figures": ROOT / "results" / "figures",
    "evaluation": ROOT / "results" / "evaluation",
    "error_analysis": ROOT / "results" / "error_analysis",
    "model_dir": ROOT / "models" / "final_model",
    "models": ROOT / "models",
    "repro": ROOT / "reproducibility",
}


def ensure_dirs():
    for p in PATHS.values():
        Path(p).mkdir(parents=True, exist_ok=True)


def load_raw_data(path=None):
    """Membaca CSV mentah dari data/raw/. Di Colab, bila file belum ada, notebook meminta unggahan."""
    path = Path(path) if path else PATHS["raw"] / DATA_FILE
    if not path.exists():
        try:
            from google.colab import files  # noqa: F401
            PATHS["raw"].mkdir(parents=True, exist_ok=True)
            cwd = os.getcwd()
            os.chdir(PATHS["raw"])
            try:
                files.upload()
            finally:
                os.chdir(cwd)
        except ImportError:
            raise FileNotFoundError(
                f"File {path} tidak ditemukan. Letakkan {DATA_FILE} di folder data/raw/."
            )
    return pd.read_csv(path)


def build_xy(df):
    """Memisahkan fitur dan target; mengeluarkan kolom konstan, ID, dan target (sama dengan M1)."""
    constant_cols = [c for c in df.columns if df[c].nunique(dropna=False) == 1]
    identity_cols = [c for c in ["EmployeeNumber"] if c in df.columns]
    drop_cols = sorted(set(constant_cols + identity_cols + ["Attrition"]))
    X = df.drop(columns=drop_cols)
    y = (df["Attrition"].astype(str).str.strip().str.lower() == "yes").astype(int)
    return X, y, drop_cols


def split_data(X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE):
    return train_test_split(X, y, test_size=test_size, stratify=y, random_state=random_state)


def load_split(path=None):
    """Pembagian deterministik (stratified 80:20, random_state=42), identik di semua notebook."""
    df = load_raw_data(path)
    X, y, drop_cols = build_xy(df)
    X_train, X_test, y_train, y_test = split_data(X, y)
    return df, X, y, drop_cols, X_train, X_test, y_train, y_test


def save_processed(X_train, X_test, y_train, y_test):
    PATHS["processed"].mkdir(parents=True, exist_ok=True)
    tr = X_train.copy(); tr["Attrition"] = y_train
    te = X_test.copy(); te["Attrition"] = y_test
    tr.to_csv(PATHS["processed"] / "train.csv")
    te.to_csv(PATHS["processed"] / "test.csv")


def load_processed():
    tr = pd.read_csv(PATHS["processed"] / "train.csv", index_col=0)
    te = pd.read_csv(PATHS["processed"] / "test.csv", index_col=0)
    return (tr.drop(columns="Attrition"), te.drop(columns="Attrition"), tr["Attrition"], te["Attrition"])


def make_preprocessor(X_reference, dense_output=False):
    """Preprocessing konsisten. Kolom ditentukan dari X_reference; dense_output=True khusus HistGradientBoosting."""
    numeric_features = X_reference.select_dtypes(include="number").columns.tolist()
    categorical_features = X_reference.select_dtypes(exclude="number").columns.tolist()
    numeric_pipeline = Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())])
    try:
        encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=not dense_output)
    except TypeError:                      # scikit-learn lama
        encoder = OneHotEncoder(handle_unknown="ignore", sparse=not dense_output)
    categorical_pipeline = Pipeline([("imputer", SimpleImputer(strategy="most_frequent")), ("onehot", encoder)])
    return ColumnTransformer([("numeric", numeric_pipeline, numeric_features),
                              ("categorical", categorical_pipeline, categorical_features)])


def make_preprocessor_dynamic():
    """Versi dengan selector kolom saat fit (dipakai M3/M4 karena kolom G6 muncul di dalam pipeline)."""
    numeric_pipeline = Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())])
    categorical_pipeline = Pipeline([("imputer", SimpleImputer(strategy="most_frequent")),
                                     ("onehot", OneHotEncoder(handle_unknown="ignore"))])
    return ColumnTransformer([
        ("numeric", numeric_pipeline, make_column_selector(dtype_include=np.number)),
        ("categorical", categorical_pipeline, make_column_selector(dtype_exclude=np.number)),
    ])
