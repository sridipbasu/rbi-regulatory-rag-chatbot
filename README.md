# RBI Regulatory KYC RAG Chatbot

An AI-powered Q&A portal designed to retrieve information and answer questions strictly based on the Reserve Bank of India (RBI) Know Your Customer (KYC) Master Directions and amendment documents.

This project is built using Retrieval-Augmented Generation (RAG) with Google Gemini 2.5 Flash, Google embeddings, ChromaDB, and Streamlit.

---

## Project Overview

The RBI Regulatory RAG Chatbot helps regulatory auditors, compliance officers, and bank officials search and query the complex, evolving landscape of RBI KYC directions. 

Traditional language models suffer from hallucinations and lack the temporal awareness required for regulatory updates. This system addresses this by semantically indexing the official PDF files in a local ChromaDB vector store. At query time, the system retrieves the most relevant segments and leverages Gemini to construct precise, cited answers, refusing to answer if the context does not contain the information.

---

## NOTE
This project demonstrates how Retrieval-Augmented Generation (RAG) can be applied to regulatory intelligence and compliance workflows. The system grounds responses in official RBI documents rather than relying solely on a foundation model's internal knowledge.

## Features

* **Bilingual Document Ingestion:** Processes and indexes official RBI KYC directions and amendments.
* **Semantic Vector Search:** Retrieves the top-4 most relevant context clauses from ChromaDB based on similarity.
* **Gemini-Powered Q&A:** Synthesizes context into natural, authoritative responses using Google Gemini 2.5 Flash.
* **Zero Hallucination Refusal:** Strictly refuses to answer questions outside the scope of the retrieved documents.
* **Verifiable Source Citations:** Appends exact PDF source filenames and page numbers for every answer.
* **Clean Light-Mode Portal UI:** An official government-style interface featuring a saffron-white-green banner, system metrics, copyable audit questions, and real-time retrieval scoring logs.

---

## Architecture

```text
       RBI PDFs (in RBI_data/)
                 │
                 ▼
       Document Loader & Chunking
                 │
                 ▼
       Google Embeddings (gemini-embedding-001)
                 │
                 ▼
       ChromaDB Vector Store (rbi_kyc_collection)
                 │
                 ▼
       Semantic Retriever (k=4 + score/distance)
                 │
                 ▼
       Google Gemini 2.5 Flash (LLM)
                 │
                 ▼
       Response Generation (Answer + Citations)
```

---

## Setup Instructions

Follow these instructions to run the application locally:

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/rbi-regulatory-rag-chatbot.git
cd rbi-regulatory-rag-chatbot
```

### 2. Create and Activate a Virtual Environment
```bash
python -m venv myenv

# Windows (Command Prompt)
myenv\Scripts\activate

# Windows (PowerShell)
.\myenv\Scripts\Activate.ps1

# macOS / Linux
source myenv/bin/activate
```

### 3. Install Requirements
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a file named `.env` in the root directory:
```env
GOOGLE_API_KEY=AIzaSy...your-actual-api-key-here
```
Get your Gemini API Key on the [Google AI Studio Console](https://aistudio.google.com/).

### 5. Ingest Regulatory Documents
Build the vector database by running the ingestion pipeline:
```bash
python ingest.py
```

### 6. Launch the Streamlit Portal
Start the web application:
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## API Key Requirement

This project is not publicly deployed because it requires a Gemini API key and incurs API usage costs.

To keep the project free and reusable for everyone, deployment has not been provided.

Users can generate their own Gemini API key and run the application locally by following the setup instructions.

---

## Demo Screenshots

Live deployment is not available due to API cost and usage limitations. Example screenshots demonstrating the application are provided below.


![Portal Interface & Document Registry](images/Screenshot%202026-06-17%20210047.png)


![Semantic Query Response & Citations](images/Screenshot%202026-06-17%20210133.png)


![Metrics Panel & Retrieval Log Audit](images/Screenshot%202026-06-17%20210144.png)

---

## Future Improvements

* **Temporal Sorting and Chunk Tagging:** Incorporate chronological metadata to prioritize the latest amendment chunks when older sections are retrieved.
* **Consolidated Base Indexing:** Ingest the base 2016 Master Direction alongside the amendments, enabling the bot to answer foundational structural queries.
* **Bilingual Query Support:** Add native Hindi language query templates to fully leverage the bilingual metadata.
* **Hybrid Lexical Search:** Combine keyword-based BM25 retrieval with semantic vector search for higher accuracy on specific sections and regulations.
