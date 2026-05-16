import unittest
from app.ingestion.chunking import Chunker
from app.ingestion.ingest_pipeline import IngestPipeline


class TestIngestPipeline(unittest.TestCase):
    def test_chunker_detects_sections(self):
        text = "EXECUTIVE SUMMARY\n\nRevenue increased 12% in Q3 FY26.\n\nOPERATING HIGHLIGHTS\n\nMargin expanded sequentially."
        chunker = Chunker()
        chunks = chunker.chunk_text(text, source="test.pdf", page=1)
        self.assertTrue(any("Revenue increased" in chunk.content for chunk in chunks))
        self.assertTrue(any(chunk.section == "EXECUTIVE SUMMARY" or chunk.section == "OPERATING HIGHLIGHTS" for chunk in chunks))

    def test_pipeline_loads_data(self):
        pipeline = IngestPipeline()
        chunks = pipeline.load_and_chunk()
        self.assertIsInstance(chunks, list)
        self.assertTrue(len(chunks) > 0)


if __name__ == "__main__":
    unittest.main()
