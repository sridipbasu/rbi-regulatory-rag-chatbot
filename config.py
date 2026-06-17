# config.py — Shared configuration and embedding isolation layer

from langchain_google_genai import GoogleGenerativeAIEmbeddings
import os
from dotenv import load_dotenv

load_dotenv()

def get_embeddings():
    """
    Returns the isolated embedding model.
    To swap the embedding provider, only this function needs to be updated.
    """
    # Using Google's embedding-001 model
    return GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
