import re
from typing import Dict, Any, List
from app.config import QUERY_TAXONOMY


class QueryClassifier:
    def __init__(self):
        self.taxonomy = QUERY_TAXONOMY

    def classify(self, text: str) -> Dict[str, Any]:
        text_lower = text.lower()
        query_type = self._infer_type(text_lower)
        entities = self._extract_entities(text)
        quarters = self._extract_quarters(text)
        tasks = self._decompose(text_lower, query_type)

        output = {
            "query_type": query_type,
            "tasks": tasks,
            "entities": entities,
            "quarters": quarters,
            "requires_calculation": query_type in {"metric_computation", "comparative_analysis", "trend_analysis"},
            "requires_semantic_context": query_type in {"factual_lookup", "comparative_analysis", "trend_analysis", "root_cause_analysis", "executive_summary"},
            "requires_timeseries": query_type in {"trend_analysis", "metric_computation"},
            "suggested_output": "pdf" if query_type in {"report_generation", "executive_summary"} else "excel" if query_type == "export_request" else "markdown",
        }
        return output

    def _infer_type(self, text: str) -> str:
        if any(token in text for token in ("what caused", "did that", "continue in", "same metric", "that decline")):
            return "followup_query"
        if "export" in text or "excel" in text:
            return "export_request"
        if ("pdf" in text or "report" in text) and any(
            word in text for word in ("generate", "create", "build", "produce", "downloadable")
        ):
            return "report_generation"
        if "generate" in text or "report" in text:
            return "report_generation"
        if "growth" in text or "calculate" in text or "compute" in text or "delta" in text:
            return "metric_computation"
        if "why" in text or "cause" in text or "explain" in text:
            if "compare" in text or "between" in text:
                return "comparative_analysis"
            return "root_cause_analysis"
        if "compare" in text or "versus" in text or " vs " in text:
            return "comparative_analysis"
        if "trend" in text or "react" in text or "follow" in text or "movement" in text or "stock" in text:
            return "trend_analysis"
        if "summarize" in text or "summary" in text or "overview" in text or "review" in text:
            return "executive_summary"
        if re.search(r"q[1-4]|fy\d{2}|quarter", text) and "what" in text:
            return "factual_lookup"
        if re.search(r"q[1-4]", text):
            return "factual_lookup"
        return "factual_lookup"

    def _extract_entities(self, text: str) -> List[str]:
        metrics = ["operating margin", "revenue growth", "net income", "cash flow", "revenue", "margin", "eps", "profit", "expenses"]
        return [metric for metric in metrics if metric in text.lower()]

    def _extract_quarters(self, text: str) -> List[str]:
        matches = re.findall(r"Q[1-4](?: FY\d{2,4})?|FY\d{2,4}", text, flags=re.IGNORECASE)
        return [match.upper().replace(" ", "") for match in matches]

    def _decompose(self, text: str, query_type: str) -> List[str]:
        tasks = []
        if "and explain" in text or "and why" in text or "and describe" in text:
            tasks.append("task_retrieve_metrics")
            tasks.append("task_compare_trends")
            tasks.append("task_synthesize_explanation")
            return tasks
        if query_type == "comparative_analysis":
            return ["task_compare_metrics", "task_build_context"]
        if query_type == "root_cause_analysis":
            return ["task_extract_drivers", "task_synthesize_reasoning"]
        return [f"task_{query_type}"]
