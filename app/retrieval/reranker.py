from typing import List, Dict, Any
from sentence_transformers import CrossEncoder


class CrossEncoderReranker:
    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.model_name = model_name
        self.model = CrossEncoder(self.model_name)

    def rank(self, query: str, candidate_docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not candidate_docs:
            return []

        pairs = [(query, self._truncate(doc.get("content", ""))) for doc in candidate_docs]
        scores = self.model.predict(pairs)
        scored = [
            {**doc, "score": float(score)}
            for doc, score in sorted(zip(candidate_docs, scores), key=lambda pair: pair[1], reverse=True)
        ]
        return scored

    @staticmethod
    def _truncate(text: str, limit: int = 256) -> str:
        return text[:limit].strip()
