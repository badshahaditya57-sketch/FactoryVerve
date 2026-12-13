# Independent vibration benchmark (optional)

FactoryVerve's existing model scores are **synthetic only**. This optional utility evaluates real laboratory vibration recordings separately; it does not change the dashboard model.

Data: https://engineering.case.edu/bearingdatacenter/download-data-file

Create a local CSV manifest with columns `filename,label,sample_rate_hz,group`:

```csv
filename,label,sample_rate_hz,group
normal_1.mat,normal,48000,normal-run-1
normal_2.mat,normal,48000,normal-run-2
normal_3.mat,normal,48000,normal-run-3
fault_1.mat,fault,48000,fault-bearing-1
fault_2.mat,fault,48000,fault-bearing-2
fault_3.mat,fault,48000,fault-bearing-3
```

*The filenames are placeholders, not actual downloads.* Use at least three distinct recording groups per class. Give recordings from the same physical bearing the same group whenever known; this may make a particular dataset unsuitable for a genuinely independent split. Record exact sampling rates, RPM, fault size and bearing setup, and never combine 12 kHz and 48 kHz files without resampling.

Run:

```powershell
python backend/cwru_benchmark.py --data-dir data/cwru --manifest data/manifest.csv --output outputs/cwru_report.json
```

The script extracts eight vibration features and evaluates a Random Forest with a held-out group split. The resulting score measures *laboratory seeded bearing fault classification on those recordings only*. It is not a prediction of failure in advance, not independent field validation, and not a guarantee of equipment safety or savings. Do not add its results to the dashboard without identifying the dataset and protocol.

**Status:** Evaluation harness supplied; no CWRU files have been evaluated in the hosted app.
