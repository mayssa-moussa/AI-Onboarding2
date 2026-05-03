import { useState } from "react";
import "./ProfileForm.css";

// images
import userIcon from "../assets/user.png";
import rocketIcon from "../assets/rocket.png";
import backIcon from "../assets/back.png";

function ProfileForm({ project, user, onNext, onBack }) {
  const [techLevels, setTechLevels] = useState({});

  const handleChange = (tech, level) => {
    setTechLevels({
      ...techLevels,
      [tech]: level
    });
  };

  const handleSubmit = async () => {
    const res = await fetch("http://127.0.0.1:5000/generate-path", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        user_id: user.user_id,
        project: project.name,
        technologies: techLevels
      })
    });

    const data = await res.json();
    onNext(data.learning_path);
  };

  return (
    <div className="modern-container">
      <div className="modern-card">

        {/* HEADER */}
        <div className="header">
          <img src={userIcon} alt="user" className="avatar" />
          <h1>Ton niveau</h1>
          <span className="project-badge">{project.name}</span>
          <p className="subtitle">
            Sélectionne ton niveau actuel dans chaque technologie
          </p>
        </div>

        {/* TECHNOLOGIES */}
        <div className="tech-list">
          {project.technologies.map((tech, i) => (
            <div key={i} className="tech-card">
              <div>
                <h3>{tech}</h3>
                <p className="tech-desc">Technologie</p>
              </div>

              <select onChange={(e) => handleChange(tech, e.target.value)}>
                <option value="">Choisir</option>
                <option value="Débutant">Débutant</option>
                <option value="Junior">Junior</option>
                <option value="Intermédiaire">Intermédiaire</option>
                <option value="Senior">Senior</option>
              </select>
            </div>
          ))}
        </div>

        {/* BUTTONS */}
        <div className="actions">
          <button className="generate-btn" onClick={handleSubmit}>
            <img src={rocketIcon} alt="generate" className="btn-icon" />
            Générer plan
          </button>

          <button className="back-btn" onClick={onBack}>
            <img src={backIcon} alt="back" className="btn-icon" />
            Retour
          </button>
        </div>

      </div>
    </div>
  );
}

export default ProfileForm;