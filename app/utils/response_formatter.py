import re
from typing import Any, Dict, List, Optional

from app.utils.citations import build_citations_block, format_citation, unique_sources


def _strip_existing_citations(text: str) -> str:
    if not text:
        return ""
    lowered = text.lower()
    for marker in ("## citations", "# citations", "## sources", "# sources"):
        idx = lowered.find(marker)
        if idx != -1:
            text = text[:idx]
    return text.strip()


def _extract_section(text: str, headers: List[str]) -> str:
    for header in headers:
        pattern = rf"(?:^|\n)#{{1,3}}\s*{re.escape(header)}\s*\n([\s\S]*?)(?=\n#{{1,3}}\s|\Z)"
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return ""


def _extract_direct_answer(analysis: str) -> str:
    for header in (
        "Direct Answer",
        "Final Answer",
        "Answer",
        "5. Final Answer",
    ):
        body = _extract_section(analysis, header)
        if body:
            return body

    numbered = re.search(
        r"(?:^|\n)(?:5\.|##\s*5\.)\s*Final Answer\s*\n([\s\S]+?)(?=\n(?:#|\d+\.)|\Z)",
        analysis,
        flags=re.IGNORECASE,
    )
    if numbered:
        return numbered.group(1).strip()

    lines = [line.strip() for line in analysis.splitlines() if line.strip()]
    if not lines:
        return analysis.strip()
    if lines[0].startswith("#"):
        return "\n".join(lines[1:3]).strip() or analysis.strip()
    return "\n".join(lines[:4]).strip()


def _extract_supporting_analysis(analysis: str) -> str:
    body = _extract_section(
        analysis,
        "Supporting Analysis",
    )
    if body:
        return body

    parts = []
    for header in (
        "Evidence Extraction",
        "Trend Identification",
        "Financial Interpretation",
        "Business Implication",
        "1. Evidence Extraction",
        "2. Trend Identification",
        "3. Financial Interpretation",
        "4. Business Implication",
    ):
        section = _extract_section(analysis, header.replace(r"^\d+\.\s*", ""))
        if not section and header[0].isdigit():
            section = _extract_section(analysis, header.split(". ", 1)[-1])
        if section:
            parts.append(f"**{header.split('. ')[-1]}**\n{section}")

    if parts:
        return "\n\n".join(parts)

    cleaned = _strip_existing_citations(analysis)
    direct = _extract_direct_answer(cleaned)
    if direct and direct in cleaned:
        remainder = cleaned.replace(direct, "", 1).strip()
        return remainder if len(remainder) > 80 else ""
    return cleaned if len(cleaned) > len(direct) + 40 else ""


def format_chat_response(
    query: str,
    analysis: str,
    evidence: List[Dict[str, Any]],
    recommendation: Optional[str] = None,
    artifact_path: Optional[str] = None,
    modality: str = "markdown",
    analytics: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    analysis = _strip_existing_citations(analysis or "")
    direct_answer = _extract_direct_answer(analysis) or analysis or (
        "_No analysis could be generated from the available evidence._"
    )
    supporting = _extract_supporting_analysis(analysis)

    citations_md = build_citations_block(evidence)
    sources = unique_sources(evidence)
    citations_list = [
        {
            "reference": format_citation(item),
            "source": item.get("source"),
            "excerpt": (item.get("content") or "")[:200],
        }
        for item in evidence[:12]
    ]

    sections = [
        "# Answer to Your Question",
        "",
        f"**You asked:** {query.strip()}",
        "",
        direct_answer,
    ]

    if supporting and supporting != direct_answer:
        sections.extend(["", "---", "", "## Supporting Analysis", "", supporting])

    if analytics and analytics.get("computed_metrics"):
        sections.extend(["", "## Computed Metrics", ""])
        for row in analytics["computed_metrics"][:6]:
            metric = row.get("metric", "metric")
            value = row.get("value", row.get("percent_change", row.get("growth")))
            sections.append(f"- **{metric}:** {value}")

    if recommendation and recommendation.strip():
        sections.extend(["", "## Analyst Note", "", recommendation.strip()])

    sections.extend(["", "---", "", citations_md])

    if artifact_path:
        artifact_name = artifact_path.split("\\")[-1].split("/")[-1]
        label = "PDF report" if modality == "pdf" else "Excel workbook" if modality == "excel" else "file"
        sections.extend([
            "",
            "## Download",
            "",
            f"A **{label}** was generated for this request: `{artifact_name}`",
            "",
            f"_Path: `{artifact_path}`_",
        ])

    formatted = "\n".join(sections).strip() + "\n"

    return {
        "formatted_response": formatted,
        "answer": direct_answer,
        "supporting_analysis": supporting,
        "citations_markdown": citations_md,
        "citations": citations_list,
        "sources": sources,
        "artifact_path": artifact_path,
        "modality": modality,
    }
