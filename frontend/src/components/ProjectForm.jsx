import { useEffect, useState } from "react";
import { api } from "../services/api";

const num = (k, label, step = 1, hint) => ({ k, label, t: "num", step, hint });
const sel = (k, label, src) => ({ k, label, t: "sel", src });
const bool = (k, label) => ({ k, label, t: "bool" });
const GROUPS = [
  ["Context", [sel("state", "State", "states"), sel("project_type", "Project type", "project_types"),
    sel("acquisition_model", "Acquisition model", "acquisition_models"), sel("current_stage", "Current stage", "stages"),
    sel("right_of_way_complexity", "Right-of-way complexity", "complexity")]],
  ["Parcels and land", [num("total_parcels", "Total parcels"), num("completed_parcels", "Completed parcels"),
    num("pending_parcels", "Pending parcels", 1, "Completed + pending must equal total"), num("total_land_area_ha", "Land area (ha)", 0.01),
    num("landowners_count_est", "Estimated landowners")]],
  ["Acquisition issues", [num("ownership_verification_pending_pct", "Ownership verification pending (%)", 0.1),
    num("unresolved_objections_count", "Unresolved objections"), num("compensation_pending_pct", "Compensation pending (%)", 0.1),
    num("approval_delay_days", "Approval delay (days)"), bool("resettlement_required", "Resettlement required"),
    bool("environmental_clearance_pending", "Environmental clearance pending"), bool("survey_rework_required", "Survey rework required"),
    bool("policy_or_regulatory_change", "Policy or regulatory change"), bool("funding_or_payment_bottleneck", "Funding or payment bottleneck")]],
  ["Schedule", [num("days_since_project_start", "Days since project start"), num("planned_duration_days", "Planned duration (days)"),
    num("schedule_buffer_days", "Schedule buffer (days)"), num("project_progress_pct", "Overall progress (%)", 0.1),
    num("historical_delay_rate_region_pct", "Regional historical delay rate (%)", 0.1), num("weather_disruption_days", "Weather disruption (days)")]],
];
const ALL = GROUPS.flatMap(([, f]) => f);

export default function ProjectForm({ initial, onSubmit, submitLabel = "Save project" }) {
  const [meta, setMeta] = useState(null);
  const [head, setHead] = useState({ project_code: initial?.project_code || "", project_name: initial?.project_name || "", planned_deadline: initial?.planned_deadline || "" });
  const [v, setV] = useState(initial?.inputs || {});
  const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  useEffect(() => { api.meta().then(setMeta).catch((e) => setErr(e.message)); }, []);
  const set = (k, val) => setV((p) => ({ ...p, [k]: val }));

  async function submit(e) {
    e.preventDefault(); setErr("");
    const missing = ALL.filter((f) => v[f.k] === undefined || v[f.k] === "");
    if (missing.length) return setErr("Fill in: " + missing.map((m) => m.label).join(", "));
    const inputs = Object.fromEntries(ALL.map((f) => [f.k, f.t === "sel" ? v[f.k] : Number(v[f.k])]));
    setBusy(true);
    try { await onSubmit({ ...head, planned_deadline: head.planned_deadline || null, inputs }); }
    catch (x) { setErr(x.message); } finally { setBusy(false); }
  }
  if (!meta) return <p>Loading form…</p>;
  return (
    <form onSubmit={submit} noValidate>
      <fieldset><legend>Project</legend><div className="grid">
        <label>Project code<input value={head.project_code} onChange={(e) => setHead({ ...head, project_code: e.target.value })} /></label>
        <label>Project name<input value={head.project_name} onChange={(e) => setHead({ ...head, project_name: e.target.value })} /></label>
        <label>Planned acquisition deadline<input type="date" value={head.planned_deadline} onChange={(e) => setHead({ ...head, planned_deadline: e.target.value })} /></label>
      </div></fieldset>
      {GROUPS.map(([title, fields]) => (
        <fieldset key={title}><legend>{title}</legend><div className="grid">
          {fields.map((f) => (
            <label key={f.k}>{f.label}
              {f.t === "num" && <input type="number" step={f.step} min="0" value={v[f.k] ?? ""} onChange={(e) => set(f.k, e.target.value)} />}
              {f.t === "sel" && <select value={v[f.k] ?? ""} onChange={(e) => set(f.k, e.target.value)}><option value="">Select…</option>{meta[f.src].map((o) => <option key={o}>{o}</option>)}</select>}
              {f.t === "bool" && <select value={v[f.k] ?? ""} onChange={(e) => set(f.k, e.target.value)}><option value="">Select…</option><option value="0">No</option><option value="1">Yes</option></select>}
              {f.hint && <small>{f.hint}</small>}
            </label>
          ))}
        </div></fieldset>
      ))}
      {err && <p className="error" role="alert">{err}</p>}
      <button className="primary" disabled={busy}>{busy ? "Saving…" : submitLabel}</button>
    </form>
  );
}
