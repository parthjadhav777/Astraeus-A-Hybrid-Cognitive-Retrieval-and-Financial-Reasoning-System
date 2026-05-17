import unittest
from pathlib import Path

from app.config import DATA_DIR
from app.ingestion.ingest_pipeline import IngestPipeline
from app.reasoning.query_classifier import QueryClassifier
from app.retrieval.hybrid_retriever import HybridRetriever
from app.retrieval.retrieval_planner import RetrievalPlanner


class TestStockRetrieval(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not DATA_DIR.exists():
            raise unittest.SkipTest("Data directory missing.")
        cls.chunks = IngestPipeline(DATA_DIR).load_and_chunk()
        cls.retriever = HybridRetriever()
        cls.retriever.index_documents(cls.chunks)

    def test_stock_query_includes_csv(self):
        query = "Did Q3 revenue performance align with Infosys stock price movement in FY26?"
        plan = RetrievalPlanner().plan(query, QueryClassifier().classify(query))
        self.assertTrue(plan.get("needs_stock_data"))
        results = self.retriever.retrieve(
            plan["query"],
            top_k=plan["top_k"],
            metadata_filters=plan["metadata_filters"],
        )
        sources = {r.get("source") for r in results}
        self.assertIn("500209.csv", sources)


if __name__ == "__main__":
    unittest.main()
