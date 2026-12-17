import json
from datetime import date, timedelta
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import init_db, conn
from . import services, schemas
from .routes import projects, predictions, actions

app = FastAPI(title="LandGuard AI", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_methods=["*"], allow_headers=["*"])
init_db()
for r in (projects.router, predictions.router, actions.router): app.include_router(r)

@app.get("/api/health")
def health():
    try: services.pipeline(); ok = True
    except FileNotFoundError: ok = False
    return {"status": "ok", "model_loaded": ok}

@app.get("/api/meta")
def meta():
    return {"states": schemas.STATES, "project_types": schemas.TYPES, "acquisition_models": schemas.MODELS,
            "stages": schemas.STAGES, "complexity": schemas.COMPLEXITY,
            "thresholds": {"low_below": services.LOW, "high_from": services.HIGH}}

@app.get("/api/model")
def model_info():
    try: return services.metrics()
    except FileNotFoundError as e: return {"error": str(e)}

@app.get("/api/dashboard/summary")
def dashboard():
    with conn() as c:
        projs = c.execute("SELECT * FROM projects").fetchall()
        out, counts, stage, soon = [], {"Low": 0, "Medium": 0, "High": 0, "Not assessed": 0}, {}, 0
        for p in projs:
            inp = json.loads(p["inputs"])
            pr = c.execute("SELECT delay_probability, risk_category FROM predictions WHERE project_id=? ORDER BY id DESC LIMIT 1", (p["id"],)).fetchone()
            counts[pr["risk_category"] if pr else "Not assessed"] += 1
            stage[inp["current_stage"]] = stage.get(inp["current_stage"], 0) + 1
            if p["planned_deadline"] and date.today() <= date.fromisoformat(p["planned_deadline"]) <= date.today() + timedelta(days=60): soon += 1
            out.append({"id": p["id"], "project_code": p["project_code"], "project_name": p["project_name"],
                        "probability": pr["delay_probability"] if pr else None, "risk": pr["risk_category"] if pr else None,
                        "pending_parcels": inp["pending_parcels"]})
        tot = sum(json.loads(p["inputs"])["total_parcels"] for p in projs)
        done = sum(json.loads(p["inputs"])["completed_parcels"] for p in projs)
    top = sorted([o for o in out if o["probability"] is not None], key=lambda o: -o["probability"])[:5]
    return {"total_projects": len(projs), "risk_counts": counts, "stage_counts": stage, "deadlines_within_60_days": soon,
            "parcel_progress_pct": round(100 * done / tot, 1) if tot else 0, "highest_risk": top}
