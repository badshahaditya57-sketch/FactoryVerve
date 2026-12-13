from fastapi.testclient import TestClient
from backend.main import app
from backend.simulator import ASSETS, make_telemetry


def test_simulator_reproducible_values():
    from datetime import datetime, timezone
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    a = make_telemetry(ASSETS[0]["id"], "healthy", 20, now=now)
    b = make_telemetry(ASSETS[0]["id"], "healthy", 20, now=now)
    assert a == b
    assert len(a) == 20
    assert all(r["temperature_c"] > -20 for r in a)


def test_api_endpoints(tmp_path, monkeypatch):
    import backend.db as db
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.sqlite3"))
    with TestClient(app) as c:
        health = c.get("/api/health")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"
        assets = c.get("/api/assets")
        assert assets.status_code == 200
        assert len(assets.json()["assets"]) == 6
        assert c.get("/api/assets/CNC-204/telemetry?scenario=bearing&count=30").status_code == 200
        assert c.get("/api/assets/not-real/telemetry").status_code == 404
        assert c.get("/api/model/metrics").json()["test_samples"] > 0
        created = c.post("/api/work-orders", json={"asset_id": "CNC-204", "title": "Check bearings", "priority": "high"})
        assert created.status_code == 201
        oid = created.json()["id"]
        assert c.patch(f"/api/work-orders/{oid}", json={"status": "resolved"}).json()["status"] == "resolved"


def test_csv_upload():
    csv_content = "timestamp,vibration_rms_g,temperature_c,current_a,rpm,load_pct\n"
    csv_content += "\n".join(f"2026-12-13T10:00:{i:02},1.2,45.0,5.0,1450,65" for i in range(6))
    with TestClient(app) as c:
        res = c.post("/api/analyze-csv?asset_id=MTR-021", files={"file": ("test.csv", csv_content, "text/csv")})
    assert res.status_code == 200, res.text
    assert res.json()["count"] == 6


def test_v2_scoped_fault_changes_only_one_machine():
    with TestClient(app) as c:
        base = {a["id"]: a for a in c.get("/api/assets?scenario=mixed").json()["assets"]}
        altered = {a["id"]: a for a in c.get("/api/assets?scenario=combined&focus_asset_id=MTR-021").json()["assets"]}
    assert base["MTR-021"]["health_score"] != altered["MTR-021"]["health_score"]
    assert all(base[i]["health_score"] == altered[i]["health_score"] for i in base if i != "MTR-021")

def test_v2_scoring_and_disclosures():
    with TestClient(app) as c:
        healthy = c.get("/api/assets/MTR-021/analysis?scenario=healthy").json()["asset"]
        bearing = c.get("/api/assets/MTR-021/analysis?scenario=bearing").json()["asset"]
        metric = c.get("/api/model/metrics").json()
        external = c.get("/api/model/external-benchmark").json()
    assert healthy["health_score"] > bearing["health_score"] > 0
    assert "score_method" in bearing
    assert "shifted_synthetic_f1" in metric
    assert external["status"] == "not_run"
