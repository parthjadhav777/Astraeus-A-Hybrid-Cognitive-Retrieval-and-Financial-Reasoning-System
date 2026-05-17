import re
from collections import defaultdict
from typing import Any, Dict, List

from app.utils.helpers import build_evidence_packet


class EvidenceBuilder:
    def build(self, retrieved_chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        evidence = []
        for chunk in retrieved_chunks:
            evidence.append({
                "source": chunk.get("source"),
                "content": chunk.get("content"),
                "metadata": {
                    "quarter": chunk.get("quarter"),
                    "section": chunk.get("section"),
                    "page": chunk.get("page"),
                    "chunk_type": chunk.get("chunk_type"),
                },
            })
        return evidence

    def compress(self, evidence: List[Dict[str, Any]], max_packets: int = 6) -> List[Dict[str, Any]]:
        if not evidence:
            return []

        grouped: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for item in evidence:
            metric = self._infer_metric(item.get("content", ""))
            grouped[metric].append(item)

        packets: List[Dict[str, Any]] = []
        for metric, items in list(grouped.items())[:max_packets]:
            trend = self._infer_trend(items)
            sources = sorted({item.get("source") for item in items if item.get("source")})
            packets.append(build_evidence_packet(metric, trend, items[:4], sources))

        return packets

    def format_for_prompt(self, evidence: List[Dict[str, Any]], packets: List[Dict[str, Any]] = None) -> str:
        lines = []
        if packets:
            for packet in packets:
                lines.append(f"Metric: {packet.get('metric')}")
                lines.append(f"Trend: {packet.get('trend')}")
                for item in packet.get("evidence", [])[:3]:
                    lines.append(f"- [{item.get('source')}] {(item.get('content') or '')[:220]}")
                lines.append("")
        else:
            for item in evidence[:8]:
                meta = item.get("metadata") or {}
                lines.append(
                    f"- [{item.get('source')}|{meta.get('quarter')}|{meta.get('section')}] "
                    f"{(item.get('content') or '')[:220]}"
                )
        return "\n".join(lines).strip()

    @staticmethod
    def _infer_metric(content: str) -> str:
        content_lower = content.lower()
        metrics = [
            "operating margin",
            "revenue growth",
            "net income",
            "cash flow",
            "revenue",
            "margin",
            "eps",
            "profit",
            "expenses",
            "employee",
        ]
        for metric in metrics:
            if metric in content_lower:
                return metric
        return "general_financial_context"

    @staticmethod
    def _infer_trend(items: List[Dict[str, Any]]) -> str:
        text = " ".join(item.get("content", "") for item in items).lower()
        if any(word in text for word in ("decline", "decrease", "fell", "down")):
            if any(word in text for word in ("recover", "improve", "increase", "up")):
                return "mixed movement with recovery signals"
            return "downward movement indicated"
        if any(word in text for word in ("increase", "growth", "improve", "up")):
            return "upward movement indicated"
        return "context available for analyst interpretation"
