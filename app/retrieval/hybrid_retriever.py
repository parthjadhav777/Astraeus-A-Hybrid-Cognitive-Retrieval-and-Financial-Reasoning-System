from typing import List, Dict, Any
from app.retrieval.bm25_index import BM25Index
from app.retrieval.vector_store import VectorStore
from app.retrieval.reranker import CrossEncoderReranker


class HybridRetriever:
    def __init__(self):
        self.bm25 = BM25Index()
        self.vector_store = VectorStore()
        self.reranker = CrossEncoderReranker()

    def index_documents(self, documents: List[Dict[str, Any]]):
        self.bm25.add_documents(documents)
        self.vector_store.add_documents(documents)

    def retrieve(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        candidate_ids = self.bm25.search(query, top_k=top_k)
        embedding_ids = self.vector_store.search(query, top_k=top_k)
        unique_ids = list(dict.fromkeys(candidate_ids + embedding_ids))
        candidate_docs = [self.bm25.get_document(doc_id) for doc_id in unique_ids]
        reranked = self.reranker.rank(query, candidate_docs)
        return reranked[:top_k]
