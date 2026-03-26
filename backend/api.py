from flask import Flask, request, jsonify
from flask_cors import CORS
from chatbot import ask_question
from langdetect import detect
from chatbot import db
from flask import Response
import time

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
    project = data.get("project")

    def generate():
        result = ask_question(question, "fr", project)
        answer = result["answer"]

        # 🔥 envoyer caractère par caractère
        for char in answer:
            yield char
            time.sleep(0.01)  # vitesse

    return Response(generate(), content_type="text/plain")


@app.route("/projects", methods=["GET"])
def get_projects():
    docs = db.get()

    projects = {}

    for meta in docs["metadatas"]:
        name = meta.get("project")

        if name and name not in projects:
            projects[name] = meta.get(
                "description",
                "Projet sans description"
            )

    return jsonify(projects)


if __name__ == "__main__":
    app.run(debug=True)
