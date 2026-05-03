import { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import "./ResetPassword.css";
function ResetPassword() {
  const { token } = useParams();
  const navigate = useNavigate();

  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");

  const resetPassword = async () => {
    if (!password || !confirm) {
      alert("Veuillez remplir tous les champs");
      return;
    }

    if (password !== confirm) {
      alert("Les mots de passe ne correspondent pas");
      return;
    }

    const res = await fetch(
      `http://127.0.0.1:5000/reset-password/${token}`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ password })
      }
    );

    const data = await res.json();

    if (res.ok) {
      alert("Mot de passe modifié avec succès");

      // =% redirection vers login
      navigate("/");
    } else {
      alert(data.error || data.message);
    }
  };

  return (
    <div className="reset-container">
      <h1>Réinitialiser mot de passe</h1>

      <input
        type="password"
        placeholder="Nouveau mot de passe"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
      />

      <input
        type="password"
        placeholder="Confirmer mot de passe"
        value={confirm}
        onChange={(e) => setConfirm(e.target.value)}
      />

      <button onClick={resetPassword}>
        Modifier mot de passe
      </button>
    </div>
  );
}

export default ResetPassword;