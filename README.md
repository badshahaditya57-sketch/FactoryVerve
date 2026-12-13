# FactoryVerve

### Predict Failures. Prevent Downtime.

**FactoryVerve* is a full-stack **software-only predictive-maintenance concept demonstrator** for Indian small and medium manufacturers. It includes a premium React dashboard, FastAPI endpoints, virtual IoT sensors, synthetic-data machine-learning models, fault scenario simulator, maintenance work orders, and a transparent business-impact calculator.

> **Important:** All built-in sensor readings are simulated. ML models were trained and evaluated using algorithmically generated, scenario-labelled readings. Model scores show how the interface would function; they are **not validated real-world failure predictions or industrial safety advice**. The product does not estimate actual remaining useful life.

## What's included

| Area | Demo capability |
|---|---|
| Command Center | Six simulated manufacturing assets, fleet health status and alerts |
| Live Monitoring | Vibration, temperature, current, RPM and load trends, CSV export |
| AI Diagnostics | Random Forest + Isolation Forest synthetic condition scoring |
| Digital Twin Lab | Healthy, bearing wear, overheat, overload and compound fault scenarios |
| Maintenance Hub | Create/update work orders in SQLite and convert alerts into tasks |
| Business Impact | User-adjustable, illustrative downtime and ROI calculator in INR |
| Model Performance | Held-out synthetic-run precision, recall, F1, ROC AUC and feature importance |
| System & Data | Upload CSV sensor readings for exploratory scoring and download results |
| Deployment | One Dockerized Render web service hosting React and FastAPI |

## Quick start – Windows 11 PowerShell

Prerequisites: **Python 3.12**, **Node.js 20+**, npm, Windows PowerShell. Your Python 3.12.10 / Node.js 24 environment is supported.

1. Extract the ZIP into a folder such as `C:\Users\<your-user>\FactoryVerve`.
2. Right-click in the folder and select **Open in Terminal**, or open PowerShell in that folder.
3. **Fastest:** double-click `INSTALL_AND_RUN.bat` to install dependencies, run the backend tests, compile the frontend, and open the two server windows. Alternatively, run the following PowerShell command:

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

4. Launch both servers with **one command**:

```powershell
powershell -ExecutionPolicy Bypass -File .\start.ps1
```

5. Open **http://localhost:5173** in the browser. Swagger API: **http://localhost:8000/docs**.

Initial installation downloads ordinary pip/npm dependencies. The model trains locally on deterministic synthetic data on first backend startup, so **no CSV download or physical hardware is needed**.

**Optional single-port production preview:** run `powershell -ExecutionPolicy Bypass -File .\start-production.ps1` after setup, and browse http://localhost:8000.

To stop local servers, close their PowerShell windows or press Ctrl+C in each.

## Suggested 3-minute competition demo

1. Open **Command Center** and explain the target segment: low-cost monitoring for Indian MSME workshops.
2. Open **Digital Twin**, choose `MTR-021 – Conveyor Drive Motor`, select **Healthy operation** and note baseline readings.
3. Switch to **Bearing degradation**, observe rising vibration and an elevated condition risk indicator.
4. Open **AI Diagnostics** to display signal-level explanations and recommended bearing inspections.
5. Open **Maintenance Hub**, create a work order from a diagnostic alert, then mark it **In Progress**.
6. Open **Business Impact** and edit the assumptions, emphasizing that economics are illustrative rather than proven.
7. Open **Model Performance** and explicitly identify the benchmark as synthetic.

## Deploy on Render (single hosted web application)

1. Push the complete project folder to a new GitHub repository (omit `.venv` and `node_modules`; `.gitignore` covers these).
2. In Render, create a **New Blueprint** and connect the repository. Render detects `render.yaml`.
3. The blueprint builds a multi-stage `Dockerfile` (React + FastAPI) and creates one Web Service.
4. Open the service URL once the deployment is healthy. Both `/` and `/api/health` are served on the same domain, eliminating CORS configuration for production.

**Render limitations:** Free plans can sleep when idle and may have changing availability/limits; verify Render's current plan offerings. The local SQLite work-order file is stored under `/tmp` in the default Render configuration and may reset after restarts, redeploys, or instance changes. **This is not a durable production database.** For durable multi-user storage, use a managed database and authentication before a real customer trial. The current demo has no user login and should not be used for sensitive production uploads.

## Architecture

```text
React + Vite + Tailwind / custom CSS
   |
   | /api HTTP (Vite proxy locally, same origin on Render)
   v
FastAPI backend
   |-- Simulated sensor telemetry (6 virtual assets)
   |-- Random Forest synthetic condition classifier
   |-- Isolation Forest synthetic anomaly detector
   |-- Rule-based interpretation and maintenance suggestions
   |-- SQLite prototype work-order tracking
   |-- CSV upload and scoring (max 750 KB / 1,000 records)
   v
Industrial dashboard, analytics and maintenance workflow
```

## Repository layout

