"""FactoryVerve API and optional built React frontend (single-service deployment)."""
from __future__ import annotations
from contextlib import asynccontextmanager
from pathlib import Path
import csv
import io
import os
from typing import Literal

from fastapi import FastAPI, HTTPException, Query, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from .simulator import ASSETS, ASSET_BY_ID, SCENARIOS, make_telemetry, scenario_for_asset
from .ml import analyze_reading, get_bundle
from .db import init_db, list_orders, add_order, update_order

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    get_bundle()  # Train demo models in memory once on start; no external downloads.
    yield

app = FastAPI(title="FactoryVerve API", version="2.0.0", description="Synthetic machine monitoring demo", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_credentials=False, allow_methods=["GET", "POST", "PATCH"], allow_headers=["*"])


def check_asset(asset_id):
    if asset_id not in ASSET_BY_ID:
        raise HTTPException(status_code=404, detail="Unknown machine")
    return ASSET_BY_ID[asset_id]

def check_scenario(s):
    if s not in SCENARIOS:
        raise HTTPException(status_code=400, detail=f"Scenario must be one of: {SCENARIOS}")

def summarize_asset(asset, scenario="mixed"):
    rows = make_telemetry(asset["id"], scenario, 64)
    diagnostic = analyze_reading(rows[-1], asset)
    return {**{k:v for k,v in asset.items() if not k.startswith("base_")}, **diagnostic,
            "scenario": scenario_for_asset(asset["id"], scenario), "latest": rows[-1],
            "last_maintenance": "2026-12-05", "uptime_pct": 97.4 if diagnostic["status"] != "critical" else 91.8}

@app.get("/api/health")
def health():
    return {"status": "ok", "app": "FactoryVerve", "mode": "synthetic software prototype", "version": "2.0.0"}

@app.get("/api/scenarios")
def scenarios():
    return {"scenarios": SCENARIOS}

@app.get("/api/assets")
def assets(scenario: str = "mixed", focus_asset_id: str | None = None):
    check_scenario(scenario)
    if scenario != "mixed" and focus_asset_id:
        check_asset(focus_asset_id)
    machines = [summarize_asset(a, scenario if not focus_asset_id or a["id"] == focus_asset_id else "mixed") for a in ASSETS]
    return {"assets": machines, "summary": {
        "total": len(machines),
        "healthy": sum(a["status"] == "healthy" for a in machines),
        "warning": sum(a["status"] == "warning" for a in machines),
        "critical": sum(a["status"] == "critical" for a in machines),
        "average_health": round(sum(a["health_score"] for a in machines) / len(machines), 1),
    }, "data_note": "All telemetry simulated; risk indicators are not real failure probabilities."}

@app.get("/api/assets/{asset_id}/telemetry")
def telemetry(asset_id: str, scenario: str = "mixed", count: int = Query(default=64, ge=6, le=240)):
    asset = check_asset(asset_id)
    check_scenario(scenario)
    rows = make_telemetry(asset_id, scenario, count)
    return {"asset_id": asset_id, "scenario": scenario_for_asset(asset_id, scenario), "readings": rows, "synthetic": True}

@app.get("/api/assets/{asset_id}/analysis")
def analysis(asset_id: str, scenario: str = "mixed"):
    asset = check_asset(asset_id)
    check_scenario(scenario)
    readings = make_telemetry(asset_id, scenario, 64)
    scored = [{**r, **analyze_reading(r, asset)} for r in readings]
    return {"asset": summarize_asset(asset, scenario), "history": scored, "synthetic": True}

@app.get("/api/events")
def events(scenario: str = "mixed", focus_asset_id: str | None = None):
    check_scenario(scenario)
    if scenario != "mixed" and focus_asset_id:
        check_asset(focus_asset_id)
    results = []
    for a in ASSETS:
        obj = summarize_asset(a, scenario if not focus_asset_id or a["id"] == focus_asset_id else "mixed")
        if obj["status"] != "healthy":
            results.append({"id": f"ALT-{a['id']}", "asset_id": a["id"], "asset_name": a["name"], "severity": obj["status"], "message": obj["diagnosis"], "recommendation": obj["recommendations"][0], "timestamp": obj["latest"]["timestamp"]})
    return {"events": sorted(results, key=lambda r: 0 if r["severity"] == "critical" else 1)}

