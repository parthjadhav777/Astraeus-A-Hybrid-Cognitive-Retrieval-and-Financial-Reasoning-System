import unittest

from app.reasoning.evidence_builder import EvidenceBuilder


class TestEvidenceBuilder(unittest.TestCase):
    def test_compress_creates_packets(self):
        builder = EvidenceBuilder()
        evidence = builder.build([
            {"source": "q3.pdf", "content": "Revenue increased in Q3", "quarter": "Q3", "section": "Metrics"},
            {"source": "q4.pdf", "content": "Revenue declined in Q4", "quarter": "Q4", "section": "Metrics"},
        ])
        packets = builder.compress(evidence)
        self.assertTrue(packets)
        self.assertIn("metric", packets[0])
        self.assertIn("trend", packets[0])


if __name__ == "__main__":
    unittest.main()
