import { useState } from "react";
import { api } from "../services/api";
import RiskBadge from "../components/RiskBadge.jsx";

export default function BatchPrediction() {
  const [res, setRes] = useState(null); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  async function upload(e) {
    const f = e.target.files[0]; if (!f) return; setErr(""); setRes(null); setBusy(true);
    try { setRes(await api.batch(f)); } catch (x) { setErr(x.message); } setBusy(false);
  }
  function download() {
    const rows = [["row", "project_id", "status", "delay_probability", "risk_category", "factors_or_error"], ...res.results.map((r) => [r.row, r.project_id || "", r.status, r.delay_probability ?? "", r.risk_category ?? "", r.factors ?? r.error ?? ""])];
    const csv = rows.map((r) => r.map((c) => `"${String(c).replace(/"/g, '""')}"`).join(",")).join("\n");
    const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" })); a.download = "batch_predictions.csv"; a.click();
  }
  return (<>
    <h2>Batch prediction</h2>
    <p>Upload a CSV with the 25 model input columns (same names as the training dataset, without outcome columns such as <code>delay_occurred</code>).</p>
    <input type="file" accept=".csv" onChange={upload} aria-label="CSV file" disabled={busy} />
    {busy && <p>Processing…</p>}{err && <p className="error" role="alert">{err}</p>}
    {res && <>
      <p><b>{res.valid}</b> predicted, <b>{res.invalid}</b> rejected, of {res.total} rows. <button onClick={download}>Download results CSV</button></p>
      <div className="scroll"><table><thead><tr><th>Row</th><th>ID</th><th>Result</th><th>Details</th></tr></thead><tbody>
        {res.results.slice(0, 200).map((r) => <tr key={r.row}><td>{r.row}</td><td>{r.project_id}</td>
          <td>{r.status === "ok" ? <RiskBadge risk={r.risk_category} probability={r.delay_probability} /> : <span className="badge none">Invalid</span>}</td><td><small>{r.factors || r.error}</small></td></tr>)}
      </tbody></table></div>{res.results.length > 200 && <small>Showing the first 200 rows. Download the CSV for all rows.</small>}</>}
  </>);
}
