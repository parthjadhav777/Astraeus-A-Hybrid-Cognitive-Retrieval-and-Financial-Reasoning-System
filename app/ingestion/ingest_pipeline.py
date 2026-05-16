import re
from pathlib import Path
from typing import List, Dict, Any
from app.config import DATA_DIR
from app.ingestion.csv_parser import CSVParser
from app.ingestion.excel_parser import ExcelParser
from app.ingestion.pdf_parser import PDFParser
from app.ingestion.chunking import Chunker

QUARTER_PATTERN = re.compile(r"(Q[1-4]\s*(?:FY)?\s*\d{2,4}|FY\d{2,4})", re.IGNORECASE)


class IngestPipeline:
    def __init__(self, source_dir: Path = None):
        source_dir = source_dir or DATA_DIR
        self.csv_parser = CSVParser(source_dir)
        self.excel_parser = ExcelParser(source_dir)
        self.pdf_parser = PDFParser(source_dir)
        self.chunker = Chunker()

    def load_documents(self) -> List[Dict[str, Any]]:
        documents: List[Dict[str, Any]] = []
        documents.extend(self.csv_parser.load())
        documents.extend(self.excel_parser.load())
        documents.extend(self.pdf_parser.load())
        return documents

    def load_and_chunk(self) -> List[Dict[str, Any]]:
        documents = self.load_documents()
        chunks: List[Dict[str, Any]] = []

        for doc in documents:
            if doc["type"] == "pdf":
                for chunk in self.chunker.chunk_text(doc["content"], source=doc["source"], page=doc.get("page")):
                    chunk_dict = chunk.to_dict()
                    chunk_dict["document_type"] = "pdf"
                    chunk_dict["quarter"] = self._extract_quarter(chunk_dict["content"]) or doc.get("quarter")
                    chunk_dict["metadata"] = {"page": chunk_dict["page"]}
                    chunks.append(chunk_dict)
            else:
                chunks.append({
                    "source": doc["source"],
                    "content": doc["content"],
                    "quarter": self._extract_quarter(doc["content"]),
                    "section": doc.get("sheet") or doc.get("type"),
                    "page": None,
                    "chunk_type": "table" if doc["type"] in {"csv", "excel"} else "text",
                    "document_type": doc["type"],
                    "metadata": {"record": doc.get("record")},
                })

        return chunks

    @staticmethod
    def _extract_quarter(text: str) -> str:
        if not text:
            return None
        match = QUARTER_PATTERN.search(text)
        if not match:
            return None
        quarter = match.group(0).upper().replace("FY ", "FY").replace(" ", "")
        return quarter
