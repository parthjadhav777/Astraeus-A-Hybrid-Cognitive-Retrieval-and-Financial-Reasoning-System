import re
from typing import Dict, List, Optional

MDA_KEYWORDS = ("management discussion", "md&a", "operational review", "business outlook")
RISK_KEYWORDS = ("risk factors", "risk management", "principal risks")
TABLE_LINE_PATTERN = re.compile(r"^\s*[\d$%,.\-]+\s+[\d$%,.\-]+")


class FinancialChunk:
    def __init__(
        self,
        content: str,
        source: str,
        quarter: str = None,
        section: str = None,
        page: int = None,
        chunk_type: str = None,
    ):
        self.content = content
        self.source = source
        self.quarter = quarter
        self.section = section
        self.page = page
        self.chunk_type = chunk_type

    def to_dict(self) -> Dict[str, any]:
        return {
            "content": self.content,
            "source": self.source,
            "quarter": self.quarter,
            "section": self.section,
            "page": self.page,
            "chunk_type": self.chunk_type,
        }


class Chunker:
    HEADER_PATTERN = re.compile(r"^[A-Z0-9 .&/-]{8,}$")

    def chunk_text(self, text: str, source: str, section: str = None, page: int = None) -> List[FinancialChunk]:
        normalized = text.replace("\r", "")
        blocks = [block.strip() for block in re.split(r"\n{2,}", normalized) if block.strip()]
        chunks: List[FinancialChunk] = []
        current_section = section or "unknown"

        for block in blocks:
            header = self._parse_header(block)
            if header and self._is_header_block(block):
                current_section = header
                continue

            content = self._clean_block(block)
            if not content:
                continue

            chunk_type = self._infer_chunk_type(content, current_section)
            chunks.append(FinancialChunk(
                content=content,
                source=source,
                quarter=None,
                section=current_section,
                page=page,
                chunk_type=chunk_type,
            ))

        return chunks

    def _parse_header(self, block: str) -> str:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            return ""
        candidate = lines[0]
        if self._looks_like_header(candidate):
            return candidate
        return ""

    def _looks_like_header(self, line: str) -> bool:
        return bool(self.HEADER_PATTERN.match(line)) and line.upper() == line

    def _is_header_block(self, block: str) -> bool:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        return len(lines) == 1 and self._looks_like_header(lines[0])

    def _clean_block(self, block: str) -> str:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        return " ".join(lines)

    def _infer_chunk_type(self, content: str, section: str) -> str:
        section_lower = (section or "").lower()
        content_lower = content.lower()
        if any(keyword in section_lower or keyword in content_lower for keyword in MDA_KEYWORDS):
            return "commentary"
        if any(keyword in section_lower for keyword in RISK_KEYWORDS):
            return "commentary"
        if self._looks_like_table(content):
            return "table"
        return "commentary"

    @staticmethod
    def _looks_like_table(content: str) -> bool:
        lines = [line for line in content.splitlines() if line.strip()]
        if len(lines) < 2:
            return False
        table_like = sum(1 for line in lines if TABLE_LINE_PATTERN.search(line))
        return table_like >= max(2, len(lines) // 2)