```text
FactoryVerve/
├── backend/
│   ├── main.py              # FastAPI HTTP endpoints and frontend serving
│   ├── simulator.py         # Deterministic virtual IoT telemetry
│   ├── ml.py                # ML features, synthetic training and diagnostics
│   ├── db.py                # SQLite work orders
│   ├── sample_sensor_data.csv
│   └── requirements.txt
├── frontend/
│   ├── src/App.jsx          # Product pages and interactions
│   ├── src/styles.css       # Industrial design system
│   ├── vite.config.js       # Local API proxy
│   └── package.json
├── tests/test_api.py
├── hardware/README.md
├── setup.ps1                # Installs all dependencies and tests
├── start.ps1                # Starts API + frontend
├── start-production.ps1     # Production-style preview
├── Dockerfile
├── render.yaml
└── README.md
```

## API endpoints

- `GET /api/health`: backend readiness and prototype disclaimer.
- `GET /api/assets?scenario=mixed`: fleet summary and health indicators.
- `GET /api/assets/{id}/telemetry?scenario=bearing&count=64`: simulator history.
- `GET /api/assets/{id}/analysis?scenario=bearing`: scored telemetry and recommendations.
- `GET /api/events?scenario=mixed`: high-level diagnostic alerts.
- `GET /api/model/metrics`: reproducible synthetic benchmark details and limitations.
- `GET /api/work-orders`, `POST /api/work-orders`, `PATCH /api/work-orders/{id}`: task tracking.
- `POST /api/analyze-csv?asset_id=MTR-021`: score user-supplied CSV.

## Input CSV format

```csv
timestamp,vibration_rms_g,temperature_c,current_a,rpm,load_pct
2026-12-13T10:00:00,1.25,49.2,5.1,1434,72
2026-12-13T10:00:30,1.28,49.5,5.2,1432,73
```

Vibration is treated as RMS acceleration **g**, temperature as **°C**, current as **A**, RPM as revolutions/min, load as percent. These are uncalibrated demo conventions, not a specification for real-world machinery. An example file is at `backend/sample_sensor_data.csv`.

## Testing

After running `setup.ps1`:

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests
cd frontend
npm run build
```

## Next milestones for a real startup pilot

- Interview at least 10 Indian MSME maintenance supervisors or owners; quantify downtime and willingness-to-pay without assuming outcomes.
- Define a narrow asset class (e.g., small induction motors or CNC spindle bearings) and collect baseline readings.
- Connect calibrated accelerometers and temperature sensors via ESP32 or industrial acquisition hardware; maintain electrical isolation.
- Define signal sampling, per-machine thresholds, and meaningful FFT/bearing frequency features before making failure-time claims.
- Validate on genuinely independent machines and repeated fault trials; measure false positives and missed failures.
- Add durable cloud storage, access controls, monitoring, user accounts, and audit logs.

**License:** MIT (see LICENSE). This is an educational proof of concept built for startup-pitch demonstrations. Do not rely on it for equipment safety or critical maintenance decisions.


## Development changes

- FactoryVerve branding with the existing navy-and-teal design retained.
- A Digital Twin fault changes **only the selected machine**, not all six assets.
- Transparent condition health index based on normalized sensor deviations; no remaining-life claim.
- Scenario-labelled synthetic runs, held-out run metrics, majority baseline and a separate noise-shifted synthetic stress test.
- Business calculator defaults to an illustrative ₹3,500 monthly charge with break-even and conservative scenario comparisons; not customer-validated pricing.
- Current scores do **not** establish field performance on real equipment. Real bearing data, customer pilots and hardware calibration are still pending.

## Measured laboratory validation (December 2026)

FactoryVerve has a **separate** measured-data condition-classification benchmark based on the UCI hydraulic-system dataset (2,205 60-second cycles). It is **not** the Random Forest/Isolation Forest model powering the simulated factory dashboard.

- **Task:** distinguish controlled cooler-efficiency conditions at 3%, 20%, 100%.
- **Measured channels:** TS1, TS2, TS3, TS4 (temperature) and VS1 (vibration); per-cycle means and standard deviations.
- **Classifier:** Gaussian Naive Bayes.
- **Holdout:** every fifth contiguous 10-cycle block; 1,760 train cycles, 445 test cycles on the **same lab rig**.
- **Reproduced GitHub Actions result:** accuracy **0.995506**, macro F1 **0.995517**, balanced accuracy **0.995556**, majority-class baseline **0.337079**.
- **Provenance:** original UCI dataset DOI [10.24432/C5CW21](https://doi.org/10.24432/C5CW21), fetched from a public GitHub mirror; mirror content was **not** independently checksum-verified against the original UCI archive.
- **Limitations:** not a test on independent equipment, not forecasting future failures, not measuring FactoryVerve's ability to prevent downtime.

Run it locally with:

```powershell
.\.venv\Scripts\python.exe -m backend.hydraulic_benchmark --download-mirror --data-dir data/hydraulic --report outputs/hydraulic_benchmark.json
```

The report is reproducible via the [External hydraulic laboratory benchmark](.github/workflows/external-hydraulic-benchmark.yml) GitHub Actions workflow. No raw sensor data are committed to this repository. The previous [CWRU bearing benchmark](docs/REAL_DATA_VALIDATION.md) remains an **unrun** independent experiment.

## Sourced business case & customer validation

Read [Business Case and Validation](docs/BUSINESS_CASE_AND_VALIDATION.md): target customer segment, Government of India and NIST source links, transparent first-year sensitivity analysis, interviews, and the list of assumptions yet to validate. The dashboard's customer ROI calculator is **illustrative**, not customer-verified savings.
