# vectorstore/faiss_store.py

"""
FAISS vector store for schema retrieval.

WHY THIS FILE IS USED:
- We do not want to send the full database schema every time.
- Instead, we retrieve only relevant table metadata.
"""

import json

import faiss
import numpy as np

from app.config import (
    METADATA_PATH,
    FAISS_INDEX_PATH,
    FAISS_DOCS_PATH,
    TOP_K_SCHEMA_DOCS,
)
from embeddings.embedder import LocalEmbedder


class FAISSSchemaStore:
    """
    Builds, saves, loads, and searches FAISS index.
    """

    def __init__(self):
        self.embedder = LocalEmbedder()
        self.index = None
        self.documents = []

    def load_metadata(self):
        """
        Loads schema metadata from metadata_store.json.
        """

        if not METADATA_PATH.exists():
            raise FileNotFoundError(
                "metadata_store.json not found. "
                "Run: python -m metadata.metadata_builder"
            )

        with open(METADATA_PATH, "r", encoding="utf-8") as file:
            self.documents = json.load(file)

        return self.documents

    def build_index(self):
        """
        Builds FAISS index from schema metadata.
        """

        documents = self.load_metadata()

        texts = [doc["content"] for doc in documents]

        embeddings = self.embedder.embed_texts(texts)
        embeddings = np.array(embeddings).astype("float32")

        dimension = embeddings.shape[1]

        self.index = faiss.IndexFlatL2(dimension)

        self.index.add(embeddings)

        FAISS_INDEX_PATH.parent.mkdir(exist_ok=True)

        faiss.write_index(self.index, str(FAISS_INDEX_PATH))

        with open(FAISS_DOCS_PATH, "w", encoding="utf-8") as file:
            json.dump(documents, file, indent=4)

        print("FAISS schema index created successfully.")
        print(f"Index path: {FAISS_INDEX_PATH}")
        print(f"Docs path: {FAISS_DOCS_PATH}")
        print(f"Total indexed documents: {len(documents)}")

    def load_index(self):
        """
        Loads existing FAISS index and document mapping.
        """

        if not FAISS_INDEX_PATH.exists():
            raise FileNotFoundError(
                "FAISS index not found. "
                "Run: python -m vectorstore.faiss_store"
            )

        if not FAISS_DOCS_PATH.exists():
            raise FileNotFoundError(
                "schema_docs.json not found. "
                "Run: python -m vectorstore.faiss_store"
            )

        self.index = faiss.read_index(str(FAISS_INDEX_PATH))

        with open(FAISS_DOCS_PATH, "r", encoding="utf-8") as file:
            self.documents = json.load(file)

    def search(self, query, top_k=TOP_K_SCHEMA_DOCS):
        """
        Searches relevant schema documents for a user question.
        """

        if self.index is None:
            self.load_index()

        query_embedding = self.embedder.embed_query(query)
        query_embedding = np.array(query_embedding).astype("float32")

        distances, indices = self.index.search(query_embedding, top_k)

        results = []

        for idx in indices[0]:
            if idx != -1:
                results.append(self.documents[idx])

        return results


if __name__ == "__main__":
    store = FAISSSchemaStore()

    store.build_index()

    question = "Which products generate the highest sales?"

    results = store.search(question)

    print("\nRelevant schema documents:")

    for result in results:
        print("\n--------------------")
        print(result["content"])