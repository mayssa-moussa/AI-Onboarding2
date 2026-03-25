#ingestion et chargement des données à partir de fichiers locaux

from langchain_community.document_loaders import DirectoryLoader, TextLoader

base_path = "../knowledge_base"

# Projet 1
loader_petclinic_java = DirectoryLoader(# DirectoryLoader lit tout le dossier
    f"{base_path}/spring-petclinic",
    glob="**/*.java",# glob permet de spécifier les types de fichiers à charger.
    loader_cls=TextLoader # TextLoader est utilisé pour charger les fichiers en tant que texte.
)

loader_petclinic_md = DirectoryLoader(
    f"{base_path}/spring-petclinic",
    glob="**/*.md",
    loader_cls=TextLoader
)

# Projet 2
loader_flasky_py = DirectoryLoader(
    f"{base_path}/flasky",
    glob="**/*.py",  
    loader_cls=TextLoader
)

loader_flasky_md = DirectoryLoader(
    f"{base_path}/flasky",
    glob="**/*.md",  
    loader_cls=TextLoader
)

# Charger les documents
documents = (
    loader_petclinic_java.load() +
    loader_petclinic_md.load() +
    loader_flasky_py.load() +
    loader_flasky_md.load()
)# La méthode load() lit les fichiers et retourne une liste de documents.

print("Nombre total de fichiers :", len(documents))

# 🔥 AJOUT IMPORTANT : enrichir metadata avec le projet
for doc in documents:
    source = doc.metadata.get("source", "")

    if "spring-petclinic" in source:
        doc.metadata["project"] = "spring"
    elif "flasky" in source:
        doc.metadata["project"] = "flask"
    else:
        doc.metadata["project"] = "unknown"

#chunking des documents pour les rendre plus gérables et adaptés à l'indexation dans une base de données vectorielle
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Création du splitter
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,      # taille du chunk
    chunk_overlap=50     # chevauchement entre les chunks pour éviter de perdre du contexte(répète une partie du texte entre chunks)
)

# Appliquer le chunking
chunks = text_splitter.split_documents(documents)

print("Nombre de chunks :", len(chunks))

# Création des embeddings à partir des chunks de texte
from langchain_huggingface import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Stockage des embeddings dans une base de données vectorielle (Chroma)
from langchain_community.vectorstores import Chroma

db = Chroma.from_documents(
    chunks,
    embeddings,
    persist_directory="../db"# Le répertoire où les données vectorielles seront stockées pour une utilisation ultérieure.
)

# Exemple de requête pour tester la base de données vectorielle(recherche sémantiques)
""" results = db.similarity_search("authentication", k=3)

for r in results:
    print("SOURCE:", r.metadata["source"])
    print("PROJECT:", r.metadata["project"])  # 🔥 ajouté
    print(r.page_content)
    print("-----") """

#vérification du contenu de la base de données vectorielle en récupérant les documents stockés
docs = db.get()

print("Nombre de chunks :", len(docs["documents"]))

for i in range(3):
    print("TEXT:", docs["documents"][i])
    print("SOURCE:", docs["metadatas"][i]["source"])
    print("PROJECT:", docs["metadatas"][i]["project"])  # 🔥 ajouté
    print("--------")