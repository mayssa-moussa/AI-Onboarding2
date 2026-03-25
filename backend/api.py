from flask import Flask, request, jsonify
from flask_cors import CORS
from chatbot import ask_question
from langdetect import detect
from chatbot import db

app = Flask(__name__)

# autoriser React
CORS(app)

def detect_language(text):
    try:
        return detect(text)
    except:
        return "fr"

@app.route("/ask", methods=["POST"])
def ask():
    data = request.json

    question = data.get("question")
    project = data.get("project")  # 🔥 important

    lang = detect_language(question)
    print("Langue détectée :", lang)
    print("Projet :", project)

    result = ask_question(question, lang, project)

    return jsonify({
        "answer": result["answer"],
        "sources": result["sources"]
    })

@app.route("/projects", methods=["GET"])
def get_projects():
    # récupérer toutes les métadonnées
    docs = db.get()

    projects = set()

    for meta in docs["metadatas"]:
        if "project" in meta:
            projects.add(meta["project"])

    return jsonify(list(projects))


if __name__ == "__main__":
    app.run(debug=True)
