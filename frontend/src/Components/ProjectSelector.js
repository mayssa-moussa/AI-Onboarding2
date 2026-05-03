import { useEffect, useState } from "react";
import "./ProjectSelector.css";
import AddProjectModal from "./AddProjectModal";

function ProjectSelector({ setProject, logout }) {
  const [projects, setProjects] = useState({});
  const [showForm, setShowForm] = useState(false);

  const loadProjects = () => {
    fetch("http://127.0.0.1:5000/projects")
      .then((res) => res.json())
      .then((data) => setProjects(data))
      .catch((err) => console.error(err));
  };

  useEffect(() => {
    loadProjects();
  }, []);

  return (
    <div className="layout">
      {/* Sidebar */}
      <div className="sidebar">
        <h2 className="logo">AI Onboarding</h2>

        <p className="menu active">AI Assistant</p>

        <button className="logout-btn" onClick={logout}>
          Logout
        </button>
      </div>

      {/* Main */}
      <div className="main">
        <div className="top-bar">
          <h1 className="title">Modules disponibles</h1>

          <button
            className="new-project"
            onClick={() => setShowForm(true)}
          >
            + Ajouter Projet
          </button>
        </div>

        <div className="cards">
          {Object.entries(projects).map(([name, data], index) => (
            <div
              key={index}
              className={`card ${
                name === "flasky" ? "blue" : "green"
              }`}
            >
              {/* Header */}
              <div className="card-header">
                <h2>{name}</h2>
              </div>

              {/* Description */}
              <p className="desc">{data?.description}</p>

              {/* Technologies */}
              <div className="badges">
                {(Array.isArray(data?.technologies) ? data.technologies : []).map((tech, i) => (
                
                  <span key={i} className="badge">
                    {tech}
                  </span>
                ))}
              </div>

              {/* Buttons */}
              <button
                className="chat-btn"
                onClick={() =>
                  setProject({
                    name,
                    description: data?.description,
                    technologies: data?.technologies,
                    action: "chat",
                  })
                }
              >
                Explorer le projet avec l'IA
              </button>

              <button
                className="learn-btn"
                onClick={() =>
                  setProject({
                    ...data,
                    name,
                    action: "learn",
                  })
                }
              >
                Parcours d'apprentissage
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Popup */}
{showForm && (
  <div className="modal-overlay">
    <AddProjectModal
      close={() => setShowForm(false)}
      refreshProjects={loadProjects}
    />
  </div>
)}
    </div>
  );
}

export default ProjectSelector;