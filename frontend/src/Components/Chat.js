import { useState, useRef, useEffect } from "react";
import "./Chat.css";
import Sidebar from "./Sidebar";
import ReactMarkdown from "react-markdown";

function Chat({
  project,
  setProject,
  conversations,
  setConversations,
  currentChatId,
  setCurrentChatId,
  handleNewChat,
  addMessage,
  
}) {
  const [question, setQuestion] = useState("");
  const messagesEndRef = useRef(null);

  const currentChat = conversations.find(
    (chat) => chat.id === currentChatId
  );

  const messages = currentChat ? currentChat.messages : [];

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleAsk = async () => {
    if (!question) return;

    let chatId = currentChatId;

    // 🔥 créer chat au 1er message
    if (!chatId) {
      const title =
        question.length > 30
          ? question.slice(0, 30) + "..."
          : question;

      const res = await fetch("http://127.0.0.1:5000/chats", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          project,
          title
        })
      });

      const data = await res.json();
      chatId = data.id;

      const newChat = {
        id: chatId,
        title,
        messages: [],
        pinned: false
      };

      setConversations((prev) => [...prev, newChat]);
      setCurrentChatId(chatId);
    }

    // ✅ message user
    const userMsg = { role: "user", content: question };
    await addMessage(chatId, userMsg);

    setQuestion("");

    // 🔥 appel API
    const res = await fetch("http://127.0.0.1:5000/ask", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ question, project,chat_id: chatId })
    });

    const reader = res.body.getReader();
    const decoder = new TextDecoder("utf-8");

    let botText = "";

    // ✅ message assistant vide
    setConversations((prev) =>
      prev.map((chat) => {
        if (chat.id !== chatId) return chat;
        return {
          ...chat,
          messages: [...chat.messages, { role: "assistant", content: "" }]
        };
      })
    );

    // 🔥 streaming
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      const chunk = decoder.decode(value);
      botText += chunk;

      setConversations((prev) =>
        prev.map((chat) => {
          if (chat.id !== chatId) return chat;

          const updatedMessages = [...chat.messages];
          updatedMessages[updatedMessages.length - 1].content = botText;

          return { ...chat, messages: updatedMessages };
        })
      );
    }

    // ✅ sauvegarde assistant
    await fetch("http://127.0.0.1:5000/messages", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        chat_id: chatId,
        role: "assistant",
        content: botText
      })
    });
  };

  return (
    <div className="app-container">
      <Sidebar
        conversations={conversations}
        setCurrentChatId={setCurrentChatId}
        handleNewChat={handleNewChat}
        currentChatId={currentChatId}
        setConversations={setConversations}
      />

      <div className="chat-wrapper">
        {/* Header */}
        <div className="chat-header">
          <button className="back-btn" onClick={() => setProject("")}>
            ⬅ Retour
          </button>
          <h2>{project}</h2>
        </div>

        {/* Messages */}
        <div className="chat-content">
  {messages.length === 0 ? (
    <div className="empty-state">
      <h1>Quel est le programme aujourd’hui ?</h1>

      <div className="input-placeholder">
        <span>+</span>
        <input
          type="text"
          placeholder="Poser une question"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleAsk()}
        />
      </div>
    </div>
  ) : (
    <>
      {messages.map((msg, i) => (
        <div key={i} className={`message ${msg.role}`}>
          <ReactMarkdown>{msg.content}</ReactMarkdown>
        </div>
      ))}
      <div ref={messagesEndRef} />
    </>
  )}
</div>

        {/* Input */}
        {messages.length > 0 && (
            <div className="chat-input">
              <input
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="Pose ta question..."
                onKeyDown={(e) => e.key === "Enter" && handleAsk()}
              />
              <button onClick={handleAsk}>➤</button>
            </div>
          )}
      </div>
    </div>
  );
}

export default Chat;