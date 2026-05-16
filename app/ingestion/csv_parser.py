from pathlib import Path
from typing import List, Dict, Any
from app.config import DATA_DIR


class CSVParser:
    def __init__(self, source_dir: Path = DATA_DIR):
        self.source_dir = source_dir

    def discover_files(self) -> List[Path]:
        return list(self.source_dir.glob("*.csv"))

    def parse(self, path: Path) -> List[Dict[str, Any]]:
        import pandas as pd

        df = pd.read_csv(path, dtype=str, keep_default_na=False)
        records = df.to_dict(orient="records")
        documents = []
        for record in records:
            content = " | ".join(f"{key}: {value}" for key, value in record.items())
            documents.append({
                "source": path.name,
                "content": content,
                "type": "csv",
                "record": record,
            })
        return documents

    def load(self) -> List[Dict[str, Any]]:
        documents: List[Dict[str, Any]] = []
        for path in self.discover_files():
            documents.extend(self.parse(path))
        return documents
