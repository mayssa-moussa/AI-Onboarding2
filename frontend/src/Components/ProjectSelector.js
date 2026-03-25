import { useEffect, useState } from "react";

function ProjectSelector({ setProject }) {
  const [projects, setProjects] = useState([]);

  // 🔥 récupérer projets depuis backend
  useEffect(() => {
    fetch("http://127.0.0.1:5000/projects")
      .then((res) => res.json())
      .then((data) => setProjects(data))
      .catch((err) => console.error(err));
  }, []);

  return (
    <div style={styles.container}>
      <h1>🤖 AI Onboarding Assistant</h1>
      <h3>Choisir un projet</h3>

      <div style={styles.buttons}>
        {projects.map((proj, index) => (
          <button
            key={index}
            style={styles.btn}
            onClick={() => setProject(proj)}
          >
            📁 {proj}
          </button>
        ))}
      </div>
    </div>
  );
}

const styles = {
  container: {
    textAlign: "center",
    marginTop: "100px",
  },
  buttons: {
    marginTop: "20px",
  },
  btn: {
    padding: "12px 20px",
    margin: "10px",
    borderRadius: "10px",
    border: "none",
    background: "#4CAF50",
    color: "white",
    cursor: "pointer",
    fontSize: "16px",
  },
};

export default ProjectSelector;