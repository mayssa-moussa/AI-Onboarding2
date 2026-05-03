import { useState, useEffect } from "react";
import {
  BrowserRouter,
  Routes,
  Route
} from "react-router-dom";

import ProjectSelector from "./Components/ProjectSelector";
import Chat from "./Components/Chat";
import Login from "./Components/Login";
import ProfileForm from "./Components/ProfileForm";
import LearningPage from "./Components/LearningPage";
import ModulesInteractifs from "./Components/ModulesInteractifs";


import ResetPassword from "./Components/ResetPassword";

function MainApp() {
  // AUTH
  const [user, setUser] = useState(null);

  // PROJECT
  const [project, setProject] = useState(null);

  // FLOW
  const [step, setStep] = useState("project");

  // LEARNING
  const [learningPath, setLearningPath] = useState("");

  // CHAT
  const [conversations, setConversations] = useState([]);
  const [currentChatId, setCurrentChatId] = useState(null);

  // localStorage
  useEffect(() => {
    const savedUser = localStorage.getItem("user");

    if (savedUser) {
      setUser(JSON.parse(savedUser));
    }
  }, []);

  // charger chats
  useEffect(() => {
    if (!project) return;

    fetch(`http://127.0.0.1:5000/chats/${project.name}`)
      .then((res) => res.json())
      .then((data) => {
        const formatted = data.map((chat) => ({
          id: chat.id,
          title: chat.title || "New Chat",
          pinned: Boolean(chat.pinned),
          messages: chat.messages || []
        }));

        setConversations(formatted);
        setCurrentChatId(
          formatted.length > 0 ? formatted[0].id : null
        );
      });
  }, [project]);

  const handleNewChat = () => {
    setCurrentChatId(null);
  };

  const addMessage = async (chatId, message) => {
    setConversations((prev) =>
      prev.map((chat) => {
        if (chat.id !== chatId) return chat;

        return {
          ...chat,
          messages: [...chat.messages, message]
        };
      })
    );

    await fetch("http://127.0.0.1:5000/messages", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        chat_id: chatId,
        role: message.role,
        content: message.content
      })
    });
  };

  const logout = () => {
    localStorage.removeItem("user");
    setUser(null);
    setProject(null);
    setStep("project");
    setConversations([]);
    setCurrentChatId(null);
    setLearningPath("");
  };

  // LOGIN
  if (!user) {
    return <Login setUser={setUser} />;
  }

  // PROJECT
  if (!project) {
    return (
      <ProjectSelector
        setProject={(proj) => {
          setProject(proj);

          if (proj.action === "learn") {
            setStep("profile");
          } else {
            setStep("chat");
          }
        }}
        logout={logout}
      />
    );
  }

  // PROFILE
  if (step === "profile") {
    return (
      <ProfileForm
        project={project}
        user={user}
        onNext={(path) => {
          setLearningPath(path);
          setStep("learning");
        }}
        onBack={() => {
          setProject(null);
          setStep("project");
        }}
      />
    );
  }

  // LEARNING
  if (step === "learning") {
    return (
      <LearningPage
        path={learningPath}
        user={user}
        project={project}
        onSkip={() => setStep("chat")}
        onContinue={() => setStep("chat")}
      />
    );
  }

  // CHAT
  return (
    <Chat
      project={project.name}
      setProject={() => {
        setProject(null);
        setStep("project");
      }}
      conversations={conversations}
      setConversations={setConversations}
      currentChatId={currentChatId}
      setCurrentChatId={setCurrentChatId}
      handleNewChat={handleNewChat}
      addMessage={addMessage}
      logout={logout}
    />
  );
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<MainApp />} />
        <Route
          path="/reset-password/:token"
          element={<ResetPassword />}
        />
       <Route path="/modules" element={<ModulesInteractifs />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
