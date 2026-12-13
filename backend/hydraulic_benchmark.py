"""Reproducible measured hydraulic test-rig cooler-condition benchmark.

This is a 3-class CONDITION CLASSIFICATION experiment, NOT prediction of future
breakdowns. Sensor data are measured; benchmark labels describe deliberately
set cooler efficiency levels. The public mirror is not independently matched
bit-for-bit with the official UCI distribution.

UCI source: https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems
Original dataset: Helwig et al. (2015), CC BY 4.0, DOI 10.24432/C5CW21.
Mirror: https://github.com/YoverCC/Project-Data-hydraulicsystemuci
"""
import argparse
import hashlib
import json
import urllib.request
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import confusion_matrix, accuracy_score, balanced_accuracy_score, f1_score, classification_report

FILES = ("profile.txt", "TS1.txt", "TS2.txt", "TS3.txt", "TS4.txt", "VS1.txt")
LABELS = (3, 20, 100)
MIRROR = "https://raw.githubusercontent.com/YoverCC/Project-Data-hydraulicsystemuci/master/"
SOURCE = "https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems"


def download_mirror(out_dir: Path):
    """Opt-in fetch; no download when merely importing/running tests."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        target = out_dir / name
        if target.exists():
            continue
        req = urllib.request.Request(MIRROR + name, headers={"User-Agent": "FactoryVerve-lab-benchmark/1.0"})
        with urllib.request.urlopen(req, timeout=90) as resp:
            payload = resp.read(6_000_000)
        if not payload or len(payload) >= 6_000_000:
            raise ValueError(f"Unexpected download length: {name}")
        target.write_bytes(payload)


def load_cycle_features(data_dir: Path):
    """Each row is a complete 60-s experimental cycle; no window-based leakage."""
    profile_path = data_dir / "profile.txt"
    profile = np.loadtxt(profile_path, delimiter="\t", dtype=float)
    if profile.ndim != 2 or profile.shape[1] < 5:
        raise ValueError("profile.txt must have five or more columns")
    labels = profile[:, 0].astype(int)
    if not set(labels).issubset(LABELS):
        raise ValueError("Cooler-condition classes must be 3, 20 and 100")
    features = []
    digests = {}
    for name in FILES:
        digests[name] = hashlib.sha256((data_dir / name).read_bytes()).hexdigest()
        if name == "profile.txt":
            continue
        arr = np.loadtxt(data_dir / name, delimiter="\t", dtype=float)
        if arr.ndim != 2 or arr.shape != (len(labels), 60):
            raise ValueError(f"{name} requires {len(labels)} cycles x 60 samples")
        if not np.isfinite(arr).all():
            raise ValueError(f"{name} contains missing or invalid values")
        features.extend([arr.mean(axis=1), arr.std(axis=1)])
    X = np.column_stack(features)
    return X, labels, digests


def evaluate(data_dir: Path, report_path: Path, block_size=10, test_modulus=5):
    if block_size < 2 or test_modulus < 2:
        raise ValueError("Invalid blocked holdout parameters")
    X, y, digests = load_cycle_features(data_dir)
    ix = np.arange(len(y))
    # Fixed nonoverlapping adjacent-cycle groups. Each fifth group is held out.
    # This is NOT an independent test rig or bearing, just cycle-level blocks.
    test_mask = (ix // block_size) % test_modulus == 0
    train, test = np.flatnonzero(~test_mask), np.flatnonzero(test_mask)
    if not set(LABELS).issubset(set(y[train])) or not set(LABELS).issubset(set(y[test])):
        raise ValueError("All cooler classes must appear in both partitions")
    model = GaussianNB(var_smoothing=1e-9)
    model.fit(X[train], y[train])
    pred = model.predict(X[test])
    counts = {str(c): int(np.count_nonzero(y == c)) for c in LABELS}
    majority_test = max(np.count_nonzero(y[test] == c) for c in LABELS) / len(test)
    result = {
        "evaluation_status": "completed_on_measured_laboratory_cycles",
        "dataset": "UCI Condition Monitoring of Hydraulic Systems (public mirror)",
        "dataset_citation": "Helwig, Pignanelli and Schuetze (2015), UCI, DOI 10.24432/C5CW21",
        "dataset_url": SOURCE,
        "mirror_url": MIRROR,
        "source_sha256": digests,
        "task": "Cooler efficiency classification: 3 / 20 / 100 percent",
        "model": "GaussianNB(var_smoothing=1e-9)",
        "channels": list(FILES[1:]),
        "features_per_channel": ["mean", "standard_deviation"],
        "n_cycles": int(len(y)),
        "n_train": int(len(train)),
        "n_test": int(len(test)),
        "class_counts": counts,
        "holdout": f"10-cycle contiguous blocks, every fifth block test (block_size={block_size}; modulus={test_modulus})",
        "holdout_limitation": "Same physical test rig throughout; neighboring runs may be correlated. NOT independent equipment or field generalization.",
        "accuracy": round(float(accuracy_score(y[test], pred)), 6),
        "balanced_accuracy": round(float(balanced_accuracy_score(y[test], pred)), 6),
        "macro_f1": round(float(f1_score(y[test], pred, average="macro", zero_division=0)), 6),
        "majority_baseline_test_accuracy": round(float(majority_test), 6),
        "confusion_matrix_rows_true_columns_predicted_labels_3_20_100": confusion_matrix(y[test], pred, labels=LABELS).tolist(),
        "per_class": classification_report(y[test], pred, labels=LABELS, output_dict=True, zero_division=0),
        "limitations": [
            "Measured data from a single laboratory hydraulic test rig, NOT real MSME machines",
            "Condition labels are controlled cooler settings, not future breakdown times",
            "Block holdout may overestimate transfer to other machines, plants, and environments",
            "Mirror bytes not independently verified against original UCI archive",
            "Model and sensor units differ from FactoryVerve's synthetic in-app model",
            "Do not present as proof of prevented downtime, customer ROI, or industrial readiness"
        ]
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", default="data/hydraulic", type=Path)
    p.add_argument("--report", default="outputs/hydraulic_benchmark.json", type=Path)
    p.add_argument("--download-mirror", action="store_true", help="Explicitly download six public mirror files if absent")
    args = p.parse_args()
    if args.download_mirror:
        download_mirror(args.data_dir)
    result = evaluate(args.data_dir, args.report)
    print(json.dumps({key: result[key] for key in ("n_train", "n_test", "accuracy", "macro_f1", "balanced_accuracy", "majority_baseline_test_accuracy")}, indent=2))


if __name__ == "__main__":
    main()
