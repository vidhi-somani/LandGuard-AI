from fastapi import APIRouter, HTTPException
from ..database import conn
from ..schemas import ActionCreate, ActionUpdate

router = APIRouter(prefix="/api")
STATUSES = ["Pending", "In progress", "Completed"]

@router.get("/actions")
def list_actions(project_id: int | None = None):
    q = "SELECT a.*, p.project_code FROM actions a JOIN projects p ON p.id=a.project_id"
    args = []
    if project_id: q += " WHERE a.project_id=?"; args.append(project_id)
    with conn() as c: return [dict(r) for r in c.execute(q + " ORDER BY a.id DESC", args)]

@router.post("/actions", status_code=201)
def create_action(a: ActionCreate):
    if a.status not in STATUSES: raise HTTPException(422, f"status must be one of {STATUSES}")
    with conn() as c:
        if not c.execute("SELECT 1 FROM projects WHERE id=?", (a.project_id,)).fetchone(): raise HTTPException(404, "Project not found")
        cur = c.execute("INSERT INTO actions(project_id,description,assigned_to,due_date,status) VALUES(?,?,?,?,?)",
                        (a.project_id, a.description, a.assigned_to, a.due_date, a.status))
        return {"id": cur.lastrowid}

@router.put("/actions/{aid}")
def update_action(aid: int, u: ActionUpdate):
    if u.status not in STATUSES: raise HTTPException(422, f"status must be one of {STATUSES}")
    with conn() as c:
        if not c.execute("UPDATE actions SET status=? WHERE id=?", (u.status, aid)).rowcount: raise HTTPException(404, "Action not found")
        return {"id": aid}
