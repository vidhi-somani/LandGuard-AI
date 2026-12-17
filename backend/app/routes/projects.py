import json, sqlite3
from fastapi import APIRouter, HTTPException
from ..database import conn
from ..schemas import ProjectCreate
from .. import services

router = APIRouter(prefix="/api")

def _row(r, latest=None):
    d = dict(r); d["inputs"] = json.loads(d["inputs"]); d["latest_prediction"] = latest; return d

def _latest(c, pid):
    p = c.execute("SELECT * FROM predictions WHERE project_id=? ORDER BY id DESC LIMIT 1", (pid,)).fetchone()
    if not p: return None
    d = dict(p); d["input_snapshot"] = json.loads(d["input_snapshot"])
    d["factors"] = services.factors(d["input_snapshot"]); return d

def save_prediction(c, pid, inputs):
    res = services.predict_many([inputs])[0]
    c.execute("INSERT INTO predictions(project_id,delay_probability,risk_category,model_version,input_snapshot) VALUES(?,?,?,?,?)",
              (pid, res["delay_probability"], res["risk_category"], res["model_version"], json.dumps(inputs)))
    return res

@router.get("/projects")
def list_projects():
    with conn() as c:
        return [_row(r, _latest(c, r["id"])) for r in c.execute("SELECT * FROM projects ORDER BY id DESC")]

@router.post("/projects", status_code=201)
def create_project(p: ProjectCreate):
    with conn() as c:
        try:
            cur = c.execute("INSERT INTO projects(project_code,project_name,planned_deadline,inputs) VALUES(?,?,?,?)",
                            (p.project_code, p.project_name, p.planned_deadline, p.inputs.model_dump_json()))
        except sqlite3.IntegrityError:
            raise HTTPException(409, f"Project code '{p.project_code}' already exists")
        return {"id": cur.lastrowid}

@router.get("/projects/{pid}")
def get_project(pid: int):
    with conn() as c:
        r = c.execute("SELECT * FROM projects WHERE id=?", (pid,)).fetchone()
        if not r: raise HTTPException(404, "Project not found")
        return _row(r, _latest(c, pid))

@router.put("/projects/{pid}")
def update_project(pid: int, p: ProjectCreate):
    with conn() as c:
        cur = c.execute("UPDATE projects SET project_code=?,project_name=?,planned_deadline=?,inputs=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
                        (p.project_code, p.project_name, p.planned_deadline, p.inputs.model_dump_json(), pid))
        if not cur.rowcount: raise HTTPException(404, "Project not found")
        return {"id": pid}

@router.delete("/projects/{pid}")
def delete_project(pid: int):
    with conn() as c:
        if not c.execute("DELETE FROM projects WHERE id=?", (pid,)).rowcount: raise HTTPException(404, "Project not found")
        return {"deleted": pid}
