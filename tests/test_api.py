import os, sys, tempfile, io
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
os.environ["LANDGUARD_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
from fastapi.testclient import TestClient
from app.main import app
c = TestClient(app)
OK = dict(state="Rajasthan", project_type="Highway", acquisition_model="Direct Purchase", current_stage="Survey",
  right_of_way_complexity="High", total_parcels=100, completed_parcels=40, pending_parcels=60, total_land_area_ha=200.5,
  landowners_count_est=90, ownership_verification_pending_pct=45, unresolved_objections_count=12, compensation_pending_pct=50,
  approval_delay_days=40, resettlement_required=1, environmental_clearance_pending=1, days_since_project_start=400,
  planned_duration_days=900, schedule_buffer_days=20, historical_delay_rate_region_pct=30, weather_disruption_days=5,
  policy_or_regulatory_change=0, survey_rework_required=0, funding_or_payment_bottleneck=1, project_progress_pct=35)

def test_health(): assert c.get("/api/health").json()["model_loaded"] is True
def test_predict_valid():
    r = c.post("/api/predict", json=OK).json()
    assert 0 <= r["delay_probability"] <= 1 and r["risk_category"] in ("Low", "Medium", "High") and r["factors"]
def test_rejects_bad_inputs():
    for patch in [{"completed_parcels": 150}, {"project_progress_pct": 120}, {"state": "Atlantis"},
                  {"pending_parcels": 10}, {"total_parcels": 0}, {"days_since_project_start": -1}]:
        assert c.post("/api/predict", json={**OK, **patch}).status_code == 422, patch
    bad = dict(OK); bad.pop("state"); assert c.post("/api/predict", json=bad).status_code == 422
def test_project_lifecycle_and_history():
    r = c.post("/api/projects", json={"project_code": "T-1", "project_name": "Test", "planned_deadline": "2027-01-01", "inputs": OK})
    pid = r.json()["id"]; assert r.status_code == 201
    assert c.post("/api/projects", json={"project_code": "T-1", "project_name": "x", "inputs": OK}).status_code == 409
    assert c.post(f"/api/projects/{pid}/predict").status_code == 200
    h = c.get(f"/api/predictions?project_id={pid}").json(); assert len(h) == 1 and h[0]["input_snapshot"]["state"] == "Rajasthan"
    a = c.post("/api/actions", json={"project_id": pid, "description": "Escalate objections"}); assert a.status_code == 201
    assert c.put(f"/api/actions/{a.json()['id']}", json={"status": "Completed"}).status_code == 200
    d = c.get("/api/dashboard/summary").json(); assert d["total_projects"] >= 1
    assert "project_code" in c.get("/api/export/predictions.csv").text
    assert c.delete(f"/api/projects/{pid}").status_code == 200 and c.get(f"/api/projects/{pid}").status_code == 404
def test_batch():
    import pandas as pd
    df = pd.DataFrame([OK, {**OK, "project_progress_pct": 500}])
    r = c.post("/api/predict/batch", files={"file": ("a.csv", df.to_csv(index=False), "text/csv")}).json()
    assert r["valid"] == 1 and r["invalid"] == 1
    assert c.post("/api/predict/batch", files={"file": ("a.txt", "x", "text/plain")}).status_code == 400
    assert c.post("/api/predict/batch", files={"file": ("a.csv", "", "text/csv")}).status_code == 400
    assert c.post("/api/predict/batch", files={"file": ("a.csv", pd.DataFrame([{**OK, "delay_occurred": 1}]).to_csv(index=False), "text/csv")}).status_code == 400
def test_model_missing(monkeypatch):
    from app import services
    monkeypatch.setattr(services, "_pipe", None); monkeypatch.setattr(services, "SAVED", services.SAVED / "nope")
    assert c.post("/api/predict", json=OK).status_code == 503
