import { useState } from "react";
import "./Chat.css";

function Chat({ project, setProject }) {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);

  const handleAsk = async () => {
  if (!question) return;

  const userMsg = { role: "user", content: question };
  setMessages((prev) => [...prev, userMsg]);

  setQuestion("");

  const res = await fetch("http://127.0.0.1:5000/ask", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ question, project }),
  });

  const reader = res.body.getReader();
  const decoder = new TextDecoder("utf-8");

  let botText = "";

  // ajouter message vide pour bot
  setMessages((prev) => [...prev, { role: "assistant", content: "" }]);

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    const chunk = decoder.decode(value);
    botText += chunk;

    // 🔥 update progressif
    setMessages((prev) => {
      const updated = [...prev];
      updated[updated.length - 1].content = botText;
      return updated;
    });
  }
};

  return (
    <div className="chat-wrapper">

      {/* Header */}
      <div className="chat-header">
        <h2>{project}</h2>
        <button onClick={() => setProject("")}>← Retour</button>
      </div>

      {/* Messages */}
      <div className="chat-content">
        {messages.map((msg, i) => (
          <div
            key={i}
            className={`message ${msg.role === "user" ? "user" : "assistant"}`}
          >
            {msg.content}
          </div>
        ))}
      </div>

      {/* Input */}
      <div className="chat-input">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Message AI..."
          onKeyDown={(e) => e.key === "Enter" && handleAsk()}
        />
        <button onClick={handleAsk}>➤</button>
      </div>

    </div>
  );
}

export default Chat;