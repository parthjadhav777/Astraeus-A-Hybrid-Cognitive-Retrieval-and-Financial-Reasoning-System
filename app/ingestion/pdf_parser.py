from pathlib import Path
from typing import List, Dict, Any
from app.config import DATA_DIR


class PDFParser:
    def __init__(self, source_dir: Path = DATA_DIR):
        self.source_dir = source_dir

    def discover_files(self) -> List[Path]:
        return list(self.source_dir.glob("*.pdf"))

    def parse(self, path: Path) -> List[Dict[str, Any]]:
        try:
            import pdfplumber
        except ImportError:
            raise ImportError("pdfplumber is required for PDF parsing. Install it via requirements.txt")

        parsed = []
        with pdfplumber.open(path) as pdf:
            for page_num, page in enumerate(pdf.pages, start=1):
                text = page.extract_text() or ""
                parsed.append({
                    "source": path.name,
                    "page": page_num,
                    "content": text,
                    "type": "pdf",
                })
        return parsed

    def load(self) -> List[Dict[str, Any]]:
        documents = []
        for path in self.discover_files():
            documents.extend(self.parse(path))
        return documents
