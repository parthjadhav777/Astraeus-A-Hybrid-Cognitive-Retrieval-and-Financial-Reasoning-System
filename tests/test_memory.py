import unittest

from app.memory.memory_manager import MemoryManager


class TestMemoryManager(unittest.TestCase):
    def test_follow_up_resolution(self):
        memory = MemoryManager()
        memory.update_short_term({
            "active_metrics": ["operating margin"],
            "active_period": "Q3 FY26",
        })
        resolved = memory.resolve_query("Why did it decline?")
        self.assertTrue(resolved["is_follow_up"])
        self.assertIn("operating margin", resolved["resolved_query"].lower())


if __name__ == "__main__":
    unittest.main()
