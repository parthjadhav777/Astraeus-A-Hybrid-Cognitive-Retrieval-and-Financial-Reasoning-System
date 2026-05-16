from pathlib import Path
from typing import Any, Dict, List


class ExcelGenerator:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir

    def generate(self, workbook_name: str, sheets: Dict[str, List[Dict[str, Any]]]) -> Path:
        output_path = self.output_dir / f"{workbook_name.replace(' ', '_')}.xlsx"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            import pandas as pd
            with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
                for sheet_name, rows in sheets.items():
                    df = pd.DataFrame(rows)
                    df.to_excel(writer, sheet_name=sheet_name[:31], index=False)
        except ImportError:
            raise ImportError("pandas and openpyxl are required for Excel export.")
        return output_path
