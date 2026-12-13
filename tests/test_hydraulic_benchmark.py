from pathlib import Path
import numpy as np
import pytest
from backend.hydraulic_benchmark import FILES, evaluate, load_cycle_features


def build_lab_fixture(folder: Path, rows=180):
    folder.mkdir(parents=True, exist_ok=True)
    labels = np.repeat([3, 20, 100], rows//3)
    np.savetxt(folder/"profile.txt",
        np.column_stack([labels, np.full(rows, 100), np.zeros(rows),
                         np.full(rows, 130), np.ones(rows)]), fmt="%d", delimiter="\t")
    times = np.linspace(0, 2*np.pi, 60)
    for k, name in enumerate(FILES[1:]):
        arr=[]
        for i, label in enumerate(labels):
            base=20+1.5*k+(0 if label==3 else 3 if label==20 else 6)
            arr.append(base+0.15*np.sin(times+k)+0.03*np.cos(times*2+i*0.12))
        np.savetxt(folder/name, np.asarray(arr), fmt="%.7f", delimiter="\t")
    return folder


def test_lab_benchmark_produces_group_heldout_report(tmp_path):
    folder=build_lab_fixture(tmp_path/"measurements")
    report=tmp_path/"result.json"
    metrics=evaluate(folder,report)
    assert report.is_file()
    assert metrics["n_cycles"]==180
    assert metrics["n_train"]==140
    assert metrics["n_test"]==40
    assert 0 <= metrics["macro_f1"] <= 1
    assert len(metrics["channels"])==5
    assert sum(sum(row) for row in metrics["confusion_matrix_rows_true_columns_predicted_labels_3_20_100"])==40
    assert set(metrics["source_sha256"]) == set(FILES)
    assert metrics["evaluation_status"]=="completed_on_measured_laboratory_cycles"


def test_benchmark_rejects_misaligned_sensor_cycles(tmp_path):
    folder=build_lab_fixture(tmp_path/"measurements")
    (folder/"VS1.txt").write_text("0\t1\t2\n",encoding="utf-8")
    with pytest.raises(ValueError, match="requires"):
        load_cycle_features(folder)
