# main.py — ONLY query logic, no ingestion on import

from langchain_chroma import Chroma
from langchain_google_genai import ChatGoogleGenerativeAI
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

# Initialize Gemini 2.5 Flash model at temperature 0
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)

def get_response(question):
    # Retrieve top 4 chunks with similarity scores (lower distance = higher similarity)
    docs_and_scores = vector_store.similarity_search_with_score(question, k=4)
    
    # Expose docs and scores separately
    docs = [doc for doc, score in docs_and_scores]
    
    # Extract unique source filenames
    sources = []
    for d in docs:
        filename = d.metadata.get("filename")
        if not filename and d.metadata.get("source"):
            filename = os.path.basename(d.metadata["source"])
        if filename and filename not in sources:
            sources.append(filename)
            
    # Build formatted context block for the prompt
    context = "\n\n".join([
        f"[Source: {d.metadata.get('filename', os.path.basename(d.metadata.get('source', 'unknown')))} | Page: {d.metadata.get('page', 0) + 1}]\n{' '.join(d.page_content.split())}"
        for d in docs
    ])
    
    prompt = f"""You are an RBI Regulatory Intelligence Assistant.

Answer strictly using the retrieved RBI documents.

If the answer is not contained in the retrieved context, say:
'I could not find sufficient information in the provided RBI documents.'

Always cite source documents.

Context:
{context}

Question:
{question}

Answer:"""
    
    response = llm.invoke(prompt)
    answer = response.content
    
    # Check if it was a refusal. If not a refusal, append citations
    refusal = "I could not find sufficient information in the provided RBI documents"
    if refusal.lower() not in answer.lower() and sources:
        sources_list = "\n".join([f"* {src}" for src in sources])
        answer += f"\n\nSources:\n{sources_list}"
        
    # Format retrieved information with scores for Streamlit debugging
    retrieved_info = []
    for doc, score in docs_and_scores:
        retrieved_info.append({
            "document": doc,
            "score": score
        })
        
    return {
        "answer": answer,
        "source_documents": docs,
        "retrieved_info": retrieved_info
    }