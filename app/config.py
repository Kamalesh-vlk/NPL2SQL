# app/config.py

"""
CONFIGURATION FILE FOR THE ENTIRE PROJECT

WHY THIS FILE EXISTS:
----------------------
Instead of hardcoding values (paths, API keys, model names) across many files,
we centralize everything here.

BENEFITS:
---------
1. Easy to change configurations without touching multiple files
2. Clean architecture (separation of config vs logic)
3. Easy migration to AWS / Gemini / PostgreSQL later
4. Environment-based flexibility (.env support)
"""


# ---------------------------------------------------------
# IMPORTS
# ---------------------------------------------------------

from pathlib import Path   # Used for handling file paths safely across OS
from dotenv import load_dotenv  # Used to load variables from .env file
import os  # Used to access environment variables


# ---------------------------------------------------------
# LOAD ENVIRONMENT VARIABLES
# ---------------------------------------------------------

# This reads the .env file and loads variables into os.environ
# Example:
# GEMINI_API_KEY=xxxxx → available via os.getenv("GEMINI_API_KEY")
load_dotenv()


# ---------------------------------------------------------
# PROJECT PATHS
# ---------------------------------------------------------

"""
WHY PATHS ARE DEFINED HERE:

Instead of writing "data/sample.db" everywhere,
we define it once here and reuse it across the project.

This makes:
- Code cleaner
- Easy to change directory structure later
"""

# BASE_DIR = root folder of project (text-to-sql-rag/)
BASE_DIR = Path(__file__).resolve().parent.parent

# Path to SQLite database file
# Example: text-to-sql-rag/data/sample.db
DB_PATH = BASE_DIR / "data" / "sample.db"

# Path where schema metadata JSON is stored
# This is generated from schema_reader
METADATA_PATH = BASE_DIR / "metadata" / "metadata_store.json"

# FAISS index file (stores vector embeddings)
FAISS_INDEX_PATH = BASE_DIR / "vectorstore" / "schema_index.faiss"

# FAISS document store (maps embeddings to actual text documents)
FAISS_DOCS_PATH = BASE_DIR / "vectorstore" / "schema_docs.json"


# ---------------------------------------------------------
# EMBEDDING CONFIGURATION
# ---------------------------------------------------------

"""
WHAT IS EMBEDDING?

Embedding = converting text → numerical vectors

WHY?
So we can do semantic search like:
"sales" ≈ "revenue"
"""

# Which embedding provider to use
# Options:
# "local" → sentence-transformers (current)
# "openai" → OpenAI embeddings (future)
# "bedrock" → AWS Titan embeddings (future)
EMBEDDING_PROVIDER = os.getenv("EMBEDDING_PROVIDER", "local")

# Model used for embeddings
# Current: local lightweight model
# Later: can switch to bigger models
EMBEDDING_MODEL_NAME = os.getenv(
    "EMBEDDING_MODEL_NAME",
    "all-MiniLM-L6-v2"
)


# ---------------------------------------------------------
# LLM CONFIGURATION
# ---------------------------------------------------------

"""
WHAT IS LLM HERE?

LLM = Large Language Model used to generate SQL

CURRENT:
- rule-based (hardcoded SQL)

FUTURE:
- Gemini
- OpenAI
- AWS Bedrock Claude
"""

# Which LLM to use
# "rules"  → current simple system
# "gemini" → Google Gemini API
# "bedrock" → AWS Bedrock (future)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "rules")

# Gemini API key (only needed if using Gemini)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# LLM model name
# Default = Gemini fast model
LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "gemini-1.5-flash")


# ---------------------------------------------------------
# VECTOR STORE CONFIGURATION
# ---------------------------------------------------------

"""
WHAT IS VECTOR STORE?

It stores embeddings and allows similarity search.

CURRENT:
- FAISS (local)

FUTURE:
- OpenSearch (AWS)
- Pinecone
"""

VECTOR_STORE_PROVIDER = os.getenv("VECTOR_STORE_PROVIDER", "faiss")

# Number of schema documents to retrieve during search
# Example:
# If TOP_K = 3 → top 3 relevant tables will be used
TOP_K_SCHEMA_DOCS = int(os.getenv("TOP_K_SCHEMA_DOCS", "3"))


# ---------------------------------------------------------
# SQL ENGINE CONFIGURATION
# ---------------------------------------------------------

"""
WHAT IS SQL ENGINE?

This defines which database we use to run SQL.

CURRENT:
- SQLite (local)

FUTURE:
- PostgreSQL
- MySQL
- AWS Athena
"""

SQL_ENGINE = os.getenv("SQL_ENGINE", "sqlite")

# Number of times we retry fixing SQL if it fails
# Example:
# 2 → try 2 corrections before giving up
MAX_CORRECTION_ATTEMPTS = int(
    os.getenv("MAX_CORRECTION_ATTEMPTS", "2")
)


# ---------------------------------------------------------
# FASTAPI CONFIGURATION
# ---------------------------------------------------------

"""
These values are used when initializing FastAPI app.
"""

API_TITLE = "Local Text-to-SQL RAG API"

API_DESCRIPTION = (
    "Local Text-to-SQL system with schema RAG and self-correction."
)

API_VERSION = "1.0.0"