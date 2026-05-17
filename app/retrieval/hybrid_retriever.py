import re
from typing import Any, Dict, List, Optional

from app.retrieval.bm25_index import BM25Index
from app.retrieval.reranker import CrossEncoderReranker
from app.retrieval.vector_store import VectorStore

STOCK_CSV_DEFAULT = "500209.csv"


class HybridRetriever:
    def __init__(self):
        self.bm25 = BM25Index()
        self.vector_store = VectorStore()
        self.reranker = CrossEncoderReranker()
        self._all_documents: List[Dict[str, Any]] = []

    def index_documents(self, documents: List[Dict[str, Any]]):
        self._all_documents = documents
        self.bm25.add_documents(documents)
        self.vector_store.add_documents(documents)

    def retrieve(
        self,
        query: str,
        top_k: int = 10,
        metadata_filters: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        metadata_filters = metadata_filters or {}
        prefer_stock = metadata_filters.get("prefer_stock_csv", False)
        min_csv = int(metadata_filters.get("min_csv_chunks", 2))

        candidate_ids = self._hybrid_search_ids(query, top_k=max(top_k * 3, 24))
        candidate_docs = [
            self._all_documents[doc_id]
            for doc_id in candidate_ids
            if doc_id < len(self._all_documents)
        ]

        filtered_docs = self._apply_metadata_filters(candidate_docs, metadata_filters)
        if filtered_docs:
            candidate_docs = filtered_docs

        if prefer_stock:
            candidate_docs = self._merge_stock_csv_candidates(query, candidate_docs, min_csv)

        reranked = self.reranker.rank(query, candidate_docs)
        final = reranked[:top_k]

        if prefer_stock:
            final = self._ensure_csv_in_results(query, final, min_csv, top_k)

        return final

    def _merge_stock_csv_candidates(
        self,
        query: str,
        candidates: List[Dict[str, Any]],
        min_csv: int,
    ) -> List[Dict[str, Any]]:
        csv_docs = self._csv_documents()
        if not csv_docs:
            return candidates

        stock_query = f"{query} close price open price trading volume 500209 BSE"
        csv_ids = self._hybrid_search_on_subset(stock_query, csv_docs, top_k=max(min_csv * 4, 12))
        csv_candidates = [csv_docs[i] for i in csv_ids if i < len(csv_docs)]

        seen = {id(doc) for doc in candidates}
        merged = list(candidates)
        for doc in csv_candidates:
            if id(doc) not in seen:
                merged.append(doc)
                seen.add(id(doc))
        return merged

    def _ensure_csv_in_results(
        self,
        query: str,
        results: List[Dict[str, Any]],
        min_csv: int,
        top_k: int,
    ) -> List[Dict[str, Any]]:
        csv_in_results = [doc for doc in results if self._is_csv_doc(doc)]
        if len(csv_in_results) >= min_csv:
            return results

        csv_docs = self._csv_documents()
        if not csv_docs:
            return results

        stock_query = f"{query} close price 500209"
        csv_ids = self._hybrid_search_on_subset(stock_query, csv_docs, top_k=min_csv * 3)
        extra = [csv_docs[i] for i in csv_ids if i < len(csv_docs)]

        non_csv = [doc for doc in results if not self._is_csv_doc(doc)]
        combined = extra[:min_csv] + non_csv
        return combined[:top_k]

    def _csv_documents(self) -> List[Dict[str, Any]]:
        return [
            doc
            for doc in self._all_documents
            if self._is_csv_doc(doc)
        ]

    @staticmethod
    def _is_csv_doc(doc: Dict[str, Any]) -> bool:
        source = (doc.get("source") or "").lower()
        doc_type = (doc.get("document_type") or doc.get("type") or "").lower()
        return source.endswith(".csv") or doc_type == "csv" or source == STOCK_CSV_DEFAULT.lower()

    def _hybrid_search_on_subset(self, query: str, documents: List[Dict[str, Any]], top_k: int) -> List[int]:
        """BM25-only search on a subset (fast path for stock CSV injection)."""
        if not documents:
            return []
        temp_bm25 = BM25Index()
        temp_bm25.add_documents(documents)
        return temp_bm25.search(query, top_k=top_k)

    def _hybrid_search_ids(self, query: str, top_k: int) -> List[int]:
        if not self._all_documents:
            return []
        return self._fuse_ranked_ids(
            self.bm25.search(query, top_k=top_k),
            self.vector_store.search(query, top_k=top_k),
        )

    @staticmethod
    def _fuse_ranked_ids(bm25_ids: List[int], vector_ids: List[int]) -> List[int]:
        scores: Dict[int, float] = {}
        for rank, doc_id in enumerate(bm25_ids):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (60 + rank + 1)
        for rank, doc_id in enumerate(vector_ids):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (60 + rank + 1)
        return [doc_id for doc_id, _ in sorted(scores.items(), key=lambda item: item[1], reverse=True)]

    @staticmethod
    def _apply_metadata_filters(
        documents: List[Dict[str, Any]],
        metadata_filters: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        quarters = [q.upper().replace(" ", "") for q in metadata_filters.get("quarters") or []]
        chunk_types = metadata_filters.get("chunk_types") or []
        skip_quarter_for = set(metadata_filters.get("skip_quarter_filter_for") or [])

        if not quarters and not chunk_types:
            return documents

        filtered = []
        for doc in documents:
            doc_type = (doc.get("document_type") or doc.get("type") or "").lower()
            if chunk_types and doc.get("chunk_type") and doc.get("chunk_type") not in chunk_types:
                if not (doc_type in skip_quarter_for and metadata_filters.get("prefer_stock_csv")):
                    continue

            if quarters and doc_type not in skip_quarter_for:
                doc_quarter = (doc.get("quarter") or "").upper().replace(" ", "")
                source = (doc.get("source") or "").upper()
                content = (doc.get("content") or "").upper()
                if not any(
                    q in doc_quarter or q in source or re.search(rf"\b{re.escape(q)}\b", content)
                    for q in quarters
                ):
                    continue

            filtered.append(doc)

        return filtered if filtered else documents
