# LandGuard AI
Predictive analytics system for early detection of land acquisition delays (React + FastAPI + scikit-learn + SQLite).

> **Important:** the dataset (`dataset/`) is **synthetic**. The model demonstrates the end-to-end workflow; its metrics and
> probabilities are **not** evidence of real-world accuracy. Risk thresholds (Low < 35%, Medium 35-65%, High >= 65%) are illustrative.

## Run it
```bash
# 1. Backend (Python 3.10+)
cd backend
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python train_model.py            # trains and saves saved_models/delay_pipeline.joblib + metrics.json
python seed_demo.py 30           # optional: 30 demo projects drawn from the synthetic data
uvicorn app.main:app --reload --port 8000     # API docs: http://localhost:8000/docs

# 2. Frontend (Node 18+), in a second terminal
cd frontend
npm install
npm run dev                      # http://localhost:5173  (proxies /api to port 8000)

# 3. Tests
cd backend && python -m pytest ../tests
```

## What is implemented
Dashboard (counts, risk chart, stage chart, highest-risk list), Projects (create, view, edit, delete, search, filter, sort),
single-project prediction with probability, risk category and factors to review, stored prediction history with input snapshots,
batch CSV prediction with row-level validation and results download, follow-up action tracking, model information page with
held-out test metrics, CSV export (`GET /api/export/predictions.csv`).

## Design notes
- **Leakage:** `project_id`, `delay_occurred`, `actual_delay_days`, `delay_probability_simulated_pct` are never model inputs.
- **Validation:** `backend/app/schemas.py` (ranges, parcel consistency, supported categories). Batch uploads reject outcome columns.
- **Factors to review** are rule-based flags computed from input values (`services.factors`), phrased as associated with risk, not causes.
  Replace with SHAP later if desired.
- **Model quality:** on this noisy synthetic data Random Forest reaches ROC-AUC about 0.60. A Logistic Regression comparison scored about 0.63
  in 5-fold CV, and the generator's own probability reaches about 0.73, which is roughly the ceiling. Discuss this honestly in the report.

## Not yet implemented (from the blueprint)
Login/roles, PDF reports, SHAP explanations, global prediction-history and actions pages (both are shown per project),
delay-days regression, PostgreSQL.
