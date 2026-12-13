"""Optional laboratory-vibration benchmark; separate from FactoryVerve live demo.

Uses CWRU drive-end .mat files listed in an explicit CSV manifest. Splits entire
recording groups, never windows of the same group. Results remain laboratory
bearing-fault classification, NOT real-world failure-time prediction.
"""
from pathlib import Path
import argparse
import csv
import json
from collections import Counter
import numpy as np
from scipy.io import loadmat
from scipy.stats import kurtosis
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, confusion_matrix
from sklearn.model_selection import StratifiedGroupKFold


def extract_features(values, rate):
    x = np.asarray(values, dtype=float).reshape(-1)
    if len(x) < 128 or not np.isfinite(x).all():
        raise ValueError("Invalid waveform window")
    x = x - x.mean()
    rms = float(np.sqrt(np.mean(x*x)))
    spectrum = np.abs(np.fft.rfft(x*np.hanning(len(x))))**2
    spectrum[0] = 0
    freqs = np.fft.rfftfreq(len(x), d=1.0/rate)
    p = spectrum/(spectrum.sum()+1e-12)
    return [rms, float(x.std()), float(np.ptp(x)),
            float(np.max(np.abs(x))/(rms+1e-12)),
            float(kurtosis(x, fisher=False, bias=False)),
            float(np.sum(freqs*p)), float(freqs[np.argmax(p)]),
            float(-np.sum(p*np.log(p+1e-12)))]


def evaluate(data_dir, manifest_path, output_path, window_size=2048, max_windows=100):
    data_dir = Path(data_dir).resolve()
    manifest_path = Path(manifest_path).resolve()
    output_path = Path(output_path)
    with manifest_path.open(newline="", encoding="utf-8-sig") as handle:
        records = list(csv.DictReader(handle))
    if len(records) < 6:
        raise ValueError("Supply at least six recording files")
    required = {"filename", "label", "sample_rate_hz", "group"}
    if not required.issubset(records[0]):
        raise ValueError("Manifest needs filename,label,sample_rate_hz,group")
    X, Y, G, files, rates = [], [], [], [], set()
    for record in records:
        path = (data_dir/record["filename"]).resolve()
        if data_dir not in path.parents or not path.is_file() or path.suffix.lower() != ".mat":
            raise ValueError("Missing or invalid .mat path: "+record["filename"])
        label = record["label"].lower().strip()
        group = record["group"].strip()
        if label not in ("normal", "fault") or not group:
            raise ValueError("Invalid label or empty group")
        rate = int(record["sample_rate_hz"])
        if rate < 1000 or rate > 100000:
            raise ValueError("Unexpected sample rate")
        rates.add(rate)
        mat = loadmat(path)
        keys = sorted(k for k in mat if k.endswith("DE_time"))
        if not keys:
            raise ValueError("Drive-end *_DE_time data missing in "+path.name)
        wave = np.asarray(mat[keys[0]],dtype=float).reshape(-1)
        if not np.isfinite(wave).all():
            raise ValueError("Nonfinite waveform")
        count = min(max_windows, len(wave)//window_size)
        if count < 2:
            raise ValueError("Too little waveform data")
        for i in range(count):
            X.append(extract_features(wave[i*window_size:(i+1)*window_size], rate))
            Y.append(label)
            G.append(group)
        files.append({"file":path.name, "label":label, "group":group, "windows":count})
    if len(rates) != 1:
        raise ValueError("Do not mix sample rates without explicit resampling")
    labels_by_group = {}
    for label, group in zip(Y,G):
        if group in labels_by_group and labels_by_group[group] != label:
            raise ValueError("Groups must have only one class")
        labels_by_group[group] = label
    counts = Counter(labels_by_group.values())
    if min(counts.get("normal",0),counts.get("fault",0)) < 3:
        raise ValueError("At least three distinct recording groups per class needed")
    X,Y,G=np.asarray(X),np.asarray(Y),np.asarray(G)
    split = StratifiedGroupKFold(n_splits=3,shuffle=True,random_state=42)
    train,test = next(split.split(X,Y,groups=G))
    if len(set(Y[train])) < 2 or len(set(Y[test])) < 2:
        raise ValueError("Split left one class absent; add independent recordings")
    model=RandomForestClassifier(n_estimators=160,max_depth=12,min_samples_leaf=3,
        class_weight="balanced",random_state=42,n_jobs=-1)
    model.fit(X[train],Y[train])
    pred=model.predict(X[test])
    report={
      "data_source":"CWRU Bearing Data Center .mat recordings supplied by researcher",
      "benchmark":"normal vs seeded lab bearing fault; not predictive maintenance or remaining life",
      "split":"StratifiedGroupKFold by manifest group (nonoverlapping recordings)",
      "sample_rate_hz":list(rates)[0],
      "train_windows":int(len(train)), "test_windows":int(len(test)),
      "train_groups":int(len(set(G[train]))), "test_groups":int(len(set(G[test]))),
      "accuracy":round(float(accuracy_score(Y[test],pred)),4),
      "balanced_accuracy":round(float(balanced_accuracy_score(Y[test],pred)),4),
      "macro_f1":round(float(f1_score(Y[test],pred,average="macro",zero_division=0)),4),
      "confusion_matrix_normal_fault":confusion_matrix(Y[test],pred,labels=["normal","fault"]).tolist(),
      "recordings":files,
      "limitations":[
        "Not validated on any production factory or MSME machine",
        "Recordings may be dependent across physical bearings even with group separation",
        "This vibration-only model is not connected to the live FactoryVerve multivariate demo",
        "No remaining-life or downtime-reduction claim is supported by this benchmark"
      ]
    }
    output_path.parent.mkdir(parents=True,exist_ok=True)
    output_path.write_text(json.dumps(report,indent=2),encoding="utf-8")
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir",type=Path,required=True)
    parser.add_argument("--manifest",type=Path,required=True)
    parser.add_argument("--output",type=Path,default=Path("outputs/cwru_report.json"))
    args=parser.parse_args()
    report=evaluate(args.data_dir,args.manifest,args.output)
    print(json.dumps({k:report[k] for k in ("train_windows","test_windows","balanced_accuracy","macro_f1")},indent=2))
