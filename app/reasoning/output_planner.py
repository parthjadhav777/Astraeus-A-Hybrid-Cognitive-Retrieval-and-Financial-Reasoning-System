from pathlib import Path
from typing import Any, Dict, List, Optional

from app.config import EXPORTS_DIR, REPORTS_DIR
from app.outputs.excel_generator import ExcelGenerator
from app.outputs.pdf_generator import PDFGenerator
class OutputPlanner:
    def __init__(self, reports_dir: Path = None, exports_dir: Path = None):
        self.pdf_generator = PDFGenerator(reports_dir or REPORTS_DIR)
        self.excel_generator = ExcelGenerator(exports_dir or EXPORTS_DIR)

    def produce(
        self,
        query: str,
        classification: Dict[str, Any],
        response_text: str,
        evidence: List[Dict[str, Any]],
        analytics: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        modality = classification.get("suggested_output", "markdown")
        full_markdown = response_text

        result: Dict[str, Any] = {
            "modality": modality,
            "response": full_markdown,
            "artifact_path": None,
        }

        if modality == "pdf":
            title = self._title_from_query(query)
            path = self.pdf_generator.generate(
                title=title,
                summary=full_markdown,
                tables=self._tables_from_analytics(analytics),
                citations=[item.get("source") for item in evidence if item.get("source")],
            )
            result["artifact_path"] = str(path)
        elif modality == "excel":
            sheets = self._excel_sheets(query, evidence, analytics)
            path = self.excel_generator.generate(
                workbook_name=self._title_from_query(query),
                sheets=sheets,
            )
            result["artifact_path"] = str(path)

        return result

    @staticmethod
    def _title_from_query(query: str) -> str:
        cleaned = "".join(ch if ch.isalnum() or ch in " -_" else "" for ch in query)
        return (cleaned[:60] or "financial_report").strip()

    @staticmethod
    def _tables_from_analytics(analytics: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not analytics:
            return []
        rows = analytics.get("rows") or analytics.get("results") or []
        return rows if isinstance(rows, list) else []

    @staticmethod
    def _excel_sheets(
        query: str,
        evidence: List[Dict[str, Any]],
        analytics: Optional[Dict[str, Any]],
    ) -> Dict[str, List[Dict[str, Any]]]:
        summary_rows = [{"query": query, "evidence_count": len(evidence)}]
        evidence_rows = [
            {
                "source": item.get("source"),
                "quarter": (item.get("metadata") or {}).get("quarter"),
                "section": (item.get("metadata") or {}).get("section"),
                "content": (item.get("content") or "")[:500],
            }
            for item in evidence
        ]
        sheets = {
            "Summary": summary_rows,
            "Evidence": evidence_rows,
        }
        if analytics and analytics.get("computed_metrics"):
            sheets["Calculations"] = analytics["computed_metrics"]
        if analytics and analytics.get("time_series"):
            sheets["Quarterly Trends"] = analytics["time_series"]
        return sheets
