# FactoryVerve V2 — honest evaluation roadmap

The in-app Random Forest and Isolation Forest models are trained on **synthetic scenario-labelled data**. V2 uses held-out virtual runs and a shifted-synthetic-data stress test. These checks do not establish field failure-prediction performance.

## Independent bearing benchmark (not yet executed)
Source: CWRU Bearing Data Center, https://engineering.case.edu/bearingdatacenter/download-data-file

1. Download healthy and faulty *drive-end vibration* recordings, recording sample rate, RPM, bearing and fault metadata.
2. Generate non-overlapping vibration windows and FFT-derived features (RMS, peak-to-peak, crest factor, kurtosis, spectral entropy and dominant frequency).
3. Split by **whole physical bearing / run**, not random windows. When bearings are shared between files, group them together; a recording-level split alone can be optimistic.
4. Compare a majority-class baseline, Random Forest and a simpler linear classifier, reporting macro F1, balanced accuracy, per-class recall and confusion matrix.
5. Test sensitivity to different loads and shaft speeds. Keep failures and predictions separate from the synthetic live dashboard.
6. Never claim remaining useful life, real downtime savings or validated failure probabilities without suitable real-world data.

## Business validation
Interview at least 10 small manufacturers/maintenance leads to establish machine count, fault frequency, cost of downtime, sensor installation constraints and willingness to pay. The illustrative subscription price and savings on the dashboard are **assumptions, not traction**.

## Current limitations
No physical IoT sensors; no industrial pilot; not a certified safety system; no persistent cloud database or multi-user authentication. Render deployment is still to be verified.
