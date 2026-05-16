from typing import Any, Dict, List


def safe_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def batch_iterable(items: List[Any], batch_size: int):
    for i in range(0, len(items), batch_size):
        yield items[i : i + batch_size]


def normalize_quarter_label(value: str) -> str:
    return value.strip().upper().replace("FY", "FY").replace("Q", "Q")


def build_evidence_packet(metric: str, trend: str, evidence: List[Dict[str, Any]], sources: List[str]) -> Dict[str, Any]:
    return {
        "metric": metric,
        "trend": trend,
        "evidence": evidence,
        "sources": sources,
    }
