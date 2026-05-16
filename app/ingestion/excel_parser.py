from pathlib import Path
from typing import List, Dict, Any
from app.config import DATA_DIR


class ExcelParser:
    def __init__(self, source_dir: Path = DATA_DIR):
        self.source_dir = source_dir

    def discover_files(self) -> List[Path]:
        return [p for p in self.source_dir.glob("*.xls*") if p.suffix in {".xls", ".xlsx"}]

    def parse(self, path: Path) -> List[Dict[str, Any]]:
        import pandas as pd

        workbook = pd.read_excel(path, sheet_name=None, dtype=str)
        parsed: List[Dict[str, Any]] = []
        for sheet_name, df in workbook.items():
            df = df.fillna("")
            records = df.to_dict(orient="records")
            for record in records:
                content = " | ".join(f"{key}: {value}" for key, value in record.items())
                parsed.append({
                    "source": path.name,
                    "sheet": sheet_name,
                    "content": content,
                    "type": "excel",
                    "record": record,
                })
        return parsed

    def load(self) -> List[Dict[str, Any]]:
        documents: List[Dict[str, Any]] = []
        for path in self.discover_files():
            documents.extend(self.parse(path))
        return documents
