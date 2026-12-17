import { useNavigate } from "react-router-dom";
import ProjectForm from "../components/ProjectForm.jsx";
import { api } from "../services/api";

export default function AddProject() {
  const nav = useNavigate();
  return (<><h2>Add project</h2>
    <ProjectForm submitLabel="Save and open project" onSubmit={async (b) => { const { id } = await api.createProject(b); await api.predictProject(id); nav(`/projects/${id}`); }} /></>);
}
