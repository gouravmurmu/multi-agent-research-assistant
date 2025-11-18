from typing import List
from .embedder import OpenAIEmbedder
from .vector_store import VectorStore


class Retriever:
    def __init__(self, embedder: OpenAIEmbedder, vector_store: VectorStore):
        self.embedder = embedder
        self.store = vector_store

    def index_documents(self, docs: List[dict]):
        """
        Index documents by embedding their text chunks and adding them to the vector store.
        Each document is expected to have a 'chunks' key containing a list of text chunks.
        """
        chunks = []
        for d in docs:
            chunks.extend(d.get('chunks', []))

        if not chunks:
            return  # No text to index

        # Generate embeddings for all chunks
        embeddings = self.embedder.embed(chunks)

        # Add embeddings and corresponding chunks to the vector store
        self.store.add(embeddings, chunks)

    def retrieve(self, query: str, top_k: int = 5) -> List[str]:
        """
        Retrieve the top_k most similar chunks for a given query.
        """
        query_vector = self.embedder.embed([query])[0]  # embed returns a list of embeddings
        results = self.store.search(query_vector, k=top_k)
        return results
