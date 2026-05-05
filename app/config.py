# app/config.py

from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "sample.db"

METADATA_PATH = BASE_DIR / "metadata" / "metadata_store.json"

FAISS_INDEX_PATH = BASE_DIR / "vectorstore" / "schema_index.faiss"
FAISS_DOCS_PATH = BASE_DIR / "vectorstore" / "schema_docs.json"

EMBEDDING_PROVIDER = os.getenv("EMBEDDING_PROVIDER", "local")
EMBEDDING_MODEL_NAME = os.getenv(
    "EMBEDDING_MODEL_NAME",
    "sentence-transformers/all-MiniLM-L6-v2"
)

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "rules")
LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "gemini-2.5-flash")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

VECTOR_STORE_PROVIDER = os.getenv("VECTOR_STORE_PROVIDER", "faiss")
TOP_K_SCHEMA_DOCS = int(os.getenv("TOP_K_SCHEMA_DOCS", "4"))

SQL_ENGINE = os.getenv("SQL_ENGINE", "sqlite")
MAX_CORRECTION_ATTEMPTS = int(os.getenv("MAX_CORRECTION_ATTEMPTS", "2"))

API_TITLE = "Local Text-to-SQL RAG API"
API_DESCRIPTION = "Local Text-to-SQL system with schema RAG, Gemini, and self-correction."
API_VERSION = "2.0.0"