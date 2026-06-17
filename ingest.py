# ingest.py — run once to build the vector store

from langchain_community.document_loaders import CSVLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_core.documents import Document
from config import get_embeddings
from uuid import uuid4
import pdfplumber
import os
import chromadb
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────
# LOADER FUNCTIONS
# ─────────────────────────────────────────

def load_pdf_with_tables(pdf_path):
    """
    Optional pdfplumber loader to parse text and tables from PDFs (preserved for potential tables).
    """
    documents = []
    filename = os.path.basename(pdf_path)
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            text = page.extract_text() or ""
            table_text = ""
            tables = page.extract_tables()
            for table in tables:
                if not table:
                    continue
                headers = [cell if cell else "" for cell in table[0]]
                for row in table[1:]:
                    row_clean = [cell if cell else "" for cell in row]
                    row_str = " | ".join(
                        f"{headers[i]}: {row_clean[i]}"
                        for i in range(min(len(headers), len(row_clean)))
                    )
                    table_text += row_str + "\n"
            full_text = text + "\n" + table_text
            if full_text.strip():
                documents.append(Document(
                    page_content=full_text,
                    metadata={"source": pdf_path, "filename": filename, "page": page_num}
                ))
    return documents


def load_csv_as_documents(csv_path):
    """
    CSV loader kept in codebase per user request.
    """
    loader = CSVLoader(
        file_path=csv_path,
        encoding="utf-8-sig",
        csv_args={"delimiter": ","}
    )
    docs = loader.load()
    filename = os.path.basename(csv_path)
    for doc in docs:
        doc.metadata["filename"] = filename
    print(f"[CSVLoader] Loaded {len(docs)} rows from {filename}")
    return docs


def load_all_files(directory):
    all_docs = []
    if not os.path.exists(directory):
        print(f"Error: Directory '{directory}' does not exist.")
        return all_docs
        
    for filename in os.listdir(directory):
        path = os.path.join(directory, filename)
        if filename.endswith(".csv"):
            print(f"[CSVLoader]    Loading: {filename}")
            all_docs.extend(load_csv_as_documents(path))
        elif filename.endswith(".pdf"):
            print(f"[PyPDFLoader]  Loading: {filename}")
            loader = PyPDFLoader(path)
            docs = loader.load()
            for doc in docs:
                doc.metadata["filename"] = filename
                doc.metadata["source"] = path
                if "page" not in doc.metadata:
                    doc.metadata["page"] = 0
            all_docs.extend(docs)
        else:
            print(f"[Skipped]      {filename}")
    print(f"\nTotal documents loaded: {len(all_docs)}")
    return all_docs


# ─────────────────────────────────────────
# INGEST
# ─────────────────────────────────────────

def run_ingestion():
    db_dir = "./chroma_vectorstore"
    collection_name = "rbi_kyc_collection"
    
    # Non-destructive reset: delete only the specific collection if it exists
    print("Initializing Chroma client for non-destructive check...")
    client = chromadb.PersistentClient(path=db_dir)
    try:
        client.get_collection(collection_name)
        print(f"Collection '{collection_name}' already exists. Deleting it to avoid duplicate chunks...")
        client.delete_collection(collection_name)
        print("Old collection cleared successfully.")
    except Exception:
        print(f"Collection '{collection_name}' does not exist yet. Creating a new one.")

    # Isolated embedding layer call
    embeddings = get_embeddings()

    vector_store = Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
        persist_directory=db_dir,
    )

    documents = load_all_files("RBI_data")
    if not documents:
        print("No documents found for ingestion. Exiting.")
        return

    # Improved chunking strategy for regulatory docs
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=300
    )
    texts = text_splitter.split_documents(documents)
    print(f"Total chunks after splitting: {len(texts)}")

    # Clean up whitespace and format text
    for doc in texts:
        doc.page_content = ' '.join(doc.page_content.split())

    uuids = [str(uuid4()) for _ in range(len(texts))]
    vector_store.add_documents(documents=texts, ids=uuids)
    print("Vector store created and saved [OK]")

if __name__ == "__main__":
    run_ingestion()