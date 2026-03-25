import { useState } from "react";
import Message from "./Message";
import Sources from "./Sources";

function Chat({ project, setProject }) {
  const [question, setQuestion] = useState("");
  const [response, setResponse] = useState("");
  const [sources, setSources] = useState([]);

  const handleAsk = async () => {
    const res = await fetch("http://127.0.0.1:5000/ask", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ question, project }),
    });

    const data = await res.json();

    setResponse(data.answer);
    setSources(data.sources || []);
  };

  return (
    <div style={styles.container}>
      <h2>📌 Projet : {project}</h2>

      <div>
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Pose ta question..."
          style={styles.input}
        />
        <button onClick={handleAsk} style={styles.btn}>
          Envoyer
        </button>
      </div>

      <Message text={response} />
      <Sources sources={sources} />

      <button onClick={() => setProject("")} style={styles.back}>
        🔙 Changer projet
      </button>
    </div>
  );
}

const styles = {
  container: {
    padding: "20px",
  },
  input: {
    padding: "10px",
    width: "300px",
    borderRadius: "8px",
  },
  btn: {
    marginLeft: "10px",
    padding: "10px",
    borderRadius: "8px",
    background: "#007bff",
    color: "white",
    border: "none",
  },
  back: {
    marginTop: "20px",
  },
};

export default Chat;