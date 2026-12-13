"""Synthetic-data demonstrator for machine-condition classification.

It MUST NOT be presented as a validated real-world remaining-useful-life model.
"""
from __future__ import annotations
from functools import lru_cache
import json
from pathlib import Path
import numpy as np
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
from sklearn.model_selection import GroupShuffleSplit

MODEL_DIR = Path(__file__).resolve().parent / "models"
FEATURES = ["vibration_ratio", "temperature_delta", "current_ratio", "load_pct", "rpm_ratio"]


def normalize(record, asset):
    return [
        float(record["vibration_rms_g"]) / asset["base_vibration"],
        float(record["temperature_c"]) - asset["base_temp"],
        float(record["current_a"]) / asset["base_current"],
        float(record["load_pct"]),
        float(record["rpm"]) / asset["base_rpm"],
    ]


def generate_training_data(seed=72, runs=320, points_per_run=24):
    """Generate independent virtual machine runs, reserving entire runs for test."""
    rng = np.random.default_rng(seed)
    X, y, groups = [], [], []
    for run_id in range(runs):
        kind = run_id % 5  # normal, bearing, overheat, overload, combined
        base_var = rng.normal(0, 0.09)
        for step in range(points_per_run):
            progress = max(0, (step / (points_per_run - 1) - 0.24) / 0.76)
            vib = 1 + base_var + rng.normal(0, 0.06)
            temp = rng.normal(0, 1.05)
            curr = 1 + rng.normal(0, 0.045)
            load = rng.normal(66, 5)
            rpm_ratio = 1 + rng.normal(0, 0.007)
            if kind in (1, 4):
                vib += 1.65 * progress
                temp += 5.5 * progress
            if kind in (2, 4):
                temp += 26 * progress
                curr += 0.12 * progress
            if kind == 3:
                curr += 0.55 * progress
                temp += 12 * progress
                load += 32 * progress
                rpm_ratio -= 0.10 * progress
            if kind == 4:
                curr += 0.25 * progress
                load += 20 * progress
            # Fault class represents a simulated abnormal operating point.
            label = int(vib > 2.05 or temp > 16 or curr > 1.36 or load > 96)
            X.append([vib, temp, curr, load, rpm_ratio])
            y.append(label)
            groups.append(run_id)
    return np.asarray(X, dtype=float), np.asarray(y, dtype=int), np.asarray(groups)


def train_bundle():
    X, y, groups = generate_training_data()
    split = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=42)
    tr, te = next(split.split(X, y, groups))
    rf = RandomForestClassifier(n_estimators=110, max_depth=9, min_samples_leaf=4, random_state=42, n_jobs=-1, class_weight="balanced_subsample")
    rf.fit(X[tr], y[tr])
    iso = IsolationForest(n_estimators=80, contamination=0.08, random_state=42, n_jobs=-1)
    normal_train = X[tr][y[tr] == 0]
    iso.fit(normal_train)
    yp = rf.predict(X[te])
    proba = rf.predict_proba(X[te])[:, 1]
    metrics = {
        "data_source": "Deterministically generated synthetic machine runs (NOT real industrial sensor data)",
        "evaluation": "Held-out simulated runs (GroupShuffleSplit), not unseen real equipment",
        "test_samples": int(len(te)),
        "train_samples": int(len(tr)),
        "train_runs": int(len(set(groups[tr]))),
        "test_runs": int(len(set(groups[te]))),
        "positive_rate_test": round(float(y[te].mean()), 4),
        "accuracy": round(float(accuracy_score(y[te], yp)), 4),
        "precision": round(float(precision_score(y[te], yp, zero_division=0)), 4),
        "recall": round(float(recall_score(y[te], yp, zero_division=0)), 4),
        "f1": round(float(f1_score(y[te], yp, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y[te], proba)), 4),
        "confusion_matrix": confusion_matrix(y[te], yp).tolist(),
        "feature_importances": [{"feature": name, "importance": round(float(value), 4)} for name, value in sorted(zip(FEATURES, rf.feature_importances_), key=lambda t: -t[1])],
        "limitations": [
            "All model scores are from synthetic, rule-labelled data. They cannot establish factory performance.",
            "The classifier estimates simulated abnormal conditions, not future breakdown or remaining useful life.",
            "Classifier outputs are not calibrated real-world failure probabilities.",
            "Hardware calibration, customer pilots and out-of-domain testing are required before practical use.",
        ],
    }
    return rf, iso, metrics


@lru_cache(maxsize=1)
def get_bundle():
    return train_bundle()


def analyze_reading(reading, asset):
    rf, iso, _ = get_bundle()
    f = np.asarray([normalize(reading, asset)])
    rf_risk = float(rf.predict_proba(f)[0, 1])
    iso_score = float(iso.decision_function(f)[0])
    anomaly = float(np.clip(0.5 - iso_score * 2.2, 0, 1))
    vib_ratio, temp_delta, curr_ratio, load_pct, rpm_ratio = f[0]
    signs = []
    actions = []
    if vib_ratio > 1.7:
        signs.append("Elevated vibration")
        actions.append("Inspect bearing wear, alignment, coupling and mounting.")
    if temp_delta > 11:
        signs.append("High temperature rise")
        actions.append("Check cooling, ventilation, lubrication and operating load.")
    if curr_ratio > 1.22 or load_pct > 90:
        signs.append("High load / current")
        actions.append("Check mechanical binding, load and motor current.")
    if rpm_ratio < 0.94:
        signs.append("Unexpected RPM drop")
        actions.append("Inspect drive system, load and speed control.")
    severity = max(
        (vib_ratio - 1.4) / 1.4,
        (temp_delta - 8) / 24,
        (curr_ratio - 1.12) / 0.55,
        (load_pct - 80) / 30,
        0,
    )
    risk = float(np.clip(0.72 * rf_risk + 0.28 * anomaly + max(0, severity) * 0.18, 0, 1))
    score = int(round(np.clip(100 * (1 - risk), 0, 100)))
    status = "critical" if risk >= 0.75 else "warning" if risk >= 0.40 else "healthy"
    if not signs:
        signs = ["Signals within demonstration baseline"]
        actions = ["Continue condition monitoring; verify against actual equipment baselines."]
    return {
        "health_score": score,
        "risk_indicator": round(risk, 4),
        "classifier_score": round(rf_risk, 4),
        "isolation_anomaly_score": round(anomaly, 4),
        "status": status,
        "diagnosis": ", ".join(signs),
        "recommendations": actions,
        "model_disclaimer": "Synthetic-data demo scores, not validated failure predictions.",
    }


if __name__ == "__main__":
    _, _, m = train_bundle()
    print(json.dumps(m, indent=2))
