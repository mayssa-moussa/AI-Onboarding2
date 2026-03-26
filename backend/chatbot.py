from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.chains import RetrievalQA
from langchain_community.llms import Ollama
from langchain.prompts import PromptTemplate

# -----------------------------
# 1. Embeddings
# -----------------------------
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# -----------------------------
# 2. Charger la base vectorielle
# -----------------------------
db = Chroma(
    persist_directory="../db",
    embedding_function=embeddings
)

# -----------------------------
# 3. LLM (Ollama - Llama3)
# -----------------------------
llm = Ollama(model="llama3")

# -----------------------------
# 4. Prompt dynamique avec langue
# -----------------------------
def build_prompt(lang):
    template = f"""
Tu es un assistant IA pour aider les développeurs.

IMPORTANT :
- Réponds STRICTEMENT dans la langue suivante : {lang}
- Ne change jamais de langue

Contexte:
{{context}}

Question:
{{question}}

Réponse:
"""
    return PromptTemplate(
        template=template,
        input_variables=["context", "question"]
    )

# -----------------------------
# 5. Fonction principale RAG (🔥 AVEC PROJET)
# -----------------------------
def ask_question(query, lang, project):

    # 🔥 retriever filtré par projet
    retriever = db.as_retriever(
        search_kwargs={
            "k": 3,
            "filter": {"project": project}
        }
    )

    prompt = build_prompt(lang)

    qa = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        chain_type="stuff",
        chain_type_kwargs={"prompt": prompt},
        return_source_documents=True
    )

    response = qa.invoke({"query": query})

    answer = response["result"]
    sources = response["source_documents"]

    # 🔥 formater sources avec projet
    formatted_sources = []
    
    for doc in sources:
        source = doc.metadata.get("source", "Unknown")
        proj = doc.metadata.get("project", "Unknown")
        formatted_sources.append(f"[{proj}] {source}")

    return {
        "answer": answer,
        "sources": formatted_sources
    }