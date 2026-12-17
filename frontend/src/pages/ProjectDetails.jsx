import { useCallback, useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../services/api";
import ProjectForm from "../components/ProjectForm.jsx";
import RiskBadge from "../components/RiskBadge.jsx";

export default function ProjectDetails() {
  const { id } = useParams(); const nav = useNavigate();
  const [p, setP] = useState(null); const [hist, setHist] = useState([]); const [acts, setActs] = useState([]);
  const [edit, setEdit] = useState(false); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const [a, setA] = useState({ description: "", assigned_to: "", due_date: "" });
  const load = useCallback(async () => {
    try { const [pr, h, ac] = await Promise.all([api.project(id), api.predictions(id), api.actions(id)]); setP(pr); setHist(h); setActs(ac); }
    catch (e) { setErr(e.message); }
  }, [id]);
  useEffect(() => { load(); }, [load]);
  if (err) return <p className="error">{err}</p>;
  if (!p) return <p>Loading…</p>;
  const lp = p.latest_prediction;

  async function run() { setBusy(true); setErr(""); try { await api.predictProject(id); await load(); } catch (e) { setErr(e.message); } setBusy(false); }
  async function addAction(e) {
    e.preventDefault(); if (!a.description.trim()) return;
    await api.createAction({ project_id: Number(id), ...a, due_date: a.due_date || null }); setA({ description: "", assigned_to: "", due_date: "" }); load();
  }
  if (edit) return (<><h2>Edit {p.project_code}</h2><ProjectForm initial={p} submitLabel="Save changes"
    onSubmit={async (b) => { await api.updateProject(id, b); await api.predictProject(id); setEdit(false); load(); }} /><button onClick={() => setEdit(false)}>Cancel</button></>);

  return (
    <>
      <div className="row"><div><h2>{p.project_name}</h2><small>{p.project_code} · {p.inputs.state} · {p.inputs.project_type} · Deadline {p.planned_deadline || "not set"}</small></div>
        <div><button onClick={() => setEdit(true)}>Edit</button> <button className="danger" onClick={async () => { if (confirm("Delete this project and its history?")) { await api.deleteProject(id); nav("/projects"); } }}>Delete</button></div></div>

      <section className="result">
        <h3>Delay risk</h3>
        {lp ? <>
          <p className="big"><RiskBadge risk={lp.risk_category} probability={lp.delay_probability} /></p>
          <p>Estimated probability of missing the planned acquisition deadline, from model {lp.model_version} (trained on simulated data). It is an estimate, not a certainty.</p>
          <h4>Factors to review</h4>
          {lp.factors.length ? <ul>{lp.factors.map((f) => <li key={f}>{f}</li>)}</ul> : <p>No recorded condition crosses the review thresholds.</p>}
          <small>These flags come from the recorded inputs. They are associated with delay risk in the data, not proven causes.</small>
        </> : <p>No prediction yet.</p>}
        <p><button className="primary" onClick={run} disabled={busy}>{busy ? "Predicting…" : "Predict delay risk"}</button></p>
      </section>

      <div className="two">
        <section><h3>Follow-up actions</h3>
          <form onSubmit={addAction} className="stack">
            <input placeholder="Action to take" value={a.description} onChange={(e) => setA({ ...a, description: e.target.value })} />
            <input placeholder="Assigned to" value={a.assigned_to} onChange={(e) => setA({ ...a, assigned_to: e.target.value })} />
            <input type="date" aria-label="Due date" value={a.due_date} onChange={(e) => setA({ ...a, due_date: e.target.value })} />
            <button>Add action</button></form>
          {acts.length === 0 ? <p>No actions recorded.</p> : <ul className="plain">{acts.map((x) => <li key={x.id}><b>{x.description}</b><br /><small>{x.assigned_to || "Unassigned"} · due {x.due_date || "—"}</small>
            <select value={x.status} aria-label="Status" onChange={async (e) => { await api.setActionStatus(x.id, e.target.value); load(); }}>{["Pending", "In progress", "Completed"].map((s) => <option key={s}>{s}</option>)}</select></li>)}</ul>}
        </section>
        <section><h3>Prediction history</h3>
          {hist.length === 0 ? <p>No predictions stored.</p> : <table><thead><tr><th>When</th><th>Risk</th></tr></thead><tbody>
            {hist.map((h) => <tr key={h.id}><td>{h.created_at}</td><td><RiskBadge risk={h.risk_category} probability={h.delay_probability} /></td></tr>)}</tbody></table>}
          <small>Each prediction stores the exact inputs it used.</small>
        </section>
      </div>
    </>
  );
}
