import unittest

from app.reasoning.query_classifier import QueryClassifier

BENCHMARK_QUERIES = [
    ("What was Q3 revenue?", "factual_lookup"),
    ("Revenue growth from Q2 to Q4?", "metric_computation"),
    ("Compare Q2 and Q4 margins", "comparative_analysis"),
    ("How did stock react after Q3?", "trend_analysis"),
    ("Summarize FY26 performance", "executive_summary"),
    ("Why did margins decline?", "root_cause_analysis"),
    ("Generate quarterly review report", "report_generation"),
    ("Export employee trends", "export_request"),
]


class TestBenchmarkSuite(unittest.TestCase):
    def setUp(self):
        self.classifier = QueryClassifier()

    def test_benchmark_classification_coverage(self):
        for query, expected_type in BENCHMARK_QUERIES:
            with self.subTest(query=query):
                result = self.classifier.classify(query)
                self.assertEqual(result["query_type"], expected_type)


if __name__ == "__main__":
    unittest.main()
