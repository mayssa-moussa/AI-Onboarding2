import { useEffect, useState } from "react";
import "./ProjectSelector.css";

function ProjectSelector({ setProject }) {
  const [projects, setProjects] = useState({});

  useEffect(() => {
    fetch("http://127.0.0.1:5000/projects")
      .then((res) => res.json())
      .then((data) => setProjects(data))
      .catch((err) => console.error(err));
  }, []);

  // 🔥 badges par projet (tu peux adapter)
  const techMap = {
    flasky: ["Python", "Flask", "REST"],
    "spring-petclinic": ["Java", "Spring", "MVC"],
  };

  return (
    <div className="layout">
      {/* Sidebar */}
      <div className="sidebar">
        <h2 className="logo"> AI Onboarding</h2>
        <p className="menu active">AI Assistant</p>
      </div>

      {/* Main */}
      <div className="main">
        <h1 className="title">Modules disponibles</h1>

        <div className="cards">
          {Object.entries(projects).map(([name, desc], index) => (
            <div
              key={index}
              className={`card ${name === "flasky" ? "blue" : "green"}`}
            >
              {/* Header */}
              <div className="card-header">
                
                <h2>{name}</h2>
              </div>

              {/* Description */}
              <p className="desc">{desc}</p>

              {/* 🔥 Tech badges */}
              <div className="badges">
                {techMap[name]?.map((tech, i) => (
                  <span key={i} className="badge">
                    {tech}
                  </span>
                ))}
              </div>

              {/* Button */}
              <button
                className="chat-btn"
                onClick={() => setProject(name)}
              >
                💬 Chat about this project
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default ProjectSelector;