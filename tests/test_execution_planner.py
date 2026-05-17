import unittest
from pathlib import Path

from app.config import DATA_DIR
from app.ingestion.ingest_pipeline import IngestPipeline
from app.memory.memory_manager import MemoryManager
from app.reasoning.evidence_builder import EvidenceBuilder
from app.reasoning.execution_planner import ExecutionPlanner
from app.reasoning.financial_reasoner import FinancialReasoner
from app.reasoning.query_classifier import QueryClassifier
from app.reasoning.response_synthesizer import ResponseSynthesizer
from app.retrieval.hybrid_retriever import HybridRetriever


class TestExecutionPlanner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not DATA_DIR.exists():
            raise unittest.SkipTest("Data directory missing.")
        pipeline = IngestPipeline(DATA_DIR)
        cls.chunks = pipeline.load_and_chunk()
        if not cls.chunks:
            raise unittest.SkipTest("No chunks available for integration test.")

    def setUp(self):
        self.retriever = HybridRetriever()
        self.retriever.index_documents(self.chunks)
        self.planner = ExecutionPlanner(
            classifier=QueryClassifier(),
            retriever=self.retriever,
            memory=MemoryManager(),
            evidence_builder=EvidenceBuilder(),
            reasoner=FinancialReasoner(),
            synthesizer=ResponseSynthesizer(),
            llm_client=None,
            data_dir=DATA_DIR,
        )

    def test_factual_lookup_pipeline(self):
        result = self.planner.run_query("What was Q3 revenue?")
        self.assertIn("response", result)
        self.assertEqual(result["classification"]["query_type"], "factual_lookup")
        self.assertTrue(result["evidence"])

    def test_follow_up_resolution(self):
        first = self.planner.run_query("Compare Q2 and Q4 operating margins")
        self.assertIn("response", first)
        second = self.planner.run_query("Why did it decline?")
        self.assertTrue(second["resolution"]["is_follow_up"])
        self.assertIn("response", second)

    def test_export_request(self):
        result = self.planner.run_query("Export employee trends")
        self.assertEqual(result["classification"]["query_type"], "export_request")
        self.assertEqual(result["modality"], "excel")
        self.assertTrue(Path(result["artifact_path"]).exists())


if __name__ == "__main__":
    unittest.main()
