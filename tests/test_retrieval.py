import unittest
from app.retrieval.bm25_index import BM25Index
from app.retrieval.vector_store import VectorStore


class TestRetrievalComponents(unittest.TestCase):
    def setUp(self):
        self.documents = [
            {"content": "Revenue grew 10% in Q3 FY26.", "source": "doc1"},
            {"content": "Operating margin improved in the same quarter.", "source": "doc2"},
            {"content": "Stock price reacted positively after the earnings release.", "source": "doc3"},
        ]

    def test_bm25_search(self):
        bm25 = BM25Index()
        bm25.add_documents(self.documents)
        results = bm25.search("Q3 revenue")
        self.assertTrue(results)
        self.assertEqual(results[0], 0)

    def test_vector_store_search(self):
        vector_store = VectorStore()
        vector_store.add_documents(self.documents)
        results = vector_store.search("revenue growth")
        self.assertTrue(results)
        self.assertIn(0, results)


if __name__ == "__main__":
    unittest.main()
