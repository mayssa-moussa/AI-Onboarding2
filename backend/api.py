from flask_cors import CORS
from chatbot import ask_question
from langdetect import detect
from chatbot import db
from flask import Flask, Response, jsonify, request
import time

import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
import json


from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer

import os
import shutil
import subprocess
import sys
from werkzeug.utils import secure_filename

app = Flask(__name__)


app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USERNAME"] = "eya.makhlouf.isic@gmail.com"
app.config["MAIL_PASSWORD"] = "qdesupyllmyibkxk"

mail = Mail(app)

serializer = URLSafeTimedSerializer("SECRET_KEY")

database = mysql.connector.connect(
    host="localhost",
    user="root",
    password="0000",
    database="onboarding"
)

cursor = database.cursor(dictionary=True)
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))

sys.path.append(PROJECT_ROOT)
# autoriser React
CORS(app)

def detect_language(text):
    try:
        return detect(text)
    except:
        return "fr"


#classe les technologies en 3 catégories pour personnaliser le plan
def analyze_profile(tech_levels):
    weak = []
    medium = []
    strong = []

    for tech, level in tech_levels.items():
        if level in ["none", "junior"]:
            weak.append(tech)
        elif level == "intermediate":
            medium.append(tech)
        else:
            strong.append(tech)

    return weak, medium, strong
@app.route("/ask", methods=["POST"])
def ask():
    data = request.json
    question = data.get("question")
    project = data.get("project")
    chat_id = data.get("chat_id")  # =%

    def generate():
        try:
            result = ask_question(question, "fr", project, chat_id, database)
            answer = result["answer"]

            for char in answer:
                yield char
                time.sleep(0.01)

        except Exception as e:
            
            yield f"\n[ERROR] {str(e)}"

    return Response(generate(), content_type="text/plain")


@app.route("/projects", methods=["GET"])
def get_projects():
    docs = db.get()

    projects = {}

    for meta in docs["metadatas"]:
        name = meta.get("project")

        if not name:
            continue

        # 🔥 récupérer technologies proprement
        techs = meta.get("technologies", [])

        # ⚠️ si c'est une string → convertir en liste
        if isinstance(techs, str):
            try:
                techs = json.loads(techs)
            except:
                techs = []

        # 🔥 ajouter projet s'il n'existe pas encore
        if name not in projects:
            projects[name] = {
                "description": meta.get("description", ""),
                "technologies": techs
            }

    return jsonify(projects)


@app.route("/chats/<project>", methods=["GET"])
def get_chats(project):
    cursor.execute("SELECT * FROM chats WHERE project=%s", (project,))
    chats = cursor.fetchall()

    for chat in chats:
        cursor.execute("SELECT * FROM messages WHERE chat_id=%s", (chat["id"],))
        chat["messages"] = cursor.fetchall()

    return jsonify(chats)

@app.route("/chats", methods=["POST"])
def create_chat():
    data = request.json

    cursor.execute(
    "INSERT INTO chats (project, title) VALUES (%s, %s)",
    (data["project"], data["title"])
)
    database.commit()

    chat_id = cursor.lastrowid

    return jsonify({"id": chat_id})

@app.route("/messages", methods=["POST"])
def add_message():
    data = request.json

    cursor.execute(
        "INSERT INTO messages (chat_id, role, content) VALUES (%s, %s, %s)",
        (data["chat_id"], data["role"], data["content"])
    )
    database.commit()

    return jsonify({"status": "ok"})


@app.route("/chats/<int:id>", methods=["PUT"])
def update_chat(id):
    data = request.json

    cursor.execute(
        "UPDATE chats SET title=%s, pinned=%s WHERE id=%s",
        (data["title"], data["pinned"], id)
    )
    database.commit()

    return jsonify({"status": "updated"})

@app.route("/chats/<int:id>", methods=["DELETE"])
def delete_chat(id):
    cursor.execute("DELETE FROM chats WHERE id=%s", (id,))
    database.commit()

    return jsonify({"status": "deleted"})

@app.route("/register", methods=["POST"])
def register():
    data = request.json

    hashed_password = generate_password_hash(data["password"])

    try:
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (data["name"], data["email"], hashed_password)
        )
        database.commit()

        return jsonify({"message": "User created"})
    
    except:
        return jsonify({"error": "Email already exists"}), 400
    

@app.route("/login", methods=["POST"])
def login():
    data = request.json

    cursor.execute("SELECT * FROM users WHERE email=%s", (data["email"],))
    user = cursor.fetchone()

    if user and check_password_hash(user["password"], data["password"]):
        return jsonify({
            "user_id": user["id"],
            "name": user["name"]
        })

    return jsonify({"error": "Invalid credentials"}), 401

import json
import hashlib
from flask import request, jsonify

