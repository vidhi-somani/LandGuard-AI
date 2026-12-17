import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../services/api";
import RiskBadge from "../components/RiskBadge.jsx";

export default function Projects() {
  const [rows, setRows] = useState(null); const [err, setErr] = useState("");
  const [q, setQ] = useState(""); const [risk, setRisk] = useState(""); const [state, setState] = useState(""); const [type, setType] = useState(""); const [sort, setSort] = useState("prob");
  useEffect(() => { api.projects().then(setRows).catch((e) => setErr(e.message)); }, []);
  const view = useMemo(() => {
    if (!rows) return [];
    const f = rows.filter((r) => (!q || (r.project_code + r.project_name).toLowerCase().includes(q.toLowerCase())) &&
      (!risk || (r.latest_prediction?.risk_category || "Not assessed") === risk) && (!state || r.inputs.state === state) && (!type || r.inputs.project_type === type));
    const key = { prob: (r) => -(r.latest_prediction?.delay_probability ?? -1), deadline: (r) => r.planned_deadline || "9999", pending: (r) => -r.inputs.pending_parcels }[sort];
    return [...f].sort((a, b) => (key(a) > key(b) ? 1 : -1));
  }, [rows, q, risk, state, type, sort]);
  if (err) return <p className="error">{err}</p>;
  if (!rows) return <p>Loading…</p>;
  const uniq = (fn) => [...new Set(rows.map(fn))].sort();
  return (
    <>
      <div className="row"><h2>Projects</h2><Link className="primary btn" to="/projects/new">Add project</Link></div>
      <div className="filters">
        <input placeholder="Search by ID or name" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search" />
        <select value={risk} onChange={(e) => setRisk(e.target.value)} aria-label="Risk"><option value="">All risk levels</option>{["High", "Medium", "Low", "Not assessed"].map((x) => <option key={x}>{x}</option>)}</select>
        <select value={state} onChange={(e) => setState(e.target.value)} aria-label="State"><option value="">All states</option>{uniq((r) => r.inputs.state).map((x) => <option key={x}>{x}</option>)}</select>
        <select value={type} onChange={(e) => setType(e.target.value)} aria-label="Type"><option value="">All types</option>{uniq((r) => r.inputs.project_type).map((x) => <option key={x}>{x}</option>)}</select>
        <select value={sort} onChange={(e) => setSort(e.target.value)} aria-label="Sort"><option value="prob">Sort: highest probability</option><option value="deadline">Sort: earliest deadline</option><option value="pending">Sort: most pending parcels</option></select>
      </div>
      {view.length === 0 ? <p>No projects match. Clear the filters or add a project.</p> :
        <div className="scroll"><table><thead><tr><th>Project</th><th>State</th><th>Type</th><th>Parcels done</th><th>Pending</th><th>Deadline</th><th>Risk</th></tr></thead><tbody>
          {view.map((r) => { const i = r.inputs, pct = Math.round(100 * i.completed_parcels / i.total_parcels); return (
            <tr key={r.id}><td><Link to={`/projects/${r.id}`}>{r.project_code}</Link><br /><small>{r.project_name}</small></td><td>{i.state}</td><td>{i.project_type}</td>
              <td><div className="bar" title={`${pct}%`}><i style={{ width: pct + "%" }} /></div><small>{pct}%</small></td><td>{i.pending_parcels}</td><td>{r.planned_deadline || "—"}</td>
              <td><RiskBadge risk={r.latest_prediction?.risk_category} probability={r.latest_prediction?.delay_probability} /></td></tr>); })}
        </tbody></table></div>}
    </>
  );
}
