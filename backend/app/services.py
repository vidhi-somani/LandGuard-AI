import json, joblib, pandas as pd
from pathlib import Path
SAVED = Path(__file__).resolve().parent.parent / "saved_models"
LOW, HIGH = 0.35, 0.65   # illustrative design thresholds from the blueprint, not validated cut-offs
_pipe = None

def metrics():
    p = SAVED / "metrics.json"
    if not p.exists(): raise FileNotFoundError("metrics.json missing. Run train_model.py")
    return json.loads(p.read_text())

def pipeline():
    global _pipe
    if _pipe is None:
        p = SAVED / "delay_pipeline.joblib"
        if not p.exists(): raise FileNotFoundError("Saved model not found. Run `python train_model.py` in backend/")
        _pipe = joblib.load(p)
    return _pipe

def category(p): return "Low" if p < LOW else ("Medium" if p < HIGH else "High")

def predict_many(rows: list[dict]):
    cols = metrics()["input_columns"]
    probs = pipeline().predict_proba(pd.DataFrame(rows)[cols])[:, 1]
    return [{"delay_probability": round(float(p), 4), "risk_category": category(p),
             "model_version": metrics()["model_version"], "factors": factors(r)} for p, r in zip(probs, rows)]

def factors(r: dict):
    """Rule-based review flags computed from the INPUT values (not from the model, not causal)."""
    f = []
    if r["ownership_verification_pending_pct"] >= 30: f.append(f"Ownership verification {r['ownership_verification_pending_pct']:.0f}% pending")
    if r["unresolved_objections_count"] >= 10: f.append(f"{r['unresolved_objections_count']} unresolved objections")
    if r["compensation_pending_pct"] >= 40: f.append(f"Compensation {r['compensation_pending_pct']:.0f}% pending")
    if r["approval_delay_days"] >= 30: f.append(f"Approvals delayed by {r['approval_delay_days']} days")
    if r["schedule_buffer_days"] <= 30: f.append(f"Only {r['schedule_buffer_days']} days of schedule buffer")
    expected = 100 * r["days_since_project_start"] / max(r["planned_duration_days"], 1)
    if expected - r["project_progress_pct"] >= 20: f.append(f"Progress {r['project_progress_pct']:.0f}% vs {min(expected,100):.0f}% of planned time elapsed")
    for k, t in [("environmental_clearance_pending","Environmental clearance pending"),
                 ("funding_or_payment_bottleneck","Funding or payment bottleneck"),
                 ("survey_rework_required","Survey rework required"),
                 ("policy_or_regulatory_change","Policy or regulatory change")]:
        if r[k]: f.append(t)
    return f
