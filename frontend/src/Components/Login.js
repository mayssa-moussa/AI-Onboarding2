import { useState } from "react";
import "./Login.css";

import mail from "../assets/email.png";
import illustration from "../assets/illustration.png";
import secureIcon from "../assets/secure.png";
import aiIcon from "../assets/ai.png";
import rocket from "../assets/rocket.png";
import ecrire from "../assets/ecrire.png";

function Login({ setUser }) {
  const [isRegister, setIsRegister] = useState(false);

  const [form, setForm] = useState({
    name: "",
    email: "",
    password: ""
  });

  // =========================
  // LOGIN / REGISTER
  // =========================
  const handleSubmit = async () => {
    const url = isRegister
      ? "http://127.0.0.1:5000/register"
      : "http://127.0.0.1:5000/login";

    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(form)
    });

    const data = await res.json();

    if (res.ok) {
      if (!isRegister) {
        localStorage.setItem("user", JSON.stringify(data));
        setUser(data);
      } else {
        alert("Compte créé avec succès !");
        setIsRegister(false);

        // reset form après register
        setForm({
          name: "",
          email: "",
          password: ""
        });
      }
    } else {
      alert(data.error || data.message);
    }
  };

  // =========================
  // FORGOT PASSWORD
  // =========================
  const forgotPassword = async () => {
    if (!form.email.trim()) {
      alert("Veuillez entrer votre email");
      return;
    }

    const res = await fetch("http://127.0.0.1:5000/forgot-password", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: form.email })
    });

    const data = await res.json();
    alert(data.message || data.error);
  };

  return (
    <div className="login-container">

      <div className="login-card">

        {/* LEFT */}
        <div className="login-left">
          <img src={illustration} alt="illustration" />
        </div>

        {/* RIGHT */}
        <div className="login-right">

          <div className="header-block">
            <h1>
              <span className="blue">KM</span> Intelligent Platform
            </h1>
            <p className="subtitle">
              AI Onboarding des développeurs
            </p>
          </div>

          <div className="divider" />

          <div className="login-title-block">
            <h3>
              {isRegister ? "Créer un compte" : "Connexion"}
            </h3>
            <p className="small-text">
              Accédez à votre espace d'apprentissage intelligent
            </p>
          </div>

          {/* NAME (REGISTER ONLY) */}
{isRegister && (
  <div className="input-box">
    <img src={ecrire} alt="name" />
    <input
      type="text"
      placeholder="Nom complet"
      value={form.name}
      onChange={(e) =>
        setForm({ ...form, name: e.target.value })
      }
    />
  </div>
)}
          {/* EMAIL */}
          <div className="input-box">
            <img src={mail} />
            <input
              type="email"
              placeholder="Email"
              value={form.email}
              onChange={(e) =>
                setForm({ ...form, email: e.target.value })
              }
            />
          </div>

          {/* PASSWORD */}
          <div className="input-box">
            <img src={secureIcon} />
            <input
              type="password"
              placeholder="Mot de passe"
              value={form.password}
              onChange={(e) =>
                setForm({ ...form, password: e.target.value })
              }
            />
          </div>

          {/* BUTTON */}
          <button onClick={handleSubmit}>
            {isRegister ? "Créer compte" : "Se connecter"}
          </button>

          {/* LINKS */}
          <div className="links">

            {!isRegister && (
              <p className="forgot" onClick={forgotPassword}>
                Mot de passe oublié ?
              </p>
            )}

            <div className="links-divider" />

            <p className="signup">
              
              {isRegister ? "Déjà un compte ?" : "Nouveau ici ?"}
              <span onClick={() => setIsRegister(!isRegister)}>
                {" "}
                {isRegister ? "Connexion" : "Créer un compte"}
              </span>
            </p>

          </div>

        </div>
      </div>

      {/* FEATURES */}
      <div className="features">

        <div className="feature-item">
          <img src={secureIcon} alt="secure" />
          <div>
            <strong>Sécurisé</strong>
            <p>Vos données sont protégées</p>
          </div>
        </div>

        <div className="feature-item">
          <img src={aiIcon} alt="ai" />
          <div>
            <strong>IA intelligente</strong>
            <p>Apprentissage personnalisé</p>
          </div>
        </div>

        <div className="feature-item">
          <img src={rocket} alt="rocket" />
          <div>
            <strong>Onboarding accéléré</strong>
            <p>Intégrez-vous plus vite</p>
          </div>
        </div>

      </div>

    </div>
  );
}

export default Login;