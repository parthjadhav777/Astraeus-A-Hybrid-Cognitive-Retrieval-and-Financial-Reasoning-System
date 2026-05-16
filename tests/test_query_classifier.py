import unittest
from app.reasoning.query_classifier import QueryClassifier


class TestQueryClassifier(unittest.TestCase):
    def setUp(self):
        self.classifier = QueryClassifier()

    def test_factual_lookup(self):
        result = self.classifier.classify("What was Q3 revenue?")
        self.assertEqual(result["query_type"], "factual_lookup")
        self.assertIn("revenue", result["entities"])
        self.assertIn("Q3", result["quarters"])

    def test_export_request(self):
        result = self.classifier.classify("Export employee trends")
        self.assertEqual(result["query_type"], "export_request")
        self.assertEqual(result["suggested_output"], "excel")


if __name__ == "__main__":
    unittest.main()
