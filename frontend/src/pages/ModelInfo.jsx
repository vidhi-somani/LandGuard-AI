import { useEffect, useState } from "react";
import { api } from "../services/api";

export default function ModelInfo() {
  const [m, setM] = useState(null); const [err, setErr] = useState("");
  useEffect(() => { api.model().then(setM).catch((e) => setErr(e.message)); }, []);
  if (err) return <p className="error">{err}</p>;
  if (!m) return <p>Loading…</p>;
  if (m.error) return <p className="error">{m.error}</p>;
  const [[tn, fp], [fn, tp]] = m.confusion_matrix; const pct = (x) => (x * 100).toFixed(1) + "%";
  return (<>
    <h2>Model information</h2>
    <p className="notice">The model learned from <b>simulated</b> records. These metrics describe how well it fits generated data and do not show how well it would predict real projects. In this dataset the outcome labels are noisy, so performance is modest.</p>
    <div className="stats">{[["Accuracy", pct(m.accuracy)], ["Precision", pct(m.precision)], ["Recall", pct(m.recall)], ["F1-score", pct(m.f1)], ["ROC-AUC", m.roc_auc.toFixed(3)]].map(([l, v]) => <div className="stat" key={l}><b>{v}</b><span>{l}</span></div>)}</div>
    <div className="two">
      <section><h3>Details</h3><table><tbody>
        <tr><td>Model</td><td>{m.model_name} ({m.model_version})</td></tr><tr><td>Dataset</td><td>{m.dataset_type}, {m.dataset_rows} rows</td></tr>
        <tr><td>Train / held-out test</td><td>{m.train_rows} / {m.test_rows}</td></tr><tr><td>Trained</td><td>{m.trained_at}</td></tr></tbody></table></section>
      <section><h3>Confusion matrix (held-out test)</h3><table className="cm"><thead><tr><th></th><th>Predicted on time</th><th>Predicted delayed</th></tr></thead><tbody>
        <tr><th>Actually on time</th><td>{tn}</td><td>{fp} false alarms</td></tr><tr><th>Actually delayed</th><td>{fn} missed delays</td><td>{tp}</td></tr></tbody></table></section>
    </div>
    <section><h3>Most influential features</h3><p><small>Importance in the Random Forest. Importance is not causation.</small></p>
      <table><tbody>{Object.entries(m.top_features).map(([k, v]) => <tr key={k}><td>{k}</td><td><div className="bar"><i style={{ width: v * 700 + "%" }} /></div></td><td>{v}</td></tr>)}</tbody></table></section>
  </>);
}
