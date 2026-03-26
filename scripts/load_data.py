
#ingestion et préparation des données pour la base de connaissances
from langchain_community.document_loaders import DirectoryLoader, TextLoader
import os #manipulation des chemins de fichiers

base_path = "../knowledge_base"

#descriptions des projets pour enrichir les métadonnées
project_descriptions = {
    "spring-petclinic": "Application Spring Boot pour gérer une clinique vétérinaire.",
    "flasky": "Application web Flask avec authentification et API REST."
}

#dIRECTORY LOADERS pour charger les fichiers Java, Python et Markdown des projets
loader_petclinic_java = DirectoryLoader(
    f"{base_path}/spring-petclinic",
    glob="**/*.java",#GLOB pour spécifier les types de fichiers à charger
    loader_cls=TextLoader#TextLoader pour charger les fichiers en tant que texte
)

loader_petclinic_md = DirectoryLoader(
    f"{base_path}/spring-petclinic",
    glob="**/*.md",
    loader_cls=TextLoader
)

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

#chargement des documents en combinant les résultats des différents loaders
documents = (
    loader_petclinic_java.load() +
    loader_petclinic_md.load() +
    loader_flasky_py.load() +
    loader_flasky_md.load()
)

print("Nombre total de fichiers :", len(documents))

#ajout de métadonnées pour chaque document en fonction de son chemin d'accès 
for doc in documents:
    source = doc.metadata.get("source", "")
    parts = source.split(os.sep)#split du chemin pour extraire le nom du projet 

    if "knowledge_base" in parts:
        index = parts.index("knowledge_base")
        project_name = parts[index + 1]#le nom du projet est le dossier juste après "knowledge_base"
    else:
        project_name = "unknown"

    #  ajout metadata
    doc.metadata["project"] = project_name
    doc.metadata["description"] = project_descriptions.get(
        project_name,
        "Projet avec documentation technique"# si pas de description spécifique, on met une description générique
    )

#découpage des documents en chunks pour faciliter la recherche et l'indexation 
from langchain_text_splitters import RecursiveCharacterTextSplitter

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,#taille maximale de chaque chunk
    chunk_overlap=50#chevauchement entre les chunks pour conserver le contexte 
    #consiste à répéter une partie du chunk précédent dans le suivant pour éviter de perdre le sens lors du découpage
)

chunks = text_splitter.split_documents(documents)

print("Nombre de chunks :", len(chunks))

#Création des Embeddings 
#Transformer les textes en vecteurs mathématiques que l’IA peut comparer
#Cela permet de chercher par sens et non par mot exact. 
from langchain_huggingface import HuggingFaceEmbeddings
#model d'embeddings pré-entraîné de Hugging Face
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

#Création de la base de données vectorielle avec Chroma
from langchain_community.vectorstores import Chroma

#stockage des chunks et de leurs embeddings
db = Chroma.from_documents(
    chunks,
    embeddings,
    persist_directory="../db"
)

#test de récupération des métadonnées 
docs = db.get()

for i in range(3):
    print("PROJECT:", docs["metadatas"][i]["project"])
    print("DESCRIPTION:", docs["metadatas"][i]["description"])  
    print("--------")