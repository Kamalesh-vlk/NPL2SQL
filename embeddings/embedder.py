# embeddings/embedder.py

"""
Local embedding model wrapper.

WHY THIS FILE IS USED:
- Embeddings convert text into numbers.
- FAISS needs numerical vectors, not raw text.
"""

from sentence_transformers import SentenceTransformer

from app.config import EMBEDDING_MODEL_NAME


class LocalEmbedder:
    """
    Handles local text embedding using sentence-transformers.
    """

    def __init__(self):
        """
        Loads the embedding model.

        Current model:
        - all-MiniLM-L6-v2
        - Small, fast, good for local testing
        """

        self.model_name = EMBEDDING_MODEL_NAME
        self.model = SentenceTransformer(self.model_name)

    def embed_texts(self, texts):
        """
        Converts multiple text documents into embeddings.

        Used when building FAISS index.
        """

        return self.model.encode(texts, convert_to_numpy=True)

    def embed_query(self, query):
        """
        Converts a user question into an embedding.

        Used during schema search.
        """

        return self.model.encode([query], convert_to_numpy=True)