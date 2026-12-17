import io, json
import pandas as pd
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from pydantic import ValidationError
from ..database import conn
from ..schemas import ProjectInputs
from .. import services
from .projects import save_prediction

router = APIRouter(prefix="/api")

def _guard():
    try: services.pipeline()
    except FileNotFoundError as e: raise HTTPException(503, str(e))

@router.post("/predict")
def predict(inputs: ProjectInputs, project_id: int | None = None):
    """Predict for one record. If project_id is given, the result and input snapshot are stored."""
    _guard()
    data = inputs.model_dump()
    with conn() as c:
        if project_id is not None:
            if not c.execute("SELECT 1 FROM projects WHERE id=?", (project_id,)).fetchone(): raise HTTPException(404, "Project not found")
            return save_prediction(c, project_id, data)
    return services.predict_many([data])[0]

@router.post("/projects/{pid}/predict")
def predict_project(pid: int):
    """Re-run prediction using the project's currently stored inputs."""
    _guard()
    with conn() as c:
        r = c.execute("SELECT inputs FROM projects WHERE id=?", (pid,)).fetchone()
        if not r: raise HTTPException(404, "Project not found")
        return save_prediction(c, pid, json.loads(r["inputs"]))

@router.post("/predict/batch")
async def predict_batch(file: UploadFile = File(...)):
    _guard()
    if not (file.filename or "").lower().endswith(".csv"): raise HTTPException(400, "Only .csv files are supported")
    try: df = pd.read_csv(io.BytesIO(await file.read()))
    except Exception: raise HTTPException(400, "Could not read the CSV file")
    if df.empty: raise HTTPException(400, "The CSV file is empty")
    cols = services.metrics()["input_columns"]
    banned = [c for c in ["delay_occurred", "actual_delay_days", "delay_probability_simulated_pct"] if c in df.columns]
    if banned: raise HTTPException(400, f"Remove outcome columns from the upload: {banned}")
    missing = [c for c in cols if c not in df.columns]
    if missing: raise HTTPException(400, f"Missing required columns: {missing}")
    valid, results = [], []
    for i, rec in enumerate(df.to_dict("records")):
        try: valid.append((i, ProjectInputs(**{k: rec[k] for k in cols}).model_dump()))
        except ValidationError as e:
            results.append({"row": i + 2, "status": "invalid", "error": "; ".join(f"{'.'.join(map(str,x['loc']))}: {x['msg']}" for x in e.errors())[:300]})
    if valid:
        for (i, d), p in zip(valid, services.predict_many([d for _, d in valid])):
            results.append({"row": i + 2, "status": "ok", "project_id": rec_id(df, i), "delay_probability": p["delay_probability"],
                            "risk_category": p["risk_category"], "factors": "; ".join(p["factors"])})
    results.sort(key=lambda r: r["row"])
    return {"total": len(df), "valid": len(valid), "invalid": len(df) - len(valid), "results": results}

def rec_id(df, i): return str(df.iloc[i]["project_id"]) if "project_id" in df.columns else ""

@router.get("/predictions")
def history(project_id: int | None = None, limit: int = 200):
    q = "SELECT p.*, j.project_code, j.project_name FROM predictions p JOIN projects j ON j.id=p.project_id"
    args = []
    if project_id: q += " WHERE p.project_id=?"; args.append(project_id)
    with conn() as c:
        rows = c.execute(q + " ORDER BY p.id DESC LIMIT ?", (*args, limit)).fetchall()
    return [{**dict(r), "input_snapshot": json.loads(r["input_snapshot"])} for r in rows]

@router.get("/export/predictions.csv")
def export_csv():
    with conn() as c:
        rows = c.execute("""SELECT j.project_code, j.project_name, j.planned_deadline, p.delay_probability, p.risk_category,
                            p.model_version, p.created_at FROM predictions p JOIN projects j ON j.id=p.project_id ORDER BY p.id DESC""").fetchall()
    df = pd.DataFrame([dict(r) for r in rows], columns=["project_code","project_name","planned_deadline","delay_probability","risk_category","model_version","created_at"])
    return StreamingResponse(io.StringIO(df.to_csv(index=False)), media_type="text/csv",
                             headers={"Content-Disposition": "attachment; filename=landguard_predictions.csv"})
