import re
from typing import Any, Dict, List

STOCK_QUERY_PATTERN = re.compile(
    r"\b(stock|share|shares|bse|nse|500209|trading|price movement|"
    r"stock price|share price|market price|react|reacted|volatility)\b",
    re.IGNORECASE,
)

STOCK_BOOST_TERMS = [
    "500209.csv",
    "close price",
    "open price",
    "stock price",
    "trading",
    "BSE",
    "Infosys stock",
]


class RetrievalPlanner:
    """Maps query classification to retrieval strategy and metadata filters."""

    def plan(self, query: str, classification: Dict[str, Any]) -> Dict[str, Any]:
        quarters = classification.get("quarters") or []
        entities = classification.get("entities") or []
        query_type = classification.get("query_type", "factual_lookup")
        needs_stock = self._needs_stock_data(query, classification)

        chunk_types: List[str] = []
        if query_type in {"factual_lookup", "root_cause_analysis", "executive_summary"}:
            chunk_types = ["commentary", "text", "table"]
        elif query_type in {"metric_computation", "comparative_analysis"}:
            chunk_types = ["table", "commentary", "text"]
        elif query_type == "trend_analysis":
            chunk_types = ["table", "commentary", "text"]

        boost_terms = list(entities)
        for quarter in quarters:
            boost_terms.append(quarter)
            boost_terms.extend(re.findall(r"Q[1-4]", quarter, flags=re.IGNORECASE))

        if needs_stock:
            boost_terms.extend(STOCK_BOOST_TERMS)

        enriched_query = query
        if boost_terms:
            enriched_query = f"{query} {' '.join(dict.fromkeys(boost_terms))}"

        metadata_filters: Dict[str, Any] = {
            "quarters": quarters,
            "chunk_types": chunk_types,
        }
        if needs_stock:
            metadata_filters["prefer_stock_csv"] = True
            metadata_filters["min_csv_chunks"] = 2
            metadata_filters["skip_quarter_filter_for"] = ["csv"]

        return {
            "query": enriched_query,
            "metadata_filters": metadata_filters,
            "top_k": 10 if query_type in {"executive_summary", "report_generation"} else 8,
            "prefer_commentary": query_type in {"root_cause_analysis", "executive_summary"},
            "needs_stock_data": needs_stock,
        }

    @staticmethod
    def _needs_stock_data(query: str, classification: Dict[str, Any]) -> bool:
        if STOCK_QUERY_PATTERN.search(query):
            return True
        if classification.get("requires_timeseries") and STOCK_QUERY_PATTERN.search(query):
            return True
        if classification.get("query_type") == "trend_analysis" and re.search(
            r"\b(stock|price|market|trading|500209)\b", query, re.IGNORECASE
        ):
            return True
        return False
