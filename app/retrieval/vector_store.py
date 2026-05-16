from typing import List, Dict, Any
import numpy as np
from sentence_transformers import SentenceTransformer


class VectorStore:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.documents: List[Dict[str, Any]] = []
        self.model_name = model_name
        self.model = SentenceTransformer(self.model_name)
        self.index = None
        self.ids: np.ndarray = np.array([], dtype=np.int64)

    def add_documents(self, documents: List[Dict[str, Any]]):
        self.documents = documents
        corpus = [self._normalize(doc.get("content", "")) for doc in documents]
        if not corpus:
            return

        embeddings = self.model.encode(corpus, convert_to_numpy=True, normalize_embeddings=True, show_progress_bar=False)
        dimension = embeddings.shape[1]

        try:
            import faiss
            self.index = faiss.IndexIDMap(faiss.IndexFlatIP(dimension))
            self.ids = np.arange(len(corpus), dtype=np.int64)
            self.index.add_with_ids(embeddings, self.ids)
        except ImportError:
            self.index = None
            self.embeddings = embeddings

    def search(self, query: str, top_k: int = 10) -> List[int]:
        query_text = self._normalize(query)
        if not query_text:
            return []

        query_embedding = self.model.encode([query_text], convert_to_numpy=True, normalize_embeddings=True, show_progress_bar=False)
        if self.index is not None:
            scores, ids = self.index.search(query_embedding, min(top_k, self.index.ntotal))
            return [int(doc_id) for doc_id in ids[0] if doc_id != -1]

        if hasattr(self, "embeddings"):
            similarities = np.dot(self.embeddings, query_embedding[0])
            top_idx = np.argsort(similarities)[::-1][:min(top_k, len(similarities))]
            return top_idx.tolist()

        return []

    def get_document(self, doc_id: int) -> Dict[str, Any]:
        return self.documents[doc_id]

    @staticmethod
    def _normalize(text: str) -> str:
        return text.lower().strip()
