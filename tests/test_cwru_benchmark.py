import csv
import numpy as np
from scipy.io import savemat
from backend.cwru_benchmark import evaluate

def test_group_disjoint_vibration_evaluation(tmp_path):
    data = tmp_path / "signals"
    data.mkdir()
    rows = []
    rate = 12000
    for label, base in [("normal", 65), ("fault", 450)]:
        for i in range(3):
            t = np.arange(2048*5)/rate
            values = np.sin(2*np.pi*(base+3*i)*t) + np.random.default_rng(i+base).normal(0,0.03,len(t))
            name = f"{label}_{i}.mat"
            savemat(data/name,{f"X{i+100}_DE_time":values.reshape(-1,1)})
            rows.append({"filename":name,"label":label,"sample_rate_hz":rate,"group":name})
    manifest=tmp_path/"manifest.csv"
    with manifest.open("w",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=["filename","label","sample_rate_hz","group"])
        writer.writeheader()
        writer.writerows(rows)
    out=tmp_path/"report.json"
    result=evaluate(data,manifest,out,window_size=2048,max_windows=5)
    assert out.is_file()
    assert result["train_windows"]+result["test_windows"]==30
    assert 0 <= result["macro_f1"] <= 1
