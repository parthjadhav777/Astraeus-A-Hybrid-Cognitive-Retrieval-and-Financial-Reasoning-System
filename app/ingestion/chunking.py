import re
from typing import Dict, List


class FinancialChunk:
    def __init__(self, content: str, source: str, quarter: str = None, section: str = None, page: int = None, chunk_type: str = None):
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

    def __init__(self):
        pass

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
            if content:
                chunks.append(FinancialChunk(
                    content=content,
                    source=source,
                    quarter=None,
                    section=current_section,
                    page=page,
                    chunk_type="commentary",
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
