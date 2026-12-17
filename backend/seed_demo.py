"""Load demo projects from the synthetic dataset. Names/deadlines are generated for the demo, not from the dataset."""
import random, pandas as pd, sys
from datetime import date, timedelta
from pathlib import Path
from app.database import init_db, conn
from app.schemas import ProjectInputs
from app.routes.projects import save_prediction

N = int(sys.argv[1]) if len(sys.argv) > 1 else 30
random.seed(7); init_db()
df = pd.read_csv(Path(__file__).resolve().parent.parent / "dataset" / "land_acquisition_delay_synthetic_dataset.csv").sample(N, random_state=7)
cols = list(ProjectInputs.model_fields)
with conn() as c:
    for _, r in df.iterrows():
        inp = ProjectInputs(**{k: r[k].item() if hasattr(r[k], "item") else r[k] for k in cols}).model_dump()
        code = "DEMO-" + r["project_id"].split("-")[1]
        if c.execute("SELECT 1 FROM projects WHERE project_code=?", (code,)).fetchone(): continue
        name = f"{inp['state']} {inp['project_type']} Corridor {r['project_id'][-3:]}"
        dl = (date.today() + timedelta(days=random.randint(10, 400))).isoformat()
        pid = c.execute("INSERT INTO projects(project_code,project_name,planned_deadline,inputs) VALUES(?,?,?,?)",
                        (code, name, dl, __import__("json").dumps(inp))).lastrowid
        save_prediction(c, pid, inp)
print(f"Seeded up to {N} demo projects (synthetic).")