@app.route("/generate-path", methods=["POST"])
def generate_path():
    # ==============================
    # 1. Récupération des données
    # ==============================
    data = request.json

    user_id = data["user_id"]
    project = data["project"]
    tech_levels = data["technologies"]

    cursor = database.cursor()

    # ==============================
    # 2. Normalisation des technologies
    # ==============================
    # On trie les clés pour garantir un ordre stable
    tech_levels_sorted = dict(sorted(tech_levels.items()))

    # Conversion en JSON stable (sans espaces inutiles)
    tech_json = json.dumps(
        tech_levels_sorted,
        separators=(',', ':'),
        sort_keys=True
    )

    # ==============================
    # 3. Création du hash (clé unique)
    # ==============================
    tech_hash = hashlib.sha256(tech_json.encode()).hexdigest()

    # ==============================
    # 4. Vérifier si le parcours existe POUR CE USER
    # ==============================
    cursor.execute("""
        SELECT content FROM learning_paths
        WHERE user_id = %s AND project = %s AND tech_hash = %s
    """, (user_id, project, tech_hash))

    existing_user = cursor.fetchone()

    # 👉 Si trouvé → on retourne مباشرة sans générer
    if existing_user:
        return jsonify({
            "learning_path": existing_user[0],
            "source": "user_database"
        })

    # ==============================
    # 5. Vérifier si un autre user a déjà ce parcours
    # ==============================
    cursor.execute("""
        SELECT content FROM learning_paths
        WHERE project = %s AND tech_hash = %s
        LIMIT 1
    """, (project, tech_hash))

    existing_global = cursor.fetchone()

    if existing_global:
        path = existing_global[0]

        # 👉 On copie le parcours pour ce user
        cursor.execute("""
            INSERT INTO learning_paths (user_id, project, content, technologies, tech_hash)
            VALUES (%s, %s, %s, %s, %s)
        """, (user_id, project, path, tech_json, tech_hash))

        database.commit()

        return jsonify({
            "learning_path": path,
            "source": "copied_from_other_user"
        })

    # ==============================
    # 6. Analyse du profil utilisateur
    # ==============================
    weak, medium, strong = analyze_profile(tech_levels)

    # ==============================
    # 7. Construction du prompt LLM
    # ==============================
    prompt = f"""
    Génère un plan d’apprentissage structuré pour un développeur.

    Projet: {project}

    Niveau utilisateur:
    - Faible: {weak}
    - Moyen: {medium}
    - Fort: {strong}

    Le plan doit contenir:
    - étapes d'apprentissage
    - ressources (docs)
    - exercices pratiques
    - mini-projets (tickets simples)
    """

    # ==============================
    # 8. Génération via LLM
    # ==============================
    result = ask_question(prompt, "fr", project, None, database)
    path = result["answer"]

    # ==============================
    # 9. Sauvegarde en base
    # ==============================
    cursor.execute("""
        INSERT INTO learning_paths (
            user_id,
            project,
            content,
            technologies,
            tech_hash
        )
        VALUES (%s, %s, %s, %s, %s)
    """, (user_id, project, path, tech_json, tech_hash))

    database.commit()

    # ==============================
    # 10. Réponse API
    # ==============================
    return jsonify({
        "learning_path": path,
        "source": "generated"
    })

@app.route("/update-learning-status", methods=["POST"])
def update_status():
    data = request.json

    cursor.execute(
        "UPDATE learning_paths SET status=%s WHERE user_id=%s AND project=%s",
        (data["status"], data["user_id"], data["project"])
    )
    database.commit()

    return jsonify({"message": "updated"})




@app.route("/forgot-password", methods=["POST"])
def forgot_password():
    data = request.json
    email = data["email"]

    cursor.execute(
        "SELECT * FROM users WHERE email=%s",
        (email,)
    )

    user = cursor.fetchone()

    if not user:
        return jsonify({
            "message": "Aucun compte trouvé"
        }), 404

    token = serializer.dumps(email, salt="reset")

    link = f"http://localhost:3000/reset-password/{token}"

    msg = Message(
        "Réinitialisation mot de passe",
        sender="eya.makhlouf.isic@gmail.com",
        recipients=[email]
    )

    msg.body = f"""
Bonjour,

Clique sur ce lien :

{link}

Lien valide 30 minutes.
"""

    mail.send(msg)

    return jsonify({
        "message": "Email envoyé"
    })




@app.route("/reset-password/<token>", methods=["POST"])
def reset_password(token):
    try:
        email = serializer.loads(
            token,
            salt="reset",
            max_age=1800
        )
    except:
        return jsonify({
            "message": "Lien expiré"
        }), 400

    data = request.json
    password = generate_password_hash(data["password"])

    cursor.execute(
        "UPDATE users SET password=%s WHERE email=%s",
        (password, email)
    )

    database.commit()

    return jsonify({
        "message": "Mot de passe changé"
    })

import os
import shutil
import subprocess
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)

KNOWLEDGE_BASE = os.path.join(PROJECT_ROOT, "knowledge_base")
LOAD_SCRIPT = os.path.join(PROJECT_ROOT, "scripts", "load_data.py")


@app.route("/add-project", methods=["POST"])
def add_project():
    name = request.form.get("name")
    description = request.form.get("description")
    

    technologies = request.form.get("technologies")

    try:
        technologies = json.loads(technologies)
    except:
        technologies = []
    
    file = request.files.get("file")

    # créer dossier projet
    project_path = os.path.join("../knowledge_base", name)
    os.makedirs(project_path, exist_ok=True)

    # sauvegarder zip
    zip_path = os.path.join(project_path, file.filename)
    file.save(zip_path)

    # extraction
    import zipfile
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(project_path)

    os.remove(zip_path)

    # ingestion
    from scripts.load_data import ingest_single_project  # type: ignore
    ingest_single_project(name, description, technologies)

    # 🔥 VERIFICATION CHROMA
    docs = db.get()

    project_chunks = [
        m for m in docs["metadatas"]
        if m.get("project") == name
    ]

    print("===================================")
    print("📦 PROJET AJOUTÉ :", name)
    print("📊 TOTAL CHUNKS DB :", len(docs["documents"]))
    print("📁 CHUNKS DU PROJET :", len(project_chunks))
    print("===================================")

    return jsonify({
        "message": "Projet ajouté",
        "total_chunks_db": len(docs["documents"]),
        "project_chunks": len(project_chunks)
    })


if __name__ == "__main__":
    app.run(debug=True,use_reloader=False)
