from typing import Dict, Any, List


class FinancialReasoner:
    def __init__(self):
        pass

    def reason(self, query_context: Dict[str, Any], evidence: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not evidence:
            return {
                "evidence": [],
                "analysis": "No relevant evidence was found in the indexed documents.",
                "recommendation": "Review the ingestion pipeline and source documents for the requested metrics.",
            }

        sources = sorted({item.get("source") for item in evidence if item.get("source")})
        snippets = [item.get("content", "")[:240] for item in evidence[:3]]
        analysis_lines = [
            "Evidence Extraction:",
            *[f"- {snippet.strip()}" for snippet in snippets],
            "",
            "Trend Identification:",
            f"- Retrieved {len(evidence)} relevant evidence chunks from {', '.join(sources)}.",
            "",
            "Financial Interpretation:",
            "- The extracted evidence suggests the analysis should focus on the requested financial metrics and quarterly comparisons.",
            "",
            "Business Implication:",
            "- These signals are useful for identifying performance drivers and contextualizing quarter-to-quarter movement.",
        ]

        recommendation = "Use the retrieved evidence to validate numerical findings and support conclusions with citations."
        if query_context.get("query_type") == "export_request":
            recommendation = "Generate an Excel export that contains the requested trend tables and source references."
        elif query_context.get("query_type") == "report_generation":
            recommendation = "Build a PDF report that combines executive summary, key metrics, and commentary citations."

        return {
            "evidence": evidence,
            "analysis": "\n".join(analysis_lines),
            "recommendation": recommendation,
        }
