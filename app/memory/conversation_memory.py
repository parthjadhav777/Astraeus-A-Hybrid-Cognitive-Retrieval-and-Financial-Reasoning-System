import re
from typing import Any, Dict, List


class ConversationMemory:
    def __init__(self):
        self.state: Dict[str, Any] = {
            "active_company": "Infosys",
            "active_metrics": [],
            "active_period": None,
            "previous_comparison": None,
            "last_generated_output": None,
            "conversation_goal": None,
        }
        self.turn_count = 0

    def update(self, updates: Dict[str, Any]):
        self.state.update({k: v for k, v in updates.items() if v is not None})
        self.turn_count += 1

    def resolve_follow_up(self, query: str) -> Dict[str, Any]:
        resolved_query = query
        replacements = []

        if self._is_follow_up(query):
            metric = self.state.get("active_metrics", [])
            period = self.state.get("active_period")
            comparison = self.state.get("previous_comparison")

            if metric and re.search(r"\b(it|that|this|same metric)\b", query, flags=re.IGNORECASE):
                metric_text = metric[0] if isinstance(metric, list) else str(metric)
                resolved_query = re.sub(
                    r"\b(it|that|this|same metric)\b",
                    metric_text,
                    resolved_query,
                    flags=re.IGNORECASE,
                )
                replacements.append(f"metric={metric_text}")

            if period and re.search(r"\b(that quarter|last quarter|same period|then)\b", query, flags=re.IGNORECASE):
                resolved_query = re.sub(
                    r"\b(that quarter|last quarter|same period|then)\b",
                    str(period),
                    resolved_query,
                    flags=re.IGNORECASE,
                )
                replacements.append(f"period={period}")

            if comparison and "compare" in query.lower() and "previous" in query.lower():
                resolved_query = f"{resolved_query} ({comparison})"
                replacements.append(f"comparison={comparison}")

        return {
            "original_query": query,
            "resolved_query": resolved_query,
            "resolved_entities": self.state.get("active_metrics", []),
            "resolved_period": self.state.get("active_period"),
            "replacements": replacements,
            "is_follow_up": self._is_follow_up(query),
        }

    def summarize(self) -> Dict[str, Any]:
        return self.state.copy()

    @staticmethod
    def _is_follow_up(query: str) -> bool:
        patterns = [
            r"\bwhy\b",
            r"\bwhat caused\b",
            r"\bdid that\b",
            r"\bcontinue\b",
            r"\bit\b",
            r"\bthat\b",
            r"\bsame metric\b",
            r"\blast quarter\b",
        ]
        return any(re.search(pattern, query, flags=re.IGNORECASE) for pattern in patterns)
