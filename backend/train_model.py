"""Train the baseline Random Forest pipeline. Run from backend/:  python train_model.py"""
import json, datetime, joblib, pandas as pd
from pathlib import Path
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, confusion_matrix)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "dataset" / "land_acquisition_delay_synthetic_dataset.csv"
OUT = ROOT / "saved_models"; OUT.mkdir(exist_ok=True)

# Leakage columns excluded: identifier, target, post-outcome value, generator probability.
EXCLUDE = ["project_id", "delay_occurred", "actual_delay_days", "delay_probability_simulated_pct"]
TARGET = "delay_occurred"
CATEGORICAL = ["state", "project_type", "acquisition_model", "current_stage", "right_of_way_complexity"]

df = pd.read_csv(DATA)
X = df.drop(columns=EXCLUDE); y = df[TARGET]
numeric = [c for c in X.columns if c not in CATEGORICAL]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

pipe = Pipeline([
    ("prep", ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL)],
                               remainder="passthrough")),
    ("model", RandomForestClassifier(n_estimators=300, min_samples_leaf=10, max_features=0.3, class_weight="balanced",
                                     random_state=42, n_jobs=-1)),
]).fit(X_tr, y_tr)

proba = pipe.predict_proba(X_te)[:, 1]; pred = (proba >= 0.5).astype(int)
names = pipe.named_steps["prep"].get_feature_names_out()
imp = pd.Series(pipe.named_steps["model"].feature_importances_, index=names)
imp.index = [n.replace("remainder__", "").replace("cat__", "") for n in imp.index]
metrics = {
    "model_name": "RandomForestClassifier", "model_version": "rf-v1",
    "dataset_type": "Synthetic (simulated)", "dataset_rows": int(len(df)),
    "train_rows": int(len(X_tr)), "test_rows": int(len(X_te)),
    "trained_at": datetime.datetime.now().isoformat(timespec="seconds"),
    "accuracy": accuracy_score(y_te, pred), "precision": precision_score(y_te, pred),
    "recall": recall_score(y_te, pred), "f1": f1_score(y_te, pred),
    "roc_auc": roc_auc_score(y_te, proba),
    "confusion_matrix": confusion_matrix(y_te, pred).tolist(),
    "top_features": imp.sort_values(ascending=False).head(12).round(4).to_dict(),
    "input_columns": list(X.columns), "categorical": CATEGORICAL, "numeric": numeric,
    "categories": {c: sorted(df[c].unique().tolist()) for c in CATEGORICAL},
}
joblib.dump(pipe, OUT / "delay_pipeline.joblib")
(OUT / "metrics.json").write_text(json.dumps(metrics, indent=2, default=float))
print({k: round(metrics[k],3) for k in ["accuracy","precision","recall","f1","roc_auc"]}, metrics["confusion_matrix"])
print(metrics["top_features"])
