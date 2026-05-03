from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.llms import Ollama
from langchain.prompts import PromptTemplate
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory


embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


#  Charger la base vectorielle deja créée

db = Chroma(
    persist_directory="../db",
    embedding_function=embeddings,
    collection_name="projects_kb"   # ⭐ AJOUT IMPORTANT
)

# Charger le modèle de langage Ollama pour générer les réponses à partir des documents récupérés
llm = Ollama(model="llama3")

#prompt pour guider le modèle de langage dans la génération de réponses pertinentes 
# et adaptées à la question posée par l'utilisateur.
def build_prompt(lang):
    template = f"""
Tu es un assistant IA expert pour aider les développeurs.

IMPORTANT :
-Utilise l'historique pour comprendre le contexte
- Réponds STRICTEMENT en {lang}
- Ne change jamais de langue
- Ne jamais inventer d'informations
- Si la réponse n'est pas dans le contexte :
  dis "Je n'ai pas assez d'informations dans le contexte"

---

RÈGLES STRICTES DE FORMAT (OBLIGATOIRE) :
- Réponds uniquement en Markdown
- Utilise des titres (##)
- Fais des paragraphes courts (max 3 lignes)
- Ne jamais écrire un seul bloc de texte long
- Sépare toujours les sections avec des espaces

CODE :
- Tout code DOIT être dans des blocs ```langage
- Ne jamais mettre de code inline
- Toujours expliquer avant le code

STYLE :
- Réponse claire et directe
- Évite les phrases comme "dans votre projet..."
- Va à l’essentiel
- Donne des exemples concrets

---

Historique de conversation:
{{chat_history}}

Contexte:
{{context}}

Question:
{{question}}

Réponse structurée :
"""
    return PromptTemplate(
        template=template,
        input_variables=["context", "question", "chat_history"]
    )


#fonction pour récupérer l’historique depuis MySQL
def load_history_from_db(chat_id, database):
    cursor = database.cursor(dictionary=True)

    cursor.execute(
        "SELECT role, content FROM messages WHERE chat_id=%s ORDER BY id ASC",
        (chat_id,)
    )

    messages = cursor.fetchall()

    history = ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True,
        output_key="answer" 
    )

    for msg in messages:
        if msg["role"] == "user":
            history.chat_memory.add_user_message(msg["content"])
        else:
            history.chat_memory.add_ai_message(msg["content"])

    return history


#fonction pour poser une question à l'IA en spécifiant la langue et le projet concerné
def ask_question(query, lang, project, chat_id, database):

    #Charger la mémoire
    memory = load_history_from_db(chat_id, database)

    #filtrer les documents par projet dans le retriever
    retriever = db.as_retriever(#retriever pour chercher dans la base vectorielle
        search_type="mmr",#le search_type est par défaut "similarity"
        #Principe : prend les documents les plus proches du vecteur de la question(documents souvent redondants)
        #mmr :équilibre entre pertinence et diversité
        search_kwargs={
            "lambda_mult": 0.7,#curseur entre pertinence et diversité 
            #(plus sa valeur est proche de 1 plus L’IA privilégie la similarité)
            "k": 5,#5 c'est le nombre de documents à récupérer
            "filter": {"project": project}
        }
    )

    prompt = build_prompt(lang)#construire le prompt avec la langue spécifiée

    #création de la chaîne de question-réponse qui combine le modèle de langage et le retriever
    qa = ConversationalRetrievalChain.from_llm(
        llm=llm,#modèle de langage pour générer les réponses
        retriever=retriever,
        memory=memory,
        return_source_documents=True,
        combine_docs_chain_kwargs={"prompt": prompt},
         output_key="answer"  #LangChain doit savoir quoi stocker dans la mémoire
        
        #verbose=True #sert à afficher des logs détaillés pendant l’exécution de la chaîne.
    )
    
   

    response = qa.invoke({"question": query})#poser la question à l'IA 

    answer = response["answer"]#récupérer la réponse générée par l'IA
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