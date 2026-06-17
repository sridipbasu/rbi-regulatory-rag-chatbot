# debug.py
from langchain_chroma import Chroma
from config import get_embeddings
from dotenv import load_dotenv
import os

load_dotenv()

# Isolated embedding layer call
embeddings = get_embeddings()

vector_store = Chroma(
    collection_name="rbi_kyc_collection",
    embedding_function=embeddings,
    persist_directory="./chroma_vectorstore",
)

out_file = "debug_output.txt"
print(f"Running diagnostics... Writing output to {out_file}")

with open(out_file, "w", encoding="utf-8") as f:
    # ── Check 1: How many chunks are stored? ──
    try:
        chunk_count = vector_store._collection.count()
        f.write(f"Total chunks in vector store ('rbi_kyc_collection'): {chunk_count}\n")
        print(f"Total chunks in vector store: {chunk_count}")
    except Exception as e:
        f.write(f"Error checking chunk count: {str(e)}\n")
        print(f"Error checking chunk count: {str(e)}")
        chunk_count = 0

    # ── Check 2: Search with different queries ──
    queries = [
        "Section 51A procedure",
        "2025 KYC amendment",
        "V-CIP liveness check",
        "UCIC Customer Due Diligence",
    ]

    if chunk_count > 0:
        for q in queries:
            docs_and_scores = vector_store.similarity_search_with_score(q, k=2)
            f.write(f"\n--- Query: '{q}' ---\n")
            for i, (doc, score) in enumerate(docs_and_scores):
                filename = doc.metadata.get("filename", "unknown")
                page = doc.metadata.get("page", 0) + 1
                f.write(f"  [{i+1}] Source: {filename} (Page {page}) [Distance Score: {score:.4f}]\n")
                f.write(f"       Preview: {doc.page_content[:300]}\n\n")
        print("Similarity search checks written to log.")
    else:
        f.write("\nVector store is empty. Please run ingestion first.\n")
        print("Vector store is empty.")

    # ── Check 3: Simulating app.py Query ──
    f.write("\n=== SIMULATING STREAMLIT QUERY ===\n")
    from main import get_response
    test_q = "What is the liveness check under V-CIP?"
    f.write(f"Query: '{test_q}'\n")
    print(f"Simulating query: '{test_q}'")
    try:
        result = get_response(test_q)
        f.write("\n--- Answer ---\n")
        f.write(result["answer"] + "\n")
        f.write("\n--- Retrieved Chunks ---\n")
        for i, doc in enumerate(result["source_documents"]):
            filename = doc.metadata.get("filename", "unknown")
            page = doc.metadata.get("page", 0) + 1
            f.write(f"  [{i+1}] {filename} (Page {page})\n")
        print("Q&A simulation complete. Output successfully saved.")
    except Exception as e:
        f.write(f"Error during simulation: {str(e)}\n")
        print(f"Error during simulation: {str(e)}")

print("Diagnostics completed successfully [OK]")