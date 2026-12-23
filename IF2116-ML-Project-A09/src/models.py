"""Definisi model, ruang pencarian hyperparameter, dan pipeline."""
from scipy.stats import loguniform, randint, uniform
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier, HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

from src.data_preprocessing import RANDOM_STATE, make_preprocessor_dynamic
from src.feature_engineering import PeerRelativeFeatures

try:
    from imblearn.over_sampling import RandomOverSampler
    from imblearn.pipeline import Pipeline as ImbPipeline
    HAS_IMBLEARN = True
except ImportError:
    HAS_IMBLEARN = False


def build_m1_models():
    """Tujuh model Milestone 1 (pengaturan identik dengan M1)."""
    return {
        "Dummy (mayoritas)": DummyClassifier(strategy="most_frequent"),
        "Logistic Regression": LogisticRegression(max_iter=2000, random_state=RANDOM_STATE),
        "LR + class_weight": LogisticRegression(max_iter=2000, class_weight="balanced", random_state=RANDOM_STATE),
        "KNN (k=15)": KNeighborsClassifier(n_neighbors=15),
        "Decision Tree (depth=5)": DecisionTreeClassifier(max_depth=5, random_state=RANDOM_STATE),
        "Random Forest": RandomForestClassifier(n_estimators=300, random_state=RANDOM_STATE, n_jobs=-1),
        "Gradient Boosting": GradientBoostingClassifier(random_state=RANDOM_STATE),
    }


def build_candidate_models():
    """Sembilan kandidat M2: tujuh model M1 + RF teregularisasi + HistGradientBoosting."""
    return {
        "Dummy (mayoritas)": DummyClassifier(strategy="most_frequent"),
        "Logistic Regression": LogisticRegression(max_iter=2000, random_state=RANDOM_STATE),
        "LR + class_weight": LogisticRegression(max_iter=2000, class_weight="balanced", random_state=RANDOM_STATE),
        "KNN (k=15)": KNeighborsClassifier(n_neighbors=15),
        "Decision Tree (depth=5)": DecisionTreeClassifier(max_depth=5, random_state=RANDOM_STATE),
        "Random Forest": RandomForestClassifier(n_estimators=300, random_state=RANDOM_STATE, n_jobs=1),
        "RF (regularisasi)": RandomForestClassifier(n_estimators=300, max_depth=8, min_samples_leaf=5,
                                                    class_weight="balanced_subsample",
                                                    random_state=RANDOM_STATE, n_jobs=1),
        "Gradient Boosting": GradientBoostingClassifier(random_state=RANDOM_STATE),
        "HistGradientBoosting": HistGradientBoostingClassifier(random_state=RANDOM_STATE),
    }


# Dasar estimator yang dituning di M3
TUNED_BASE = {
    "Logistic Regression": lambda: LogisticRegression(max_iter=5000, solver="liblinear", random_state=RANDOM_STATE),
    "Random Forest": lambda: RandomForestClassifier(random_state=RANDOM_STATE, n_jobs=1),
    "Gradient Boosting": lambda: GradientBoostingClassifier(random_state=RANDOM_STATE),
}


def make_final_estimator(name, params):
    """Membangun estimator final dari nama model dan hiperparameter hasil tuning (tanpa prefiks 'model__')."""
    if name not in TUNED_BASE:
        raise ValueError(f"Model {name!r} tidak memiliki dasar tuning yang dikenal.")
    est = TUNED_BASE[name]()
    est.set_params(**params)
    return est


def search_spaces(n_iter=40):
    """Ruang pencarian RandomizedSearchCV untuk tiga keluarga model (M3)."""
    return {
        "Logistic Regression": (
            LogisticRegression(max_iter=5000, solver="liblinear", random_state=RANDOM_STATE),
            {"model__C": loguniform(1e-3, 1e2), "model__penalty": ["l1", "l2"],
             "model__class_weight": [None, "balanced"]}, n_iter),
        "Random Forest": (
            RandomForestClassifier(random_state=RANDOM_STATE, n_jobs=1),
            {"model__n_estimators": randint(200, 600), "model__max_depth": randint(3, 15),
             "model__min_samples_leaf": randint(1, 20), "model__max_features": ["sqrt", "log2", 0.3, 0.5],
             "model__class_weight": [None, "balanced_subsample"]}, n_iter),
        "Gradient Boosting": (
            GradientBoostingClassifier(random_state=RANDOM_STATE),
            {"model__n_estimators": randint(100, 500), "model__learning_rate": loguniform(0.01, 0.3),
             "model__max_depth": randint(2, 5), "model__subsample": uniform(0.6, 0.4),
             "model__min_samples_leaf": randint(1, 20), "model__max_features": ["sqrt", 0.5, None]}, n_iter),
    }


def base_model(kind, class_weight=None):
    if kind == "Logistic Regression":
        return LogisticRegression(max_iter=2000, class_weight=class_weight, random_state=RANDOM_STATE)
    return RandomForestClassifier(n_estimators=300, max_depth=8, min_samples_leaf=5,
                                  class_weight=class_weight, random_state=RANDOM_STATE, n_jobs=1)


def strategies_for(kind):
    """Strategi imbalance yang dibandingkan di M3. SMOTE tidak dipakai karena bekerja pada ruang hasil
    one-hot (dummy pecahan); RandomOverSampler menduplikasi baris tanpa kelemahan itu."""
    cw = "balanced" if kind == "Logistic Regression" else "balanced_subsample"
    s = {"Tanpa penanganan": dict(class_weight=None, sampler=None),
         "class_weight": dict(class_weight=cw, sampler=None)}
    if HAS_IMBLEARN:
        s["RandomOverSampler"] = dict(class_weight=None, sampler=RandomOverSampler(random_state=RANDOM_STATE))
    return s


def build_pipeline(estimator, use_peer=False, sampler=None):
    """Pipeline anti-kebocoran: [G6 peer] -> preprocessing -> [sampler] -> model."""
    steps = []
    if use_peer:
        steps.append(("peer", PeerRelativeFeatures()))
    steps.append(("preprocessing", make_preprocessor_dynamic()))
    if sampler is not None:
        return ImbPipeline(steps + [("sampler", sampler), ("model", estimator)])
    return Pipeline(steps + [("model", estimator)])
