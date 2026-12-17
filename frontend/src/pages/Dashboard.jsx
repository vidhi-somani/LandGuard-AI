import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArcElement, BarElement, CategoryScale, Chart as C, Legend, LinearScale, Tooltip } from "chart.js";
import { Bar, Doughnut } from "react-chartjs-2";
import { api } from "../services/api";
import RiskBadge from "../components/RiskBadge.jsx";
C.register(ArcElement, BarElement, CategoryScale, LinearScale, Tooltip, Legend);

export default function Dashboard() {
  const [d, setD] = useState(null); const [err, setErr] = useState("");
  useEffect(() => { api.dashboard().then(setD).catch((e) => setErr(e.message)); }, []);
  if (err) return <p className="error">Could not load the dashboard: {err}. Is the backend running on port 8000?</p>;
  if (!d) return <p>Loading…</p>;
  const rc = d.risk_counts;
  return (
    <>
      <h2>Dashboard</h2>
      <div className="stats">
        <Stat n={d.total_projects} label="Projects monitored" />
        <Stat n={rc.High} label="High risk" cls="high" />
        <Stat n={rc.Medium} label="Medium risk" cls="medium" />
        <Stat n={rc.Low} label="Low risk" cls="low" />
        <Stat n={d.deadlines_within_60_days} label="Deadlines within 60 days" />
        <Stat n={`${d.parcel_progress_pct}%`} label="Parcels completed overall" />
      </div>
      <div className="two">
        <section><h3>Projects by risk category</h3>
          <Doughnut data={{ labels: ["Low", "Medium", "High", "Not assessed"], datasets: [{ data: [rc.Low, rc.Medium, rc.High, rc["Not assessed"]], backgroundColor: ["#2e8b57", "#e0a526", "#c0392b", "#b8c2cc"] }] }} options={{ plugins: { legend: { position: "bottom" } } }} /></section>
        <section><h3>Projects by acquisition stage</h3>
          <Bar data={{ labels: Object.keys(d.stage_counts), datasets: [{ label: "Projects", data: Object.values(d.stage_counts), backgroundColor: "#1b6f77" }] }} options={{ indexAxis: "y", plugins: { legend: { display: false } } }} /></section>
      </div>
      <section><h3>Highest-risk projects</h3>
        {d.highest_risk.length === 0 ? <p>No predictions yet. Open a project and run a prediction.</p> :
          <table><thead><tr><th>Project</th><th>Pending parcels</th><th>Risk</th></tr></thead><tbody>
            {d.highest_risk.map((p) => <tr key={p.id}><td><Link to={`/projects/${p.id}`}>{p.project_code}</Link> {p.project_name}</td><td>{p.pending_parcels}</td><td><RiskBadge risk={p.risk} probability={p.probability} /></td></tr>)}
          </tbody></table>}
      </section>
    </>
  );
}
const Stat = ({ n, label, cls = "" }) => <div className={`stat ${cls}`}><b>{n}</b><span>{label}</span></div>;
