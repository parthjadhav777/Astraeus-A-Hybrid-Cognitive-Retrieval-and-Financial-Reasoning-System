import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from typing import List, Dict, Any


class BM25Index:
    def __init__(self):
        self.documents: List[Dict[str, Any]] = []
        self.vectorizer = CountVectorizer(stop_words="english")
        self.doc_term_matrix = None
        self.idf = None
        self.doc_len = None
        self.avgdl = 0.0
        self.k1 = 1.5
        self.b = 0.75

    def add_documents(self, documents: List[Dict[str, Any]]):
        self.documents = documents
        corpus = [self._normalize(doc.get("content", "")) for doc in documents]
        self.doc_term_matrix = self.vectorizer.fit_transform(corpus)
        self.doc_len = np.asarray(self.doc_term_matrix.sum(axis=1)).ravel()
        self.avgdl = float(self.doc_len.mean()) if len(self.doc_len) else 0.0
        document_frequency = np.diff(self.doc_term_matrix.tocsc().indptr)
        n = len(corpus)
        self.idf = np.log((n - document_frequency + 0.5) / (document_frequency + 0.5) + 1)

    def search(self, query: str, top_k: int = 10) -> List[int]:
        if self.doc_term_matrix is None or len(self.documents) == 0:
            return []

        query_vector = self.vectorizer.transform([self._normalize(query)])
        if query_vector.nnz == 0:
            return []

        scores = np.zeros(len(self.documents), dtype=float)
        term_indices = query_vector.indices
        for term_idx in term_indices:
            tf = np.asarray(self.doc_term_matrix[:, term_idx].todense()).ravel()
            denominator = tf + self.k1 * (1 - self.b + self.b * self.doc_len / self.avgdl)
            scores += self.idf[term_idx] * (tf * (self.k1 + 1)) / np.where(denominator == 0, 1, denominator)

        top_indices = np.argsort(scores)[::-1][: min(top_k, len(scores))]
        return top_indices.tolist()

    def get_document(self, doc_id: int) -> Dict[str, Any]:
        return self.documents[doc_id]

    @staticmethod
    def _normalize(text: str) -> str:
        return text.lower().strip()
