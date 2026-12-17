async function req(path, opts = {}) {
  const res = await fetch("/api" + path, opts);
  if (!res.ok) {
    let msg = res.statusText;
    try {
      const j = await res.json();
      msg = Array.isArray(j.detail) ? j.detail.map((d) => `${(d.loc || []).slice(-1)[0]}: ${d.msg}`).join("; ") : j.detail || msg;
    } catch {}
    throw new Error(msg);
  }
  return res.headers.get("content-type")?.includes("json") ? res.json() : res;
}
const json = (method, body) => ({ method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
export const api = {
  meta: () => req("/meta"),
  model: () => req("/model"),
  dashboard: () => req("/dashboard/summary"),
  projects: () => req("/projects"),
  project: (id) => req(`/projects/${id}`),
  createProject: (b) => req("/projects", json("POST", b)),
  updateProject: (id, b) => req(`/projects/${id}`, json("PUT", b)),
  deleteProject: (id) => req(`/projects/${id}`, { method: "DELETE" }),
  predictProject: (id) => req(`/projects/${id}/predict`, { method: "POST" }),
  predictions: (id) => req(`/predictions?project_id=${id}`),
  actions: (id) => req(`/actions?project_id=${id}`),
  createAction: (b) => req("/actions", json("POST", b)),
  setActionStatus: (id, status) => req(`/actions/${id}`, json("PUT", { status })),
  batch: (file) => { const f = new FormData(); f.append("file", file); return req("/predict/batch", { method: "POST", body: f }); },
};
