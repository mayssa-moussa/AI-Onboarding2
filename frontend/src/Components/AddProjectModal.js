import { useState } from "react";
import "./AddProjectModal.css";
function AddProjectModal({ close, refreshProjects }) {
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [technologies, setTechnologies] = useState("");
  const [file, setFile] = useState(null);

  const handleSubmit = async () => {
    const formData = new FormData();

    formData.append("name", name);
    formData.append("description", description);
    formData.append(
      "technologies",
      JSON.stringify(technologies.split(","))
    );
    formData.append("file", file);

    await fetch("http://127.0.0.1:5000/add-project", {
      method: "POST",
      body: formData,
    });

    refreshProjects();
    close();
  };

  return (
    <div className="modal">
      <h2>Ajouter Projet</h2>

      <input
        placeholder="Nom du projet"
        onChange={(e) => setName(e.target.value)}
      />

      <textarea
        placeholder="Description"
        onChange={(e) => setDescription(e.target.value)}
      />

      <input
        placeholder="Technologies (ex: React,Node)"
        onChange={(e) => setTechnologies(e.target.value)}
      />

      <input
        type="file"
        onChange={(e) => setFile(e.target.files[0])}
      />

      <button onClick={handleSubmit}>Valider</button>
      <button onClick={close}>Annuler</button>
    </div>
  );
}

export default AddProjectModal;