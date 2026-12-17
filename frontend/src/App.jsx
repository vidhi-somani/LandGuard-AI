import { NavLink, Route, Routes } from "react-router-dom";
import Dashboard from "./pages/Dashboard.jsx";
import Projects from "./pages/Projects.jsx";
import AddProject from "./pages/AddProject.jsx";
import ProjectDetails from "./pages/ProjectDetails.jsx";
import BatchPrediction from "./pages/BatchPrediction.jsx";
import ModelInfo from "./pages/ModelInfo.jsx";

const NAV = [["/", "Dashboard"], ["/projects", "Projects"], ["/projects/new", "Add project"], ["/batch", "Batch prediction"], ["/model", "Model information"]];

export default function App() {
  return (
    <div className="shell">
      <aside>
        <h1>LandGuard AI</h1>
        <p className="tag">Land acquisition delay early warning</p>
        <nav>{NAV.map(([to, label]) => <NavLink key={to} to={to} end>{label}</NavLink>)}</nav>
        <p className="synthetic">Prototype trained on a simulated dataset. Predictions are demonstration estimates, not validated forecasts.</p>
      </aside>
      <main>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/projects" element={<Projects />} />
          <Route path="/projects/new" element={<AddProject />} />
          <Route path="/projects/:id" element={<ProjectDetails />} />
          <Route path="/batch" element={<BatchPrediction />} />
          <Route path="/model" element={<ModelInfo />} />
        </Routes>
      </main>
    </div>
  );
}
