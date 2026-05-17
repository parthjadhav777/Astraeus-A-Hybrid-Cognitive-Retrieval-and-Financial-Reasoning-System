from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from app.analytics.metric_calculator import MetricCalculator


class DataFrameEngine:
    def __init__(self, data_dir: Optional[Path] = None):
        self.data_dir = data_dir
        self.calculator = MetricCalculator()
        self._cache: Dict[str, pd.DataFrame] = {}

    def load_csv(self, filename: str) -> pd.DataFrame:
        if filename in self._cache:
            return self._cache[filename]
        if not self.data_dir:
            raise ValueError("data_dir is required to load CSV files.")
        path = self.data_dir / filename
        df = pd.read_csv(path)
        self._cache[filename] = df
        return df

    def compute_growth(self, series: List[float]) -> Dict[str, Any]:
        if len(series) < 2:
            return {"growth": None, "percent_change": None}
        delta = self.calculator.calculate_delta(series)
        return {
            "growth": delta.get("delta"),
            "percent_change": delta.get("percent_change"),
        }

    def stock_summary(self, filename: str = "500209.csv", window: int = 20) -> Dict[str, Any]:
        df = self.load_csv(filename)
        close_col = self._find_column(df, ["close price", "close"])
        date_col = self._find_column(df, ["date"])
        if close_col is None:
            return {"error": "Close price column not found."}

        closes = pd.to_numeric(df[close_col], errors="coerce").dropna()
        if closes.empty:
            return {"error": "No numeric close prices found."}

        recent = closes.head(window).tolist()
        growth = self.compute_growth(list(reversed(recent)))
        return {
            "rows": df.head(window).to_dict(orient="records"),
            "time_series": [
                {"period_index": idx, "close_price": value}
                for idx, value in enumerate(reversed(recent))
            ],
            "computed_metrics": [
                {
                    "metric": "close_price_change",
                    "latest": recent[0] if recent else None,
                    "growth": growth.get("growth"),
                    "percent_change": growth.get("percent_change"),
                }
            ],
            "date_column": date_col,
            "summary": f"Analyzed {min(window, len(closes))} trading sessions.",
        }

    def pivot_metrics(self, data: List[Dict[str, Any]], index: str, values: List[str]) -> Dict[str, Any]:
        if not data:
            return {"index": index, "values": values, "results": []}
        df = pd.DataFrame(data)
        available = [col for col in values if col in df.columns]
        if index not in df.columns or not available:
            return {"index": index, "values": values, "results": data}
        pivoted = df.groupby(index)[available].mean(numeric_only=True).reset_index()
        return {"index": index, "values": values, "results": pivoted.to_dict(orient="records")}

    @staticmethod
    def _find_column(df: pd.DataFrame, candidates: List[str]) -> Optional[str]:
        normalized = {col.lower().strip(): col for col in df.columns}
        for candidate in candidates:
            if candidate in normalized:
                return normalized[candidate]
        return None
