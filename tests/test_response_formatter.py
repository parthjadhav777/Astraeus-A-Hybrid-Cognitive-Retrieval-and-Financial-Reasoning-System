import unittest

from app.utils.response_formatter import format_chat_response


class TestResponseFormatter(unittest.TestCase):
    def test_structured_sections(self):
        analysis = """## Direct Answer
Q3 revenue data is available in the investor workbook.

## Supporting Analysis
- Press release notes 0.6% sequential growth.

## Uncertainty & Limitations
Exact dollar total not stated in snippets.
"""
        evidence = [
            {
                "source": "investor-sheet.xls",
                "content": "Revenue Q3 FY26",
                "metadata": {"quarter": "Q3"},
            }
        ]
        result = format_chat_response(
            query="What was Q3 revenue?",
            analysis=analysis,
            evidence=evidence,
        )
        text = result["formatted_response"]
        self.assertIn("# Answer to Your Question", text)
        self.assertIn("**You asked:**", text)
        self.assertIn("## Sources & Citations", text)
        self.assertIn("investor-sheet.xls", text)
        self.assertNotIn("## Citations\n\n## Citations", text)


if __name__ == "__main__":
    unittest.main()
