from typing import Any, Dict, List, Optional

from app.prompts.reasoning_prompts import FINANCIAL_REASONING_PROMPT


class FinancialReasoner:
    def reason(
        self,
        query_context: Dict[str, Any],
        evidence: List[Dict[str, Any]],
        evidence_packets: Optional[List[Dict[str, Any]]] = None,
        analytics: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        if not evidence and not analytics:
            return {
                "evidence": [],
                "analysis": (
                    "Documents do not explicitly mention the requested information. "
                    "No relevant evidence was retrieved from indexed sources."
                ),
                "recommendation": "Rephrase the query with a quarter, metric, or document reference.",
                "system_prompt": FINANCIAL_REASONING_PROMPT,
            }

        sources = sorted({item.get("source") for item in evidence if item.get("source")})
        packet_lines = []
        if evidence_packets:
            for packet in evidence_packets[:5]:
                packet_lines.append(
                    f"- {packet.get('metric')}: {packet.get('trend')} "
                    f"(sources: {', '.join(packet.get('sources') or [])})"
                )

        analytics_lines = []
        if analytics:
            if analytics.get("reaction_summary"):
                analytics_lines.append(f"- {analytics['reaction_summary']}")
            for row in analytics.get("computed_metrics") or []:
                analytics_lines.append(f"- {row.get('metric')}: {row.get('value')}")

        snippets = [item.get("content", "")[:240] for item in evidence[:3]]
        supporting = [
            "**Evidence highlights**",
            *[f"- {snippet.strip()}" for snippet in snippets if snippet.strip()],
            f"- Retrieved {len(evidence)} items from {', '.join(sources) if sources else 'indexed documents'}.",
            *(packet_lines if packet_lines else []),
            *(analytics_lines if analytics_lines else []),
            "",
            self._interpret(query_context, evidence_packets, analytics),
        ]
        analysis_lines = [
            "## Direct Answer",
            self._final_answer(query_context, evidence, analytics),
            "",
            "## Supporting Analysis",
            "\n".join(supporting),
            "",
            "## Uncertainty & Limitations",
            "Validate all figures against the cited source documents before making investment decisions.",
        ]

        recommendation = self._recommendation(query_context)
        return {
            "evidence": evidence,
            "evidence_packets": evidence_packets or [],
            "analytics": analytics,
            "analysis": "\n".join(analysis_lines),
            "recommendation": recommendation,
            "system_prompt": FINANCIAL_REASONING_PROMPT,
        }

    @staticmethod
    def _interpret(
        query_context: Dict[str, Any],
        evidence_packets: Optional[List[Dict[str, Any]]],
        analytics: Optional[Dict[str, Any]],
    ) -> str:
        query_type = query_context.get("query_type")
        if query_type == "metric_computation" and analytics:
            return "- Numeric analysis was performed on structured market data; validate against filing disclosures before conclusions."
        if query_type == "trend_analysis" and analytics:
            return "- Time-series behavior suggests directional movement around the referenced event window."
        if evidence_packets:
            return "- Compressed evidence indicates thematic movement across the requested financial dimensions."
        return "- Evidence supports an analyst-style interpretation grounded in retrieved disclosures."

    @staticmethod
    def _final_answer(
        query_context: Dict[str, Any],
        evidence: List[Dict[str, Any]],
        analytics: Optional[Dict[str, Any]],
    ) -> str:
        entities = ", ".join(query_context.get("entities") or []) or "requested metrics"
        quarters = ", ".join(query_context.get("quarters") or []) or "the referenced period"
        if not evidence and analytics:
            return f"Structured analysis for {entities} around {quarters} is available from computed datasets."
        if evidence:
            return f"Based on indexed documents, {entities} for {quarters} can be analyzed with cited evidence below."
        return "Insufficient evidence to provide a confident factual answer."

    @staticmethod
    def _recommendation(query_context: Dict[str, Any]) -> str:
        query_type = query_context.get("query_type")
        if query_type == "export_request":
            return "Export structured tables with evidence references for auditability."
        if query_type == "report_generation":
            return "Generate a PDF report with executive summary, metrics, and citations."
        return "Validate numerical findings against source documents and cite every factual claim."
