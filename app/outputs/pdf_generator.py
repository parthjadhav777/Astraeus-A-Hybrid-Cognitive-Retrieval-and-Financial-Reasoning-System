from pathlib import Path
from typing import Any, Dict, List, Optional


class PDFGenerator:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir

    def generate(
        self,
        title: str,
        summary: str,
        tables: Optional[List[Dict[str, Any]]] = None,
        charts: Optional[List[Any]] = None,
        citations: Optional[List[str]] = None,
    ) -> Path:
        output_path = self.output_dir / f"{title.replace(' ', '_')}.pdf"
        output_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

            doc = SimpleDocTemplate(str(output_path), pagesize=letter)
            styles = getSampleStyleSheet()
            story = [
                Paragraph(self._escape(title), styles["Title"]),
                Spacer(1, 12),
                Paragraph("Executive Summary", styles["Heading2"]),
                Paragraph(self._escape(summary[:6000]), styles["BodyText"]),
            ]

            if tables:
                story.append(Spacer(1, 12))
                story.append(Paragraph("Key Metrics", styles["Heading2"]))
                for row in tables[:12]:
                    story.append(Paragraph(self._escape(str(row)), styles["BodyText"]))

            if citations:
                story.append(Spacer(1, 12))
                story.append(Paragraph("Citations", styles["Heading2"]))
                for citation in citations[:20]:
                    story.append(Paragraph(self._escape(f"- {citation}"), styles["BodyText"]))

            doc.build(story)
            return output_path
        except ImportError:
            return self._write_text_fallback(output_path, title, summary, citations)

    @staticmethod
    def _write_text_fallback(output_path: Path, title: str, summary: str, citations: Optional[List[str]]) -> Path:
        with open(output_path.with_suffix(".txt"), "w", encoding="utf-8") as handle:
            handle.write(title + "\n\n")
            handle.write(summary + "\n\n")
            if citations:
                handle.write("Citations:\n")
                for citation in citations:
                    handle.write(f"- {citation}\n")
        return output_path.with_suffix(".txt")

    @staticmethod
    def _escape(text: str) -> str:
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace("\n", "<br/>")
        )
