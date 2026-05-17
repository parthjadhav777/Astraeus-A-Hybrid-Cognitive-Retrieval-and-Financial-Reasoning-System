from datetime import datetime
from typing import Any, Dict, List, Optional

import pandas as pd

from app.analytics.metric_calculator import MetricCalculator


class StockAnalyzer:
    def __init__(self):
        self.calculator = MetricCalculator()

    def analyze_price_reaction(
        self,
        price_data: List[Dict[str, Any]],
        event_date: Optional[str] = None,
        window_before: int = 5,
        window_after: int = 5,
    ) -> Dict[str, Any]:
        if not price_data:
            return {
                "event_date": event_date,
                "price_trend": None,
                "volatility": None,
                "reaction_summary": "No price data available.",
            }

        df = pd.DataFrame(price_data)
        date_col = self._find_column(df, ["date"])
        close_col = self._find_column(df, ["close price", "close"])
        if close_col is None:
            return {
                "event_date": event_date,
                "price_trend": None,
                "volatility": None,
                "reaction_summary": "Close price column missing.",
            }

        df[close_col] = pd.to_numeric(df[close_col], errors="coerce")
        df = df.dropna(subset=[close_col])
        if df.empty:
            return {
                "event_date": event_date,
                "price_trend": None,
                "volatility": None,
                "reaction_summary": "No valid price observations.",
            }

        if date_col:
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce", dayfirst=True)
            df = df.sort_values(date_col, ascending=False)

        if event_date and date_col:
            event_ts = pd.to_datetime(event_date, errors="coerce", dayfirst=True)
            if pd.notna(event_ts):
                idx = (df[date_col] - event_ts).abs().idxmin()
                event_row = df.loc[idx]
                before = df[df[date_col] > event_row[date_col]].head(window_before)
                after = df[df[date_col] < event_row[date_col]].head(window_after)
                before_avg = before[close_col].mean() if not before.empty else None
                after_avg = after[close_col].mean() if not after.empty else None
                reaction = None
                if before_avg and after_avg:
                    reaction = self.calculator.percent_change(before_avg, after_avg)
                return {
                    "event_date": str(event_row[date_col].date()) if pd.notna(event_row[date_col]) else event_date,
                    "price_trend": "up" if reaction and reaction > 0 else "down" if reaction and reaction < 0 else "flat",
                    "volatility": float(df[close_col].head(window_before + window_after).std()),
                    "reaction_summary": f"Estimated post-event move: {reaction:.2f}%" if reaction is not None else "Insufficient window around event.",
                    "computed_metrics": [
                        {"metric": "pre_event_avg_close", "value": before_avg},
                        {"metric": "post_event_avg_close", "value": after_avg},
                        {"metric": "reaction_percent", "value": reaction},
                    ],
                }

        recent = df[close_col].head(window_before + window_after).tolist()
        growth = self.calculator.calculate_delta(list(reversed(recent)))
        volatility = float(pd.Series(recent).std()) if len(recent) > 1 else None
        return {
            "event_date": event_date,
            "price_trend": "up" if growth.get("delta") and growth["delta"] > 0 else "down" if growth.get("delta") and growth["delta"] < 0 else "flat",
            "volatility": volatility,
            "reaction_summary": f"Recent close change: {growth.get('percent_change'):.2f}%" if growth.get("percent_change") is not None else "Recent trend computed from latest prices.",
            "computed_metrics": [{"metric": "recent_close_change_pct", "value": growth.get("percent_change")}],
        }

    @staticmethod
    def _find_column(df: pd.DataFrame, candidates: List[str]) -> Optional[str]:
        normalized = {col.lower().strip(): col for col in df.columns}
        for candidate in candidates:
            if candidate in normalized:
                return normalized[candidate]
        return None
