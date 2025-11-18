import faiss
import numpy as np
from typing import List


class VectorStore:
    def __init__(self, dim: int = 1536):
        self.dim = dim
        self.index = faiss.IndexFlatL2(dim)
        self.texts: List[str] = []

    def add(self, embeddings: List[List[float]], texts: List[str]):
        arr = np.array(embeddings, dtype='float32')
        if arr.ndim == 1:
            arr = arr.reshape(1, -1)
        if arr.shape[1] != self.dim:
            raise ValueError(f"Embedding dim {arr.shape[1]} does not match index dim {self.dim}")
        
        self.index.add(arr)
        self.texts.extend(texts)

    def search(self, query_vector: List[float], k: int = 5) -> List[str]:
        q = np.array(query_vector, dtype='float32').reshape(1, -1)
        D, I = self.index.search(q, k)
        results = []
        for idx in I[0]:
            if idx < len(self.texts):
                results.append(self.texts[idx])
        return results
