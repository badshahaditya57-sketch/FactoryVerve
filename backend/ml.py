"""Synthetic-data demonstrator for machine-condition classification.

It MUST NOT be presented as a validated real-world remaining-useful-life model.
"""
from __future__ import annotations
from functools import lru_cache
import json
from pathlib import Path
import numpy as np
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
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


def generate_training_data(seed=72, runs=320, points_per_run=24, noise_scale=1.0, fault_strength=1.0):
    """Generate independent virtual machine runs, reserving entire runs for test."""
    rng = np.random.default_rng(seed)
    X, y, groups = [], [], []
    for run_id in range(runs):
        kind = run_id % 5  # normal, bearing, overheat, overload, combined
        base_var = rng.normal(0, 0.09 * noise_scale)
        for step in range(points_per_run):
            progress = max(0, (step / (points_per_run - 1) - 0.24) / 0.76)
            vib = 1 + base_var + rng.normal(0, 0.06 * noise_scale)
            temp = rng.normal(0, 1.05 * noise_scale)
            curr = 1 + rng.normal(0, 0.045 * noise_scale)
            load = rng.normal(66, 5 * noise_scale)
            rpm_ratio = 1 + rng.normal(0, 0.007 * noise_scale)
            if kind in (1, 4):
                vib += 1.65 * progress * fault_strength
                temp += 5.5 * progress * fault_strength
            if kind in (2, 4):
                temp += 26 * progress * fault_strength
                curr += 0.12 * progress * fault_strength * fault_strength
            if kind == 3:
                curr += 0.55 * progress * fault_strength
                temp += 12 * progress
                load += 32 * progress * fault_strength
                rpm_ratio -= 0.10 * progress * fault_strength
            if kind == 4:
                curr += 0.25 * progress * fault_strength
                load += 20 * progress * fault_strength
            # Fault class represents a simulated abnormal operating point.
            label = int(kind != 0 and progress >= 0.32)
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
    shifted_x, shifted_y, _ = generate_training_data(seed=120, runs=100, noise_scale=1.65, fault_strength=0.70)
    shifted_pred = rf.predict(shifted_x)
    metrics = {
        "data_source": "Deterministically generated synthetic machine runs (NOT real industrial sensor data)",
        "evaluation": "Held-out simulated runs (GroupShuffleSplit), not unseen real equipment",
        "label_definition": "Scenario injection active after 32% of each virtual fault run, independent of measured features",
        "split_unit": "whole simulated run",
        "test_samples": int(len(te)),
        "train_samples": int(len(tr)),
        "train_runs": int(len(set(groups[tr]))),
        "test_runs": int(len(set(groups[te]))),
        "positive_rate_test": round(float(y[te].mean()), 4),
        "accuracy": round(float(accuracy_score(y[te], yp)), 4),
        "balanced_accuracy": round(float(balanced_accuracy_score(y[te], yp)), 4),
        "majority_baseline_accuracy": round(float(max(y[te].mean(), 1-y[te].mean())), 4),
        "shifted_synthetic_f1": round(float(f1_score(shifted_y, shifted_pred, zero_division=0)), 4),
        "shifted_synthetic_samples": int(len(shifted_y)),
        "precision": round(float(precision_score(y[te], yp, zero_division=0)), 4),
        "recall": round(float(recall_score(y[te], yp, zero_division=0)), 4),
        "f1": round(float(f1_score(y[te], yp, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y[te], proba)), 4),
        "confusion_matrix": confusion_matrix(y[te], yp).tolist(),
        "feature_importances": [{"feature": name, "importance": round(float(value), 4)} for name, value in sorted(zip(FEATURES, rf.feature_importances_), key=lambda t: -t[1])],
        "limitations": [
            "All model scores are from synthetic, scenario-labelled data. They cannot establish factory performance.",
            "A separate noise-shifted synthetic test checks sensitivity to simulated conditions.",
            "Independent real industrial sensor data has not been evaluated.",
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
    # Explainable per-asset DEMO health index; not remaining useful life or a failure probability.
    vib_sev = float(np.clip((vib_ratio - 1.18) / 1.55, 0, 1))
    temp_sev = float(np.clip((temp_delta - 3.0) / 30, 0, 1))
    current_sev = float(np.clip((curr_ratio - 1.04) / 0.65, 0, 1))
    load_sev = float(np.clip((load_pct - 76) / 28, 0, 1))
    speed_sev = float(np.clip((0.985 - rpm_ratio) / 0.13, 0, 1))
    strongest = max(vib_sev, temp_sev, current_sev, load_sev, speed_sev)
    weighted = 0.38*vib_sev + 0.30*temp_sev + 0.15*current_sev + 0.10*load_sev + 0.07*speed_sev
    signal_severity = float(np.clip(0.58*strongest + 0.42*weighted, 0, 1))
    score = int(round(np.clip(98 - 75*signal_severity, 15, 99)))
    risk = float(np.clip(0.63*signal_severity + 0.27*rf_risk + 0.10*anomaly, 0, 1))
    status = "critical" if risk >= 0.58 else "warning" if risk >= 0.30 else "healthy"
    if not signs:
        signs = ["Signals within demonstration baseline"]
        actions = ["Continue condition monitoring; verify against actual equipment baselines."]
    return {
        "health_score": score,
        "risk_indicator": round(risk, 4),
        "signal_severity_index": round(signal_severity, 4),
        "score_method": "Transparent normalized signal deviations; illustrative condition index, not remaining life",
        "classifier_score": round(rf_risk, 4),
        "isolation_anomaly_score": round(anomaly, 4),
        "status": status,
        "diagnosis": ", ".join(signs),
        "recommendations": actions,
        "model_disclaimer": "Synthetic-data indicators, not calibrated failure probabilities.",
    }


if __name__ == "__main__":
    _, _, m = train_bundle()
    print(json.dumps(m, indent=2))
