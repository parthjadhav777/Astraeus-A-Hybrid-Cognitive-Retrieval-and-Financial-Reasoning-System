from typing import Dict, Any, List


class MetricCalculator:
    def __init__(self):
        pass

    def calculate_delta(self, values: List[float]) -> Dict[str, Any]:
        if len(values) < 2:
            return {"delta": None}
        return {"delta": values[-1] - values[-2], "percent_change": None}

    def compute_ratio(self, numerator: float, denominator: float) -> Dict[str, Any]:
        if denominator == 0:
            return {"ratio": None}
        return {"ratio": numerator / denominator}
