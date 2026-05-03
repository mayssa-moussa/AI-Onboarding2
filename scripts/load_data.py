def ingest_single_project(project_name, description, technologies):
    from langchain_community.document_loaders import TextLoader
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_huggingface import HuggingFaceEmbeddings
    from langchain_community.vectorstores import Chroma
    import os

    base_path = "../knowledge_base"
    project_path = os.path.join(base_path, project_name)
    

    documents = []
    extensions = (".py", ".java", ".js", ".md", ".txt")

    for root, dirs, files in os.walk(project_path):
        dirs[:] = [d for d in dirs if d not in ["node_modules", ".git", "_pycache_"]]

        for file in files:
            if not file.endswith(extensions):
                continue

            file_path = os.path.join(root, file)

            try:
                loader = TextLoader(file_path, encoding="utf-8")
                docs = loader.load()

                for doc in docs:
                    doc.metadata["project"] = project_name
                    doc.metadata["description"] = description
                    doc.metadata["technologies"] = technologies
                    doc.metadata["source"] = file_path

                documents.extend(docs)

            except Exception as e:
                print("Erreur:", e)

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(documents)

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    db = Chroma(
        persist_directory="../db",
        embedding_function=embeddings,
        collection_name="projects_kb"
    )

    for i, doc in enumerate(chunks):
        doc.metadata["project"] = project_name
        doc.metadata["description"] = description
        doc.metadata["technologies"] = technologies
        doc.metadata["source"] = file_path
        doc.metadata["id"] = f"{project_name}_{i}"

    db.add_documents(chunks)
    db.persist()

    print("✅ Projet ajouté dynamiquement :", project_name)