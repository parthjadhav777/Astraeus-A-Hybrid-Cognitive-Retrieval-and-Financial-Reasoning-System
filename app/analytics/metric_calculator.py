from typing import Any, Dict, List, Optional


class MetricCalculator:
    def calculate_delta(self, values: List[float]) -> Dict[str, Any]:
        if len(values) < 2:
            return {"delta": None, "percent_change": None}
        delta = values[-1] - values[-2]
        percent_change = self.percent_change(values[-2], values[-1])
        return {"delta": delta, "percent_change": percent_change}

    def compute_ratio(self, numerator: float, denominator: float) -> Dict[str, Any]:
        if denominator == 0:
            return {"ratio": None}
        return {"ratio": numerator / denominator}

    @staticmethod
    def percent_change(base: float, current: float) -> Optional[float]:
        if base == 0:
            return None
        return ((current - base) / abs(base)) * 100.0
