"""Fitur turunan M1, kelompok fitur M2 (G2-G4), G5 (M3), dan G6 (relatif terhadap peer, aman dari kebocoran)."""
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin


def add_features(data):
    """Fitur turunan Milestone 1."""
    data = data.copy()
    data["IncomePerExpYear"] = data["MonthlyIncome"] / (data["TotalWorkingYears"] + 1)
    data["TenureRatio"] = data["YearsAtCompany"] / (data["TotalWorkingYears"] + 1)
    data["PromotionGapRatio"] = data["YearsSinceLastPromotion"] / (data["YearsAtCompany"] + 1)
    data["AvgYearsPerCompany"] = data["TotalWorkingYears"] / (data["NumCompaniesWorked"] + 1)
    data["LogMonthlyIncome"] = np.log1p(data["MonthlyIncome"].clip(lower=0))
    return data


M1_DERIVED = ["IncomePerExpYear", "TenureRatio", "PromotionGapRatio", "AvgYearsPerCompany", "LogMonthlyIncome"]
SAT_COLS = ["EnvironmentSatisfaction", "JobSatisfaction", "RelationshipSatisfaction", "WorkLifeBalance"]
GROUP_COLS = {
    "G2": ["SatisfactionMean", "SatisfactionMin", "LowSatisfactionCount"],
    "G3": ["OverTimeFlag", "SingleOverTime", "FrequentTravelFlag", "OverTimeTravel", "DistanceOverTime"],
    "G4": ["IncomePerJobLevel", "YearsInRoleRatio", "ManagerYearsRatio"],
}
G5_COLS = ["ShortTenureFlag", "JobHopperFlag", "EarlyCareerFlag", "LowSatOverTime", "YoungSingle"]
G6_COLS = ["MonthlyIncomeVsRoleMedian", "YearsAtCompanyVsRoleMedian"]


def m2_new_features(data):
    """Kolom baru M2 (G2-G4), dihitung per baris dari kolom mentah."""
    out = pd.DataFrame(index=data.index)
    sat = data[SAT_COLS]
    out["SatisfactionMean"] = sat.mean(axis=1)
    out["SatisfactionMin"] = sat.min(axis=1)
    out["LowSatisfactionCount"] = (sat <= 2).sum(axis=1)
    ot = (data["OverTime"] == "Yes").astype(int)
    out["OverTimeFlag"] = ot
    out["SingleOverTime"] = ((data["OverTime"] == "Yes") & (data["MaritalStatus"] == "Single")).astype(int)
    out["FrequentTravelFlag"] = (data["BusinessTravel"] == "Travel_Frequently").astype(int)
    out["OverTimeTravel"] = ot * out["FrequentTravelFlag"]
    out["DistanceOverTime"] = data["DistanceFromHome"] * ot
    out["IncomePerJobLevel"] = data["MonthlyIncome"] / data["JobLevel"].clip(lower=1)
    out["YearsInRoleRatio"] = data["YearsInCurrentRole"] / (data["YearsAtCompany"] + 1)
    out["ManagerYearsRatio"] = data["YearsWithCurrManager"] / (data["YearsAtCompany"] + 1)
    return out


def m3_row_features(data):
    """Kolom baru G5 (M3), dihitung per baris."""
    out = pd.DataFrame(index=data.index)
    ot = (data["OverTime"] == "Yes").astype(int)
    low = (data[SAT_COLS] <= 2).sum(axis=1)
    out["ShortTenureFlag"] = (data["YearsAtCompany"] <= 2).astype(int)
    out["JobHopperFlag"] = ((data["NumCompaniesWorked"] >= 4) & (data["YearsAtCompany"] <= 5)).astype(int)
    out["EarlyCareerFlag"] = (data["TotalWorkingYears"] <= 5).astype(int)
    out["LowSatOverTime"] = low * ot
    out["YoungSingle"] = ((data["Age"] <= 30) & (data["MaritalStatus"] == "Single")).astype(int)
    return out


def make_set(data, use_m1=True, groups=()):
    base = add_features(data) if use_m1 else data.copy()
    if groups:
        extra = m2_new_features(data)
        base = pd.concat([base, extra[[c for g in groups for c in GROUP_COLS[g]]]], axis=1)
    return base


FEATURE_SETS = {
    "F0": dict(use_m1=False, groups=()),
    "F1": dict(use_m1=True, groups=()),
    "F2": dict(use_m1=True, groups=("G2",)),
    "F3": dict(use_m1=True, groups=("G3",)),
    "F4": dict(use_m1=True, groups=("G4",)),
    "F5": dict(use_m1=True, groups=("G2", "G3", "G4")),
}
SET_LABEL = {
    "F0": "Fitur asli", "F1": "Baseline M1 (asli + turunan M1)", "F2": "F1 + G2 Kepuasan",
    "F3": "F1 + G3 Beban kerja", "F4": "F1 + G4 Karier & kompensasi", "F5": "F1 + semua kelompok M2",
}


def make_m3_set(data, base_key, g5):
    """Set fitur M3: set dasar dari M2 (+ G5 bila g5=True). G6 dibentuk di dalam pipeline."""
    base = make_set(data, **FEATURE_SETS[base_key])
    return pd.concat([base, m3_row_features(data)], axis=1) if g5 else base


class PeerRelativeFeatures(BaseEstimator, TransformerMixin):
    """G6: posisi relatif karyawan terhadap median rekan seprofesi (JobRole).
    Median dipelajari HANYA dari data fit (fold training), lalu dipakai untuk transformasi,
    sehingga tidak ada informasi dari fold validasi atau data test."""

    def __init__(self, group_col="JobRole", value_cols=("MonthlyIncome", "YearsAtCompany")):
        self.group_col = group_col
        self.value_cols = value_cols

    def fit(self, X, y=None):
        self.medians_ = {c: X.groupby(self.group_col)[c].median() for c in self.value_cols}
        self.global_ = {c: X[c].median() for c in self.value_cols}
        return self

    def transform(self, X):
        X = X.copy()
        for c in self.value_cols:
            med = X[self.group_col].map(self.medians_[c]).fillna(self.global_[c])
            X[f"{c}VsRoleMedian"] = X[c] / (med + 1)
        return X
