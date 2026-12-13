"""Deterministic virtual IoT sensor simulator.

The readings are SIMULATED and not measurements of industrial machinery.
"""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
import math
import random
from typing import Any

ASSETS = [
    {"id": "CNC-204", "name": "Precision Lathe", "type": "CNC Lathe", "line": "Production Line A", "location": "Bay 01", "base_vibration": 1.22, "base_temp": 46.0, "base_current": 7.8, "base_rpm": 1580, "base_load": 68},
    {"id": "CNC-118", "name": "Vertical Milling Center", "type": "CNC Mill", "line": "Production Line A", "location": "Bay 02", "base_vibration": 1.03, "base_temp": 43.5, "base_current": 9.2, "base_rpm": 1750, "base_load": 63},
    {"id": "MTR-021", "name": "Conveyor Drive Motor", "type": "Drive Motor", "line": "Production Line B", "location": "Bay 05", "base_vibration": 1.34, "base_temp": 49.0, "base_current": 5.1, "base_rpm": 1435, "base_load": 72},
    {"id": "PUMP-008", "name": "Cooling Circulation Pump", "type": "Centrifugal Pump", "line": "Utilities", "location": "Pump Room", "base_vibration": 1.12, "base_temp": 39.0, "base_current": 3.8, "base_rpm": 1480, "base_load": 60},
    {"id": "COMP-016", "name": "Air Compressor", "type": "Compressor", "line": "Utilities", "location": "Compressor Room", "base_vibration": 1.45, "base_temp": 53.0, "base_current": 12.1, "base_rpm": 1755, "base_load": 78},
    {"id": "PACK-033", "name": "Packaging Drive", "type": "Packaging Motor", "line": "Production Line C", "location": "Bay 08", "base_vibration": 0.98, "base_temp": 42.0, "base_current": 4.3, "base_rpm": 1360, "base_load": 56},
]
ASSET_BY_ID = {a["id"]: a for a in ASSETS}
SCENARIOS = ["mixed", "healthy", "bearing", "overheat", "overload", "combined"]

def scenario_for_asset(asset_id: str, scenario: str) -> str:
    if scenario != "mixed":
        return scenario
    return {"CNC-204": "healthy", "CNC-118": "healthy", "MTR-021": "bearing", "PUMP-008": "healthy", "COMP-016": "overheat", "PACK-033": "healthy"}.get(asset_id, "healthy")

def make_telemetry(asset_id: str, scenario: str = "mixed", count: int = 64, *, now: datetime | None = None) -> list[dict[str, Any]]:
    if asset_id not in ASSET_BY_ID:
        raise KeyError(asset_id)
    if scenario not in SCENARIOS:
        raise ValueError(f"Invalid scenario: {scenario}")
    count = max(6, min(int(count), 240))
    a = ASSET_BY_ID[asset_id]
    effective = scenario_for_asset(asset_id, scenario)
    seed = sum(ord(c) * (i + 13) for i, c in enumerate(asset_id)) + sum(ord(c) for c in effective)
    rng = random.Random(seed)
    now = (now or datetime.now(timezone.utc)).replace(microsecond=0)
    rows = []
    for i in range(count):
        progress = i / max(count - 1, 1)
        developing = max(0.0, (progress - 0.28) / 0.72)
        periodic = math.sin(i * 0.35) * 0.045
        vibration = a["base_vibration"] + periodic + rng.gauss(0, 0.065)
        temperature = a["base_temp"] + math.sin(i * 0.15) * 0.55 + rng.gauss(0, 0.65)
        current = a["base_current"] + math.sin(i * 0.19) * 0.08 + rng.gauss(0, 0.10)
        rpm = a["base_rpm"] + math.sin(i * 0.12) * 9 + rng.gauss(0, 6)
        load = a["base_load"] + math.sin(i * 0.17) * 2 + rng.gauss(0, 2)
        if effective in ("bearing", "combined"):
            vibration += 2.0 * developing + 0.22 * math.sin(i * 2.1) * developing
            temperature += 6.5 * developing
        if effective in ("overheat", "combined"):
            temperature += 27 * developing
            current += 0.85 * developing
        if effective == "overload":
            current += 2.9 * developing
            load += 32 * developing
            temperature += 11.0 * developing
            rpm -= 90 * developing
        if effective == "combined":
            current += 1.8 * developing
            load += 19 * developing
        rows.append({
            "timestamp": (now - timedelta(seconds=(count - i - 1) * 30)).isoformat(),
            "vibration_rms_g": round(max(0.05, vibration), 3),
            "temperature_c": round(temperature, 2),
            "current_a": round(max(0.05, current), 3),
            "rpm": round(max(0, rpm), 1),
            "load_pct": round(max(0.0, min(load, 100.0)), 1),
        })
    return rows