@app.get("/api/model/metrics")
def model_metrics():
    _, _, metrics = get_bundle()
    return metrics

@app.get("/api/model/external-benchmark")
def external_benchmark():
    return {"status": "not_run", "message": "No external real-vibration dataset has been evaluated; demo metrics are synthetic."}

class WorkOrderIn(BaseModel):
    asset_id: str
    title: str = Field(min_length=3, max_length=160)
    priority: Literal["low", "medium", "high"] = "medium"
    notes: str = Field(default="", max_length=1000)

class WorkOrderStatus(BaseModel):
    status: Literal["open", "in_progress", "resolved"]

@app.get("/api/work-orders")
def work_orders():
    return {"work_orders": list_orders()}

@app.post("/api/work-orders", status_code=201)
def create_work_order(item: WorkOrderIn):
    check_asset(item.asset_id)
    return add_order(item.asset_id, item.title, item.priority, item.notes)

@app.patch("/api/work-orders/{order_id}")
def patch_work_order(order_id: str, item: WorkOrderStatus):
    obj = update_order(order_id, item.status)
    if obj is None:
        raise HTTPException(status_code=404, detail="Work order not found")
    return obj

@app.post("/api/analyze-csv")
async def analyze_csv(file: UploadFile = File(...), asset_id: str = "MTR-021"):
    asset = check_asset(asset_id)
    if not (file.filename or "").lower().endswith(".csv"):
        raise HTTPException(400, "Upload a .csv file")
    raw = await file.read(750_001)
    if len(raw) > 750_000:
        raise HTTPException(413, "CSV limit is 750 KB")
    try:
        content = raw.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(content))
        rows = []
        for row in reader:
            if len(rows) >= 1000:
                break
            obj = {
                "timestamp": row.get("timestamp", "uploaded sample"),
                "vibration_rms_g": float(row.get("vibration_rms_g", row.get("vibration", ""))),
                "temperature_c": float(row.get("temperature_c", row.get("temperature", ""))),
                "current_a": float(row.get("current_a", row.get("current", ""))),
                "rpm": float(row.get("rpm", asset["base_rpm"])),
                "load_pct": float(row.get("load_pct", asset["base_load"])),
            }
            for v in [obj[k] for k in ["vibration_rms_g", "temperature_c", "current_a", "rpm", "load_pct"]]:
                import math
                if not math.isfinite(v):
                    raise ValueError("Non-finite sensor value")
            if not (0 <= obj["vibration_rms_g"] <= 200 and -50 <= obj["temperature_c"] <= 300
                    and 0 <= obj["current_a"] <= 5000 and 0 <= obj["rpm"] <= 100000
                    and 0 <= obj["load_pct"] <= 100):
                raise ValueError("Out-of-range sensor value; verify units")
            rows.append({**obj, **analyze_reading(obj, asset)})
    except (ValueError, TypeError, KeyError, UnicodeError) as exc:
        raise HTTPException(400, f"Invalid CSV: {exc}") from exc
    if len(rows) < 5:
        raise HTTPException(400, "At least five valid CSV rows are required")
    return {"asset_id": asset_id, "count": len(rows), "readings": rows, "summary": rows[-1], "data_note": "Uncalibrated scores are illustrative only; confirm sensor units and machine baseline."}

# Serve compiled React on the same host (Docker / Render); development uses Vite's proxy.
ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "frontend" / "dist"
@app.get("/{full_path:path}", include_in_schema=False)
def react_fallback(full_path: str):
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="Unknown API endpoint")
    if DIST.is_dir():
        target = (DIST / full_path).resolve()
        if target.is_file() and DIST.resolve() in target.parents:
            return FileResponse(target)
        return FileResponse(DIST / "index.html")
    return {"message": "FactoryVerve backend is ready. Start the React development server on http://localhost:5173."}
